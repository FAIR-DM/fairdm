"""The data a record's page gives the Metadata viewer and the links in its head."""

from fairdm.contrib.formats.addresses import format_address
from fairdm.contrib.formats.registry import formats
from fairdm.core.citation import file_stem


def viewer_tabs(record, request) -> list[dict]:
    """Describe each format a record has, in family order.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        request: The request the page answers, to write absolute addresses.

    Returns:
        One dict per format the record has an address for: ``key``, ``name``,
        ``summary``, ``family``, ``media_type``, ``profile``, ``spec_url``, ``language``
        (how the viewer highlights the text), ``url`` (relative), ``absolute_url``,
        ``download_url`` and ``filename``. A record with no API address gives none.
    """
    tabs = []
    stem = file_stem(record.name, str(record.uuid))
    for metadata_format in formats.for_record(record):
        url = format_address(record, metadata_format)
        if not url:
            continue
        if metadata_format.family in ("json", "xml"):
            language = metadata_format.family
        elif metadata_format.media_type.startswith("text/"):
            language = "prose"
        else:
            language = "plain"
        tabs.append(
            {
                "key": metadata_format.key,
                "name": metadata_format.name,
                "summary": metadata_format.summary,
                "family": metadata_format.family,
                "media_type": metadata_format.media_type,
                "profile": metadata_format.profile,
                "spec_url": metadata_format.spec_url,
                "language": language,
                "url": url,
                "absolute_url": request.build_absolute_uri(url),
                "download_url": format_address(record, metadata_format, download=True),
                "filename": f"{stem}.{metadata_format.extension}",
            }
        )
    return tabs
