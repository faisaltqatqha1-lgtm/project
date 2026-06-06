from django.db import models
from apps.accounts.models import User
from apps.orders.models import Order


class Conversation(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='conversation')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customer_conversations')
    provider = models.ForeignKey(User, on_delete=models.CASCADE, related_name='provider_conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversations'


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    attachment = models.FileField(upload_to='chat/', blank=True, null=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
