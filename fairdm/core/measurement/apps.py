"""App configuration for the measurement app."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FairDMMeasurementConfig(AppConfig):
    """Configuration for the ``fairdm.core.measurement`` app."""

    name = "fairdm.core.measurement"
    label = "measurement"
    verbose_name = _("Measurement")
    verbose_name_plural = _("Measurements")

    def ready(self):
        """Connect the guards on saving a bare ``Measurement`` and deleting a published one."""
        from django.db.models.signals import pre_delete, pre_save

        from ..dataset.receivers import (
            prevent_published_record_deletion,
            refuse_base_record,
        )
        from .models import Measurement

        pre_save.connect(
            refuse_base_record,
            sender=Measurement,
            dispatch_uid="fairdm.refuse_base_measurement",
        )
        pre_delete.connect(
            prevent_published_record_deletion,
            sender=Measurement,
            dispatch_uid="fairdm.prevent_published_measurement_deletion",
        )
