from smtplib import SMTPException
from unittest.mock import patch
import time
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.core import mail
from model_bakery import baker

from accounts.tokens import create_activation_token

User = get_user_model()


class UserRegistrationTests(TestCase):
    def test_registration_creates_inactive_user_with_pending_verification_status(self):
        data = {
            "username": "test_user_123",
            "email": "test@test.com",
            "timezone": "UTC",
            "password1": "testpassword123",
            "password2": "testpassword123"
        }
        url = reverse("accounts:register")
        response = self.client.post(url, data)
        user = User.objects.get(username="test_user_123")
        self.assertFalse(user.is_active)
        self.assertTrue(user.email_verification_pending)
        self.assertRedirects(response, reverse("accounts:registration_completed"))

    def test_registering_sends_activation_email(self):
        data = {
            "username": "test_user_123",
            "email": "test@test.com",
            "timezone": "UTC",
            "password1": "testpassword123",
            "password2": "testpassword123"
        }
        url = reverse("accounts:register")
        self.client.post(url, data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["test@test.com"])
        self.assertEqual(mail.outbox[0].subject, "Activate your Argus Monitoring account")
        self.assertIn("/accounts/activate/", mail.outbox[0].body)

    def test_registration_keeps_pending_user_status_if_smtp_fail_occurs(self):
        data = {
            "username": "test_user_123",
            "email": "test@test.com",
            "timezone": "UTC",
            "password1": "testpassword123",
            "password2": "testpassword123"
        }
        url = reverse("accounts:register")
        with patch("accounts.views.send_activation_email") as mock_smtp:
            mock_smtp.side_effect = SMTPException
            response = self.client.post(url, data)
        user = User.objects.get(username="test_user_123")
        self.assertFalse(user.is_active)
        self.assertTrue(user.email_verification_pending)
        self.assertEqual(response.status_code, 503)
        self.assertTemplateUsed(response, "accounts/activation_email_failed.html")
        self.assertEqual(len(mail.outbox), 0)


class UserActivationTests(TestCase):
    def test_valid_token_activates_pending_user(self):
        self.user = baker.make(
            User,
            is_active=False,
            email_verification_pending=True
        )
        activation_token = create_activation_token(self.user)
        activation_url = reverse("accounts:activate", kwargs={"token": activation_token})
        response = self.client.get(activation_url)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.email_verification_pending)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/activation_successful.html")

    def test_invalid_token_does_not_activate_pending_user(self):
        self.user = baker.make(
            User,
            is_active=False,
            email_verification_pending=True
        )
        activation_token = create_activation_token(self.user) + "a"
        activation_url = reverse("accounts:activate", kwargs={"token": activation_token})
        response = self.client.get(activation_url)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(self.user.email_verification_pending)
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "accounts/activation_invalid.html")

    def test_valid_token_does_not_reactivate_user_disabled_by_admin(self):
        self.user = baker.make(
            User,
            is_active=False,
            email_verification_pending=False
        )
        activation_token = create_activation_token(self.user)
        activation_url = reverse("accounts:activate", kwargs={"token": activation_token})
        response = self.client.get(activation_url)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertFalse(self.user.email_verification_pending)
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "accounts/activation_invalid.html")

    def test_expired_token_does_not_activate_pending_user(self):
        self.user = baker.make(
            User,
            is_active=False,
            email_verification_pending=True
        )
        past_timestamp = time.time() - 86401
        with patch("django.core.signing.time.time") as mock_time:
            mock_time.return_value = past_timestamp
            activation_token = create_activation_token(self.user)
        activation_url = reverse("accounts:activate", kwargs={"token": activation_token})
        response = self.client.get(activation_url)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(self.user.email_verification_pending)
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "accounts/activation_invalid.html")

    def test_token_invalidates_after_email_change(self):
        self.user = baker.make(
            User,
            email="test@test.com",
            is_active=False,
            email_verification_pending=True
        )
        activation_token = create_activation_token(self.user)
        self.user.email = "testuser@test.com"
        self.user.save()
        activation_url = reverse("accounts:activate", kwargs={"token": activation_token})
        response = self.client.get(activation_url)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertTrue(self.user.email_verification_pending)
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "accounts/activation_invalid.html")


class ResendActivationEmailTests(TestCase):
    def test_resend_activation_email_for_pending_user(self):
        self.user = baker.make(
            User,
            email="test@test.com",
            is_active=False,
            email_verification_pending=True
        )
        response = self.client.post(reverse("accounts:resend_activation_email"), {"email": self.user.email})
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["test@test.com"])
        self.assertIn("/accounts/activate/", mail.outbox[0].body)
        self.assertRedirects(response, reverse("accounts:registration_completed"))

    def test_resend_does_not_send_email_for_active_users(self):
        self.user = baker.make(
            User,
            email="test@test.com",
            is_active=True,
            email_verification_pending=False
        )
        response = self.client.post(reverse("accounts:resend_activation_email"), {"email": self.user.email})
        self.assertEqual(len(mail.outbox), 0)
        self.assertRedirects(response, reverse("accounts:registration_completed"))

    def test_resend_does_not_send_email_for_disabled_users(self):
        self.user = baker.make(
            User,
            email="test@test.com",
            is_active=False,
            email_verification_pending=False
        )
        response = self.client.post(reverse("accounts:resend_activation_email"), {"email": self.user.email})
        self.assertEqual(len(mail.outbox), 0)
        self.assertRedirects(response, reverse("accounts:registration_completed"))

    def test_resend_does_not_send_email_for_nonexistent_users(self):
        response = self.client.post(reverse("accounts:resend_activation_email"), {"email": "test123@gmail.com"})
        self.assertEqual(len(mail.outbox), 0)
        self.assertRedirects(response, reverse("accounts:registration_completed"))
        self.assertFalse(User.objects.filter(email="test123@gmail.com").exists())

    def test_resend_results_in_generic_response_on_smtp_failure(self):
        self.user = baker.make(
            User,
            email="test@test.com",
            is_active=False,
            email_verification_pending=True
        )
        data = {
            "email": "test@test.com"
        }
        url = reverse("accounts:resend_activation_email")
        with patch("accounts.views.send_activation_email") as mock_smtp:
            mock_smtp.side_effect = SMTPException
            response = self.client.post(url, data)
        self.user.refresh_from_db()
        self.assertEqual(len(mail.outbox), 0)
        self.assertFalse(self.user.is_active)
        self.assertTrue(self.user.email_verification_pending)
        self.assertRedirects(response, reverse("accounts:registration_completed"))
