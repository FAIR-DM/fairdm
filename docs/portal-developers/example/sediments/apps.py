import json

from django.apps import AppConfig

from fairdm.contrib.formats.registry import MetadataFormat, formats
from sediments.publication import register_schema


def write_dataset_summary(record, request):
    """Write a dataset as a short JSON summary."""
    return json.dumps({"name": record.name, "uuid": str(record.uuid)})


class SedimentsConfig(AppConfig):
    name = "sediments"
    verbose_name = "Sediments"

    def ready(self):
        formats.register(
            MetadataFormat(
                key="dataset-summary",
                name="Dataset summary",
                media_type="application/x-dataset-summary+json",
                extension="json",
                summary="The dataset's name and identifier, for a quick look.",
                family="json",
                kinds=("dataset",),
                writer=write_dataset_summary,
            )
        )
        register_schema()
