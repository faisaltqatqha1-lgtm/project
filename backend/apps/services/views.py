from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from apps.accounts.permissions import IsProvider, IsAdmin, IsCustomer
from apps.accounts.admin_utils import log_admin_action
from .models import (
    ServiceCategory, Service, ProviderService, PortfolioImage, PromoCode,
    ServiceDeletionRequest, DeletionRequestStatus,
)
from .serializers import (
    ServiceCategorySerializer, ServiceSerializer, ProviderServiceSerializer,
    PortfolioImageSerializer, PromoCodeSerializer,
    ServiceDeletionRequestSerializer, AdminProviderServiceSerializer,
)


class PublicMarketplaceView(APIView):
    """سوق الخدمات: كل العروض النشطة التي يراها العميل"""
    permission_classes = [AllowAny]

    def get(self, request):
        from apps.accounts.serializers import ProviderOfferingPublicSerializer
        qs = ProviderService.objects.filter(
            is_active=True,
            service__is_active=True,
            provider__banned=False,
            provider__user__is_active=True,
            provider__kyc_status__in=['approved', 'pending'],
        ).select_related('provider__user', 'service', 'service__category')
        category = request.query_params.get('category')
        city = request.query_params.get('city')
        if category:
            qs = qs.filter(service__category__slug=category)
        if city:
            qs = qs.filter(provider__work_city__icontains=city)
        items = []
        for ps in qs.order_by('-provider__is_featured', '-provider__average_rating')[:100]:
            off = ProviderOfferingPublicSerializer(ps).data
            u = ps.provider.user
            items.append({
                **off,
                'provider_id': ps.provider_id,
                'provider_name': u.get_full_name() or u.username,
                'work_city': ps.provider.work_city,
                'average_rating': str(ps.provider.average_rating),
                'is_available': ps.provider.is_available,
                'kyc_status': ps.provider.kyc_status,
            })
        return Response(items)


class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = ServiceCategorySerializer
    queryset = ServiceCategory.objects.filter(is_active=True)
    lookup_field = 'slug'


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = ServiceSerializer
    queryset = Service.objects.filter(is_active=True).select_related('category')
    filterset_fields = ['category']


class ProviderServiceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsProvider]
    serializer_class = ProviderServiceSerializer
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        return ProviderService.objects.filter(
            provider=self.request.user.provider_profile
        ).select_related('service')

    def perform_create(self, serializer):
        profile = self.request.user.provider_profile
        serializer.save(provider=profile)
        from apps.accounts.models import KYCStatus
        if profile.kyc_status == KYCStatus.PENDING:
            profile.kyc_status = KYCStatus.APPROVED
            profile.save(update_fields=['kyc_status'])
            self.request.user.is_active_provider = True
            self.request.user.save(update_fields=['is_active_provider'])

    @action(detail=True, methods=['post'])
    def request_deletion(self, request, pk=None):
        """الحرفي يطلب إزالة خدمة؛ لا تُحذف إلا بعد موافقة المدير"""
        ps = self.get_object()
        if ServiceDeletionRequest.objects.filter(
            provider_service=ps, status=DeletionRequestStatus.PENDING
        ).exists():
            return Response({'detail': 'يوجد طلب حذف قيد المراجعة مسبقاً'}, status=400)
        req = ServiceDeletionRequest.objects.create(
            provider_service=ps,
            reason=request.data.get('reason', ''),
        )
        return Response(ServiceDeletionRequestSerializer(req).data, status=201)

    @action(detail=False, methods=['get'])
    def deletion_requests(self, request):
        qs = ServiceDeletionRequest.objects.filter(
            provider_service__provider=request.user.provider_profile
        ).select_related('provider_service__service', 'provider_service__provider__user')
        return Response(ServiceDeletionRequestSerializer(qs, many=True).data)


class PortfolioViewSet(viewsets.ModelViewSet):
    permission_classes = [IsProvider]
    serializer_class = PortfolioImageSerializer

    def get_queryset(self):
        return PortfolioImage.objects.filter(provider=self.request.user.provider_profile)

    def perform_create(self, serializer):
        serializer.save(provider=self.request.user.provider_profile)


