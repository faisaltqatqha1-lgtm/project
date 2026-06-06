from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Notification


@shared_task
def send_notification_task(user_id, notif_type, title_ar, title_en, body_ar, body_en, data=None):
    from apps.accounts.models import User
    user = User.objects.get(id=user_id)
    notif = Notification.objects.create(
        user=user,
        type=notif_type,
        title_ar=title_ar,
        title_en=title_en or title_ar,
        body_ar=body_ar,
        body_en=body_en or body_ar,
        data=data or {},
    )
    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            f'notifications_{user_id}',
            {
                'type': 'notification_message',
                'notification': {
                    'id': notif.id,
                    'type': notif.type,
                    'title': notif.title_ar,
                    'body': notif.body_ar,
                    'data': notif.data,
                    'created_at': notif.created_at.isoformat(),
                },
            },
        )
    return notif.id
