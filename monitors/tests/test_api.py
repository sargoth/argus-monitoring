from django.contrib.auth import get_user_model
from django.urls import reverse
from model_bakery import baker
from rest_framework.test import APITestCase

import monitors
from monitors.models import Monitor

User = get_user_model()


class MonitorAPITests(APITestCase):
    def setUp(self) -> None:
        self.user1 = baker.make(
            User,
            display_name="User1",
            timezone="Europe/Sofia",
            email="user1@example.com"
        )
        self.user2 = baker.make(
            User,
            display_name="User2",
            timezone="UTC",
            email="user2@example.com"
        )
        self.monitor1 = baker.make(
            Monitor,
            owner=self.user1,
            name="User 1 Monitor",
            url="http://user1.com",
            status=Monitor.Status.UP,
            is_enabled=True
        )
        self.monitor2 = baker.make(
            Monitor,
            owner=self.user2,
            name="User 2 Monitor",
            url="http://user2.com",
            status=Monitor.Status.UP,
            is_enabled=True
        )

    def test_unauthorized_user_cannot_access_api(self):
        url = reverse("monitors_api:list_monitors")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_monitor_list_contains_only_users_own_monitors(self):
        for user, monitor in [
            (self.user1, self.monitor1),
            (self.user2, self.monitor2)
        ]:
            self.client.force_login(user)
            url = reverse("monitors_api:list_monitors")
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data["results"]), 1)
            self.assertEqual(response.data["results"][0]["id"], monitor.pk)

    def test_user_cannot_access_other_users_monitor(self):
        self.client.force_login(self.user1)
        url = reverse("monitors_api:detail_monitor", kwargs={"pk": self.monitor2.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
