from django.contrib.admin import AdminSite
from django.test import TestCase
from model_bakery import baker

from monitors.admin import MonitorAdmin
from monitors.models import Monitor


class MonitorAdminTests(TestCase):
    def test_admin_monitor_update_preserves_monitoring_status(self):
        self.monitor = baker.make(
            Monitor,
            name="Test Monitor",
            url="http://testmonitor.com",
            status=Monitor.Status.UP,
            is_enabled=True
        )
        Monitor.objects.filter(pk=self.monitor.pk).update(status=Monitor.Status.DOWN)
        self.monitor.name = "New Test Monitor"
        monitor_admin = MonitorAdmin(Monitor, AdminSite())
        monitor_admin.save_model(request=None, obj=self.monitor, form=None, change=True)
        self.monitor.refresh_from_db()
        self.assertEqual(self.monitor.name, "New Test Monitor")
        self.assertEqual(self.monitor.status, Monitor.Status.DOWN)