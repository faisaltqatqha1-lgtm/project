"""
يملأ المنصة ببيانات تجريبية للتجربة والعرض.

التشغيل العادي (يتخطى الموجود):
    python manage.py seed_data

بداية من الصفر (يحذف البيانات التجريبية ثم يعيدها):
    python manage.py seed_data --fresh
"""
import secrets
from decimal import Decimal
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.accounts.models import UserRole, CustomerProfile, ProviderProfile, FavoriteProvider
from apps.services.models import ServiceCategory, Service, ProviderService, PromoCode
from apps.orders.models import Order, OrderStatus, Rating
from apps.notifications.models import Notification
from .seed_categories import CATEGORIES

User = get_user_model()

PASSWORD = 'test123456'
CITIES = ['الرياض', 'جدة', 'الدمام', 'مكة', 'المدينة', 'الخبر', 'الطائف', 'أبها']

# عملاء تجريبيون: (اسم المستخدم، الاسم الأول، الأخير، المدينة)
CUSTOMERS = [
    ('customer1', 'أحمد', 'العتيبي', 'الرياض'),
    ('customer2', 'سارة', 'المطيري', 'جدة'),
    ('customer3', 'فهد', 'القحطاني', 'الدمام'),
    ('customer4', 'نورة', 'الشهري', 'مكة'),
    ('customer5', 'عبدالله', 'الحربي', 'المدينة'),
]

# حرفيون تجريبيون: (المستخدم، الاسم، المدينة، التصنيف، السعر/ساعة، التقييم، الوظائف، الخبرة)
PROVIDERS = [
    ('provider_plumber1', 'خالد', 'السباك', 'الرياض', 'plumber', 85, 4.9, 156, 12),
    ('provider_plumber2', 'سعد', 'الغامدي', 'جدة', 'plumber', 70, 4.5, 89, 7),
    ('provider_electric1', 'محمد', 'الكهربائي', 'الرياض', 'electrician', 95, 4.8, 203, 15),
    ('provider_electric2', 'يوسف', 'الزهراني', 'الدمام', 'electrician', 80, 4.6, 112, 9),
    ('provider_painter1', 'عمر', 'الدهان', 'الرياض', 'painter', 75, 4.9, 178, 10),
    ('provider_painter2', 'راشد', 'الحارثي', 'جدة', 'painter', 65, 4.4, 67, 5),
    ('provider_painter3', 'فارس', 'المري', 'مكة', 'painter', 90, 4.7, 134, 8),
    ('provider_carpenter1', 'ناصر', 'النجار', 'الرياض', 'carpenter', 88, 4.7, 145, 11),
    ('provider_ac1', 'بندر', 'التكييف', 'جدة', 'ac-technician', 100, 4.8, 167, 13),
    ('provider_clean1', 'هند', 'التنظيف', 'الرياض', 'cleaner', 55, 4.9, 220, 6),
    ('provider_mechanic1', 'طلال', 'الميكانيكي', 'الدمام', 'mechanic', 110, 4.6, 98, 14),
    ('provider_it1', 'زياد', 'التقني', 'الرياض', 'it-support', 120, 4.9, 87, 8),
    ('provider_barber1', 'ماجد', 'الحلاق', 'جدة', 'barber', 60, 4.8, 310, 9),
    ('provider_garden1', 'سلمان', 'البستاني', 'الرياض', 'gardener', 50, 4.5, 76, 6),
    ('provider_photo1', 'لينا', 'المصورة', 'جدة', 'photographer', 150, 5.0, 95, 7),
    ('provider_tutor1', 'ريم', 'المعلمة', 'الرياض', 'tutor', 80, 4.9, 64, 5),
    ('provider_mover1', 'حمد', 'النقل', 'الدمام', 'mover', 70, 4.4, 142, 10),
    ('provider_lock1', 'فيصل', 'الأقفال', 'الرياض', 'locksmith', 90, 4.7, 55, 8),
    ('provider_solar1', 'تركي', 'الشمسي', 'جدة', 'solar', 130, 4.8, 43, 6),
    ('provider_handyman1', 'وليد', 'الصيانة', 'مكة', 'handyman', 75, 4.6, 118, 9),
]


