"""Write a record as schema.org JSON-LD, for the page head and for the format."""

import json
from collections import OrderedDict

from django.db.models import prefetch_related_objects
from django.utils.text import capfirst

from fairdm.contrib.contributors.models import Person
from fairdm.contrib.formats.registry import kind_of
from fairdm.contrib.formats.writers import overview_of
from fairdm.core.citation import CitedName
from fairdm.core.overview import as_date
from fairdm.core.vocabularies import ABSTRACT, CREATOR

CONTEXT = "https://schema.org/"


def address_of(record, request) -> str:
    """Give the address of a record's page.

    Args:
        record: Any record with a page.
        request: The current request.

    Returns:
        The page's absolute address.
    """
    return request.build_absolute_uri(record.get_absolute_url())


def contributor_data(contributor, request) -> dict:
    """Describe a person or organization, leaving the email address out.

    The page's address is the ``@id`` and the ``url``. The ORCID iD or ROR ID, and the
    link the person gave, are the same entity elsewhere, so they are ``sameAs``.

    Args:
        contributor: A person or an organization.
        request: The current request.

    Returns:
        The schema.org ``Person`` or ``Organization``.
    """
    data = contributor.to_public_schema_org()
    address = address_of(contributor, request)
    same_as = [data.pop(key) for key in ("@id", "url") if key in data]
    described = {"@context": CONTEXT, "@type": data.pop("@type")}
    described.update({"@id": address, "url": address, **data})
    if same_as:
        described["sameAs"] = same_as
    return described


def project_data(project, request) -> dict:
    """Describe a project as a schema.org ``ResearchProject``.

    The creators are the credited contributors the project's citation names, and the
    publisher is the one it names, as for a dataset. Everyone else credited is a
    ``contributor``. The ``email`` key is dropped from each, which is how the contributor
    description is shared with callers who need the address.

    Args:
        project: The project to describe.
        request: The current request.

    Returns:
        The JSON-LD dictionary, carrying an explicit context.
    """
    address = address_of(project, request)
    data = {
        "@context": {"@vocab": CONTEXT},
        "@type": "ResearchProject",
        "@id": address,
        "url": address,
        "name": project.name,
    }
    # `.all()` reads the prefetch cache; `.filter()` would always query.
    abstract = next(
        (
            description
            for description in project.descriptions.all()
            if description.type_id == ABSTRACT
        ),
        None,
    )
    if abstract:
        data["description"] = abstract.value
    credited = [c for c in project.contributors.all() if c.contributor is not None]
    cited = [
        c
        for c in credited
        if c.in_citation and CREATOR in {role.uri for role in c.roles.all()}
    ]
    if cited:
        data["creator"] = [c.contributor.to_public_schema_org() for c in cited]
    site = getattr(request, "site", None)
    if site is not None and site.name:
        data["publisher"] = {"@type": "Organization", "name": site.name}
    others = [c for c in credited if c not in cited]
    if others:
        data["contributor"] = [c.contributor.to_public_schema_org() for c in others]
    return data


def people_of(contributors) -> list[dict]:
    """Describe people and organizations as the contributors' pages do.

    Each is the contributor's schema.org description without the email address: the
    ORCID iD or ROR ID as ``@id``, and the affiliation the person's page shows.

    Args:
        contributors: The people and organizations to describe.

    Returns:
        A schema.org ``Person`` or ``Organization`` for each.
    """
    contributors = list(contributors)
    prefetch_related_objects(contributors, "identifiers")
    prefetch_related_objects(
        [c for c in contributors if isinstance(c, Person)],
        "affiliations__organization__identifiers",
    )
    return [contributor.to_public_schema_org() for contributor in contributors]


