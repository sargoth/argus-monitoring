from datetime import timedelta

from django.db import models
from django.db.models import Q
from django.utils import timezone


class Incident(models.Model):
    monitor = models.ForeignKey(
        to="monitors.Monitor",
        on_delete=models.CASCADE,
        related_name="incidents"
    )
    started_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["monitor"],
                condition=Q(resolved_at__isnull=True),
                name="one_unresolved_incident_per_monitor"
            )
        ]

    @property
    def duration(self) -> timedelta:
        if self.resolved_at is not None:
            return self.resolved_at - self.started_at
        return timezone.now() - self.started_at

    def __str__(self) -> str:
        if self.resolved_at is not None:
            return (f"Monitor {self.monitor} was down from {self.started_at} to {self.resolved_at}."
                f" Total incident duration {self.resolved_at - self.started_at}.")
        return f"Monitor {self.monitor} has been down since {self.started_at}."
