"""Where a record is written in a metadata format."""

from urllib.parse import urlencode

from django.urls import NoReverseMatch

from fairdm.contrib.formats.registry import MetadataFormat
from fairdm.contrib.plugins import reverse as plugin_reverse


def format_address(record, metadata_format: MetadataFormat, download=False):
    """Give the address that answers with a record in a format.

    A citation format is answered beside the record's page. Every other format is
    answered by the record's API address, which is asked for the format by its key.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        metadata_format: The format to write the record in.
        download: Whether the answer is to be saved as a file.

    Returns:
        The address, or ``None`` when the record has no address that answers in the
        format: no API route, or no citation address on the portal's plugin.
    """
    if metadata_format.family == "citation":
        try:
            return plugin_reverse(
                record, "overview-citation", format=metadata_format.key
            )
        except NoReverseMatch:
            return None
    api_address = record.get_api_url()
    if api_address is None:
        return None
    query = {"format": metadata_format.key}
    if download:
        query["download"] = 1
    return f"{api_address}?{urlencode(query)}"
