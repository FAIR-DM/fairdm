"""App configuration for the sample app."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FairDMSampleConfig(AppConfig):
    """Configuration for the ``fairdm.core.sample`` app."""

    name = "fairdm.core.sample"
    label = "sample"
    verbose_name = _("Sample")

    def ready(self):
        """Connect the guards on saving a bare ``Sample`` and deleting a published one."""
        from django.db.models.signals import pre_delete, pre_save

        from ..dataset.receivers import (
            prevent_published_record_deletion,
            refuse_base_record,
        )
        from .models import Sample

        pre_save.connect(
            refuse_base_record,
            sender=Sample,
            dispatch_uid="fairdm.refuse_base_sample",
        )
        pre_delete.connect(
            prevent_published_record_deletion,
            sender=Sample,
            dispatch_uid="fairdm.prevent_published_sample_deletion",
        )
