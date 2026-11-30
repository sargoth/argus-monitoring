from incidents.models import Incident
from monitors.models import MonitorCheck


def process_incident(monitor_check: MonitorCheck) -> None:
    if monitor_check.is_successful:
        Incident.objects.filter(
            monitor=monitor_check.monitor,
            resolved_at__isnull=True
        ).update(resolved_at=monitor_check.checked_at)
    else:
        Incident.objects.get_or_create(
            monitor=monitor_check.monitor,
            resolved_at=None,
            defaults={"started_at": monitor_check.checked_at}
        )
