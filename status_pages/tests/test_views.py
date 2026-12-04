from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from status_pages.models import StatusPage


class PublicStatusPageTests(TestCase):
    def setUp(self) -> None:
        self.status_page = baker.make(
            StatusPage,
            name="Test Page",
            slug="test_page",
            is_published=True
        )

    def test_published_status_page_is_publicly_accessible(self):
        public_url = reverse("status_pages:public_status_page", kwargs={"slug": self.status_page.slug})
        response = self.client.get(public_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.status_page.name)

    def test_unpublished_status_page_not_publicly_accessible(self):
        self.status_page.is_published = False
        self.status_page.save()
        public_url = reverse("status_pages:public_status_page", kwargs={"slug": self.status_page.slug})
        response = self.client.get(public_url)
        self.assertEqual(response.status_code, 404)
