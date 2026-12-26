"""What a dataset still lacks for a data repository, read from the metadata the portal serves.

A publication addon asks :func:`what_is_missing` before it submits a dataset. The answer is
worked out from the same JSON the portal serves for the dataset, so what an addon is told
is missing is what a reader of that JSON would find missing.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass

from django.core.exceptions import ImproperlyConfigured

from fairdm.contrib.formats.registry import formats
from fairdm.contrib.formats.writers.datacite import UNAVAILABLE


@dataclass(frozen=True)
class Requirement:
    """One element a publisher's metadata schema requires.

    Attributes:
        key: The element's short name, reported as ``element``.
        name: What the element is called to a person.
        present: Takes the served metadata dictionary and says whether the element is
            there.
    """

    key: str
    name: str
    present: Callable[[dict], bool]


@dataclass(frozen=True)
class PublisherSchema:
    """The elements a data repository requires, read from one of the served formats.

    Attributes:
        key: The schema's short name, such as ``datacite``.
        name: The name shown to readers.
        format_key: The key of a registered JSON metadata format the requirements read.
        requirements: The elements the publisher requires, in the order they are reported.
    """

    key: str
    name: str
    format_key: str
    requirements: tuple[Requirement, ...]


@dataclass(frozen=True)
class MissingElement:
    """One required element a dataset lacks.

    Attributes:
        dataset: The dataset that lacks it.
        schema: The key of the publisher's schema that requires it.
        element: The element's key.
        name: What the element is called to a person.
    """

    dataset: object
    schema: str
    element: str
    name: str


class SchemaList:
    """The publisher schemas a portal knows, found by key."""

    def __init__(self):
        """Start with no schemas."""
        self.by_key = {}

    def register(self, schema: PublisherSchema) -> PublisherSchema:
        """Add a schema to the list.

        A portal or addon calls this from its app's ``ready()``.

        Args:
            schema: The schema to add.

        Returns:
            The schema, so a caller can keep it.

        Raises:
            ImproperlyConfigured: When another schema has the same key, or the schema
                reads a format that is not registered or is not JSON.
        """
        if schema.key in self.by_key:
            raise ImproperlyConfigured(
                f"The publisher schema {schema.key!r} is already registered. Give "
                f"{schema.name!r} another key."
            )
        read = formats.get(schema.format_key)
        if read is None or read.family != "json":
            raise ImproperlyConfigured(
                f"The publisher schema {schema.key!r} reads the format "
                f"{schema.format_key!r}, which is not a registered JSON format."
            )
        self.by_key[schema.key] = schema
        return schema

    def get(self, key: str) -> PublisherSchema | None:
        """Find a schema by its key.

        Args:
            key: The schema's key.

        Returns:
            The schema, or ``None`` when no schema has the key.
        """
        return self.by_key.get(key)


publisher_schemas = SchemaList()


def has_description(data, kind) -> bool:
    """Say whether the served metadata carries a description of a kind.

    Args:
        data: The DataCite metadata dictionary.
        kind: ``Abstract``, or the name of a description type written as ``Other``.

    Returns:
        Whether a description of that kind has text.
    """
    return any(
        entry.get("description")
        and kind in (entry["descriptionType"], entry.get("type"))
        for entry in data.get("descriptions", [])
    )


def has_date(data, date_type) -> bool:
    """Say whether the served metadata carries a date of a DataCite type."""
    return any(entry["dateType"] == date_type for entry in data.get("dates", []))


DATACITE_SCHEMA = PublisherSchema(
    key="datacite",
    name="DataCite",
    format_key="datacite",
    requirements=(
        Requirement(
            "identifier", "An identifier", lambda d: bool(d.get("identifiers"))
        ),
        Requirement(
            "creators",
            "At least one creator",
            lambda d: any(c["name"] != UNAVAILABLE for c in d.get("creators", [])),
        ),
        Requirement("titles", "A title", lambda d: bool(d.get("titles"))),
        Requirement(
            "publisher",
            "A publisher",
            lambda d: d.get("publisher", UNAVAILABLE) != UNAVAILABLE,
        ),
        Requirement(
            "publicationYear",
            "A publication year",
            lambda d: bool(d.get("publicationYear")),
        ),
        Requirement("resourceType", "A resource type", lambda d: bool(d.get("types"))),
        Requirement(
            "abstract", "An abstract", lambda d: has_description(d, "Abstract")
        ),
        Requirement(
            "methods",
            "A description of the methods",
            lambda d: has_description(d, "Methods"),
        ),
        Requirement(
            "contact",
            "A named contact",
            lambda d: any(
                c["contributorType"] == "ContactPerson"
                for c in d.get("contributors", [])
            ),
        ),
        Requirement("rights", "A licence", lambda d: bool(d.get("rightsList"))),
        Requirement(
            "collected", "A collection period", lambda d: has_date(d, "Collected")
        ),
    ),
)


def what_is_missing(dataset, schema, request) -> list[MissingElement]:
    """List each element a publisher's schema requires that a dataset lacks.

    Args:
        dataset: The dataset an addon is about to submit.
        schema: A :class:`PublisherSchema`, or the key of a registered one.
        request: The current request, which the served metadata is written for.

    Returns:
        The missing elements in the schema's order, each against the dataset. Empty when
        the dataset lacks nothing.

    Raises:
        ValueError: When ``schema`` is a key no registered schema has.
    """
    if isinstance(schema, str):
        found = publisher_schemas.get(schema)
        if found is None:
            known = ", ".join(sorted(publisher_schemas.by_key)) or "none"
            raise ValueError(
                f"There is no publisher schema {schema!r}; the registered ones are {known}."
            )
        schema = found
    served = json.loads(formats.get(schema.format_key).writer(dataset, request))
    return [
        MissingElement(dataset, schema.key, requirement.key, requirement.name)
        for requirement in schema.requirements
        if not requirement.present(served)
    ]
