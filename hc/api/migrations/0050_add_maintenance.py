from django.db import migrations, models
import json


def default_maintenance():
    return []

class Migration(migrations.Migration):
    dependencies = [
        ('api', '0118_alter_check_badge_key'),
    ]
    operations = [
        migrations.AddField(
            model_name='check',
            name='maintenance',
            field=models.JSONField(default=list, blank=True),
        ),
    ]
