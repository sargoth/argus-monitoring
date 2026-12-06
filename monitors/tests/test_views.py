from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings, TransactionTestCase
from django.urls import reverse
from model_bakery import baker
from threading import Thread, Barrier
from django.test import Client
from django.db import close_old_connections, connections
from monitors.models import Monitor

User = get_user_model()


@override_settings(MAX_MONITORS_PER_USER=2, SECURE_SSL_REDIRECT=False)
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

    def test_monitor_creation_below_max_limit_succeeds(self):
        self.monitor = baker.make(
            Monitor,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP
        )
        data = {
            "name": "Test Monitor 2",
            "url": "https://test2.example.com",
            "is_enabled": True,
        }
        url = reverse("monitors:create_monitor")
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("monitors:list_monitors"))
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)

    def test_monitor_creation_at_max_limit_fails(self):
        baker.make(
            Monitor,
            _quantity=2,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP
        )
        data = {
            "name": "Test Monitor 3",
            "url": "https://test3.example.com",
            "is_enabled": True,
        }
        expected_error = "You have reached the maximum number of monitors allowed per account (2)."
        url = reverse("monitors:create_monitor")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].non_field_errors(), [expected_error])
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)

    def test_disabled_monitors_count_towards_max_limit(self):
        baker.make(
            Monitor,
            _quantity=2,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP,
            is_enabled=False
        )
        data = {
            "name": "Test Monitor 3",
            "url": "https://test3.example.com",
            "is_enabled": True,
        }
        expected_error = "You have reached the maximum number of monitors allowed per account (2)."
        url = reverse("monitors:create_monitor")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].non_field_errors(), [expected_error])
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)

    def test_other_users_monitors_do_not_count_towards_max_limit(self):
        user2 = baker.make(
            User
        )
        baker.make(
            Monitor,
            _quantity=2,
            owner=user2,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP,
            is_enabled=False
        )
        baker.make(
            Monitor,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP,
            is_enabled=False
        )
        data = {
            "name": "Test Monitor 3",
            "url": "https://test3.example.com",
            "is_enabled": True,
        }
        url = reverse("monitors:create_monitor")
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("monitors:list_monitors"))
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)
        self.assertEqual(Monitor.objects.filter(owner=user2.pk).count(), 2)


@override_settings(MAX_MONITORS_PER_USER=2, SECURE_SSL_REDIRECT=False)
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
        expected_error = "Only ports 80 and 443 are permitted."
        url = reverse("monitors:edit_monitor", kwargs={"pk": self.monitor.pk})
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].errors["url"], [expected_error])
        self.monitor.refresh_from_db()
        self.assertEqual(self.monitor.url, "http://example.com")

    def test_edit_monitor_at_max_limit_works(self):
        baker.make(
            Monitor,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP
        )
        data = {
            "name": "Changed Name",
            "url": self.monitor.url,
            "is_enabled": self.monitor.is_enabled,
            "tags": list(self.monitor.tags.values_list("pk", flat=True))
        }
        url = reverse("monitors:edit_monitor", kwargs={"pk": self.monitor.pk})
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("monitors:detail_monitor", kwargs={"pk": self.monitor.pk}))
        self.monitor.refresh_from_db()
        self.assertEqual(self.monitor.name, "Changed Name")
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)


@override_settings(MAX_MONITORS_PER_USER=2, SECURE_SSL_REDIRECT=False)
class MonitorSimultaneousCreationTests(TransactionTestCase):
    def setUp(self) -> None:
        self.user = baker.make(
            User
        )
        baker.make(
            Monitor,
            owner=self.user,
            name="Test Monitor 1",
            url="https://test1.example.com",
            status=Monitor.Status.UP
        )

    def test_simultaneous_monitor_creation_adheres_to_max_limit(self):
        barrier = Barrier(2)
        responses = []
        errors = []

        def create_monitor(name: str):
            try:
                close_old_connections()
                client = Client()
                client.force_login(self.user)
                data = {
                    "name": name,
                    "url": "https://test3.example.com",
                    "is_enabled": True,
                }
                barrier.wait(timeout=10)
                url = reverse("monitors:create_monitor")
                response = client.post(url, data)
                responses.append(response)
            except Exception as e:
                errors.append(e)
            finally:
                connections.close_all()

        thread1 = Thread(
            target=create_monitor,
            args=("Test Monitor 2",)
        )
        thread2 = Thread(
            target=create_monitor,
            args=("Test Monitor 3",)
        )

        thread1.start()
        thread2.start()

        thread1.join(timeout=15)
        thread2.join(timeout=15)
        response_200 = [r for r in responses if r.status_code == 200]
        expected_error = "You have reached the maximum number of monitors allowed per account (2)."
        self.assertFalse(thread1.is_alive())
        self.assertFalse(thread2.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(len(responses), 2)
        self.assertCountEqual([r.status_code for r in responses], [200, 302])
        self.assertEqual(Monitor.objects.filter(owner=self.user.pk).count(), 2)
        self.assertContains(response_200[0], expected_error)
