from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTests(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            username="test_user",
            email="test_user@test.com",
            password="testpassword123"
        )

    def test_user_creation_with_default_timezone(self):
        self.assertEqual(self.user.timezone, "UTC")

    def test_password_is_hashed(self):
        self.assertNotEqual(self.user.password, "testpassword123")
        self.assertTrue(self.user.check_password("testpassword123"))
