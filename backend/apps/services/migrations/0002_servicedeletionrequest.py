# أُنشئ يدوياً لجدول طلبات حذف خدمات الحرفيين

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('services', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='ServiceDeletionRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reason', models.TextField(blank=True)),
                ('status', models.CharField(
                    choices=[('pending', 'قيد المراجعة'), ('approved', 'موافق عليه'), ('rejected', 'مرفوض')],
                    default='pending', max_length=20,
                )),
                ('admin_notes', models.TextField(blank=True)),
                ('reviewed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('provider_service', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='deletion_requests',
                    to='services.providerservice',
                )),
                ('reviewed_by', models.ForeignKey(
                    blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                    related_name='reviewed_deletions', to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'db_table': 'service_deletion_requests',
                'ordering': ['-created_at'],
            },
        ),
    ]
