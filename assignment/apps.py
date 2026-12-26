from django.apps import AppConfig


class AssignmentConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "assignment"

    def ready(self):
        # Importing the module connects the receivers (see signals.py).
        from . import signals  # noqa: F401
