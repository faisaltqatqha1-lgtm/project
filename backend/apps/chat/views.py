from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer


class ConversationViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = ConversationSerializer

    def get_queryset(self):
        user = self.request.user
        return Conversation.objects.filter(
            Q(customer=user) | Q(provider=user)
        ).select_related('order').prefetch_related('messages')


class MessageViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = MessageSerializer
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        conv_id = self.kwargs.get('conversation_pk')
        return Message.objects.filter(
            conversation_id=conv_id,
            conversation__in=Conversation.objects.filter(
                Q(customer=self.request.user) | Q(provider=self.request.user)
            ),
        ).select_related('sender')

    def create(self, request, *args, **kwargs):
        conv_id = self.kwargs.get('conversation_pk')
        conv = Conversation.objects.filter(
            Q(customer=request.user) | Q(provider=request.user),
            pk=conv_id,
        ).first()
        if not conv:
            return Response({'detail': 'المحادثة غير موجودة'}, status=status.HTTP_404_NOT_FOUND)
        content = (request.data.get('content') or '').strip()
        if not content:
            return Response({'detail': 'الرسالة فارغة'}, status=status.HTTP_400_BAD_REQUEST)
        msg = Message.objects.create(
            conversation=conv,
            sender=request.user,
            content=content,
        )
        conv.save(update_fields=['updated_at'])
        return Response(MessageSerializer(msg).data, status=status.HTTP_201_CREATED)
