from fairdm.contrib.formats.publication import (
    DATACITE_SCHEMA,
    PublisherSchema,
    Requirement,
    publisher_schemas,
    what_is_missing,
)
from fairdm.contrib.formats.registry import formats
from fairdm.contrib.import_export.utils import recorded_doi
from fairdm.core.dataset.models import DatasetIdentifier
from fairdm.core.vocabularies import DOI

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


def served_metadata(dataset, request):
    """Read the DataCite JSON the portal serves for the dataset."""
    return formats.get("datacite").writer(dataset, request)


def register_schema():
    """Make the archive's requirements known to every addon."""
    publisher_schemas.register(CORE_ARCHIVE)


def gaps_before_submitting(dataset, request):
    """Name what the archive would refuse the dataset for."""
    return [m.name for m in what_is_missing(dataset, "core-archive", request)]


def record_doi(dataset, doi):
    """Keep the DOI the archive returned on the dataset's identifiers page."""
    DatasetIdentifier.objects.update_or_create(
        related=dataset, type_id=DOI, defaults={"value": doi}
    )
    return recorded_doi(dataset)
