from django.urls import re_path
from .consumers import NotificationConsumer

notification_ws_urlpatterns = [
    re_path(r'ws/notifications/$', NotificationConsumer.as_asgi()),
]
