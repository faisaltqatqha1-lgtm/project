from django.db import models
from apps.accounts.models import ProviderProfile
from apps.orders.models import Order


class PaymentMethod(models.TextChoices):
    CASH = 'cash', 'نقداً'
    CARD = 'card', 'بطاقة'
    WALLET = 'wallet', 'محفظة'


class PaymentStatus(models.TextChoices):
    PENDING = 'pending', 'قيد الانتظار'
    COMPLETED = 'completed', 'مكتمل'
    FAILED = 'failed', 'فشل'
    REFUNDED = 'refunded', 'مسترد'


class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    provider_payout = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    transaction_id = models.CharField(max_length=100, blank=True)
    stripe_payment_intent = models.CharField(max_length=100, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'


class ProviderPayout(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='payouts')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        default='pending',
        choices=[('pending', 'قيد المعالجة'), ('paid', 'مدفوع'), ('failed', 'فشل')],
    )
    reference = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'provider_payouts'
