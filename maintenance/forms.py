from django import forms

from maintenance.models import MaintenanceWindow
from monitors.models import Monitor


class MaintenanceWindowForm(forms.ModelForm):
    class Meta:
        model = MaintenanceWindow
        fields = ["name", "description", "monitors", "starts_at", "ends_at"]
        widgets = {
            "starts_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "ends_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            )
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["monitors"].queryset = Monitor.objects.filter(owner=user)

        self.fields["name"].help_text = "Name of the maintenance window"
        self.fields["description"].help_text = "Optional description"
        self.fields["monitors"].help_text = "Select the monitors to be associated with the maintenance window."
        self.fields["starts_at"].help_text = "Default time is in UTC."
        self.fields["ends_at"].help_text = "Default time is in UTC."
