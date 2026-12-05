from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from monitors.validators import validate_public_ip, validate_monitoring_url


class PublicIpValidatorTests(SimpleTestCase):
    def test_public_ip_is_accepted(self):
        self.assertIsNone(validate_public_ip("8.8.8.8"))

    def test_private_ip_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_public_ip("192.168.1.1")

    def test_loopback_ip_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_public_ip("127.0.0.1")

    def test_link_local_ip_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_public_ip("169.254.169.254")

    def test_ipv6_loopback_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_public_ip("::1")


class MonitoringUrlValidatorTests(SimpleTestCase):
    def test_https_url_is_accepted(self):
        self.assertIsNone(validate_monitoring_url("https://test.com"))

    def test_unsupported_scheme_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_monitoring_url("ftp://youtube.com")

    def test_localhost_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_monitoring_url("http://localhost")

    def test_url_with_credentials_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_monitoring_url("http://user:pass@fb.com")

    def test_private_ip_url_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_monitoring_url("http://192.168.1.1")

    def test_http_without_port_is_accepted(self):
        self.assertIsNone(validate_monitoring_url("http://example.com"))

    def test_http_with_port_80_is_accepted(self):
        self.assertIsNone(validate_monitoring_url("http://example.com:80"))

    def test_https_with_port_443_is_accepted(self):
        self.assertIsNone(validate_monitoring_url("https://example.com:443"))

    def test_http_with_disallowed_ports_is_rejected(self):
        ports = [443, 2087]
        for p in ports:
            with self.subTest(port=p):
                with self.assertRaises(ValidationError):
                    validate_monitoring_url(f"http://example.com:{p}")

    def test_https_with_disallowed_ports_is_rejected(self):
        ports = [80, 2087]
        for p in ports:
            with self.subTest(port=p):
                with self.assertRaises(ValidationError):
                    validate_monitoring_url(f"https://example.com:{p}")
