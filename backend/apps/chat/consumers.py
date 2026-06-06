import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.db.models import Q
from django.utils import timezone
from .models import Conversation, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'
        user = self.scope['user']
        if user.is_anonymous:
            await self.close()
            return
        if not await self.user_in_conversation(user.id):
            await self.close()
            return
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        content = data.get('content', '').strip()
        if not content:
            return
        user = self.scope['user']
        message = await self.save_message(user.id, content)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': message.id,
                    'content': message.content,
                    'sender_id': user.id,
                    'sender_name': user.get_full_name() or user.username,
                    'created_at': message.created_at.isoformat(),
                },
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event['message']))

    @database_sync_to_async
    def user_in_conversation(self, user_id):
        return Conversation.objects.filter(
            id=self.conversation_id
        ).filter(
            Q(customer_id=user_id) | Q(provider_id=user_id)
        ).exists()

    @database_sync_to_async
    def save_message(self, user_id, content):
        from django.contrib.auth import get_user_model
        conv = Conversation.objects.get(id=self.conversation_id)
        msg = Message.objects.create(conversation=conv, sender_id=user_id, content=content)
        conv.updated_at = timezone.now()
        conv.save(update_fields=['updated_at'])
        return msg
