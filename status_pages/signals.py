from django.db.models.signals import pre_save, post_delete, post_save
from django.dispatch import receiver
from django.db import transaction

from .models import StatusPage


@receiver(pre_save, sender=StatusPage)
def cleanup_old_logo(sender, instance, **kwargs):
    instance._old_logo = None

    if not instance.pk:
        return

    if kwargs["raw"]:
        return

    if kwargs["update_fields"] is not None and "logo" not in kwargs["update_fields"]:
        return

    try:
        status_page = StatusPage.objects.using(kwargs["using"]).get(pk=instance.pk)
    except StatusPage.DoesNotExist:
        return

    if not status_page.logo:
        return

    if status_page.logo.name == instance.logo.name:
        return

    instance._old_logo = status_page.logo


@receiver(post_save, sender=StatusPage)
def delete_old_logo(sender, instance, **kwargs):
    old_logo = getattr(instance, "_old_logo", None)

    if not old_logo:
        return

    transaction.on_commit(
        lambda: old_logo.storage.delete(old_logo.name),
        using=kwargs["using"],
        robust=True
    )


@receiver(post_delete, sender=StatusPage)
def delete_status_page_logo(sender, instance, **kwargs):
    if not instance.logo:
        return

    transaction.on_commit(
        lambda: instance.logo.storage.delete(instance.logo.name),
        using=kwargs["using"],
        robust=True
    )
