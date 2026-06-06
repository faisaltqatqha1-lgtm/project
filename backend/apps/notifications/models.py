from django.db import models
from apps.accounts.models import User


class NotificationType(models.TextChoices):
    ORDER_NEW = 'order_new', 'طلب جديد'
    ORDER_ACCEPTED = 'order_accepted', 'تم قبول الطلب'
    ORDER_STATUS = 'order_status', 'تحديث حالة'
    MESSAGE = 'message', 'رسالة جديدة'
    PAYMENT = 'payment', 'دفع'
    PROMO = 'promo', 'عرض'
    SYSTEM = 'system', 'نظام'


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=30, choices=NotificationType.choices)
    title_ar = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200, blank=True)
    body_ar = models.TextField()
    body_en = models.TextField(blank=True)
    data = models.JSONField(default=dict)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
