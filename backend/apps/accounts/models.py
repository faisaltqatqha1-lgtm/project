from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class UserRole(models.TextChoices):
    CUSTOMER = 'customer', 'عميل'
    PROVIDER = 'provider', 'مقدم خدمة'
    ADMIN = 'admin', 'مدير'


class User(AbstractUser):
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.CUSTOMER)
    phone = PhoneNumberField(blank=True, null=True, unique=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    preferred_language = models.CharField(max_length=5, default='ar', choices=[('ar', 'AR'), ('en', 'EN')])
    is_verified = models.BooleanField(default=False)
    is_active_provider = models.BooleanField(default=False)
    last_seen = models.DateTimeField(null=True, blank=True)
    fcm_token = models.CharField(max_length=512, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'مستخدم'
        verbose_name_plural = 'المستخدمون'

    @property
    def is_customer(self):
        return self.role == UserRole.CUSTOMER

    @property
    def is_provider(self):
        return self.role == UserRole.PROVIDER

    @property
    def is_platform_admin(self):
        return self.role == UserRole.ADMIN or self.is_superuser


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_orders = models.PositiveIntegerField(default=0)
    referral_code = models.CharField(max_length=20, unique=True, blank=True)
    referred_by = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True, related_name='referrals'
    )
    loyalty_points = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f'Customer: {self.user.get_full_name() or self.user.username}'


class KYCStatus(models.TextChoices):
    PENDING = 'pending', 'قيد المراجعة'
    APPROVED = 'approved', 'موثّق'
    REJECTED = 'rejected', 'مرفوض'


class ProviderProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='provider_profile')
    bio_ar = models.TextField(blank=True)
    bio_en = models.TextField(blank=True)
    national_id = models.CharField(max_length=50, blank=True)
    id_document = models.FileField(upload_to='kyc/', blank=True, null=True)
    kyc_status = models.CharField(max_length=20, choices=KYCStatus.choices, default=KYCStatus.PENDING)
    kyc_notes = models.TextField(blank=True)
    years_experience = models.PositiveSmallIntegerField(default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_radius_km = models.PositiveSmallIntegerField(default=15)
    work_city = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_available = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    badge_tier = models.CharField(
        max_length=20,
        default='bronze',
        choices=[('bronze', 'برونزي'), ('silver', 'فضي'), ('gold', 'ذهبي'), ('platinum', 'بلاتيني')],
    )
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    total_reviews = models.PositiveIntegerField(default=0)
    completed_jobs = models.PositiveIntegerField(default=0)
    acceptance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=100)
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    portfolio_description = models.TextField(blank=True)
    banned = models.BooleanField(default=False)
    ban_reason = models.TextField(blank=True)

    class Meta:
        db_table = 'service_providers'

    def __str__(self):
        return f'Provider: {self.user.get_full_name() or self.user.username}'


class ProviderAvailability(models.Model):
    """أيام وساعات عمل الحرفي خلال الأسبوع"""
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='availability')
    day_of_week = models.PositiveSmallIntegerField()  # 0 = الإثنين
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'provider_availability'
        unique_together = ('provider', 'day_of_week', 'start_time')


class FavoriteProvider(models.Model):
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='favorites')
    provider = models.ForeignKey(ProviderProfile, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'favorite_providers'
        unique_together = ('customer', 'provider')


class AdminLog(models.Model):
    admin = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='admin_actions')
    action = models.CharField(max_length=100)
    target_model = models.CharField(max_length=50, blank=True)
    target_id = models.CharField(max_length=50, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_logs'
        ordering = ['-created_at']
