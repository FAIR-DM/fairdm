"""What the sediment core archive's addon asks FairDM, in the publication guide."""


def served_metadata(dataset, request):
    """Read the DataCite JSON the portal serves for the dataset."""
    from fairdm.contrib.formats.registry import formats

    return formats.get("datacite").writer(dataset, request)


def gaps_before_submitting(dataset, request):
    """Name what the archive would refuse the dataset for."""
    from fairdm.contrib.formats.publication import what_is_missing

    return [m.name for m in what_is_missing(dataset, "core-archive", request)]


def record_doi(dataset, doi):
    """Keep the DOI the archive returned on the dataset's identifiers page."""
    from fairdm.contrib.import_export.utils import recorded_doi
    from fairdm.core.dataset.models import DatasetIdentifier
    from fairdm.core.vocabularies import DOI

    DatasetIdentifier.objects.update_or_create(
        related=dataset, type_id=DOI, defaults={"value": doi}
    )
    return recorded_doi(dataset)
