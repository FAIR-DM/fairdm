"""Signal receivers for datasets and the samples and measurements in them.

The dataset, sample and measurement apps connect them in their ``ready()``.
"""

from ..abstract import base_record_error
from .models import Dataset, PublishedDatasetProtect


def prevent_published_dataset_deletion(sender, instance, **kwargs):
    """Block deleting a published dataset, however the deletion is reached.

    The signal fires for a single delete, a queryset delete and a cascade from a
    project, so the portal's pages and the API share this one rule.

    Args:
        sender: The Dataset model class.
        instance: The dataset being deleted.
        **kwargs: Additional signal arguments.

    Raises:
        PublishedDatasetProtect: The dataset is published.
    """
    if instance.published:
        raise PublishedDatasetProtect(instance)


def prevent_published_record_deletion(sender, instance, **kwargs):
    """Block deleting a sample or measurement of a published dataset, by any route.

    Connected to ``pre_delete`` for ``Sample`` and ``Measurement``. Every type a portal
    registers deletes its base row too, so the one connection covers them all.

    Args:
        sender: The Sample or Measurement model class.
        instance: The record being deleted.
        **kwargs: Additional signal arguments.

    Raises:
        PublishedDatasetProtect: The record's dataset is published.
    """
    dataset = Dataset.all_objects.filter(pk=instance.dataset_id, published=True).first()
    if dataset is not None:
        raise PublishedDatasetProtect(dataset, record=instance)


def refuse_base_record(sender, instance, **kwargs):
    """Refuse to save a bare ``Sample`` or ``Measurement`` row, by any route.

    Connected to ``pre_save`` with the base model as sender. A registered type sends its own
    class on save, so this never fires for one. ``pre_save`` also covers fixture loading, and
    ``bulk_create`` on the record querysets refuses base rows itself. ``clean()`` on both
    models raises the same error, so forms and the admin show it as a validation error.

    Args:
        sender: The base model class being saved.
        instance: The instance being saved.
        **kwargs: Additional signal arguments.

    Raises:
        ValidationError: Always, since a bare base row cannot be saved.
    """
    raise base_record_error(sender)
