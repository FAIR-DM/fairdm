import json

from django.apps import AppConfig

from fairdm.contrib.formats.publication import (
    DATACITE_SCHEMA,
    PublisherSchema,
    Requirement,
    publisher_schemas,
)
from fairdm.contrib.formats.registry import MetadataFormat, formats

CORE_ARCHIVE = PublisherSchema(
    key="core-archive",
    name="Sediment core archive",
    format_key="datacite",
    requirements=(
        *DATACITE_SCHEMA.requirements,
        Requirement(
            "geoLocations",
            "Where the cores were taken",
            lambda data: bool(data.get("geoLocations")),
        ),
    ),
)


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
        publisher_schemas.register(CORE_ARCHIVE)
