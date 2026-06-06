from django.db import models
from apps.accounts.models import ProviderProfile


class ServiceCategory(models.Model):
    slug = models.SlugField(unique=True)
    name_ar = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    description_ar = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='wrench')  # اسم أيقونة Lucide في الواجهة
    color = models.CharField(max_length=7, default='#3B82F6')
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'service_categories'
        ordering = ['sort_order', 'name_ar']
        verbose_name_plural = 'Service categories'

    def __str__(self):
        return self.name_ar


class Service(models.Model):
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services')
    name_ar = models.CharField(max_length=150)
    name_en = models.CharField(max_length=150)
    description_ar = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'services'

    def __str__(self):
        return self.name_ar


class ProviderService(models.Model):
    """عرض الحرفي لخدمة معينة: السعر والعنوان كما يراه العميل في السوق"""
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='offered_services')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='providers')
    offer_title_ar = models.CharField(
        max_length=150, blank=True,
        help_text='العنوان الذي يراه العميل في بطاقة الخدمة، مثل: خدمة كهربائي',
    )
    price_subtitle = models.CharField(
        max_length=200, blank=True,
        help_text='سطر تحت العنوان يوضح السعر، مثل: سعر يبدأ من 80 ر.س/ساعة',
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    @property
    def display_title_ar(self):
        return self.offer_title_ar.strip() or self.service.name_ar

    class Meta:
        db_table = 'provider_services'
        unique_together = ('provider', 'service')


class PortfolioImage(models.Model):
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='portfolio')
    image = models.ImageField(upload_to='portfolio/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'portfolio_images'


class DeletionRequestStatus(models.TextChoices):
    PENDING = 'pending', 'قيد المراجعة'
    APPROVED = 'approved', 'موافق عليه'
    REJECTED = 'rejected', 'مرفوض'


class ServiceDeletionRequest(models.Model):
    """الحرفي يطلب إخفاء خدمة من عروضه، والمدير يوافق أو يرفض"""
    provider_service = models.ForeignKey(
        ProviderService, on_delete=models.CASCADE, related_name='deletion_requests'
    )
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=DeletionRequestStatus.choices, default=DeletionRequestStatus.PENDING
    )
    admin_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_deletions'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'service_deletion_requests'
        ordering = ['-created_at']

    def __str__(self):
        return f'حذف #{self.pk} — {self.provider_service}'


class PromoCode(models.Model):
    code = models.CharField(max_length=30, unique=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_uses = models.PositiveIntegerField(default=100)
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = 'promo_codes'
