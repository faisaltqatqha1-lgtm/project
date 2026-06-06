from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderViewSet, OrderOfferViewSet, SupportTicketViewSet, AdminOrderViewSet

router = DefaultRouter()
router.register('', OrderViewSet, basename='orders')
router.register('offers', OrderOfferViewSet, basename='offers')
router.register('support', SupportTicketViewSet, basename='support')
router.register('admin/all', AdminOrderViewSet, basename='admin-orders')

urlpatterns = [
    path('', include(router.urls)),
]
