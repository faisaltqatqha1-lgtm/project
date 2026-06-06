from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, ProviderEarningsView, ProviderPayoutViewSet

router = DefaultRouter()
router.register('', PaymentViewSet, basename='payments')
router.register('payouts', ProviderPayoutViewSet, basename='payouts')

urlpatterns = [
    path('earnings/', ProviderEarningsView.as_view(), name='earnings'),
    path('', include(router.urls)),
]