class JsonLd:
    """Describe a project, dataset, sample or measurement as schema.org JSON-LD.

    The page head builds one with the page it is gathering, and the format builds one
    through the page, so the two are the same by construction. Subclass it to change how
    a kind is described, overriding ``dataset_data``, ``thing_data`` or ``describe``.

    Attributes:
        overview: The record's overview plugin, set up for the request.
        page: The page context gathered so far.
    """

    def __init__(self, overview, page):
        """Hold the overview plugin and the page it is describing.

        Args:
            overview: The record's overview plugin, set up for the request.
            page: The page context gathered so far.
        """
        self.overview = overview
        self.page = page

    def describe(self) -> dict:
        """Describe the record as schema.org JSON-LD.

        Returns:
            The JSON-LD dictionary.
        """
        record = self.overview.base_object
        kind = kind_of(record)
        if kind == "project":
            return project_data(record, self.overview.request)
        if kind == "dataset":
            return self.dataset_data()
        type_key = "sample_type" if kind == "sample" else "measurement_type"
        return self.thing_data(self.page[type_key])

    def cited_by(self) -> list:
        """List the contributors a sample's or measurement's citation names.

        Returns:
            The credited contributors whose cited name is in the citation, in its order.
        """
        credited = {
            CitedName.from_contributor(entry["contributor"]): entry["contributor"]
            for entry in self.overview.get_credits()
        }
        return [
            credited[name]
            for name in self.page["citation"]["work"].authors
            if name in credited
        ]

    def credited_beyond(self, creators) -> list:
        """List the contributors the record credits who are not among its creators.

        Args:
            creators: The contributors the record names as creators.

        Returns:
            The other credited contributors, in the order of the credits.
        """
        named = {creator.pk for creator in creators}
        return [
            entry["contributor"]
            for entry in self.overview.get_credits()
            if entry["contributor"].pk not in named
        ]

    def publisher_of(self) -> dict | None:
        """Describe the publisher the record's citation names.

        Returns:
            The publisher as an ``Organization``, or ``None`` when it has none.
        """
        publisher = self.page["citation"]["work"].publisher
        return {"@type": "Organization", "name": publisher} if publisher else None

    def variables_of(self) -> list[str]:
        """Name the variables of the dataset's records the viewer may see.

        Returns:
            The labels of the fields of each type of record, none for a viewer who may
            not see the records.
        """
        from fairdm.core.measurement.models import Measurement
        from fairdm.core.sample.models import Sample

        dataset = self.overview.base_object
        user = self.overview.request.user
        types = self.overview.get_record_types(
            Sample.objects.filter(dataset=dataset).visible_to(user),
            Measurement.objects.filter(dataset=dataset).visible_to(user),
        )
        return [label for record_type in types for label in record_type["fields"]]

    def dataset_data(self) -> dict:
        """Describe the dataset as schema.org ``Dataset``, the shape harvesters read.

        It names the variables measured and never their values. The variables are those
        of the records the viewer may see, so a viewer who may not see the records gets
        none.

        Returns:
            The description.
        """
        page = self.page
        request = self.overview.request
        dataset = self.overview.base_object
        url = address_of(dataset, request)
        abstract = next(
            (d["value"] for d in page["descriptions"] if d["type"] == ABSTRACT), ""
        )
        data = OrderedDict(
            [
                ("@context", CONTEXT),
                ("@type", "Dataset"),
                ("@id", url),
                ("name", dataset.name),
                ("url", url),
                ("identifier", page["citation"]["link"] or url),
                ("isAccessibleForFree", True),
                ("dateModified", dataset.modified.date().isoformat()),
            ]
        )
        if abstract:
            data["description"] = abstract
        if dataset.license_id:
            data["license"] = dataset.license.canonical_url or dataset.license.name
        keywords = [k.display_label() for k in dataset.keywords.all()]
        if keywords:
            data["keywords"] = keywords
        creators = [
            entry["contributor"] for entry in page["team"]["creators"] if entry["cited"]
        ]
        self.add_people(data, creators)
        if publisher := self.publisher_of():
            data["publisher"] = publisher
        start, end = (
            as_date(page["dates"]["collection_start"]),
            as_date(page["dates"]["collection_end"]),
        )
        if start:
            data["temporalCoverage"] = (
                f"{start.isoformat()}/{end.isoformat() if end else '..'}"
            )
        if variables := self.variables_of():
            data["variableMeasured"] = variables
        if page["project_info"]:
            project = dataset.project
            project_url = address_of(project, request)
            data["isPartOf"] = {
                "@type": "ResearchProject",
                "@id": project_url,
                "name": project.name,
                "url": project_url,
            }
        site = getattr(request, "site", None)
        if site is not None:
            data["includedInDataCatalog"] = {"@type": "DataCatalog", "name": site.name}
        return data

    def thing_data(self, type_name) -> dict:
        """Describe a sample as a schema.org ``Thing`` and a measurement as a ``Dataset``.

        schema.org has no type for a specimen, so a sample is a ``Thing`` of its type.
        A measurement is data, as DataCite describes it, so it is a ``Dataset`` and its
        type is the ``measurementTechnique``.

        It builds on what the dataset's description carries, so a sample is named,
        linked, identified, credited and licensed the way its dataset is, and says which
        dataset it belongs to. It carries only what the record's page shows, and no
        result value.

        Args:
            type_name: The name of the record's own type, which becomes
                ``additionalType`` for a sample and ``measurementTechnique`` for a
                measurement.

        Returns:
            The description.
        """
        page = self.page
        request = self.overview.request
        record = self.overview.base_object
        url = address_of(record, request)
        primary = page["primary_identifier"]
        is_measurement = kind_of(record) == "measurement"
        data = OrderedDict(
            [
                ("@context", CONTEXT),
                ("@type", "Dataset" if is_measurement else "Thing"),
                ("@id", url),
                (
                    "measurementTechnique" if is_measurement else "additionalType",
                    capfirst(str(type_name)),
                ),
                ("name", page.get("record_title") or str(record)),
                ("url", url),
                ("identifier", primary["link"] if primary else url),
            ]
        )
        if page["notes"]:
            data["description"] = page["notes"]
        licence = getattr(record, "license", None)
        if licence:
            data["license"] = licence.canonical_url or licence.name
        self.add_people(data, self.cited_by())
        if publisher := self.publisher_of():
            data["publisher"] = publisher
        if is_measurement:
            effective = page["effective_location"]
            point = effective.point if effective else None
        else:
            point = page["location"]
        if point is not None:
            data["spatialCoverage"] = {
                "@type": "Place",
                "geo": {
                    "@type": "GeoCoordinates",
                    "latitude": point.y,
                    "longitude": point.x,
                },
            }
        dataset = record.dataset
        dataset_url = address_of(dataset, request)
        data["isPartOf"] = {
            "@type": "Dataset",
            "@id": dataset_url,
            "name": dataset.name,
            "url": dataset_url,
        }
        return data

    def add_people(self, data, creators):
        """Add the creators and the other credited contributors to a description.

        Args:
            data: The description being built.
            creators: The contributors the record names as creators.
        """
        if creators:
            data["creator"] = people_of(creators)
        if others := self.credited_beyond(creators):
            data["contributor"] = people_of(others)


def write(record, request) -> str:
    """Write a record as schema.org JSON-LD, the writer of the ``jsonld`` format.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        request: The current request.

    Returns:
        The indented JSON text.
    """
    if kind_of(record) in ("person", "organization"):
        data = contributor_data(record, request)
    else:
        page = overview_of(record, request).get_context_data()
        data = json.loads(page["json_ld"])
    return json.dumps(data, indent=2, ensure_ascii=False, default=str)
