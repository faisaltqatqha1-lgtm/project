from django.db.models import Q, Prefetch
from apps.services.models import ProviderService
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User, UserRole, CustomerProfile, ProviderProfile, FavoriteProvider
from .permissions import IsCustomer, IsProvider, IsAdmin
from .serializers import (
    CustomTokenObtainPairSerializer, RegisterSerializer, UserSerializer,
    CustomerProfileSerializer, ProviderProfileSerializer, ProviderPublicSerializer,
    FavoriteProviderSerializer, AdminUserSerializer,
)
from .admin_utils import log_admin_action
from .models import KYCStatus


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = UserSerializer(request.user).data
        if request.user.role == UserRole.CUSTOMER and hasattr(request.user, 'customer_profile'):
            data['profile'] = CustomerProfileSerializer(request.user.customer_profile).data
        elif request.user.role == UserRole.PROVIDER and hasattr(request.user, 'provider_profile'):
            data['profile'] = ProviderProfileSerializer(request.user.provider_profile).data
        return Response(data)

    def patch(self, request):
        user = request.user
        data = dict(request.data)
        profile_data = data.pop('profile', None)
        serializer = UserSerializer(user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if profile_data:
            if user.role == UserRole.CUSTOMER and hasattr(user, 'customer_profile'):
                prof = CustomerProfileSerializer(
                    user.customer_profile, data=profile_data, partial=True
                )
            elif user.role == UserRole.PROVIDER and hasattr(user, 'provider_profile'):
                prof = ProviderProfileSerializer(
                    user.provider_profile, data=profile_data, partial=True
                )
            else:
                prof = None
            if prof is not None:
                prof.is_valid(raise_exception=True)
                prof.save()
        return self.get(request)


def _provider_public_queryset():
    """نُرجع الحرفيين الذين لديهم عروض نشطة (موثّقون أو قيد مراجعة التوثيق)"""
    offerings = ProviderService.objects.filter(
        is_active=True, service__is_active=True,
    ).select_related('service', 'service__category')
    return ProviderProfile.objects.filter(
        banned=False,
        user__is_active=True,
        kyc_status__in=['approved', 'pending'],
        offered_services__is_active=True,
        offered_services__service__is_active=True,
    ).select_related('user').prefetch_related(
        Prefetch('offered_services', queryset=offerings)
    ).distinct()


class ProviderDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProviderPublicSerializer
    queryset = _provider_public_queryset()


class ProviderSearchView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProviderPublicSerializer

    def get_queryset(self):
        qs = _provider_public_queryset()
        service_id = self.request.query_params.get('service')
        category_slug = self.request.query_params.get('category')
        city = self.request.query_params.get('city')
        min_rating = self.request.query_params.get('min_rating')
        max_price = self.request.query_params.get('max_price')
        available = self.request.query_params.get('available')

        if service_id:
            qs = qs.filter(offered_services__service_id=service_id, offered_services__is_active=True)
        if category_slug:
            qs = qs.filter(
                offered_services__service__category__slug=category_slug,
                offered_services__is_active=True,
            )
        if city:
            qs = qs.filter(work_city__icontains=city)
        if min_rating:
            qs = qs.filter(average_rating__gte=min_rating)
        if max_price:
            qs = qs.filter(hourly_rate__lte=max_price)
        if available == 'true':
            qs = qs.filter(is_available=True)
        search = self.request.query_params.get('q')
        if search:
            qs = qs.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(bio_ar__icontains=search)
            )
        return qs.distinct().order_by('-is_featured', '-average_rating')


class FavoriteProviderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsCustomer]
    serializer_class = FavoriteProviderSerializer

    def get_queryset(self):
        return FavoriteProvider.objects.filter(
            customer=self.request.user.customer_profile
        ).select_related('provider__user').prefetch_related(
            Prefetch(
                'provider__offered_services',
                queryset=ProviderService.objects.filter(is_active=True).select_related(
                    'service', 'service__category'
                ),
            )
        )

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user.customer_profile)


class AdminUserViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAdmin]
    serializer_class = AdminUserSerializer
    queryset = User.objects.all().select_related('provider_profile').order_by('-date_joined')
    filterset_fields = ['role', 'is_active', 'is_verified']

    @action(detail=True, methods=['post'])
    def ban(self, request, pk=None):
        user = self.get_object()
        if user.role != UserRole.PROVIDER or not hasattr(user, 'provider_profile'):
            return Response({'detail': 'يمكن حظر مقدمي الخدمة فقط'}, status=400)
        profile = user.provider_profile
        profile.banned = True
        profile.ban_reason = request.data.get('reason', '')
        profile.save(update_fields=['banned', 'ban_reason'])
        log_admin_action(request, 'ban_provider', 'ProviderProfile', profile.id, {'user_id': user.id})
        return Response(AdminUserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def unban(self, request, pk=None):
        user = self.get_object()
        if not hasattr(user, 'provider_profile'):
            return Response({'detail': 'ليس حرفياً'}, status=400)
        profile = user.provider_profile
        profile.banned = False
        profile.ban_reason = ''
        profile.save(update_fields=['banned', 'ban_reason'])
        log_admin_action(request, 'unban_provider', 'ProviderProfile', profile.id)
        return Response(AdminUserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user.is_superuser and user != request.user:
            return Response({'detail': 'لا يمكن تعطيل مدير النظام'}, status=403)
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
        log_admin_action(request, 'toggle_user_active', 'User', user.id, {'is_active': user.is_active})
        return Response(AdminUserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def kyc_approve(self, request, pk=None):
        user = self.get_object()
        if not hasattr(user, 'provider_profile'):
            return Response({'detail': 'ليس حرفياً'}, status=400)
        profile = user.provider_profile
        profile.kyc_status = KYCStatus.APPROVED
        profile.kyc_notes = request.data.get('notes', '')
        profile.save(update_fields=['kyc_status', 'kyc_notes'])
        user.is_active_provider = True
        user.save(update_fields=['is_active_provider'])
        log_admin_action(request, 'kyc_approve', 'ProviderProfile', profile.id)
        return Response(AdminUserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def kyc_reject(self, request, pk=None):
        user = self.get_object()
        if not hasattr(user, 'provider_profile'):
            return Response({'detail': 'ليس حرفياً'}, status=400)
        profile = user.provider_profile
        profile.kyc_status = KYCStatus.REJECTED
        profile.kyc_notes = request.data.get('notes', '')
        profile.save(update_fields=['kyc_status', 'kyc_notes'])
        log_admin_action(request, 'kyc_reject', 'ProviderProfile', profile.id)
        return Response(AdminUserSerializer(user).data)

    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        user = self.get_object()
        user.is_verified = True
        user.save(update_fields=['is_verified'])
        log_admin_action(request, 'verify_user', 'User', user.id)
        return Response(AdminUserSerializer(user).data)
