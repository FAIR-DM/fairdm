"""App configuration for the dataset app."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FairDMDatasetConfig(AppConfig):
    """Configuration for the ``fairdm.core.dataset`` app."""

    name = "fairdm.core.dataset"
    label = "dataset"
    verbose_name = _("Dataset")

    def ready(self):
        """Connect the guard on deleting a published dataset."""
        from django.db.models.signals import pre_delete

        from .models import Dataset
        from .receivers import prevent_published_dataset_deletion

        pre_delete.connect(
            prevent_published_dataset_deletion,
            sender=Dataset,
            dispatch_uid="fairdm.prevent_published_dataset_deletion",
        )
