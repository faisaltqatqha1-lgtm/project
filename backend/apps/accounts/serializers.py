from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from apps.services.serializers import ProviderOfferingPublicSerializer
from .models import User, UserRole, CustomerProfile, ProviderProfile, FavoriteProvider, ProviderAvailability


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['username'] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user_data = UserSerializer(self.user).data
        user = self.user
        if user.role == UserRole.CUSTOMER and hasattr(user, 'customer_profile'):
            user_data['profile'] = CustomerProfileSerializer(user.customer_profile).data
        elif user.role == UserRole.PROVIDER and hasattr(user, 'provider_profile'):
            user_data['profile'] = ProviderProfileSerializer(user.provider_profile).data
        data['user'] = user_data
        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'phone',
            'role', 'avatar', 'preferred_language', 'is_verified', 'date_joined',
        )
        read_only_fields = ('id', 'role', 'is_verified', 'date_joined')


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=[UserRole.CUSTOMER, UserRole.PROVIDER])

    class Meta:
        model = User
        fields = (
            'username', 'email', 'password', 'password_confirm', 'first_name',
            'last_name', 'phone', 'role', 'preferred_language',
        )

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'كلمات المرور غير متطابقة'})
        return attrs

    def create(self, validated_data):
        role = validated_data.pop('role')
        password = validated_data.pop('password')
        user = User(**validated_data, role=role)
        user.set_password(password)
        user.save()
        if role == UserRole.CUSTOMER:
            import secrets
            CustomerProfile.objects.create(
                user=user,
                referral_code=secrets.token_hex(4).upper(),
            )
        else:
            ProviderProfile.objects.create(user=user)
        return user


class CustomerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = CustomerProfile
        fields = '__all__'
        read_only_fields = ('user', 'total_orders', 'loyalty_points', 'referral_code')


class ProviderProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    offered_service_ids = serializers.SerializerMethodField()

    class Meta:
        model = ProviderProfile
        fields = '__all__'
        read_only_fields = (
            'user', 'kyc_status', 'average_rating', 'total_reviews',
            'completed_jobs', 'total_earnings', 'acceptance_rate', 'is_featured', 'badge_tier',
        )

    def get_offered_service_ids(self, obj):
        return list(obj.offered_services.filter(is_active=True).values_list('service_id', flat=True))


class ProviderPublicSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    offered_services = serializers.SerializerMethodField()
    provider_name = serializers.SerializerMethodField()

    class Meta:
        model = ProviderProfile
        fields = (
            'id', 'user', 'provider_name', 'bio_ar', 'bio_en', 'years_experience', 'hourly_rate',
            'work_city', 'average_rating', 'total_reviews', 'completed_jobs',
            'badge_tier', 'is_available', 'is_featured', 'acceptance_rate', 'kyc_status',
            'offered_services',
        )

    def get_provider_name(self, obj):
        u = obj.user
        return u.get_full_name() or u.username

    def get_offered_services(self, obj):
        prefetched = getattr(obj, '_prefetched_objects_cache', {}).get('offered_services')
        if prefetched is not None:
            qs = [ps for ps in prefetched if ps.is_active and ps.service.is_active]
        else:
            qs = obj.offered_services.filter(
                is_active=True, service__is_active=True,
            ).select_related('service', 'service__category')
        return ProviderOfferingPublicSerializer(qs, many=True).data


class ProviderAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderAvailability
        fields = '__all__'


class AdminUserSerializer(serializers.ModelSerializer):
    provider_kyc = serializers.CharField(source='provider_profile.kyc_status', read_only=True)
    provider_banned = serializers.BooleanField(source='provider_profile.banned', read_only=True)

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'phone',
            'role', 'is_active', 'is_verified', 'date_joined',
            'provider_kyc', 'provider_banned',
        )


class FavoriteProviderSerializer(serializers.ModelSerializer):
    provider = ProviderPublicSerializer(read_only=True)
    provider_id = serializers.PrimaryKeyRelatedField(
        queryset=ProviderProfile.objects.filter(
            kyc_status__in=['approved', 'pending'], banned=False,
        ),
        source='provider',
        write_only=True,
    )

    class Meta:
        model = FavoriteProvider
        fields = ('id', 'provider', 'provider_id', 'created_at')
