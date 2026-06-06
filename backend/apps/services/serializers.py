from rest_framework import serializers
from .models import (
    ServiceCategory, Service, ProviderService, PortfolioImage, PromoCode,
    ServiceDeletionRequest,
)


class ServiceCategorySerializer(serializers.ModelSerializer):
    services_count = serializers.SerializerMethodField()

    class Meta:
        model = ServiceCategory
        fields = '__all__'

    def get_services_count(self, obj):
        return obj.services.filter(is_active=True).count()


class ServiceSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name_ar', read_only=True)

    class Meta:
        model = Service
        fields = '__all__'


class ProviderOfferingPublicSerializer(serializers.ModelSerializer):
    """شكل عرض الحرفي كما يظهر للعميل في صفحة الخدمات"""
    service_id = serializers.IntegerField(source='service.id', read_only=True)
    name_ar = serializers.SerializerMethodField()
    name_en = serializers.CharField(source='service.name_en', read_only=True)
    category_slug = serializers.CharField(source='service.category.slug', read_only=True)
    display_title_ar = serializers.SerializerMethodField()

    class Meta:
        model = ProviderService
        fields = (
            'id', 'service_id', 'name_ar', 'name_en', 'display_title_ar',
            'offer_title_ar', 'price_subtitle', 'price', 'description', 'category_slug',
        )

    def get_display_title_ar(self, obj):
        return obj.display_title_ar

    def get_name_ar(self, obj):
        return obj.display_title_ar

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not data.get('price_subtitle') and data.get('description'):
            data['price_subtitle'] = data['description']
        return data


class ProviderServiceSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)
    service_id = serializers.IntegerField(write_only=True)
    display_title_ar = serializers.SerializerMethodField()

    class Meta:
        model = ProviderService
        fields = (
            'id', 'service', 'service_id', 'offer_title_ar', 'price_subtitle',
            'price', 'description', 'is_active', 'display_title_ar',
        )

    def get_display_title_ar(self, obj):
        return obj.display_title_ar

    def validate(self, attrs):
        if self.instance is None:
            if not attrs.get('price_subtitle', '').strip():
                hourly = getattr(self.context['request'].user.provider_profile, 'hourly_rate', None)
                if hourly and float(hourly) > 0:
                    attrs['price_subtitle'] = f'سعر يبدأ من {hourly} ر.س/ساعة'
                else:
                    raise serializers.ValidationError({
                        'price_subtitle': 'أدخل وصف السعر، مثل: سعر يبدأ من 80 ر.س/ساعة',
                    })
        return attrs

    def create(self, validated_data):
        service_id = validated_data.pop('service_id')
        validated_data['service'] = Service.objects.get(pk=service_id)
        return super().create(validated_data)


class PortfolioImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioImage
        fields = ('id', 'image', 'caption', 'created_at')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        image = data.get('image')
        if image and not str(image).startswith(('http://', 'https://', '/')):
            data['image'] = f'/{image}'
        return data


class PromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ('code', 'discount_percent', 'discount_amount', 'min_order_amount', 'valid_until')


class ServiceDeletionRequestSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='provider_service.service.name_ar', read_only=True)
    provider_name = serializers.SerializerMethodField()
    price = serializers.DecimalField(
        source='provider_service.price', max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = ServiceDeletionRequest
        fields = (
            'id', 'provider_service', 'service_name', 'provider_name', 'price',
            'reason', 'status', 'admin_notes', 'reviewed_at', 'created_at',
        )
        read_only_fields = ('status', 'admin_notes', 'reviewed_at', 'created_at')

    def get_provider_name(self, obj):
        u = obj.provider_service.provider.user
        return u.get_full_name() or u.username


class AdminProviderServiceSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name_ar', read_only=True)
    provider_name = serializers.SerializerMethodField()

    class Meta:
        model = ProviderService
        fields = (
            'id', 'provider', 'service', 'service_name', 'provider_name',
            'price', 'description', 'is_active',
        )

    def get_provider_name(self, obj):
        u = obj.provider.user
        return u.get_full_name() or u.username
