from decimal import Decimal, InvalidOperation
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from apps.accounts.permissions import IsCustomer, IsProvider, IsAdmin
from apps.chat.models import Conversation
from .models import Order, OrderStatus, OrderOffer, Rating, SupportTicket
from .serializers import (
    OrderSerializer, CreateOrderSerializer, OrderOfferSerializer,
    RatingSerializer, SupportTicketSerializer,
)
from .services import (
    calculate_commission, notify_order_status,
    finalize_order_completion, reverse_order_completion,
)


def _to_decimal(value, default=None):
    if value is None:
        return default
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return default


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status', 'is_urgent']
    ordering_fields = ['created_at', 'scheduled_at']

    def get_permissions(self):
        if self.action == 'create':
            return [IsCustomer()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateOrderSerializer
        return OrderSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related(
            'customer__user', 'provider__user', 'service', 'service__category'
        ).prefetch_related('images')
        if user.role == 'customer':
            return qs.filter(customer__user=user)
        if user.role == 'provider':
            return qs.filter(provider__user=user)
        if user.is_platform_admin:
            return qs
        return qs.none()

    def perform_create(self, serializer):
        order = serializer.save()
        if order.estimated_price:
            order.platform_commission = calculate_commission(order.estimated_price)
            order.save(update_fields=['platform_commission'])
        if order.provider_id and order.status == OrderStatus.PENDING:
            now = timezone.now()
            order.status = OrderStatus.ACCEPTED
            order.accepted_at = now
            order.save(update_fields=['status', 'accepted_at'])
            Conversation.objects.get_or_create(
                order=order,
                defaults={'customer': order.customer.user, 'provider': order.provider.user},
            )
            from apps.notifications.tasks import send_notification_task
            customer_name = order.customer.user.get_full_name() or order.customer.user.username
            send_notification_task.delay(
                order.provider.user.id, 'order_new',
                'طلب جديد مخصص لك', 'طلب جديد مخصص لك',
                f'{customer_name} — {order.title} ({order.city})',
                f'New order from {customer_name}',
                {'order_id': order.id, 'order_number': order.order_number},
            )

    @action(detail=True, methods=['post'], permission_classes=[IsProvider])
    def accept(self, request, pk=None):
        order = self.get_object()
        if order.status != OrderStatus.PENDING:
            return Response({'detail': 'لا يمكن قبول هذا الطلب'}, status=400)
        provider = request.user.provider_profile
        if order.provider_id and order.provider_id != provider.id:
            return Response({'detail': 'الطلب مخصص لحرفي آخر'}, status=400)
        if provider.kyc_status != 'approved' or provider.banned:
            return Response({'detail': 'حسابك غير مفعّل'}, status=403)
        order.provider = provider
        order.status = OrderStatus.ACCEPTED
        order.accepted_at = timezone.now()
        order.save()
        Conversation.objects.get_or_create(
            order=order,
            defaults={'customer': order.customer.user, 'provider': provider.user},
        )
        notify_order_status(order, 'order_accepted', 'تم قبول الطلب', f'قبل {provider.user.get_full_name()} طلبك')
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], permission_classes=[IsProvider])
    def reject(self, request, pk=None):
        order = self.get_object()
        if order.status != OrderStatus.PENDING:
            return Response({'detail': 'لا يمكن رفض هذا الطلب'}, status=400)
        return Response({'detail': 'تم تخطي الطلب'})

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        if new_status not in dict(OrderStatus.choices):
            return Response({'detail': 'حالة غير صالحة'}, status=400)
        user = request.user
        if user.is_platform_admin:
            order.status = new_status
            if new_status == OrderStatus.CANCELLED:
                order.cancelled_by = user
                order.cancellation_reason = request.data.get('reason', 'إلغاء إداري')
            order.save()
            notify_order_status(order, 'order_status', 'تحديث إداري', f'الحالة: {order.get_status_display()}')
            return Response(OrderSerializer(order).data)
        if user.role == 'customer':
            if order.customer.user_id != user.id:
                return Response({'detail': 'غير مصرح'}, status=403)
            if new_status != OrderStatus.CANCELLED:
                return Response({'detail': 'يمكن للعميل إلغاء الطلب فقط'}, status=403)
            if order.status not in (OrderStatus.PENDING, OrderStatus.ACCEPTED):
                return Response({'detail': 'لا يمكن إلغاء هذا الطلب'}, status=400)
            order.status = OrderStatus.CANCELLED
            order.cancelled_by = user
            order.cancellation_reason = request.data.get('reason', '')
            order.save()
        elif user.role == 'provider':
            if not order.provider or order.provider.user_id != user.id:
                return Response({'detail': 'غير مصرح'}, status=403)
            if new_status == OrderStatus.IN_PROGRESS:
                if order.status not in (OrderStatus.ACCEPTED, OrderStatus.NOT_COMPLETED):
                    return Response({'detail': 'لا يمكن بدء التنفيذ من هذه الحالة'}, status=400)
                order.status = OrderStatus.IN_PROGRESS
                if not order.started_at:
                    order.started_at = timezone.now()
                order.save()
            elif new_status == OrderStatus.NOT_COMPLETED:
                if order.status not in (
                    OrderStatus.IN_PROGRESS, OrderStatus.ACCEPTED, OrderStatus.COMPLETED,
                ):
                    return Response({'detail': 'لا يمكن تعيين لم يكتمل لهذا الطلب'}, status=400)
                if order.status == OrderStatus.COMPLETED:
                    reverse_order_completion(order)
                order.status = OrderStatus.NOT_COMPLETED
                order.save(update_fields=['status', 'final_price', 'completed_at'])
                notify_order_status(
                    order, 'order_status', 'لم يُكتمل الطلب',
                    'يمكن إعادة جدولة العمل أو تغيير الحالة',
                )
            elif new_status == OrderStatus.COMPLETED:
                if order.status not in (
                    OrderStatus.IN_PROGRESS, OrderStatus.ACCEPTED, OrderStatus.NOT_COMPLETED,
                ):
                    return Response({'detail': 'لا يمكن إكمال هذا الطلب في حالته الحالية'}, status=400)
                if order.status == OrderStatus.ACCEPTED:
                    order.started_at = timezone.now()
                order.status = OrderStatus.COMPLETED
                order.completed_at = timezone.now()
                final_price = _to_decimal(
                    request.data.get('final_price'), order.estimated_price
                ) or order.estimated_price
                order.final_price = final_price
                order.platform_commission = calculate_commission(final_price)
                order.save()
                finalize_order_completion(order, final_price)
                notify_order_status(
                    order, 'order_status', 'اكتمل الطلب',
                    'يمكنك الآن تقييم الحرفي من صفحة طلباتك',
                )
                return Response(OrderSerializer(order).data)
            elif new_status in (OrderStatus.IN_PROGRESS, OrderStatus.ACCEPTED):
                if order.status != OrderStatus.COMPLETED:
                    return Response({'detail': 'يمكن الرجوع من مكتمل فقط'}, status=400)
                reverse_order_completion(order)
                order.status = new_status
                if new_status == OrderStatus.ACCEPTED:
                    order.started_at = None
                order.save(update_fields=['status', 'started_at', 'final_price', 'completed_at'])
                notify_order_status(
                    order, 'order_status', 'تحديث حالة الطلب',
                    f'الحالة: {order.get_status_display()}',
                )
            else:
                return Response({'detail': 'حالة غير مسموحة'}, status=403)
        else:
            return Response({'detail': 'غير مصرح'}, status=403)
        notify_order_status(order, 'order_status', 'تحديث الطلب', f'الحالة: {order.get_status_display()}')
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['post'], permission_classes=[IsCustomer])
    def rate(self, request, pk=None):
        order = self.get_object()
        if order.status != OrderStatus.COMPLETED:
            return Response({'detail': 'يجب إكمال الطلب أولاً'}, status=400)
        if hasattr(order, 'rating'):
            return Response({'detail': 'تم التقييم مسبقاً'}, status=400)
        serializer = RatingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(
            order=order,
            customer=order.customer,
            provider=order.provider,
        )
        return Response(serializer.data, status=201)

    @action(detail=False, methods=['get'])
    def nearby_pending(self, request):
        """طلبات مفتوحة في مدينة الحرفي (لم يُسند لها حرفي بعد)"""
        if request.user.role != 'provider':
            return Response({'detail': 'غير مصرح'}, status=403)
        city = request.user.provider_profile.work_city
        qs = Order.objects.filter(status=OrderStatus.PENDING, provider__isnull=True)
        if city:
            qs = qs.filter(city__icontains=city)
        return Response(OrderSerializer(qs[:20], many=True).data)


class OrderOfferViewSet(viewsets.ModelViewSet):
    permission_classes = [IsProvider]
    serializer_class = OrderOfferSerializer

    def get_queryset(self):
        return OrderOffer.objects.filter(provider=self.request.user.provider_profile)

    def perform_create(self, serializer):
        serializer.save(provider=self.request.user.provider_profile)


class SupportTicketViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = SupportTicketSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_platform_admin:
            return SupportTicket.objects.all().select_related('user')
        return SupportTicket.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def admin_reply(self, request, pk=None):
        ticket = self.get_object()
        ticket.admin_reply = request.data.get('admin_reply', '')
        if request.data.get('status'):
            ticket.status = request.data['status']
        ticket.save()
        return Response(SupportTicketSerializer(ticket).data)


class AdminOrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdmin]
    serializer_class = OrderSerializer
    queryset = Order.objects.all().select_related('customer__user', 'provider__user', 'service')
    filterset_fields = ['status', 'city', 'is_urgent']
    http_method_names = ['get', 'patch', 'head', 'options']
