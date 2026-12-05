import socket
from unittest.mock import patch

from django.test import TestCase, SimpleTestCase
from model_bakery import baker
from django.core.exceptions import ValidationError
from monitors.models import Monitor, MonitorCheck
from monitors.services import HttpCheckResult, execute_monitor_check, execute_http_check
from monitors.validators import resolve_public_ips


class MonitorServiceTests(TestCase):
    def setUp(self) -> None:
        self.monitor = baker.make(
            Monitor,
            url="https://www.youtube.com/",
            status=Monitor.Status.PENDING,
            is_enabled=True
        )

    def test_successful_check_sets_monitor_status_up(self):
        with patch("monitors.services.execute_http_check") as mock_check:
            mock_check.return_value = HttpCheckResult(
                is_successful=True,
                response_time_ms=5,
                http_status_code=200,
                error_message=""
            )
            execute_monitor_check(monitor=self.monitor)
            mock_check.assert_called_once_with(self.monitor.url)
            self.monitor.refresh_from_db()
            monitor_check = MonitorCheck.objects.get(monitor=self.monitor)
            self.assertTrue(monitor_check.is_successful)
            self.assertEqual(monitor_check.http_status_code, 200)
            self.assertEqual(monitor_check.response_time_ms, 5)
            self.assertEqual(monitor_check.error_message, "")
            self.assertEqual(self.monitor.status, Monitor.Status.UP)

    def test_failed_check_sets_monitor_status_down(self):
        with patch("monitors.services.execute_http_check") as mock_check:
            mock_check.return_value = HttpCheckResult(
                is_successful=False,
                response_time_ms=25,
                http_status_code=503,
                error_message="Unexpected HTTP status code: 503"
            )
            execute_monitor_check(monitor=self.monitor)
            mock_check.assert_called_once_with(self.monitor.url)
            self.monitor.refresh_from_db()
            monitor_check = MonitorCheck.objects.get(monitor=self.monitor)
            self.assertFalse(monitor_check.is_successful)
            self.assertEqual(monitor_check.http_status_code, 503)
            self.assertEqual(monitor_check.response_time_ms, 25)
            self.assertEqual(monitor_check.error_message, "Unexpected HTTP status code: 503")
            self.assertEqual(self.monitor.status, Monitor.Status.DOWN)

    def test_disabled_monitor_is_not_checked(self):
        self.monitor.is_enabled = False
        self.monitor.save()
        with patch("monitors.services.execute_http_check") as mock_check:
            self.assertIsNone(execute_monitor_check(monitor=self.monitor))
            self.monitor.refresh_from_db()
            mock_check.assert_not_called()
            self.assertFalse(MonitorCheck.objects.filter(monitor=self.monitor).exists())
            self.assertEqual(self.monitor.status, Monitor.Status.PENDING)

    def test_check_is_discarded_when_monitoring_url_changes(self):
        def update_monitor_url(url):
            Monitor.objects.filter(pk=self.monitor.pk).update(
                url="http://google.com"
            )
            return HttpCheckResult(
                is_successful=True,
                response_time_ms=3,
                http_status_code=200,
                error_message=""
            )

        with patch("monitors.services.execute_http_check") as mock_check:
            mock_check.side_effect = update_monitor_url
            result = execute_monitor_check(monitor=self.monitor)
            self.assertIsNone(result)
            mock_check.assert_called_once_with(self.monitor.url)
            self.monitor.refresh_from_db()
            self.assertEqual(self.monitor.url, "http://google.com")
            self.assertEqual(self.monitor.status, Monitor.Status.PENDING)
            self.assertFalse(MonitorCheck.objects.filter(monitor=self.monitor).exists())


class HttpCheckServiceTests(SimpleTestCase):
    def test_invalid_port_is_rejected_before_dns_resolution_during_http_check_service_execution(self):
        with patch("monitors.services.resolve_public_ips") as mock_check:
            with self.assertRaises(ValidationError):
                execute_http_check("http://example.com:2087")
        mock_check.assert_not_called()
        

class DnsResolutionTests(SimpleTestCase):
    def test_dns_resolution_rejects_private_ip(self):
        with patch("monitors.services.socket.getaddrinfo") as mock_check:
            mock_check.return_value = [
                (
                    socket.AF_INET,
                    socket.SOCK_STREAM,
                    socket.IPPROTO_TCP,
                    "",
                    ("192.168.1.1", 0)
                )
            ]
            with self.assertRaises(ValidationError):
                resolve_public_ips("google.com")
        mock_check.assert_called_once()
