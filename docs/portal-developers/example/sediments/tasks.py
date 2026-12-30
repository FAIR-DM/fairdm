from celery import shared_task

from .models import SedimentSample


@shared_task
def count_undated_samples():
    """Count the sediment samples with no collection date."""
    return SedimentSample.all_objects.filter(collected_on__isnull=True).count()
