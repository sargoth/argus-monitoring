from django.core import signing
from django.core.signing import BadSignature, SignatureExpired


def create_activation_token(user):
    return signing.dumps({"user_pk": user.pk, "user_email": user.email}, salt="account_activation")


def validate_activation_token(token):
    try:
        return signing.loads(token, salt="account_activation", max_age=86400)
    except BadSignature:
        return None
