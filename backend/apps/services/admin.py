from django.contrib import admin
from .models import ServiceDeletionRequest
from .models import ServiceCategory, Service, ProviderService, PromoCode


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'slug', 'is_active', 'sort_order')
    prepopulated_fields = {'slug': ('name_ar',)}


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name_ar', 'category', 'base_price', 'is_active')
    list_filter = ('category',)


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'used_count', 'max_uses', 'is_active')


@admin.register(ServiceDeletionRequest)
class ServiceDeletionRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'provider_service', 'status', 'created_at')
    list_filter = ('status',)
