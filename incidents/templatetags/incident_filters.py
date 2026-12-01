from datetime import timedelta
from django import template

register = template.Library()


@register.filter
def format_duration(value: timedelta) -> str:
    total_seconds = value.total_seconds()

    if total_seconds < 0:
        return "Invalid duration"

    if total_seconds < 1:
        return "Less than a second"

    total_seconds = int(value.total_seconds())

    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)

    items = [
        (days, "day"),
        (hours, "hour"),
        (minutes, "minute"),
        (seconds, "second")
    ]

    output = []

    for amount, unit in items:
        if amount > 0:
            suffix = "" if amount == 1 else "s"
            output.append(f"{amount} {unit}{suffix}")

    return ", ".join(output)
