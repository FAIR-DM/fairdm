from django.urls import reverse

from fairdm.registry import registry

from .models import Loan


def loans_by_type():
    """One row for each registered sample type: its name, its loans and its listing."""
    rows = []
    for model in registry.samples:
        config = registry.get_for_model(model)
        rows.append(
            {
                "name": config.get_verbose_name_plural(),
                "loans": Loan.objects.filter(sample__in=model.objects.all()).count(),
                "url": reverse(f"{config.get_slug()}-list"),
            }
        )
    return rows
