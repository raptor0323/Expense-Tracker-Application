from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'expenses'
    def ready(self):
        # Import signals to ensure they are registered when the app is ready
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass
