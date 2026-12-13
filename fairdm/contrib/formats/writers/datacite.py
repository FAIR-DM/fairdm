"""Write a record as DataCite JSON or DataCite XML, both from one dictionary."""

import json
from functools import cached_property
from io import StringIO

from defusedxml.minidom import parseString
from django.utils.text import capfirst
from django.utils.xmlutils import SimplerXMLGenerator

from fairdm.contrib.formats.registry import kind_of
from fairdm.contrib.formats.writers import overview_of
from fairdm.contrib.formats.writers.jsonld import address_of
from fairdm.contrib.import_export.utils import SPDX_IDENTIFIERS, datacite_dates
from fairdm.core.citation import CitedName
from fairdm.core.project.transforms import ProjectDataCiteTransform
from fairdm.views.permalink import get_permalink

SCHEMA_VERSION = "http://datacite.org/schema/kernel-4"
XML_SCHEMA_LOCATION = "https://schema.datacite.org/meta/kernel-4.7/metadata.xsd"
DOI_PREFIXES = ("https://doi.org/", "http://doi.org/", "doi:")
RESOURCE_TYPES = {
    "project": "Project",
    "dataset": "Dataset",
    # Samples are registered as PhysicalObject, which is checked again when IGSN is
    # reworked.
    "sample": "PhysicalObject",
    "measurement": "Dataset",
}
#: The contributor types DataCite's schema allows; any other role is written as Other.
CONTRIBUTOR_TYPES = frozenset(
    {
        "ContactPerson",
        "DataCollector",
        "DataCurator",
        "DataManager",
        "Distributor",
        "Editor",
        "HostingInstitution",
        "Other",
        "Producer",
        "ProjectLeader",
        "ProjectManager",
        "ProjectMember",
        "RegistrationAgency",
        "RegistrationAuthority",
        "RelatedPerson",
        "ResearchGroup",
        "RightsHolder",
        "Researcher",
        "Sponsor",
        "Supervisor",
        "Translator",
        "WorkPackageLeader",
    }
)
#: DataCite's own value for a required property the record cannot give.
UNAVAILABLE = "(:unav)"


def leaf(xml, name, text=None, attrs=None):
    """Write one element holding text, leaving out the attributes that have no value.

    Args:
        xml: The XML generator to write to.
        name: The element's name.
        text: The element's text. Nothing is written for ``None``.
        attrs: The element's attributes by name.
    """
    if text is None:
        return
    given = {key: str(value) for key, value in (attrs or {}).items() if value}
    xml.addQuickElement(name, str(text), given)


