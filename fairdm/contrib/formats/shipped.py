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
    summary=_("The metadata a DOI is registered with, as JSON."),
    family="json",
    kinds=KINDS,
    writer=datacite.write_json,
    spec_url="https://schema.datacite.org/meta/kernel-4/",
)

DATACITE_XML = MetadataFormat(
    key="datacite-xml",
    name="DataCite XML",
    media_type="application/vnd.datacite.datacite+xml",
    extension="xml",
    summary=_("The same metadata as XML, the form repositories harvest."),
    family="xml",
    kinds=WORKS,
    writer=datacite.write_xml,
    spec_url="https://schema.datacite.org/meta/kernel-4/",
)

JSON = MetadataFormat(
    key="json",
    name="JSON",
    media_type="application/json",
    extension="json",
    summary=_("Everything the portal holds on the record, as its API serves it."),
    family="json",
    kinds=KINDS,
)

JSONLD = MetadataFormat(
    key="jsonld",
    name="JSON-LD",
    media_type="application/ld+json",
    extension="jsonld",
    summary=_("schema.org, the form search engines and Google Dataset Search read."),
    family="json",
    kinds=KINDS,
    profile="https://schema.org/",
    writer=jsonld.write,
    spec_url="https://schema.org/",
)

TEXT = MetadataFormat(
    key="text",
    name=_("Citation"),
    media_type="text/x-bibliography",
    extension="txt",
    summary=_("The citation as a reader writes it, to paste into a reference list."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("text"),
)

BIBTEX = MetadataFormat(
    key="bibtex",
    name="BibTeX",
    media_type="application/x-bibtex",
    extension="bib",
    summary=_("The citation, for LaTeX and most reference managers."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("bibtex"),
)

RIS = MetadataFormat(
    key="ris",
    name="RIS",
    media_type="application/x-research-info-systems",
    extension="ris",
    summary=_("The citation, for EndNote, Zotero and Mendeley."),
    family="citation",
    kinds=WORKS,
    writer=CitationWriter("ris"),
)

SHIPPED = (JSON, JSONLD, DATACITE, DATACITE_XML, TEXT, BIBTEX, RIS)
