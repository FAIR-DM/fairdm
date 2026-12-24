"""The sediment core portal's configuration."""

from fairdm.conf.celery import app as celery_app

# Imported at start-up, so the worker finds the Celery app in `config`.
__all__ = ("celery_app",)