class Command(BaseCommand):
    help = 'Seed categories (100+ trades), users, orders, ratings, notifications'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fresh',
            action='store_true',
            help='حذف الطلبات والتقييمات والإشعارات ثم إعادة البذر',
        )

    def handle(self, *args, **options):
        if options['fresh']:
            self._clear_transactional_data()
            self._force_orders = True

        cat_count = self._seed_categories()
        self._seed_users()
        self._seed_provider_services()
        self._seed_promos()
        order_count = self._seed_orders()
        notif_count = self._seed_notifications()
        fav_count = self._seed_favorites()

        self.stdout.write(self.style.SUCCESS(
            f'\n[OK] Seed completed:\n'
            f'   - {cat_count} categories/trades\n'
            f'   - {len(CUSTOMERS)} customers + {len(PROVIDERS)} providers\n'
            f'   - {order_count} demo orders\n'
            f'   - {notif_count} notifications\n'
            f'   - {fav_count} favorites\n'
            f'\nPassword for all test users: {PASSWORD}\n'
            f'   admin / admin123456 (superuser)\n'
        ))

    def _clear_transactional_data(self):
        Rating.objects.all().delete()
        Order.objects.all().delete()
        Notification.objects.all().delete()
        FavoriteProvider.objects.all().delete()
        self.stdout.write('تم مسح الطلبات والإشعارات...')

    def _seed_categories(self):
        count = 0
        for i, (slug, name_ar, name_en, icon, color) in enumerate(CATEGORIES):
            cat, _ = ServiceCategory.objects.update_or_create(
                slug=slug,
                defaults={
                    'name_ar': name_ar,
                    'name_en': name_en,
                    'icon': icon,
                    'color': color,
                    'sort_order': i,
                    'is_active': True,
                    'description_ar': f'خدمات {name_ar} احترافية في منطقتك',
                    'description_en': f'Professional {name_en} services near you',
                },
            )
            _, created = Service.objects.get_or_create(
                category=cat,
                name_ar=f'خدمة {name_ar}',
                defaults={
                    'name_en': f'{name_en} Service',
                    'base_price': Decimal(40 + (i % 20) * 5),
                    'is_active': True,
                    'description_ar': f'طلب خدمة {name_ar} مع حرفيين موثّقين',
                },
            )
            if created:
                count += 1
        self.stdout.write(f'تصنيفات: {len(CATEGORIES)} حرفة')
        return len(CATEGORIES)

    def _seed_users(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@khadamak.com',
                password='admin123456',
                role=UserRole.ADMIN,
                first_name='مدير',
                last_name='النظام',
            )

        for username, first, last, city in CUSTOMERS:
            u, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@test.com',
                    'role': UserRole.CUSTOMER,
                    'first_name': first,
                    'last_name': last,
                    'is_verified': True,
                },
            )
            if created:
                u.set_password(PASSWORD)
                u.save()
            CustomerProfile.objects.update_or_create(
                user=u,
                defaults={
                    'city': city,
                    'address': f'حي النخيل، {city}',
                    'loyalty_points': secrets.randbelow(500),
                },
            )
            if not u.customer_profile.referral_code:
                u.customer_profile.referral_code = secrets.token_hex(4).upper()
                u.customer_profile.save(update_fields=['referral_code'])

        badges = ['bronze', 'silver', 'gold', 'platinum']
        for i, row in enumerate(PROVIDERS):
            username, first, last, city, cat_slug, hourly, rating, jobs, years = row
            u, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@test.com',
                    'role': UserRole.PROVIDER,
                    'first_name': first,
                    'last_name': last,
                    'is_verified': True,
                },
            )
            if created:
                u.set_password(PASSWORD)
                u.save()
            ProviderProfile.objects.update_or_create(
                user=u,
                defaults={
                    'kyc_status': 'approved',
                    'work_city': city,
                    'hourly_rate': Decimal(hourly),
                    'years_experience': years,
                    'average_rating': Decimal(str(rating)),
                    'total_reviews': jobs // 3,
                    'completed_jobs': jobs,
                    'acceptance_rate': Decimal('92') + Decimal(i % 8),
                    'total_earnings': Decimal(jobs * hourly),
                    'badge_tier': badges[min(i % 4, 3)],
                    'is_available': True,
                    'is_featured': (i < 5),
                    'bio_ar': f'خبير {cat_slug} بخبرة {years} سنوات — جودة وضمان',
                    'bio_en': f'Experienced professional — {years} years',
                    'service_radius_km': 15 + (i % 10),
                },
            )

        self.stdout.write(f'مستخدمون: {len(CUSTOMERS)} عملاء، {len(PROVIDERS)} حرفيين')

    def _seed_provider_services(self):
        categories = {c.slug: c for c in ServiceCategory.objects.all()}
        linked = 0
        for row in PROVIDERS:
            username, _, _, _, cat_slug, hourly, _, _, _ = row
            try:
                user = User.objects.get(username=username)
                provider = user.provider_profile
            except (User.DoesNotExist, ProviderProfile.DoesNotExist):
                continue
            cat = categories.get(cat_slug)
            if not cat:
                continue
            service = Service.objects.filter(category=cat).first()
            if not service:
                continue
            _, created = ProviderService.objects.update_or_create(
                provider=provider,
                service=service,
                defaults={
                    'price': Decimal(hourly) * 2,
                    'description': f'سعر يبدأ من {hourly} ر.س/ساعة',
                    'is_active': True,
                },
            )
            linked += 1
        self.stdout.write(f'ربط خدمات: {linked} عرض سعر')

    def _seed_promos(self):
        now = timezone.now()
        promos = [
            ('KHADAMAK15', 15, None, 500),
            ('FIRST50', None, 50, 200),
            ('PAINT20', 20, None, 300),
        ]
        for code, pct, amt, min_amt in promos:
            PromoCode.objects.update_or_create(
                code=code,
                defaults={
                    'discount_percent': Decimal(pct) if pct else None,
                    'discount_amount': Decimal(amt) if amt else None,
                    'max_uses': 500,
                    'valid_from': now - timedelta(days=30),
                    'valid_until': now + timedelta(days=180),
                    'is_active': True,
                    'min_order_amount': Decimal(min_amt),
                },
            )

    def _seed_orders(self):
        if Order.objects.exists() and not getattr(self, '_force_orders', False):
            self.stdout.write('الطلبات موجودة مسبقاً — تخطي (استخدم --fresh)')
            return Order.objects.count()

        from django.db.models.signals import post_save
        from apps.orders.signals import on_order_status_change

        post_save.disconnect(on_order_status_change, sender=Order)

        customers = list(CustomerProfile.objects.select_related('user')[:5])
        providers = list(ProviderProfile.objects.filter(kyc_status='approved')[:15])
        services = list(Service.objects.select_related('category')[:30])
        if not customers or not services:
            return 0

        statuses = [
            OrderStatus.PENDING,
            OrderStatus.ACCEPTED,
            OrderStatus.IN_PROGRESS,
            OrderStatus.COMPLETED,
            OrderStatus.COMPLETED,
            OrderStatus.CANCELLED,
        ]
        titles = [
            'تسريب ماء في الحمام',
            'دهان غرفة المعيشة',
            'صيانة مكيف سبليت',
            'تركيب نجارة مطبخ',
            'تنظيف شقة بعد الانتقال',
            'إصلاح كهرباء لوحة',
            'نقل أثاث 3 غرف',
            'صيانة سيارة دورية',
        ]
        count = 0
        now = timezone.now()
        for i in range(24):
            customer = customers[i % len(customers)]
            service = services[i % len(services)]
            provider = providers[i % len(providers)] if i % 4 != 0 else None
            status = statuses[i % len(statuses)]
            price = Decimal(150 + (i * 37) % 800)

            order = Order.objects.create(
                customer=customer,
                provider=provider if status != OrderStatus.PENDING else None,
                service=service,
                status=status,
                title=titles[i % len(titles)],
                description=f'طلب تجريبي #{i + 1} — يحتاج حرفي {service.category.name_ar}',
                address=f'حي العليا، شارع {(i + 1) * 10}',
                city=customer.city or 'الرياض',
                scheduled_at=now + timedelta(days=(i % 7) + 1),
                estimated_price=price,
                final_price=price if status == OrderStatus.COMPLETED else None,
                is_urgent=(i % 5 == 0),
                paint_type='interior' if service.category.slug == 'painter' else '',
                paint_quality='medium' if service.category.slug == 'painter' else '',
                area_sqm=Decimal('80') if service.category.slug == 'painter' else None,
                platform_commission=price * Decimal('0.1'),
                accepted_at=now - timedelta(hours=12) if provider else None,
                completed_at=now - timedelta(hours=2) if status == OrderStatus.COMPLETED else None,
            )
            customer.total_orders += 1
            customer.save(update_fields=['total_orders'])
            count += 1

            if status == OrderStatus.COMPLETED and provider:
                Rating.objects.get_or_create(
                    order=order,
                    defaults={
                        'customer': customer,
                        'provider': provider,
                        'score': 4 + (i % 2),
                        'comment': 'خدمة ممتازة وتعامل راقي — بيانات تجريبية',
                        'punctuality': 5,
                        'quality': 4 + (i % 2),
                        'communication': 5,
                    },
                )

        post_save.connect(on_order_status_change, sender=Order)
        return count

    def _seed_notifications(self):
        if Notification.objects.exists():
            return Notification.objects.count()
        count = 0
        samples = [
            ('order_new', 'طلب جديد', 'لديك طلب خدمة جديد بانتظارك'),
            ('order_accepted', 'تم قبول طلبك', 'قبل الحرفي طلب الدهان'),
            ('order_status', 'تحديث الحالة', 'طلبك الآن قيد التنفيذ'),
            ('promo', 'عرض خاص', 'خصم 15% بكود KHADAMAK15'),
            ('system', 'مرحباً بك', 'شكراً لاستخدامك خدّامك'),
        ]
        for user in User.objects.filter(role__in=[UserRole.CUSTOMER, UserRole.PROVIDER])[:25]:
            for j, (typ, title, body) in enumerate(samples[:3]):
                Notification.objects.create(
                    user=user,
                    type=typ,
                    title_ar=title,
                    title_en=title,
                    body_ar=body,
                    body_en=body,
                    is_read=(j == 0),
                    data={'demo': True},
                )
                count += 1
        return count

    def _seed_favorites(self):
        customers = list(CustomerProfile.objects.all()[:3])
        providers = list(ProviderProfile.objects.filter(kyc_status='approved')[:8])
        count = 0
        for c in customers:
            for p in providers[:3]:
                _, created = FavoriteProvider.objects.get_or_create(customer=c, provider=p)
                if created:
                    count += 1
        return count
