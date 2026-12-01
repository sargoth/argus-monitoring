from django.core.exceptions import ValidationError


def validate_logo_size(logo) -> None:
    file_size = logo.size

    if file_size > 2_097_152:
        raise ValidationError("Image exceeds the maximum allowed size of 2MB.")
