"""The metadata formats the portal ships with."""

from django.utils.translation import gettext_lazy as _

from fairdm.contrib.formats.registry import KINDS, MetadataFormat
from fairdm.contrib.formats.writers import datacite, jsonld
from fairdm.contrib.formats.writers.citation import CitationWriter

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
    spec_url="https://datacite-metadata-schema.readthedocs.io/en/4.7/",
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
    spec_url="https://datacite-metadata-schema.readthedocs.io/en/4.7/",
)

JSON = MetadataFormat(
    key="json",
    name="JSON",
    media_type="application/json",
    extension="json",
    summary=_("The record as the portal's API gives it."),
    family="json",
    kinds=KINDS,
    spec_url="https://www.rfc-editor.org/rfc/rfc8259",
)

JSONLD = MetadataFormat(
    key="jsonld",
    name="JSON-LD",
    media_type="application/ld+json",
    extension="jsonld",
    summary=_(
        "The record as schema.org describes it, the form search engines and "
        "harvesters read from the page."
    ),
    family="json",
    kinds=KINDS,
    profile="https://schema.org/",
    writer=jsonld.write,
    spec_url="https://www.w3.org/TR/json-ld11/",
)

TEXT = MetadataFormat(
    key="text",
    name=_("Citation"),
    media_type="text/x-bibliography",
    extension="txt",
    summary=_("The record as a reference to put in a reading list or a paper."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("text"),
)

BIBTEX = MetadataFormat(
    key="bibtex",
    name="BibTeX",
    media_type="application/x-bibtex",
    extension="bib",
    summary=_("The record as a BibTeX entry, for LaTeX and reference managers."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("bibtex"),
    spec_url="https://www.bibtex.org/Format/",
)

RIS = MetadataFormat(
    key="ris",
    name="RIS",
    media_type="application/x-research-info-systems",
    extension="ris",
    summary=_("The record as an RIS reference, for reference managers."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("ris"),
    spec_url="https://en.wikipedia.org/wiki/RIS_(file_format)",
)

SHIPPED = (JSON, JSONLD, DATACITE, DATACITE_XML, TEXT, BIBTEX, RIS)
