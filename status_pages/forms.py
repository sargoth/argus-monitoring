from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile

from monitors.models import Monitor
from status_pages.models import StatusPage
from status_pages.services import re_encode_logo
from status_pages.validators import validate_logo_size


class StatusPageForm(forms.ModelForm):
    class Meta:
        model = StatusPage
        fields = ["name", "slug", "description", "monitors", "logo", "is_published"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["monitors"].queryset = Monitor.objects.filter(owner=user)

        self.fields["slug"].help_text = "Used in the public URL of the status page."
        self.fields["monitors"].help_text = "Select the monitors to be shown publicly."
        self.fields["logo"].help_text = "A WEBP, PNG, or JPEG file with a maximum size of 2MB and 1024 x 1024 pixels."
        self.fields["is_published"].help_text = "Makes the status page publicly available."

    def clean_logo(self):
        logo = self.cleaned_data["logo"]

        if not isinstance(logo, UploadedFile):
            return logo

        validate_logo_size(logo)

        if logo.image.format not in ["WEBP", "PNG", "JPEG"]:
            raise ValidationError("Invalid file format. Only WEBP, PNG, and JPEG images are allowed.")
        if logo.image.width > 1024 or logo.image.height > 1024:
            raise ValidationError("Image cannot exceed 1024 x 1024 pixels.")

        logo = re_encode_logo(logo)

        return logo