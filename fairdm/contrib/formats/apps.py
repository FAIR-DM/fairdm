"""App configuration for the metadata formats."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FormatsConfig(AppConfig):
    """Holds the list of metadata formats a portal offers."""

    name = "fairdm.contrib.formats"
    label = "formats"
    verbose_name = _("Metadata formats")

    def ready(self):
        """Register the formats the portal ships with."""
        from .registry import formats
        from .shipped import SHIPPED

        for shipped in SHIPPED:
            formats.register(shipped)
