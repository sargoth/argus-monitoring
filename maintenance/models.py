from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import models
from django.db.models import Q, F
from django.utils import timezone


class MaintenanceWindow(models.Model):
    owner = models.ForeignKey(
        to="accounts.User",
        on_delete=models.CASCADE,
        related_name="maintenance_windows"
    )
    name = models.CharField(max_length=150)
    description = models.TextField(
        max_length=500,
        validators=[MaxLengthValidator(500)],
        blank=True
    )
    monitors = models.ManyToManyField(
        to="monitors.Monitor",
        related_name="maintenance_windows"
    )
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-starts_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(starts_at__lt=F("ends_at")),
                name="ensure_end_time_after_start_time"
            )
        ]

    def __str__(self) -> str:
        return self.name

    @property
    def status(self) -> str:
        current_time = timezone.now()
        if current_time < self.starts_at:
            return "upcoming"
        elif current_time >= self.ends_at:
            return "completed"
        return "ongoing"

    def clean(self):
        if self.starts_at and self.ends_at:
            if self.starts_at >= self.ends_at:
                raise ValidationError({"ends_at": "End time must be later than start time."})
