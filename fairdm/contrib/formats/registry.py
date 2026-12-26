"""The list of metadata formats a portal offers, and the lookups every surface reads."""

from collections.abc import Callable
from dataclasses import dataclass

from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

#: DataCite's own value for a required property the record cannot give.
UNAVAILABLE = "(:unav)"
FAMILIES = ("json", "xml", "citation")
KINDS = ("project", "dataset", "sample", "measurement", "person", "organization")
KIND_NAMES = {
    "project": _("project"),
    "dataset": _("dataset"),
    "sample": _("sample"),
    "measurement": _("measurement"),
    "person": _("person"),
    "organization": _("organization"),
}


@dataclass(frozen=True)
class MetadataFormat:
    """One way to write a record for a reader or a program.

    Attributes:
        key: The short name used in addresses, such as ``datacite``.
        name: The name shown to readers.
        media_type: The media type the format is served as, without a profile.
        extension: The file extension of a downloaded file, without the dot.
        summary: What the format is for.
        family: Where the format sits in the viewer: ``json``, ``xml`` or ``citation``.
        kinds: The kinds of record that have the format, from ``KINDS``.
        profile: The profile the media type needs to be unambiguous, or empty.
        writer: Writes a record in this format, as ``writer(record, request)``.
        spec_url: Where the format is published and documented, or empty. The
            viewer offers it as a link beside the format's description.
    """

    key: str
    name: str
    media_type: str
    extension: str
    summary: str
    family: str
    kinds: tuple[str, ...]
    profile: str = ""
    writer: Callable | None = None
    spec_url: str = ""

    def __post_init__(self):
        """Refuse a family or a kind the list does not know.

        Raises:
            ImproperlyConfigured: When the family is not one of ``FAMILIES`` or a kind
                is not one of ``KINDS``.
        """
        if self.family not in FAMILIES:
            raise ImproperlyConfigured(
                f"The metadata format {self.name!r} is in the family {self.family!r}, "
                f"which is not one of {', '.join(FAMILIES)}."
            )
        unknown = [kind for kind in self.kinds if kind not in KINDS]
        if unknown:
            raise ImproperlyConfigured(
                f"The metadata format {self.name!r} names the unknown kinds "
                f"{', '.join(unknown)}; the kinds are {', '.join(KINDS)}."
            )


def kind_of(record) -> str | None:
    """Name the kind of a record.

    Args:
        record: A project, dataset, sample, measurement, person or organization.

    Returns:
        The kind's name, or ``None`` when the object is not a record of one of the six
        kinds.
    """
    from fairdm.contrib.contributors.models import Organization, Person
    from fairdm.core.dataset.models import Dataset
    from fairdm.core.measurement.models import Measurement
    from fairdm.core.project.models import Project
    from fairdm.core.sample.models import Sample

    for kind, model in (
        ("project", Project),
        ("dataset", Dataset),
        ("sample", Sample),
        ("measurement", Measurement),
        ("person", Person),
        ("organization", Organization),
    ):
        if isinstance(record, model):
            return kind
    return None


class FormatList:
    """The formats a portal offers, found by key or media type and listed per kind."""

    def __init__(self):
        """Start with no formats."""
        self.by_key = {}

    def register(self, metadata_format: MetadataFormat) -> MetadataFormat:
        """Add a format to the list.

        A portal calls this from its app's ``ready()``.

        Args:
            metadata_format: The format to add.

        Returns:
            The format, so a caller can keep it.

        Raises:
            ImproperlyConfigured: When another format already has the same key or the
                same media type. The message names both formats.
        """
        for known in self.by_key.values():
            if known.key == metadata_format.key:
                shared = f"the key {known.key!r}"
            elif known.media_type == metadata_format.media_type:
                shared = f"the media type {known.media_type!r}"
            else:
                continue
            raise ImproperlyConfigured(
                f"The metadata formats {known.name!r} and {metadata_format.name!r} "
                f"both have {shared}. Give one of them another."
            )
        self.by_key[metadata_format.key] = metadata_format
        return metadata_format

    def get(self, key: str) -> MetadataFormat | None:
        """Find a format by its key.

        Args:
            key: The format's key.

        Returns:
            The format, or ``None`` when no format has the key.
        """
        return self.by_key.get(key)

    def by_media_type(self, media_type: str) -> MetadataFormat | None:
        """Find a format by its media type.

        Args:
            media_type: The media type, without a profile.

        Returns:
            The format, or ``None`` when no format has the media type.
        """
        for metadata_format in self.by_key.values():
            if metadata_format.media_type == media_type:
                return metadata_format
        return None

    def for_kind(self, kind: str) -> list[MetadataFormat]:
        """List the formats a kind of record has, in family order.

        Args:
            kind: One of ``KINDS``.

        Returns:
            The formats grouped by family, in the order they were registered within a
            family.
        """
        return sorted(
            (f for f in self.by_key.values() if kind in f.kinds),
            key=lambda f: FAMILIES.index(f.family),
        )

    def for_record(self, record) -> list[MetadataFormat]:
        """List the formats a record has, in family order.

        Args:
            record: A project, dataset, sample, measurement, person or organization.

        Returns:
            The formats of the record's kind, or none when it is not a record of a kind.
        """
        kind = kind_of(record)
        return self.for_kind(kind) if kind else []


formats = FormatList()
