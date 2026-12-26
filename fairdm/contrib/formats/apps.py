"""App configuration for the metadata formats."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FormatsConfig(AppConfig):
    """Holds the list of metadata formats a portal offers."""

    name = "fairdm.contrib.formats"
    label = "formats"
    verbose_name = _("Metadata formats")

    def ready(self):
        """Register the formats and the publisher schema the portal ships with."""
        from .publication import DATACITE_SCHEMA, publisher_schemas
        from .registry import formats
        from .shipped import SHIPPED

        for shipped in SHIPPED:
            formats.register(shipped)
        publisher_schemas.register(DATACITE_SCHEMA)
