from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserRole, CustomerProfile, ProviderProfile


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.role == UserRole.CUSTOMER and not hasattr(instance, 'customer_profile'):
        import secrets
        CustomerProfile.objects.get_or_create(
            user=instance,
            defaults={'referral_code': secrets.token_hex(4).upper()},
        )
    elif instance.role == UserRole.PROVIDER and not hasattr(instance, 'provider_profile'):
        ProviderProfile.objects.get_or_create(user=instance)
