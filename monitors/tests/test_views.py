from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from monitors.models import Monitor

User = get_user_model()


class MonitorCreateViewTests(TestCase):
    def setUp(self) -> None:
        self.user = baker.make(
            User
        )
        self.client.force_login(self.user)

    def test_monitor_creation_with_invalid_url_fails(self):
        data = {
            "name": "Test Monitor",
            "url": "http://example.com:2087",
            "is_enabled": True
        }
        expected_error = "Only ports 80 and 443 are permitted."
        url = reverse("monitors:create_monitor")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].errors["url"], [expected_error])
        self.assertFalse(Monitor.objects.filter(owner=self.user).exists())


class MonitorUpdateViewTests(TestCase):
    def setUp(self) -> None:
        self.user = baker.make(
            User
        )
        self.monitor = baker.make(
            Monitor,
            owner=self.user,
            name="Test Monitor",
            url="http://example.com",
            status=Monitor.Status.UP,

        )
        self.client.force_login(self.user)

    def test_update_monitor_with_invalid_url_fails(self):
        data = {
            "name": self.monitor.name,
            "url": "http://example.com:2087",
            "is_enabled": self.monitor.is_enabled,
            "tags": list(self.monitor.tags.values_list("pk", flat=True))
        }
        print(data)
        expected_error = "Only ports 80 and 443 are permitted."
        url = reverse("monitors:edit_monitor", kwargs={"pk": self.monitor.pk})
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].errors["url"], [expected_error])
        self.monitor.refresh_from_db()
        self.assertEqual(self.monitor.url, "http://example.com")
