from django.utils import timezone
from rest_framework import serializers
from apps.accounts.models import ProviderProfile
from apps.accounts.serializers import ProviderPublicSerializer, UserSerializer
from apps.services.models import PromoCode
from apps.services.serializers import ServiceSerializer
from .models import Order, OrderImage, OrderOffer, Rating, SupportTicket, OrderStatus


class OrderImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderImage
        fields = ('id', 'image', 'uploaded_at')


class OrderSerializer(serializers.ModelSerializer):
    service_detail = ServiceSerializer(source='service', read_only=True)
    provider_detail = ProviderPublicSerializer(source='provider', read_only=True)
    images = OrderImageSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_rated = serializers.SerializerMethodField()
    can_rate = serializers.SerializerMethodField()
    provider_payout = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = (
            'order_number', 'customer', 'provider', 'status', 'platform_commission',
            'accepted_at', 'started_at', 'completed_at', 'created_at', 'updated_at',
        )

    def get_is_rated(self, obj):
        return hasattr(obj, 'rating')

    def get_can_rate(self, obj):
        return obj.status == OrderStatus.COMPLETED and not hasattr(obj, 'rating')

    def get_provider_payout(self, obj):
        if hasattr(obj, 'payment'):
            return obj.payment.provider_payout
        return None


class CreateOrderSerializer(serializers.ModelSerializer):
    images = serializers.ListField(
        child=serializers.ImageField(), write_only=True, required=False
    )
    provider = serializers.PrimaryKeyRelatedField(
        queryset=ProviderProfile.objects.filter(
            banned=False,
            kyc_status__in=['approved', 'pending'],
            user__is_active=True,
        ),
        required=True,
    )
    promo_code_str = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Order
        fields = (
            'service', 'provider', 'title', 'description', 'address', 'city',
            'latitude', 'longitude', 'scheduled_at', 'is_urgent',
            'estimated_price', 'promo_code_str', 'images',
            'paint_type', 'paint_quality', 'area_sqm',
        )

    def validate(self, attrs):
        provider = attrs.get('provider')
        service = attrs.get('service')
        if not provider:
            raise serializers.ValidationError({'provider': 'يجب اختيار حرفي'})
        if provider and service:
            if not provider.offered_services.filter(service=service, is_active=True).exists():
                raise serializers.ValidationError(
                    {'provider': 'الحرفي المختار لا يقدّم هذه الخدمة'}
                )
        return attrs

    def create(self, validated_data):
        images = validated_data.pop('images', [])
        code_str = (validated_data.pop('promo_code_str', None) or '').strip().upper()
        customer = self.context['request'].user.customer_profile
        amount = float(validated_data.get('estimated_price') or 0)
        discount = 0
        promo = None
        if code_str:
            try:
                promo = PromoCode.objects.get(code=code_str, is_active=True)
            except PromoCode.DoesNotExist:
                raise serializers.ValidationError({'promo_code_str': 'كود الخصم غير صالح'})
            now = timezone.now()
            if not (promo.valid_from <= now <= promo.valid_until):
                raise serializers.ValidationError({'promo_code_str': 'انتهت صلاحية الكود'})
            if promo.used_count >= promo.max_uses:
                raise serializers.ValidationError({'promo_code_str': 'تم استنفاد استخدامات الكود'})
            if amount < float(promo.min_order_amount):
                raise serializers.ValidationError({'promo_code_str': 'المبلغ أقل من الحد الأدنى للكود'})
            if promo.discount_percent:
                discount = amount * float(promo.discount_percent) / 100
            elif promo.discount_amount:
                discount = float(promo.discount_amount)
            promo.used_count += 1
            promo.save(update_fields=['used_count'])
        order = Order.objects.create(
            customer=customer,
            promo_code=promo,
            discount_amount=discount,
            **validated_data,
        )
        for img in images:
            OrderImage.objects.create(order=order, image=img)
        return order


class OrderOfferSerializer(serializers.ModelSerializer):
    provider = ProviderPublicSerializer(read_only=True)

    class Meta:
        model = OrderOffer
        fields = '__all__'
        read_only_fields = ('provider', 'is_accepted', 'created_at')


class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = '__all__'
        read_only_fields = ('customer', 'provider', 'created_at', 'order')

    def validate_score(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('التقييم من 1 إلى 5')
        return value


class SupportTicketSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = SupportTicket
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at')
