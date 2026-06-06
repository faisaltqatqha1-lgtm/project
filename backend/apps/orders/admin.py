from django.contrib import admin
from .models import Order, OrderImage, Rating, SupportTicket, OrderOffer


class OrderImageInline(admin.TabularInline):
    model = OrderImage
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer', 'provider', 'service', 'status', 'city', 'created_at')
    list_filter = ('status', 'is_urgent', 'city')
    inlines = [OrderImageInline]
    readonly_fields = ('order_number',)


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('order', 'provider', 'score', 'created_at')
