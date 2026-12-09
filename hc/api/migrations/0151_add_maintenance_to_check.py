"""Add maintenance field to Check model"""

from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0150_check_last_ping_body'),
    ]

    operations = [
        migrations.AddField(
            model_name='check',
            name='maintenance',
            field=models.JSONField(default=list, blank=True),
        ),
    ]
