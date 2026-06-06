from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from apps.accounts.models import ProviderProfile
from apps.services.models import ProviderService, Service, ServiceCategory, PortfolioImage
from .painting import calculate_paint_price, PAINT_TYPE_LABELS, QUALITY_LABELS


def _estimate_duration_days(provider, completed_jobs: int) -> int:
    """تقدير تقريبي لمدة التنفيذ: كلما زادت الخبرة قلّت المدة"""
    if completed_jobs >= 100:
        return 2
    if completed_jobs >= 50:
        return 3
    if completed_jobs >= 20:
        return 4
    return 5


class CompareProvidersView(APIView):
    """جدول مقارنة يساعد العميل على اختيار الحرفي المناسب قبل الحجز"""
    permission_classes = [AllowAny]

    def get(self, request):
        category_slug = request.query_params.get('category', 'painter')
        service_id = request.query_params.get('service_id')
        city = request.query_params.get('city', '')
        paint_type = request.query_params.get('paint_type', '')
        paint_quality = request.query_params.get('paint_quality', '')
        area_sqm = request.query_params.get('area_sqm')

        providers = ProviderProfile.objects.filter(
            kyc_status='approved', banned=False, is_available=True,
        ).select_related('user')

        if service_id:
            providers = providers.filter(
                offered_services__service_id=service_id,
                offered_services__is_active=True,
            )
        elif category_slug:
            providers = providers.filter(
                offered_services__service__category__slug=category_slug,
                offered_services__is_active=True,
            )

        if city:
            providers = providers.filter(work_city__icontains=city)

        results = []
        for p in providers.distinct()[:20]:
            ps = None
            if service_id:
                ps = ProviderService.objects.filter(provider=p, service_id=service_id, is_active=True).first()
            else:
                ps = ProviderService.objects.filter(
                    provider=p, service__category__slug=category_slug, is_active=True,
                ).first()

            price = float(ps.price) if ps else float(p.hourly_rate)
            if area_sqm and paint_type and paint_quality:
                price = float(calculate_paint_price(float(area_sqm), paint_type, paint_quality))
                # ندمج تقدير الدهان مع سعر الحرفي (قد يختلف قليلاً عن المتوسط)
                if ps:
                    price = (price + float(ps.price)) / 2

            duration = _estimate_duration_days(p, p.completed_jobs)
            portfolio_count = PortfolioImage.objects.filter(provider=p).count()

            score = (
                float(p.average_rating) * 0.4 +
                min(p.completed_jobs / 100, 1) * 0.3 +
                float(p.acceptance_rate) / 100 * 0.2 +
                (1 / duration) * 0.1
            )

            results.append({
                'id': p.id,
                'name': p.user.get_full_name() or p.user.username,
                'avatar': p.user.avatar.url if getattr(p.user.avatar, 'name', None) else None,
                'price': round(price, 2),
                'rating': float(p.average_rating),
                'duration_days': duration,
                'duration_label': f'{duration} أيام' if duration > 1 else 'يوم واحد',
                'completed_jobs': p.completed_jobs,
                'badge': p.badge_tier,
                'work_city': p.work_city,
                'portfolio_count': portfolio_count,
                'match_score': round(score, 2),
                'is_available': p.is_available,
            })

        results.sort(key=lambda x: (-x['match_score'], -x['rating']))
        return Response({
            'providers': results,
            'count': len(results),
            'filters': {
                'category': category_slug,
                'paint_type': paint_type,
                'paint_quality': paint_quality,
                'area_sqm': area_sqm,
            },
        })


class PaintQuoteView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        area = float(request.data.get('area_sqm', 0))
        paint_type = request.data.get('paint_type', 'interior')
        paint_quality = request.data.get('paint_quality', 'medium')
        if area <= 0:
            return Response({'detail': 'المساحة مطلوبة'}, status=400)
        price = calculate_paint_price(area, paint_type, paint_quality)
        return Response({
            'area_sqm': area,
            'paint_type': paint_type,
            'paint_type_label': PAINT_TYPE_LABELS.get(paint_type, paint_type),
            'paint_quality': paint_quality,
            'paint_quality_label': QUALITY_LABELS.get(paint_quality, paint_quality),
            'estimated_price': float(price),
            'currency': 'SAR',
        })

    def get(self, request):
        return Response({
            'paint_types': [
                {'id': 'interior', 'label': PAINT_TYPE_LABELS['interior']},
                {'id': 'exterior', 'label': PAINT_TYPE_LABELS['exterior']},
                {'id': 'decorative', 'label': PAINT_TYPE_LABELS['decorative']},
            ],
            'qualities': [
                {'id': 'economy', 'label': QUALITY_LABELS['economy']},
                {'id': 'medium', 'label': QUALITY_LABELS['medium']},
                {'id': 'premium', 'label': QUALITY_LABELS['premium']},
            ],
        })
