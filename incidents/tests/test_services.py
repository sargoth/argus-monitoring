from django.test import TestCase
from model_bakery import baker

from incidents.models import Incident
from incidents.services import process_incident
from monitors.models import Monitor, MonitorCheck


class IncidentServiceTests(TestCase):
    def setUp(self) -> None:
        self.monitor = baker.make(
            Monitor,
            url="https://www.youtube.com/",
            status=Monitor.Status.PENDING,
            is_enabled=True
        )

    def test_failed_check_creates_incident(self):
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=False
        )
        process_incident(monitor_check)
        new_incident = Incident.objects.get(monitor=self.monitor)
        self.assertEqual(new_incident.started_at, monitor_check.checked_at)
        self.assertIsNone(new_incident.resolved_at)

    def test_repeated_failed_checks_do_not_create_duplicate_incident(self):
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=False
        )
        process_incident(monitor_check)
        second_monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=False
        )
        process_incident(second_monitor_check)
        queryset = Incident.objects.filter(monitor=self.monitor)
        self.assertEqual(queryset.count(), 1)
        incident = queryset.get(monitor=self.monitor)
        self.assertEqual(incident.started_at, monitor_check.checked_at)
        self.assertIsNone(incident.resolved_at)

    def test_successful_check_resolves_incident(self):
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
        self.assertEqual(Incident.objects.filter(monitor=self.monitor).count(), 1)

    def test_successful_check_without_incident(self):
        monitor_check = MonitorCheck.objects.create(
            monitor=self.monitor,
            is_successful=True
        )
        process_incident(monitor_check)
        self.assertFalse(Incident.objects.filter(monitor=self.monitor).exists())
