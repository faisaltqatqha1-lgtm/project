from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from apps.accounts.permissions import IsAdmin, IsCustomer
from apps.accounts.models import User, ProviderProfile, UserRole
from apps.orders.models import Order, OrderStatus
from apps.payments.models import Payment, PaymentStatus
from apps.services.models import ServiceCategory


class PublicStatsView(APIView):
    """أرقام عامة تظهر في الصفحة الرئيسية للزوار"""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            'providers': ProviderProfile.objects.filter(kyc_status='approved').count(),
            'completed_orders': Order.objects.filter(status=OrderStatus.COMPLETED).count(),
            'categories': ServiceCategory.objects.filter(is_active=True).count(),
            'cities': ProviderProfile.objects.values('work_city').distinct().count(),
        })


class AdminDashboardView(APIView):
    """ملخص إحصائيات المنصة لمدير النظام"""
    permission_classes = [IsAdmin]

    def get(self, request):
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        orders_qs = Order.objects.all()
        return Response({
            'users': {
                'total': User.objects.count(),
                'customers': User.objects.filter(role=UserRole.CUSTOMER).count(),
                'providers': User.objects.filter(role=UserRole.PROVIDER).count(),
            },
            'orders': {
                'total': orders_qs.count(),
                'pending': orders_qs.filter(status=OrderStatus.PENDING).count(),
                'in_progress': orders_qs.filter(status=OrderStatus.IN_PROGRESS).count(),
                'completed': orders_qs.filter(status=OrderStatus.COMPLETED).count(),
                'this_week': orders_qs.filter(created_at__date__gte=week_ago).count(),
            },
            'revenue': {
                'total_commission': Payment.objects.filter(
                    status=PaymentStatus.COMPLETED
                ).aggregate(s=Sum('commission'))['s'] or 0,
                'avg_order': orders_qs.filter(
                    final_price__isnull=False
                ).aggregate(a=Avg('final_price'))['a'] or 0,
            },
            'providers_pending_kyc': ProviderProfile.objects.filter(kyc_status='pending').count(),
            'orders_by_status': list(
                orders_qs.values('status').annotate(count=Count('id'))
            ),
        })


class SmartMatchView(APIView):
    """اقتراح أفضل الحرفيين لخدمة ومدينة معيّنة"""
    permission_classes = [IsCustomer]

    def get(self, request):
        from apps.accounts.models import ProviderProfile
        from apps.services.models import ProviderService
        service_id = request.query_params.get('service_id')
        city = request.query_params.get('city', '')
        if not service_id:
            return Response({'detail': 'service_id مطلوب'}, status=400)
        providers = ProviderProfile.objects.filter(
            kyc_status='approved',
            banned=False,
            is_available=True,
            offered_services__service_id=service_id,
            offered_services__is_active=True,
        ).select_related('user')
        if city:
            providers = providers.filter(work_city__icontains=city)
        # نقاط التطابق: التقييم 50٪ + نسبة القبول 30٪ + الخبرة 20٪
        results = []
        for p in providers[:10]:
            score = (
                float(p.average_rating) * 0.5 +
                float(p.acceptance_rate) / 100 * 0.3 +
                min(p.completed_jobs / 100, 1) * 0.2
            )
            ps = ProviderService.objects.filter(provider=p, service_id=service_id).first()
            results.append({
                'id': p.id,
                'name': p.user.get_full_name() or p.user.username,
                'rating': float(p.average_rating),
                'price': float(ps.price) if ps else float(p.hourly_rate),
                'badge': p.badge_tier,
                'match_score': round(score, 2),
                'completed_jobs': p.completed_jobs,
            })
        results.sort(key=lambda x: x['match_score'], reverse=True)
        return Response(results)
