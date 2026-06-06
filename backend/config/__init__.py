try:
    from .celery import app as celery_app
except ImportError:
    celery_app = None  # optional for local dev without Celery installed

__all__ = ('celery_app',)
