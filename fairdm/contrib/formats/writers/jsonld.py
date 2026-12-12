"""Write a record as schema.org JSON-LD, the one builder behind the page head and the format."""

import json
from collections import OrderedDict

from django.utils.text import capfirst

from fairdm.contrib.contributors.models import Person
from fairdm.contrib.formats.registry import kind_of
from fairdm.contrib.formats.writers import overview_of
from fairdm.core.citation import CitedName
from fairdm.core.overview import as_date
from fairdm.core.vocabularies import ABSTRACT

CONTEXT = "https://schema.org/"


def contributor_data(contributor) -> dict:
    """Describe a person or organization, leaving the email address out.

    Args:
        contributor: A person or an organization.

    Returns:
        The schema.org ``Person`` or ``Organization``.
    """
    return {"@context": CONTEXT, **contributor.to_public_schema_org()}


def project_data(project) -> dict:
    """Describe a project as a schema.org ``ResearchProject``.

    The ``email`` key is dropped from each contributor, which is how the contributor
    description is shared with callers who need the address.

    Args:
        project: The project to describe.

    Returns:
        The JSON-LD dictionary, carrying an explicit context.
    """
    data = {
        "@context": {"@vocab": CONTEXT},
        "@type": "ResearchProject",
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
    contributors = [
        contribution.contributor.to_public_schema_org()
        for contribution in project.contributors.all()
        if contribution.contributor is not None
    ]
    if contributors:
        data["contributor"] = contributors
    return data


def creators_of(contributors) -> list[dict]:
    """Describe the people and organizations a citation names.

    Args:
        contributors: The people and organizations the record's citation names.

    Returns:
        A schema.org ``Person`` or ``Organization`` for each, named as the page names it.
    """
    creators = []
    for person in contributors:
        if isinstance(person, Person):
            creators.append(
                {
                    "@type": "Person",
                    "name": str(person),
                    "givenName": person.first_name,
                    "familyName": person.last_name,
                }
            )
        else:
            creators.append({"@type": "Organization", "name": str(person)})
    return creators


def cited_by(overview, page) -> list:
    """List the contributors a sample's or measurement's citation names.

    Args:
        overview: The record's overview plugin, set up for the request.
        page: The page context gathered so far.

    Returns:
        The credited contributors whose cited name is in the citation, in its order.
    """
    credited = {
        CitedName.from_contributor(entry["contributor"]): entry["contributor"]
        for entry in overview.get_credits()
    }
    return [
        credited[name] for name in page["citation"]["work"].authors if name in credited
    ]


def variables_of(overview) -> list[str]:
    """Name the variables of the dataset's records the viewer may see.

    Args:
        overview: The dataset's overview plugin, set up for the request.

    Returns:
        The labels of the fields of each type of record, none for a viewer who may not
        see the records.
    """
    from fairdm.core.measurement.models import Measurement
    from fairdm.core.sample.models import Sample

    dataset = overview.base_object
    user = overview.request.user
    types = overview.get_record_types(
        Sample.objects.filter(dataset=dataset).visible_to(user),
        Measurement.objects.filter(dataset=dataset).visible_to(user),
    )
    return [label for record_type in types for label in record_type["fields"]]


def dataset_data(overview, page) -> dict:
    """Describe a dataset as schema.org ``Dataset``, the shape harvesters read.

    It names the variables measured and never their values. The variables are those of
    the records the viewer may see, so a viewer who may not see the records gets none.

    Args:
        overview: The dataset's overview plugin, set up for the request.
        page: The page context gathered so far.

    Returns:
        The description.
    """
    request = overview.request
    dataset = overview.base_object
    url = request.build_absolute_uri(dataset.get_absolute_url())
    abstract = next(
        (d["value"] for d in page["descriptions"] if d["type"] == ABSTRACT), ""
    )
    data = OrderedDict(
        [
            ("@context", CONTEXT),
            ("@type", "Dataset"),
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
    if creators := creators_of(
        entry["contributor"] for entry in page["team"]["creators"] if entry["cited"]
    ):
        data["creator"] = creators
    start, end = (
        as_date(page["dates"]["collection_start"]),
        as_date(page["dates"]["collection_end"]),
    )
    if start:
        data["temporalCoverage"] = (
            f"{start.isoformat()}/{end.isoformat() if end else '..'}"
        )
    if variables := variables_of(overview):
        data["variableMeasured"] = variables
    if page["project_info"]:
        data["isPartOf"] = {
            "@type": "ResearchProject",
            "name": dataset.project.name,
            "url": request.build_absolute_uri(dataset.project.get_absolute_url()),
        }
    site = getattr(request, "site", None)
    if site is not None:
        data["includedInDataCatalog"] = {"@type": "DataCatalog", "name": site.name}
    return data


def thing_data(overview, page, type_name) -> dict:
    """Describe a sample or measurement as a schema.org ``Thing`` of its type.

    It builds on what the dataset's description carries, so a sample is named, linked,
    identified, credited and licensed the way its dataset is, and says which dataset it
    belongs to. It carries only what the record's page shows, and no result value.

    Args:
        overview: The sample's or measurement's overview plugin, set up for the request.
        page: The page context gathered so far.
        type_name: The name of the record's own type, which becomes ``additionalType``.

    Returns:
        The description.
    """
    request = overview.request
    record = overview.base_object
    url = request.build_absolute_uri(record.get_absolute_url())
    primary = page["primary_identifier"]
    data = OrderedDict(
        [
            ("@context", CONTEXT),
            ("@type", "Thing"),
            ("additionalType", capfirst(str(type_name))),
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
    if creators := creators_of(cited_by(overview, page)):
        data["creator"] = creators
    dataset = record.dataset
    data["isPartOf"] = {
        "@type": "Dataset",
        "name": dataset.name,
        "url": request.build_absolute_uri(dataset.get_absolute_url()),
    }
    return data


def describe(overview, page) -> dict:
    """Describe a project, dataset, sample or measurement as schema.org JSON-LD.

    The page head calls this with the page it is gathering, and the format calls it
    through the page, so the two are the same by construction.

    Args:
        overview: The record's overview plugin, set up for the request.
        page: The page context gathered so far.

    Returns:
        The JSON-LD dictionary.
    """
    kind = kind_of(overview.base_object)
    if kind == "project":
        return project_data(overview.base_object)
    if kind == "dataset":
        return dataset_data(overview, page)
    type_key = "sample_type" if kind == "sample" else "measurement_type"
    return thing_data(overview, page, page[type_key])


def write(record, request) -> str:
    """Write a record as schema.org JSON-LD, the writer of the ``jsonld`` format.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        request: The current request.

    Returns:
        The indented JSON text.
    """
    if kind_of(record) in ("person", "organization"):
        data = contributor_data(record)
    else:
        page = overview_of(record, request).get_context_data()
        data = json.loads(page["json_ld"])
    return json.dumps(data, indent=2, ensure_ascii=False, default=str)
