from datetime import timedelta

from celery import shared_task
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from monitors.models import Monitor
from monitors.services import execute_monitor_check

MONITOR_CHECK_INTERVAL = timedelta(minutes=5)
MONITOR_CHECK_LEASE_DURATION = timedelta(minutes=2)


@shared_task(ignore_result=True)
def run_monitor_check(monitor_id: int) -> None:
    with transaction.atomic():
        try:
            monitor = Monitor.objects.select_for_update().get(pk=monitor_id)
        except Monitor.DoesNotExist:
            return None

        if not monitor.is_enabled:
            return None

        current_timestamp = timezone.now()

        if (
            monitor.check_lease_expires_at is not None
            and monitor.check_lease_expires_at > current_timestamp
        ):
            return None

        lease_expiration_timestamp = current_timestamp + MONITOR_CHECK_LEASE_DURATION
        monitor.check_lease_expires_at = lease_expiration_timestamp
        monitor.save(update_fields=["check_lease_expires_at"])

    try:
        execute_monitor_check(monitor)
    finally:
        Monitor.objects.filter(
            pk=monitor.pk,
            check_lease_expires_at=lease_expiration_timestamp
        ).update(check_lease_expires_at=None)


@shared_task(ignore_result=True)
def dispatch_due_monitor_checks() -> None:
    current_timestamp = timezone.now()
    next_scheduled_timestamp = current_timestamp + MONITOR_CHECK_INTERVAL

    with transaction.atomic():
        due_monitors = list(Monitor.objects.filter(
            is_enabled=True
        ).filter(
            Q(next_check_at__isnull=True) | Q(next_check_at__lte=current_timestamp),
            Q(check_lease_expires_at__isnull=True) | Q(check_lease_expires_at__lte=current_timestamp)
        ).select_for_update(skip_locked=True).order_by("pk"))

        if not due_monitors:
            return None

        for m in due_monitors:
            m.next_check_at = next_scheduled_timestamp

        Monitor.objects.bulk_update(
            due_monitors,
            ["next_check_at"]
        )

        for m in due_monitors:
            transaction.on_commit(
                lambda monitor_id=m.pk: run_monitor_check.delay(monitor_id),
                robust=True
            )