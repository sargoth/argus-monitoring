from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse

from accounts.tokens import create_activation_token


def send_activation_email(request, user):
    token = create_activation_token(user)
    activation_url = request.build_absolute_uri(reverse("accounts:activate", kwargs={"token": token}))
    rendered_content = render_to_string(
        template_name="accounts/account_activation_email.txt",
        context={"activation_url": activation_url}
    )
    rendered_html_content = render_to_string(
        template_name="accounts/account_activation_email.html",
        context={"activation_url": activation_url}
    )
    rendered_subject = render_to_string(template_name="accounts/account_activation_subject.txt").strip()
    send_mail(
        subject=rendered_subject,
        message=rendered_content,
        html_message=rendered_html_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
