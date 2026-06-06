from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, CustomerProfile, ProviderProfile, AdminLog, FavoriteProvider


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'role', 'phone', 'is_verified', 'is_active')
    list_filter = ('role', 'is_verified', 'is_active')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('معلومات إضافية', {'fields': ('role', 'phone', 'avatar', 'preferred_language', 'is_verified')}),
    )


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'city', 'total_orders', 'loyalty_points')


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'kyc_status', 'work_city', 'average_rating', 'is_available', 'banned')
    list_filter = ('kyc_status', 'is_available', 'banned', 'badge_tier')
    actions = ['approve_kyc', 'reject_kyc']

    @admin.action(description='قبول التوثيق')
    def approve_kyc(self, request, queryset):
        queryset.update(kyc_status='approved')
        AdminLog.objects.create(
            admin=request.user, action='kyc_approved',
            details={'count': queryset.count()},
        )

    @admin.action(description='رفض التوثيق')
    def reject_kyc(self, request, queryset):
        queryset.update(kyc_status='rejected')


@admin.register(AdminLog)
class AdminLogAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action', 'target_model', 'created_at')
    readonly_fields = ('admin', 'action', 'target_model', 'target_id', 'details', 'ip_address', 'created_at')
