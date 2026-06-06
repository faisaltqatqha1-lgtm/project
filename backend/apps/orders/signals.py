from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Order, OrderStatus, Rating
from .services import generate_order_number, update_provider_rating, notify_order_status


@receiver(pre_save, sender=Order)
def set_order_number(sender, instance, **kwargs):
    if not instance.order_number:
        instance.order_number = generate_order_number()


@receiver(post_save, sender=Order)
def on_order_status_change(sender, instance, created, **kwargs):
    if created:
        from apps.notifications.tasks import send_notification_task
        send_notification_task.delay(
            instance.customer.user.id, 'order_new',
            'طلب جديد', 'طلب جديد',
            f'تم إنشاء الطلب {instance.order_number}',
            f'Order {instance.order_number} created',
            {'order_id': instance.id, 'order_number': instance.order_number},
        )
        return
    # إشعارات تغيير الحالة تُرسل من الـ views عند الحاجة


@receiver(post_save, sender=Rating)
def on_rating_created(sender, instance, created, **kwargs):
    if created:
        update_provider_rating(instance.provider)
        provider = instance.provider
        provider.completed_jobs = Order.objects.filter(
            provider=provider, status=OrderStatus.COMPLETED
        ).count()
        provider.save(update_fields=['completed_jobs'])
