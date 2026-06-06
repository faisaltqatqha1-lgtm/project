from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LoginView, RegisterView, MeView, ProviderSearchView, ProviderDetailView,
    FavoriteProviderViewSet, AdminUserViewSet,
)

router = DefaultRouter()
router.register('favorites', FavoriteProviderViewSet, basename='favorites')
router.register('admin/users', AdminUserViewSet, basename='admin-users')

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegisterView.as_view(), name='register'),
    path('me/', MeView.as_view(), name='me'),
    path('providers/search/', ProviderSearchView.as_view(), name='provider-search'),
    path('providers/<int:pk>/', ProviderDetailView.as_view(), name='provider-detail'),
    path('', include(router.urls)),
]
