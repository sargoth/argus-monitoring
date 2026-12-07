from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse

from accounts.tokens import create_activation_token


def send_activation_email(request, user):
    token = create_activation_token(user)
    activation_url = request.build_absolute_uri(reverse("accounts:activate", kwargs={"token": token}))
    send_mail(
        subject="Activate your Argus Monitoring account",
        message=f"Hello, welcome to Argus Monitoring! "
                f"Please visit the following URL in order to activate your account:"
                f"\n{activation_url}\nThis link will expire in 24 hours.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
