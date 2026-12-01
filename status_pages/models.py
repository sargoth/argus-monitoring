from django.core.validators import MaxLengthValidator
from django.db import models

from status_pages.validators import validate_logo_size


class StatusPage(models.Model):
    owner = models.ForeignKey(
        to="accounts.User",
        on_delete=models.CASCADE,
        related_name="status_pages"
    )
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=150, unique=True)
    description = models.TextField(
        max_length=500,
        validators=[MaxLengthValidator(500)],
        blank=True
    )
    monitors = models.ManyToManyField(
        to="monitors.Monitor",
        related_name="status_pages",
        blank=True
    )
    logo = models.ImageField(
        upload_to="status_pages/logos",
        validators=[validate_logo_size],
        blank=True
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]


    def __str__(self) -> str:
        return self.name
