"""Which formats a record can be read in, and where each is served.

Adding a format is one ``register(RecordFormat(...))`` call. The API's renderers, the overview
page's Metadata menu, the page's redirect for ``?format=`` and its ``Link`` headers are all read
from this list, so a new format shows up everywhere at once.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlencode

from django.urls import NoReverseMatch, reverse
from django.utils.translation import gettext_lazy as _

#: Record kinds, as the overview names them.
CORE = ("project", "dataset", "sample", "measurement")
PEOPLE = ("person", "organization")
ALL = CORE + PEOPLE


@dataclass(frozen=True)
class RecordFormat:
    """One way to read a record.

    Attributes:
        key: The ``?format=`` value, on the API and on the record's page.
        label: The name a reader knows the format by.
        media_type: Its media type, matched against ``Accept`` and given on ``Link`` headers.
        extension: The file extension of a download.
        summary: One line on who reads it, shown in the menu.
        group: ``metadata`` (served by the API) or ``citation`` (served beside the page).
        kinds: The record kinds it applies to.
        export: Builds the data from the record, or ``None`` when the API's own serializer is
            the format (plain JSON).
        language: How the viewer highlights it: ``json``, ``xml`` or ``text``.
        profile: The URI that names the format when its media type is a generic one.
        spec_url: Where the format is documented.
    """

    key: str
    label: str
    media_type: str
    extension: str
    summary: str
    group: str = "metadata"
    kinds: tuple[str, ...] = ALL
    export: Callable | None = None
    language: str = "json"
    profile: str | None = None
    spec_url: str | None = None
    #: The viewer draws a line between neighbouring tabs of different families.
    family: str = "json"
    extra: dict = field(default_factory=dict)


FORMATS: list[RecordFormat] = []


def register(fmt: RecordFormat) -> RecordFormat:
    """Add a format to the list every surface reads."""
    FORMATS.append(fmt)
    return fmt


def get(key: str) -> RecordFormat | None:
    """Find a format by its key."""
    return next((f for f in FORMATS if f.key == key), None)


def record_kind(obj) -> str:
    """Name the kind of a record: project, dataset, sample, measurement, person or organization."""
    from fairdm.contrib.contributors.models import Organization, Person
    from fairdm.core.models import Dataset, Measurement, Project, Sample

    for model, kind in (
        (Project, "project"),
        (Dataset, "dataset"),
        (Sample, "sample"),
        (Measurement, "measurement"),
        (Person, "person"),
        (Organization, "organization"),
    ):
        if isinstance(obj, model):
            return kind
    return ""


def api_detail_url(obj) -> str | None:
    """Give the address of the record on the API, or ``None`` when the API does not serve it.

    A sample or measurement is served under its own type's address, such as
    ``/api/v1/samples/rock-samples/<uuid>/``.
    """
    from fairdm.api.viewsets import _model_to_slug

    kind = record_kind(obj)
    if kind in ("sample", "measurement"):
        real = obj.get_real_instance() if hasattr(obj, "get_real_instance") else obj
        name = f"api:{kind}s-{_model_to_slug(type(real))}-detail"
    else:
        name = f"api:{kind}-detail"
    try:
        return reverse(name, kwargs={"uuid": obj.uuid})
    except NoReverseMatch:
        return None


def citation_url(obj, key) -> str | None:
    """Give the address of a citation file beside the record's page."""
    try:
        return obj.get_absolute_url().rstrip("/") + f"/cite/{key}/"
    except Exception:  # noqa: BLE001 - prototype: a record with no page has no citation
        return None


def address(obj, fmt: RecordFormat, *, download=False) -> str | None:
    """Give the address that serves the record in this format."""
    if fmt.group == "citation":
        return citation_url(obj, fmt.key)
    base = api_detail_url(obj)
    if base is None:
        return None
    query = {"format": fmt.key}
    if download:
        query["download"] = "1"
    return f"{base}?{urlencode(query)}"


def formats_for(obj) -> list[RecordFormat]:
    """List the formats that apply to a record, in menu order."""
    kind = record_kind(obj)
    return [f for f in FORMATS if kind in f.kinds]


def menu_entries(request, obj) -> list[dict]:
    """Describe each format of a record for the overview's Metadata menu and dialog.

    Returns:
        One dict per format: key, label, summary, group, media type, language, the address it
        is served from (absolute, so it can be copied into a script), its download address and
        the file name a download is saved under.
    """
    entries = []
    for fmt in formats_for(obj):
        url = address(obj, fmt)
        if url is None:
            continue
        download = address(obj, fmt, download=True)
        entries.append(
            {
                "key": fmt.key,
                "label": fmt.label,
                "summary": fmt.summary,
                "group": fmt.group,
                "family": fmt.family,
                "media_type": fmt.media_type,
                "language": fmt.language,
                "url": url,
                "absolute_url": request.build_absolute_uri(url),
                "download_url": download,
                "filename": f"{obj.uuid}.{fmt.extension}",
                "spec_url": fmt.spec_url,
            }
        )
    return entries


