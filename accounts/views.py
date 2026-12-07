import logging
from smtplib import SMTPException

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetConfirmView, \
    PasswordResetDoneView, PasswordResetCompleteView
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView
from django.views.generic.base import TemplateView
from django.views.generic.detail import DetailView
from django.views.generic.edit import UpdateView, FormView

from accounts.forms import UserRegistrationForm, UserProfileUpdateForm, UserPasswordResetForm, UserSetPasswordForm, \
    ResendActivationEmailForm
from accounts.services import send_activation_email
from accounts.tokens import validate_activation_token

UserModel = get_user_model()
logger = logging.getLogger(__name__)


class UserRegistrationView(CreateView):
    form_class = UserRegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:registration_completed")

    def form_valid(self, form):
        form.instance.is_active = False
        form.instance.email_verification_pending = True
        response = super().form_valid(form)
        try:
            send_activation_email(self.request, self.object)
        except (OSError, SMTPException):
            logger.exception("Failed to send activation email during registration.")
            return render(self.request, template_name="accounts/activation_email_failed.html", status=503)
        return response


class UserRegistrationCompletedView(TemplateView):
    template_name = "accounts/registration_completed.html"


class UserActivationView(View):
    def get(self, request, token):
        token_payload = validate_activation_token(token)

        if token_payload is None:
            return render(request, template_name="accounts/activation_invalid.html", status=400)
        try:
            user = UserModel.objects.get(pk=token_payload["user_pk"], email=token_payload["user_email"])
        except UserModel.DoesNotExist:
            return render(request, template_name="accounts/activation_invalid.html", status=400)

        if user.is_active:
            return render(request, template_name="accounts/activation_successful.html", status=200)
        if not user.email_verification_pending:
            return render(request, template_name="accounts/activation_invalid.html", status=400)

        user.is_active = True
        user.email_verification_pending = False
        user.save(update_fields=["is_active", "email_verification_pending"])

        return render(request, template_name="accounts/activation_successful.html", status=200)


class ResendActivationEmailView(FormView):
    form_class = ResendActivationEmailForm
    template_name = "accounts/resend_activation_email.html"
    success_url = reverse_lazy("accounts:registration_completed")

    def form_valid(self, form):
        cleaned_data = form.cleaned_data
        user = UserModel.objects.filter(
            email__iexact=cleaned_data["email"],
            is_active=False,
            email_verification_pending=True
        ).first()

        if user is None:
            return super().form_valid(form)

        try:
            send_activation_email(self.request, user)
        except (OSError, SMTPException):
            logger.exception("Failed to send activation email.")

        return super().form_valid(form)


class UserLoginView(LoginView):
    template_name = "accounts/login.html"


class UserLogoutView(LogoutView):
    pass


class UserProfileView(LoginRequiredMixin, DetailView):
    model = UserModel
    template_name = "accounts/profile.html"

    def get_object(self, queryset=None):
        return self.request.user


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = UserProfileUpdateForm
    template_name = "accounts/profile_edit.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user


class UserPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset_form.html"
    form_class = UserPasswordResetForm
    email_template_name = "accounts/password_reset_email.txt"
    html_email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    form_class = UserSetPasswordForm
    success_url = reverse_lazy("accounts:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"
