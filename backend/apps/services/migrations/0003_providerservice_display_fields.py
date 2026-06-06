from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('services', '0002_servicedeletionrequest'),
    ]

    operations = [
        migrations.AddField(
            model_name='providerservice',
            name='offer_title_ar',
            field=models.CharField(blank=True, help_text='عنوان يظهر للعميل، مثل: خدمة كهربائي', max_length=150),
        ),
        migrations.AddField(
            model_name='providerservice',
            name='price_subtitle',
            field=models.CharField(blank=True, help_text='سطر ثانوي، مثل: سعر يبدأ من 80 ر.س/ساعة', max_length=200),
        ),
    ]