def negotiate(request, obj) -> RecordFormat | None:
    """Pick the format a request to the record's page asks for, if any.

    ``?format=<key>`` wins. Otherwise an ``Accept`` header that names one of the formats'
    media types and not HTML picks it, as a DOI resolver does for DataCite and Crossref.
    """
    key = request.GET.get("format")
    kind = record_kind(obj)
    if key:
        fmt = get(key)
        return fmt if fmt and kind in fmt.kinds else None
    accept = request.headers.get("Accept", "")
    if not accept or "text/html" in accept or "*/*" == accept.strip():
        return None
    wanted = [part.split(";")[0].strip() for part in accept.split(",")]
    for media_type in wanted:
        for fmt in formats_for(obj):
            if fmt.media_type.split(";")[0] == media_type:
                return fmt
    return None


def link_header(request, obj) -> str:
    """Write the page's Signposting ``Link`` header: its metadata, by media type.

    See https://signposting.org/FAIR/ (Level 1, ``describedby`` and ``cite-as``).
    """
    from fairdm.templatetags.fairdm import get_permalink  # noqa: PLC0415

    links = []
    try:
        cite_as = get_permalink(obj, request)
    except Exception:  # noqa: BLE001
        cite_as = None
    if cite_as:
        links.append(f'<{cite_as}>; rel="cite-as"')
    for fmt in formats_for(obj):
        url = address(obj, fmt)
        if not url:
            continue
        part = f'<{request.build_absolute_uri(url)}>; rel="describedby"; type="{fmt.media_type.split(";")[0]}"'
        if fmt.profile:
            part += f'; profile="{fmt.profile}"'
        links.append(part)
    return ", ".join(links)


# --------------------------------------------------------------------------- the formats


def register_defaults():
    from . import exporters

    register(
        RecordFormat(
            key="json",
            label="JSON",
            media_type="application/json",
            extension="json",
            summary=_("Everything the portal holds on the record, as its API serves it."),
            spec_url=None,
        )
    )
    register(
        RecordFormat(
            key="jsonld",
            label="JSON-LD",
            media_type="application/ld+json",
            extension="jsonld",
            summary=_("schema.org, the form search engines and Google Dataset Search read."),
            export=exporters.schema_org,
            profile="https://schema.org/",
            spec_url="https://schema.org/",
        )
    )
    register(
        RecordFormat(
            key="datacite",
            label="DataCite JSON",
            media_type="application/vnd.datacite.datacite+json",
            extension="json",
            summary=_("The metadata a DOI is registered with, as JSON."),
            export=exporters.datacite,
            spec_url="https://schema.datacite.org/meta/kernel-4/",
        )
    )
    register(
        RecordFormat(
            key="datacite-xml",
            label="DataCite XML",
            media_type="application/vnd.datacite.datacite+xml",
            extension="xml",
            summary=_("The same metadata as XML, the form repositories harvest."),
            # Not for a person or organization: DataCite describes people and organizations only
            # as the creators, contributors and affiliations inside a record's metadata. There is
            # no DataCite resource for one on its own, so there is no XML document to serve. The
            # JSON entry gives the creator object a record would carry.
            kinds=CORE,
            export=exporters.datacite,
            language="xml",
            family="xml",
            spec_url="https://schema.datacite.org/meta/kernel-4/",
        )
    )
    register(
        RecordFormat(
            key="text",
            label=_("Citation"),
            media_type="text/x-bibliography",
            extension="txt",
            summary=_("The citation as a reader writes it, to paste into a reference list."),
            group="citation",
            family="citation",
            kinds=CORE,
            language="prose",
        )
    )
    register(
        RecordFormat(
            key="bibtex",
            label="BibTeX",
            media_type="application/x-bibtex",
            extension="bib",
            summary=_("The citation, for LaTeX and most reference managers."),
            group="citation",
            family="citation",
            kinds=CORE,
            language="text",
        )
    )
    register(
        RecordFormat(
            key="ris",
            label="RIS",
            media_type="application/x-research-info-systems",
            extension="ris",
            summary=_("The citation, for EndNote, Zotero and Mendeley."),
            group="citation",
            family="citation",
            kinds=CORE,
            language="text",
        )
    )

register_defaults()
