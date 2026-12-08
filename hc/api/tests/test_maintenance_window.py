from datetime import datetime, timezone, timedelta
from django.test import TestCase
from hc.api.models import Check, Flip, Channel, Project
from django.contrib.auth.models import User

class MaintenanceWindowTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='pw')
        self.project = Project.objects.create(name='proj', owner=self.owner)
        self.channel = Channel.objects.create(project=self.project, kind='webhook', value='{"url_up":"http://example.com","url_down":"http://example.com","method_up":"POST","method_down":"POST","body_up":"","body_down":"","headers_up":{},"headers_down":{}}')
        self.check = Check.objects.create(project=self.project)
        self.check.channel_set.add(self.channel)
        # maintenance window runs every minute for 2 minutes UTC
        self.check.maintenance = [{
            'schedule': '* * * * *',
            'duration': 2,
            'tz': 'UTC',
        }]
        self.check.save()
        self.flip = Flip.objects.create(
            owner=self.check,
            created=datetime.now(timezone.utc),
            old_status='up',
            new_status='down',
            reason='')

    def test_select_channels_suppressed_during_maintenance(self):
        # Should return empty list because now is within maintenance window
        self.assertEqual(self.flip.select_channels(), [])

    def test_select_channels_outside_maintenance(self):
        # Adjust maintenance to a past schedule so now is outside
        self.check.maintenance = [{
            'schedule': '0 0 1 1 *',  # Jan 1st
            'duration': 10,
            'tz': 'UTC',
        }]
        self.check.save()
        self.assertNotEqual(self.flip.select_channels(), [])
