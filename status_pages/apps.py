from django.apps import AppConfig


class StatusPagesConfig(AppConfig):
    name = 'status_pages'

    def ready(self) -> None:
        from status_pages import signals
