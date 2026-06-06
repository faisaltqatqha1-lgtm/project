from rest_framework import serializers
from apps.accounts.serializers import UserSerializer
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'sender', 'content', 'attachment', 'is_read', 'created_at')
        read_only_fields = ('sender', 'is_read', 'created_at')


class ConversationSerializer(serializers.ModelSerializer):
    last_message = serializers.SerializerMethodField()
    order_number = serializers.CharField(source='order.order_number', read_only=True)

    class Meta:
        model = Conversation
        fields = ('id', 'order', 'order_number', 'customer', 'provider', 'last_message', 'updated_at')

    def get_last_message(self, obj):
        msg = obj.messages.last()
        return MessageSerializer(msg).data if msg else None
