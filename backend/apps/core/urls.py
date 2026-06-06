from django.urls import path
from .views import PublicStatsView, AdminDashboardView, SmartMatchView

urlpatterns = [
    path('stats/', PublicStatsView.as_view(), name='public-stats'),
    path('admin/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('match/', SmartMatchView.as_view(), name='smart-match'),
]
