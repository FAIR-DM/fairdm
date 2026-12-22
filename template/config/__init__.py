"""The portal's configuration: settings, URLs, the WSGI application and Celery."""

from fairdm.conf.celery import app as celery_app

# The worker and beat start Celery with `--app config`, which finds this name.
__all__ = ("celery_app",)