class DataCite:
    """One record described as DataCite metadata.

    The record's creators, year and publisher are the ones its citation gives, read
    from the record's overview plugin, so the page, the citation and this metadata
    agree. The dictionary from :meth:`data` is the one source: the JSON is that
    dictionary and the XML is written from it.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        request: The current request.
    """

    def __init__(self, record, request):
        self.record = record
        self.request = request
        self.kind = kind_of(record)

    @cached_property
    def overview(self):
        """The record's overview plugin, set up for the request."""
        return overview_of(self.record, self.request)

    @cached_property
    def page(self) -> dict:
        """What the record's page gathers, for the request's reader."""
        return self.overview.get_context_data()

    @cached_property
    def work(self):
        """The record's citation, as its overview gives it."""
        return self.page["citation"]["work"]

    @cached_property
    def data(self) -> dict:
        """Describe the record in DataCite's JSON form.

        A person or organization is described as DataCite describes a creator. It is
        worked out once for each writer.

        Returns:
            The DataCite metadata dictionary.
        """
        if self.kind in ("person", "organization"):
            return self.record.to_datacite()
        parts = ProjectDataCiteTransform().export(self.record)
        identifiers, alternates = self.identifiers(parts)
        data = {
            "identifiers": identifiers,
            "creators": self.creators(),
            "titles": parts["titles"],
            "publisher": self.work.publisher or UNAVAILABLE,
            "publicationYear": str(self.work.year or self.record.added.year),
            "types": self.types(),
            "url": address_of(self.record, self.request),
        }
        optional = {
            "subjects": self.subjects(),
            "contributors": self.contributors(parts),
            "dates": self.dates(parts),
            "alternateIdentifiers": alternates,
            "relatedIdentifiers": self.related_identifiers(),
            "version": self.version(),
            "rightsList": self.rights(),
            "descriptions": parts.get("descriptions"),
            "geoLocations": self.geo_locations(),
            "fundingReferences": parts.get("fundingReferences"),
            "language": getattr(self.record, "lang", None),
        }
        if self.kind == "dataset":
            optional["formats"] = ["csv"]
        data.update({key: value for key, value in optional.items() if value})
        data["schemaVersion"] = SCHEMA_VERSION
        return data

    def to_json(self) -> str:
        """Write the record as DataCite JSON.

        Returns:
            The indented JSON text.
        """
        return json.dumps(self.data, indent=2, default=str)

    def to_xml(self) -> str:
        """Write the record as DataCite XML, from the same dictionary as the JSON.

        Returns:
            The indented XML text.

        Raises:
            ValueError: When the record is a person or organization, which DataCite
                describes only inside a record's metadata.
        """
        if self.kind in ("person", "organization"):
            raise ValueError(f"A {self.kind} has no DataCite XML.")
        data = self.data
        out = StringIO()
        xml = SimplerXMLGenerator(out, "utf-8")
        xml.startElement(
            "resource",
            {
                "xmlns": SCHEMA_VERSION,
                "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "xsi:schemaLocation": f"{SCHEMA_VERSION} {XML_SCHEMA_LOCATION}",
            },
        )
        self.write_identifiers(xml, data)
        self.write_people(xml, "creators", "creator", data["creators"])
        self.write_list(xml, "titles", "title", data["titles"], "title")
        leaf(xml, "publisher", data["publisher"])
        leaf(xml, "publicationYear", data["publicationYear"])
        types = data["types"]
        leaf(
            xml,
            "resourceType",
            types["resourceType"],
            {"resourceTypeGeneral": types["resourceTypeGeneral"]},
        )
        self.write_optional(xml, data)
        xml.endElement("resource")
        return parseString(out.getvalue()).toprettyxml(indent="  ")

    @cached_property
    def permalink(self) -> str:
        """The record's permalink, absolute for the request."""
        return get_permalink(self.record, self.request)

    @staticmethod
    def bare_doi(value) -> str:
        """Write a DOI without its resolver address.

        Args:
            value: A DOI, as ``10.1234/x`` or as an address or ``doi:`` form.

        Returns:
            The DOI as DataCite writes it, or an empty string for no value.
        """
        value = (value or "").strip()
        for prefix in DOI_PREFIXES:
            value = value.removeprefix(prefix)
        return value

    @cached_property
    def identifier(self) -> dict:
        """The record's DOI, or else its permalink, as DataCite's identifier.

        Returns:
            The identifier with its type, ``DOI`` or ``URL``.
        """
        doi = self.bare_doi(self.work.doi)
        if doi:
            return {"identifier": doi, "identifierType": "DOI"}
        return {"identifier": self.permalink, "identifierType": "URL"}

    def related_identifiers(self) -> list[dict]:
        """Give the record's permalink and the records the reader may open around it.

        Returns:
            The related identifiers: the permalink as a variant form of the record; for
            a sample or measurement the dataset, and for a dataset the project, as the
            whole the record is part of; and for a measurement its sample, as the record
            it derives from. Each is given by its DOI where it has one and else its
            permalink. A project or sample the reader may not open is left out.
        """
        related = [
            {
                "relatedIdentifier": self.permalink,
                "relatedIdentifierType": "URL",
                "relationType": "IsVariantFormOf",
            }
        ]
        whole = None
        if self.kind in ("sample", "measurement"):
            whole = self.record.dataset
        elif self.kind == "dataset" and self.page["project_info"]:
            whole = self.page["project_info"]["project"]
        if whole is not None:
            related.append(self.relation(whole, "IsPartOf"))
        if self.kind == "measurement" and self.page["sample_visible"]:
            related.append(self.relation(self.record.sample, "IsDerivedFrom"))
        return related

    def relation(self, record, relation_type) -> dict:
        """Name another record by its DOI, or else its permalink.

        Args:
            record: The record to name.
            relation_type: How this record relates to it.

        Returns:
            The related identifier.
        """
        named = DataCite(record, self.request).identifier
        return {
            "relatedIdentifier": named["identifier"],
            "relatedIdentifierType": named["identifierType"],
            "relationType": relation_type,
        }

    def identifiers(self, parts) -> tuple[list, list]:
        """Give the record's identifier and the other identifiers it carries.

        Args:
            parts: What the project transform made of the record.

        Returns:
            The identifier list, holding the DOI or else the permalink with type
            ``URL``, and the alternate identifiers.
        """
        doi = self.bare_doi(self.work.doi)
        primary = [self.identifier]
        alternates = list(parts.get("alternateIdentifiers", []))
        alternates += [
            {
                "alternateIdentifier": other["identifier"],
                "alternateIdentifierType": other["identifierType"],
            }
            for other in parts.get("identifiers", [])
            if self.bare_doi(other["identifier"]) != doi
        ]
        return primary, alternates

    def creators(self) -> list[dict]:
        """Give the creators the record's citation names.

        A sample or measurement whose citation names nobody is credited to its
        dataset's creators. A record nobody is credited on is given as DataCite writes
        an unavailable value, since a creator is required.

        Returns:
            The creators in DataCite's form.
        """
        credited = {
            CitedName.from_contributor(c.contributor): c.contributor
            for c in self.overview.get_contributions()
        }
        creators = [
            credited[name].to_datacite() if name in credited else self.named(name)
            for name in self.work.authors
        ]
        if not creators and self.kind in ("sample", "measurement"):
            return DataCite(self.record.dataset, self.request).creators()
        return creators or [{"name": UNAVAILABLE}]

    @staticmethod
    def contributors(parts) -> list[dict]:
        """Give the contributors beyond the creators, with roles as DataCite types them.

        Args:
            parts: What the project transform made of the record.

        Returns:
            The contributors, a role DataCite has no type for written as ``Other`` and
            a person given once for each type.
        """
        written = []
        for contributor in parts.get("contributors", []):
            role = contributor["contributorType"]
            entry = {
                **contributor,
                "contributorType": role if role in CONTRIBUTOR_TYPES else "Other",
            }
            if entry not in written:
                written.append(entry)
        return written

    @staticmethod
    def named(name) -> dict:
        """Write a cited name as a DataCite creator.

        Args:
            name: A :class:`~fairdm.core.citation.CitedName`.

        Returns:
            The creator, personal when the name has a family and a given part.
        """
        if name.family and name.given:
            return {
                "name": f"{name.family}, {name.given}",
                "nameType": "Personal",
                "givenName": name.given,
                "familyName": name.family,
            }
        return {"name": name.literal or name.family}

    def types(self) -> dict:
        """Give the record's resource type and what kind of thing it is.

        Returns:
            DataCite's general type and, for a sample or measurement, its type's name.
        """
        general = RESOURCE_TYPES[self.kind]
        if self.kind in ("sample", "measurement"):
            real = self.record.get_real_instance()
            name = capfirst(str(type(real)._meta.verbose_name))
        else:
            name = general
        return {"resourceTypeGeneral": general, "resourceType": name}

    def dates(self, parts) -> list[dict]:
        """Give the record's dates, a dataset's with DataCite's own date types.

        Args:
            parts: What the project transform made of the record.

        Returns:
            The dates in DataCite's form.
        """
        if self.kind == "dataset":
            return [
                {"date": date["value"], "dateType": date["type"]}
                for date in datacite_dates(self.record)
            ]
        return parts.get("dates", [])

    def subjects(self) -> list[dict]:
        """Give the record's keywords, with their scheme, and its tags.

        Returns:
            The subjects in DataCite's form.
        """
        subjects = []
        for keyword in self.record.keywords.all():
            subject = {"subject": keyword.display_label(), "valueUri": keyword.uri}
            if keyword.scheme:
                subject["subjectScheme"] = keyword.scheme.pref_label
                subject["schemeUri"] = keyword.scheme.uri
            subjects.append(subject)
        subjects += [{"subject": str(tag)} for tag in self.record.tags.all()]
        return subjects

    def version(self) -> str | None:
        """Give a dataset's version, or ``1.0`` when it has none recorded."""
        if self.kind != "dataset":
            return None
        return str(getattr(self.record, "version", None) or "1.0")

    def rights(self) -> list[dict]:
        """Give the licence the record is under, named by SPDX where possible.

        Returns:
            One rights entry, or none when the record has no licence.
        """
        licence = getattr(self.record, "license", None)
        if not licence:
            return []
        url = licence.canonical_url
        rights = {"rights": licence.name, "rightsUri": url}
        if identifier := SPDX_IDENTIFIERS.get(url):
            rights.update(
                rightsIdentifier=identifier,
                rightsIdentifierScheme="SPDX",
                schemeUri="https://spdx.org/licenses/",
            )
        return [rights]

    def geo_locations(self) -> list[dict]:
        """Give where the record is: its own point, or the box holding its records.

        A sample or measurement gives only its own point. A measurement with none is
        never placed where its sample is, since the reader may not be allowed to open
        the sample.

        Returns:
            One geo location, or none when nothing is located.
        """
        if self.kind in ("sample", "measurement"):
            point = self.record.location
            if point is None:
                return []
            return [
                {
                    "geoLocationPoint": {
                        "pointLongitude": point.x,
                        "pointLatitude": point.y,
                    }
                }
            ]
        coverage = getattr(self.record, "spatial_coverage", lambda: None)()
        if coverage is None:
            return []
        return [
            {
                "geoLocationBox": {
                    "westBoundLongitude": coverage.west,
                    "eastBoundLongitude": coverage.east,
                    "southBoundLatitude": coverage.south,
                    "northBoundLatitude": coverage.north,
                }
            }
        ]

    def write_identifiers(self, xml, data):
        """Write the record's identifier and its alternate identifiers.

        Args:
            xml: The XML generator to write to.
            data: The DataCite dictionary.
        """
        identifier = data["identifiers"][0]
        leaf(
            xml,
            "identifier",
            identifier["identifier"],
            {"identifierType": identifier["identifierType"]},
        )
        if "alternateIdentifiers" in data:
            xml.startElement("alternateIdentifiers", {})
            for alternate in data["alternateIdentifiers"]:
                leaf(
                    xml,
                    "alternateIdentifier",
                    alternate["alternateIdentifier"],
                    {"alternateIdentifierType": alternate["alternateIdentifierType"]},
                )
            xml.endElement("alternateIdentifiers")

    def write_list(self, xml, outer, inner, entries, key, attributes=()):
        """Write a list of elements that each hold one text and some attributes.

        Args:
            xml: The XML generator to write to.
            outer: The wrapping element's name.
            inner: Each entry's element name.
            entries: The dictionaries to write.
            key: The entry key that holds the text.
            attributes: Pairs of an attribute name and the entry key it reads.
        """
        xml.startElement(outer, {})
        for entry in entries:
            attrs = {name: entry.get(source) for name, source in attributes}
            leaf(xml, inner, entry[key], attrs)
        xml.endElement(outer)

    def write_people(self, xml, outer, inner, people):
        """Write creators or contributors with their names and identifiers.

        Args:
            xml: The XML generator to write to.
            outer: ``creators`` or ``contributors``.
            inner: ``creator`` or ``contributor``.
            people: The dictionaries to write.
        """
        xml.startElement(outer, {})
        for person in people:
            xml.startElement(
                inner,
                {"contributorType": person["contributorType"]}
                if "contributorType" in person
                else {},
            )
            leaf(
                xml,
                f"{inner}Name",
                person["name"],
                {"nameType": person.get("nameType")},
            )
            leaf(xml, "givenName", person.get("givenName"))
            leaf(xml, "familyName", person.get("familyName"))
            for identifier in person.get("nameIdentifiers", []):
                leaf(
                    xml,
                    "nameIdentifier",
                    identifier["nameIdentifier"],
                    {
                        "nameIdentifierScheme": identifier["nameIdentifierScheme"],
                        "schemeURI": identifier.get("schemeURI")
                        or identifier.get("schemeUri"),
                    },
                )
            for affiliation in person.get("affiliation", []):
                leaf(
                    xml,
                    "affiliation",
                    affiliation["name"],
                    {
                        "affiliationIdentifier": affiliation.get(
                            "affiliationIdentifier"
                        ),
                        "affiliationIdentifierScheme": affiliation.get(
                            "affiliationIdentifierScheme"
                        ),
                    },
                )
            xml.endElement(inner)
        xml.endElement(outer)

    def write_optional(self, xml, data):
        """Write the parts of the record that have no value on some records.

        Args:
            xml: The XML generator to write to.
            data: The DataCite dictionary.
        """
        if "subjects" in data:
            self.write_list(
                xml,
                "subjects",
                "subject",
                data["subjects"],
                "subject",
                (
                    ("subjectScheme", "subjectScheme"),
                    ("schemeURI", "schemeUri"),
                    ("valueURI", "valueUri"),
                ),
            )
        if "contributors" in data:
            self.write_people(xml, "contributors", "contributor", data["contributors"])
        if "dates" in data:
            self.write_list(
                xml,
                "dates",
                "date",
                data["dates"],
                "date",
                (("dateType", "dateType"), ("dateInformation", "dateInformation")),
            )
        if "language" in data:
            leaf(xml, "language", data["language"])
        if "relatedIdentifiers" in data:
            self.write_list(
                xml,
                "relatedIdentifiers",
                "relatedIdentifier",
                data["relatedIdentifiers"],
                "relatedIdentifier",
                (
                    ("relatedIdentifierType", "relatedIdentifierType"),
                    ("relationType", "relationType"),
                ),
            )
        if "formats" in data:
            xml.startElement("formats", {})
            for name in data["formats"]:
                leaf(xml, "format", name)
            xml.endElement("formats")
        if "version" in data:
            leaf(xml, "version", data["version"])
        if "rightsList" in data:
            self.write_list(
                xml,
                "rightsList",
                "rights",
                data["rightsList"],
                "rights",
                (
                    ("rightsURI", "rightsUri"),
                    ("rightsIdentifier", "rightsIdentifier"),
                    ("rightsIdentifierScheme", "rightsIdentifierScheme"),
                    ("schemeURI", "schemeUri"),
                ),
            )
        if "descriptions" in data:
            self.write_list(
                xml,
                "descriptions",
                "description",
                data["descriptions"],
                "description",
                (("descriptionType", "descriptionType"),),
            )
        if "geoLocations" in data:
            self.write_geo_locations(xml, data["geoLocations"])
        if "fundingReferences" in data:
            self.write_funding(xml, data["fundingReferences"])

    def write_geo_locations(self, xml, locations):
        """Write the geo locations, each a point or a box.

        Args:
            xml: The XML generator to write to.
            locations: The geo locations of the dictionary.
        """
        xml.startElement("geoLocations", {})
        for location in locations:
            xml.startElement("geoLocation", {})
            for shape in ("geoLocationPoint", "geoLocationBox"):
                if shape in location:
                    xml.startElement(shape, {})
                    for side, value in location[shape].items():
                        leaf(xml, side, value)
                    xml.endElement(shape)
            xml.endElement("geoLocation")
        xml.endElement("geoLocations")

    def write_funding(self, xml, references):
        """Write the funding references.

        Args:
            xml: The XML generator to write to.
            references: The funding references of the dictionary.
        """
        xml.startElement("fundingReferences", {})
        for reference in references:
            xml.startElement("fundingReference", {})
            leaf(xml, "funderName", reference["funderName"])
            if reference.get("funderIdentifier"):
                leaf(
                    xml,
                    "funderIdentifier",
                    reference["funderIdentifier"],
                    {"funderIdentifierType": reference.get("funderIdentifierType")},
                )
            if reference.get("awardNumber"):
                leaf(
                    xml,
                    "awardNumber",
                    reference["awardNumber"],
                    {"awardURI": reference.get("awardURI")},
                )
            leaf(xml, "awardTitle", reference.get("awardTitle"))
            xml.endElement("fundingReference")
        xml.endElement("fundingReferences")


def write_json(record, request) -> str:
    """Write a record as DataCite JSON, the writer of the ``datacite`` format.

    Args:
        record: A project, dataset, sample, measurement, person or organization.
        request: The current request.

    Returns:
        The JSON text.
    """
    return DataCite(record, request).to_json()


def write_xml(record, request) -> str:
    """Write a record as DataCite XML, the writer of the ``datacite-xml`` format.

    Args:
        record: A project, dataset, sample or measurement.
        request: The current request.

    Returns:
        The XML text.
    """
    return DataCite(record, request).to_xml()
