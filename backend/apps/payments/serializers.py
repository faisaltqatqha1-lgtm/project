from rest_framework import serializers
from .models import Payment, ProviderPayout


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('order', 'commission', 'provider_payout', 'created_at')


class ProviderPayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderPayout
        fields = '__all__'
        read_only_fields = ('provider', 'created_at', 'paid_at')
