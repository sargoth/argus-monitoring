from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from model_bakery import baker

from incidents.models import Incident
from incidents.services import process_incident
from maintenance.models import MaintenanceWindow
from monitors.models import Monitor, MonitorCheck


class MaintenanceWindowTests(TestCase):
    def setUp(self) -> None:
        self.monitor = baker.make(
            Monitor,
            url="https://test.com/",
            status=Monitor.Status.UP,
            is_enabled=True
        )
        self.maintenance_window = baker.make(
            MaintenanceWindow,
            owner=self.monitor.owner,
            starts_at=timezone.now() - timedelta(hours=1),
            ends_at=timezone.now() + timedelta(hours=1)
        )
        self.maintenance_window.monitors.add(self.monitor)

    def test_failed_check_during_maintenance_doesnt_create_incident(self):
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=False
        )
        process_incident(monitor_check)
        self.assertFalse(Incident.objects.filter(monitor=self.monitor).exists())

    def test_failed_check_after_maintenance_creates_incident(self):
        self.maintenance_window.starts_at = timezone.now() - timedelta(hours=2)
        self.maintenance_window.ends_at = timezone.now() - timedelta(hours=1)
        self.maintenance_window.save()
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=False
        )
        process_incident(monitor_check)
        incident = Incident.objects.get(monitor=self.monitor)
        self.assertEqual(incident.started_at, monitor_check.checked_at)
        self.assertIsNone(incident.resolved_at)

    def test_successful_check_during_maintenance_resolves_incident(self):
        incident = baker.make(
            Incident,
            monitor=self.monitor,
            resolved_at=None
        )
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=True
        )
        process_incident(monitor_check)
        incident.refresh_from_db()
        self.assertEqual(incident.resolved_at, monitor_check.checked_at)
