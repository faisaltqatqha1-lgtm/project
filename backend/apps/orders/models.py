from django.db import models
from apps.accounts.models import CustomerProfile, ProviderProfile, User
from apps.services.models import Service, PromoCode


class OrderStatus(models.TextChoices):
    PENDING = 'pending', 'قيد الانتظار'
    ACCEPTED = 'accepted', 'مقبول'
    IN_PROGRESS = 'in_progress', 'قيد التنفيذ'
    NOT_COMPLETED = 'not_completed', 'لم يكتمل'
    COMPLETED = 'completed', 'مكتمل'
    CANCELLED = 'cancelled', 'ملغي'
    DISPUTED = 'disputed', 'نزاع'


class Order(models.Model):
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='orders')
    provider = models.ForeignKey(
        ProviderProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders'
    )
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    title = models.CharField(max_length=200)
    description = models.TextField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    scheduled_at = models.DateTimeField()
    is_urgent = models.BooleanField(default=False)
    # خيارات خاصة بطلبات الدهان
    paint_type = models.CharField(
        max_length=20, blank=True,
        choices=[
            ('interior', 'داخلي'),
            ('exterior', 'خارجي'),
            ('decorative', 'ديكوري'),
        ],
    )
    paint_quality = models.CharField(
        max_length=20, blank=True,
        choices=[
            ('economy', 'اقتصادي'),
            ('medium', 'متوسط'),
            ('premium', 'فاخر'),
        ],
    )
    area_sqm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    estimated_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    promo_code = models.ForeignKey(PromoCode, on_delete=models.SET_NULL, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    platform_commission = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    provider_notes = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    cancelled_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cancelled_orders'
    )
    accepted_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number


class OrderImage(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='orders/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'order_images'


class OrderOffer(models.Model):
    """عرض سعر من حرفي على طلب مفتوح (نظام المزايدة)"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='offers')
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='order_offers')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    message = models.TextField(blank=True)
    estimated_duration_hours = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    is_accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'order_offers'
        unique_together = ('order', 'provider')


class Rating(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='rating')
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='ratings_given')
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='ratings')
    score = models.PositiveSmallIntegerField()  # من 1 إلى 5 نجوم
    comment = models.TextField(blank=True)
    punctuality = models.PositiveSmallIntegerField(default=5)
    quality = models.PositiveSmallIntegerField(default=5)
    communication = models.PositiveSmallIntegerField(default=5)
    provider_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ratings'

    def __str__(self):
        return f'{self.score}/5 - {self.order.order_number}'


class SupportTicket(models.Model):
    class TicketStatus(models.TextChoices):
        OPEN = 'open', 'مفتوح'
        IN_PROGRESS = 'in_progress', 'قيد المعالجة'
        RESOLVED = 'resolved', 'محلول'
        CLOSED = 'closed', 'مغلق'

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='tickets', null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=TicketStatus.choices, default=TicketStatus.OPEN)
    admin_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'support_tickets'
