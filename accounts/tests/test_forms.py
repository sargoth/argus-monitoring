from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.forms import UserRegistrationForm, UserProfileUpdateForm

User = get_user_model()


class UserFormTests(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            username="test_user",
            email="test_user@test.com",
            password="testpassword123"
        )

    def test_registration_normalizes_email(self):
        form_data = {
            "username": "new_user",
            "email": "New_User@Example.com",
            "timezone": "UTC",
            "password1": "RandomPassword123",
            "password2": "RandomPassword123"
        }
        form = UserRegistrationForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["email"], "new_user@example.com")

    def test_registration_rejects_duplicate_email(self):
        form_data = {
            "username": "new_user_2",
            "email": "Test_User@test.com",
            "timezone": "UTC",
            "password1": "RandomPassword123",
            "password2": "RandomPassword123"
        }
        form = UserRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid(), form.errors)
        self.assertIn("email", form.errors)

    def test_profile_update_accepts_existing_email(self):
        form_data = {
            "email": "test_user@test.com",
            "display_name": "Test",
            "timezone": "Europe/Sofia"
        }
        form = UserProfileUpdateForm(data=form_data, instance=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.user.refresh_from_db()
        self.assertEqual(self.user.display_name, "Test")

    def test_profile_update_cannot_change_username(self):
        form_data = {
            "username": "admin",
            "email": "test_user@test.com",
            "display_name": "Test",
            "timezone": "Europe/Sofia"
        }
        form = UserProfileUpdateForm(data=form_data, instance=self.user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "test_user")