class ValidatePromoView(generics.GenericAPIView):
    permission_classes = [IsCustomer]
    serializer_class = PromoCodeSerializer

    def post(self, request):
        code = request.data.get('code', '').upper()
        amount = float(request.data.get('amount', 0))
        try:
            promo = PromoCode.objects.get(code=code, is_active=True)
        except PromoCode.DoesNotExist:
            return Response({'valid': False, 'message': 'كود غير صالح'}, status=400)
        now = timezone.now()
        if not (promo.valid_from <= now <= promo.valid_until):
            return Response({'valid': False, 'message': 'انتهت صلاحية الكود'}, status=400)
        if promo.used_count >= promo.max_uses:
            return Response({'valid': False, 'message': 'تم استنفاد استخدامات الكود'}, status=400)
        if amount < float(promo.min_order_amount):
            return Response({'valid': False, 'message': 'المبلغ أقل من الحد الأدنى'}, status=400)
        discount = 0
        if promo.discount_percent:
            discount = amount * float(promo.discount_percent) / 100
        elif promo.discount_amount:
            discount = float(promo.discount_amount)
        return Response({'valid': True, 'discount': discount, 'promo_id': promo.id})


class AdminCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdmin]
    serializer_class = ServiceCategorySerializer
    queryset = ServiceCategory.objects.all()

    def perform_create(self, serializer):
        obj = serializer.save()
        log_admin_action(self.request, 'create_category', 'ServiceCategory', obj.id)

    def perform_update(self, serializer):
        obj = serializer.save()
        log_admin_action(self.request, 'update_category', 'ServiceCategory', obj.id)

    def perform_destroy(self, instance):
        log_admin_action(self.request, 'delete_category', 'ServiceCategory', instance.id)
        instance.delete()


class AdminServiceViewSet(viewsets.ModelViewSet):
    """المدير يدير التصنيفات والخدمات العامة في المنصة"""
    permission_classes = [IsAdmin]
    serializer_class = ServiceSerializer
    queryset = Service.objects.all().select_related('category')
    filterset_fields = ['category', 'is_active']

    def perform_create(self, serializer):
        obj = serializer.save()
        log_admin_action(self.request, 'create_service', 'Service', obj.id)

    def perform_update(self, serializer):
        obj = serializer.save()
        log_admin_action(self.request, 'update_service', 'Service', obj.id, {'is_active': obj.is_active})


class AdminProviderServiceViewSet(viewsets.ModelViewSet):
    """المدير يطلع على عروض الحرفيين ويوقفها عند الحاجة"""
    permission_classes = [IsAdmin]
    serializer_class = AdminProviderServiceSerializer
    queryset = ProviderService.objects.all().select_related('service', 'provider__user')
    filterset_fields = ['is_active', 'provider']
    http_method_names = ['get', 'patch', 'head', 'options']

    def perform_update(self, serializer):
        obj = serializer.save()
        log_admin_action(
            self.request, 'toggle_provider_service', 'ProviderService', obj.id,
            {'is_active': obj.is_active},
        )


class AdminDeletionRequestViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdmin]
    serializer_class = ServiceDeletionRequestSerializer
    queryset = ServiceDeletionRequest.objects.all().select_related(
        'provider_service__service', 'provider_service__provider__user'
    )
    filterset_fields = ['status']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        req = self.get_object()
        if req.status != DeletionRequestStatus.PENDING:
            return Response({'detail': 'تمت معالجة الطلب مسبقاً'}, status=400)
        req.status = DeletionRequestStatus.APPROVED
        req.reviewed_by = request.user
        req.reviewed_at = timezone.now()
        req.admin_notes = request.data.get('admin_notes', '')
        req.save()
        ps = req.provider_service
        ps.is_active = False
        ps.save(update_fields=['is_active'])
        log_admin_action(request, 'approve_deletion', 'ServiceDeletionRequest', req.id)
        return Response(ServiceDeletionRequestSerializer(req).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        req = self.get_object()
        if req.status != DeletionRequestStatus.PENDING:
            return Response({'detail': 'تمت معالجة الطلب مسبقاً'}, status=400)
        req.status = DeletionRequestStatus.REJECTED
        req.reviewed_by = request.user
        req.reviewed_at = timezone.now()
        req.admin_notes = request.data.get('admin_notes', '')
        req.save()
        log_admin_action(request, 'reject_deletion', 'ServiceDeletionRequest', req.id)
        return Response(ServiceDeletionRequestSerializer(req).data)
