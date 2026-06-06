import uuid
from decimal import Decimal
from django.conf import settings
from django.db.models import Avg, Sum
from django.utils import timezone
from apps.notifications.tasks import send_notification_task
from apps.payments.models import Payment, PaymentMethod, PaymentStatus
from .models import Order, OrderStatus, Rating


def generate_order_number():
    return f'KH-{timezone.now().strftime("%Y%m%d")}-{uuid.uuid4().hex[:6].upper()}'


def calculate_commission(amount: Decimal) -> Decimal:
    percent = Decimal(str(settings.PLATFORM_COMMISSION_PERCENT))
    return (amount * percent / 100).quantize(Decimal('0.01'))


def update_provider_rating(provider):
    agg = Rating.objects.filter(provider=provider).aggregate(avg=Avg('score'))
    provider.average_rating = agg['avg'] or 0
    provider.total_reviews = Rating.objects.filter(provider=provider).count()
    provider.save(update_fields=['average_rating', 'total_reviews'])


def sync_provider_job_stats(provider):
    if not provider:
        return
    provider.completed_jobs = Order.objects.filter(
        provider=provider, status=OrderStatus.COMPLETED
    ).count()
    total = Payment.objects.filter(
        order__provider=provider,
        order__status=OrderStatus.COMPLETED,
        status=PaymentStatus.COMPLETED,
    ).aggregate(s=Sum('provider_payout'))['s'] or Decimal('0')
    provider.total_earnings = total
    provider.save(update_fields=['completed_jobs', 'total_earnings'])


def finalize_order_completion(order: Order, final_price: Decimal):
    commission = calculate_commission(final_price)
    payout = final_price - commission
    payment, _ = Payment.objects.update_or_create(
        order=order,
        defaults={
            'amount': final_price,
            'commission': commission,
            'provider_payout': payout,
            'method': PaymentMethod.CASH,
            'status': PaymentStatus.COMPLETED,
            'paid_at': timezone.now(),
        },
    )
    payment.amount = final_price
    payment.commission = commission
    payment.provider_payout = payout
    payment.status = PaymentStatus.COMPLETED
    payment.paid_at = timezone.now()
    payment.save()
    if order.provider:
        sync_provider_job_stats(order.provider)


def reverse_order_completion(order: Order):
    if hasattr(order, 'payment'):
        order.payment.delete()
    if hasattr(order, 'rating'):
        order.rating.delete()
        if order.provider:
            update_provider_rating(order.provider)
    order.final_price = None
    order.completed_at = None
    if order.provider:
        sync_provider_job_stats(order.provider)


def notify_order_status(order: Order, notif_type: str, title_ar: str, body_ar: str):
    users = [order.customer.user]
    if order.provider:
        users.append(order.provider.user)
    for user in users:
        send_notification_task.delay(
            user.id, notif_type, title_ar, title_ar, body_ar, body_ar,
            {'order_id': order.id, 'order_number': order.order_number},
        )
