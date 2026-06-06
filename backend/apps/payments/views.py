from decimal import Decimal
from rest_framework import viewsets, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from django.utils import timezone
from apps.accounts.permissions import IsProvider, IsAdmin
from apps.orders.models import OrderStatus
from apps.orders.services import sync_provider_job_stats
from .models import Payment, ProviderPayout, PaymentStatus
from .serializers import PaymentSerializer, ProviderPayoutSerializer


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.select_related('order')
        if user.role == 'customer':
            return qs.filter(order__customer__user=user)
        if user.role == 'provider':
            return qs.filter(order__provider__user=user)
        return qs


class ProviderEarningsView(generics.GenericAPIView):
    permission_classes = [IsProvider]

    def get(self, request):
        provider = request.user.provider_profile
        sync_provider_job_stats(provider)
        provider.refresh_from_db()
        completed_qs = Payment.objects.filter(
            order__provider=provider,
            order__status=OrderStatus.COMPLETED,
            status=PaymentStatus.COMPLETED,
        )
        total = completed_qs.aggregate(s=Sum('provider_payout'))['s'] or Decimal('0')
        pending_sum = Payment.objects.filter(
            order__provider=provider, status=PaymentStatus.PENDING
        ).aggregate(s=Sum('provider_payout'))['s'] or Decimal('0')
        return Response({
            'total_earnings': provider.total_earnings,
            'completed_payments': completed_qs.count(),
            'pending_payments': Payment.objects.filter(
                order__provider=provider, status=PaymentStatus.PENDING
            ).count(),
            'calculated_total': total,
            'pending_amount': pending_sum,
        })


class ProviderPayoutViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsProvider]
    serializer_class = ProviderPayoutSerializer

    def get_queryset(self):
        return ProviderPayout.objects.filter(provider=self.request.user.provider_profile)
