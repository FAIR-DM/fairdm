"""The metadata formats the portal ships with."""

from django.utils.translation import gettext_lazy as _

from fairdm.contrib.formats.registry import KINDS, MetadataFormat
from fairdm.contrib.formats.writers import datacite

WORKS = ("project", "dataset", "sample", "measurement")

DATACITE = MetadataFormat(
    key="datacite",
    name="DataCite JSON",
    media_type="application/vnd.datacite.datacite+json",
    extension="json",
    summary=_(
        "The record as DataCite describes a resource, the form repositories and "
        "harvesters register DOIs from."
    ),
    family="json",
    kinds=KINDS,
    writer=datacite.write_json,
)

DATACITE_XML = MetadataFormat(
    key="datacite-xml",
    name="DataCite XML",
    media_type="application/vnd.datacite.datacite+xml",
    extension="xml",
    summary=_("The record as DataCite XML, the form a DOI is registered with."),
    family="xml",
    kinds=WORKS,
    writer=datacite.write_xml,
)

SHIPPED = (DATACITE, DATACITE_XML)
