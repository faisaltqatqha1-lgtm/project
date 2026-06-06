from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ServiceCategoryViewSet, ServiceViewSet, ProviderServiceViewSet,
    PortfolioViewSet, ValidatePromoView, AdminCategoryViewSet,
    AdminServiceViewSet, AdminProviderServiceViewSet, AdminDeletionRequestViewSet,
    PublicMarketplaceView,
)
from .views_compare import CompareProvidersView, PaintQuoteView

router = DefaultRouter()
router.register('categories', ServiceCategoryViewSet, basename='categories')
router.register('items', ServiceViewSet, basename='services')
router.register('provider/services', ProviderServiceViewSet, basename='provider-services')
router.register('provider/portfolio', PortfolioViewSet, basename='portfolio')
router.register('admin/categories', AdminCategoryViewSet, basename='admin-categories')
router.register('admin/services', AdminServiceViewSet, basename='admin-services')
router.register('admin/provider-services', AdminProviderServiceViewSet, basename='admin-provider-services')
router.register('admin/deletion-requests', AdminDeletionRequestViewSet, basename='admin-deletion-requests')

urlpatterns = [
    path('marketplace/', PublicMarketplaceView.as_view(), name='marketplace'),
    path('promo/validate/', ValidatePromoView.as_view(), name='validate-promo'),
    path('compare/', CompareProvidersView.as_view(), name='compare-providers'),
    path('painting/quote/', PaintQuoteView.as_view(), name='paint-quote'),
    path('', include(router.urls)),
]
