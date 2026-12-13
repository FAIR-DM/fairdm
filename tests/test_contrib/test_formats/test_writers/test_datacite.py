"""DataCite JSON and XML: valid, equal in value and taken from the citation."""

import json
from pathlib import Path

import pytest
import xmlschema
from defusedxml.ElementTree import fromstring
from django.contrib.auth.models import AnonymousUser
from django.contrib.gis.geos import Point
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.db import transaction
from django.db.models import Prefetch
from django.test import RequestFactory, override_settings
from jsonschema import validators

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.contributors.models import Contribution, Contributor
from fairdm.contrib.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
)
from fairdm.contrib.formats.registry import formats
from fairdm.contrib.formats.writers.datacite import DataCite
from fairdm.core.citation import CitedName
from fairdm.core.dataset.models import Dataset, DatasetDate
from fairdm.core.dataset.plugins import Overview as DatasetOverview
from fairdm.core.measurement.models import Measurement
from fairdm.core.measurement.plugins import Overview as MeasurementOverview
from fairdm.core.project.models import Project
from fairdm.core.project.plugins import Overview as ProjectOverview
from fairdm.core.sample.models import Sample
from fairdm.core.sample.plugins import Overview as SampleOverview
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, DATE_TYPES, IGSN
from fairdm.factories import (
    ContributorIdentifierFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.factories.core import (
    DatasetDateFactory,
    DatasetIdentifierFactory,
    ProjectIdentifierFactory,
    SampleIdentifierFactory,
)
from fairdm.utils.choices import Visibility

SCHEMAS = Path(__file__).parent.parent / "schemas"
XS = "{http://www.w3.org/2001/XMLSchema}"
NS = {"d": "http://datacite.org/schema/kernel-4"}
CREATOR = f"{CONTRIBUTOR_ROLES}/creator"
OVERVIEWS = {
    Project: ProjectOverview,
    Dataset: DatasetOverview,
    Sample: SampleOverview,
    Measurement: MeasurementOverview,
}
# DataCite's JSON schema stops at 4.3, so each closed list in it is widened to the
# values of the 4.7 XML schema the XML is checked against.
CLOSED_LISTS = {
    "resourceTypeGeneral": "resourceType",
    "relationType": "relationType",
    "relatedIdentifierType": "relatedIdentifierType",
    "contributorType": "contributorType",
    "dateType": "dateType",
}


@pytest.fixture(scope="module")
def xml_schema():
    return xmlschema.XMLSchema(str(SCHEMAS / "metadata.xsd"))


@pytest.fixture(scope="module")
def json_validator():
    schema = json.loads((SCHEMAS / "datacite_4.3_schema.json").read_text())
    # The stored schema describes the metadata block. A landing page's `url` is a sibling
    # attribute of it in DataCite's JSON, so it is allowed here as an absolute address.
    schema["properties"]["url"] = {"type": "string", "pattern": "^https?://"}
    for definition, name in CLOSED_LISTS.items():
        include = fromstring(
            (SCHEMAS / "include" / f"datacite-{name}-v4.xsd").read_text()
        )
        schema["definitions"][definition]["enum"] = [
            e.get("value") for e in include.iter(f"{XS}enumeration")
        ]
    return validators.validator_for(schema)(schema)


@pytest.fixture(scope="module")
def seeded(django_db_setup, django_db_blocker, tmp_path_factory):
    """Write the development data behind the four overview pages once per module."""
    with (
        override_settings(MEDIA_ROOT=str(tmp_path_factory.mktemp("media"))),
        django_db_blocker.unblock(),
        transaction.atomic(),
    ):
        call_command("seed_overviews", verbosity=0)
        yield
        transaction.set_rollback(True)


def a_request():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    request.site = Site.objects.get_current()
    return request


def citation_of(record):
    """The citation the record's own page gives, from its overview."""
    request = a_request()
    model = next(m for m in OVERVIEWS if isinstance(record, m))
    plugin = OVERVIEWS[model]()
    plugin.registered_model = model
    plugin.setup(request, uuid=record.uuid)
    return plugin.get_context_data()["citation"]["work"]


def values_of_json(data):
    return {
        "identifier": data["identifiers"][0]["identifier"],
        "identifierType": data["identifiers"][0]["identifierType"],
        "creators": [c["name"] for c in data["creators"]],
        "titles": [t["title"] for t in data["titles"]],
        "publisher": data["publisher"],
        "year": data["publicationYear"],
        "types": (
            data["types"]["resourceTypeGeneral"],
            data["types"]["resourceType"],
        ),
        "contributors": sorted(
            (c["name"], c["contributorType"]) for c in data.get("contributors", [])
        ),
        "alternates": sorted(
            a["alternateIdentifier"] for a in data.get("alternateIdentifiers", [])
        ),
    }


def values_of_xml(root):
    def texts(path):
        return [e.text for e in root.findall(path, NS)]

    identifier = root.find("d:identifier", NS)
    resource_type = root.find("d:resourceType", NS)
    return {
        "identifier": identifier.text,
        "identifierType": identifier.get("identifierType"),
        "creators": texts("d:creators/d:creator/d:creatorName"),
        "titles": texts("d:titles/d:title"),
        "publisher": root.find("d:publisher", NS).text,
        "year": root.find("d:publicationYear", NS).text,
        "types": (resource_type.get("resourceTypeGeneral"), resource_type.text),
        "contributors": sorted(
            (c.find("d:contributorName", NS).text, c.get("contributorType"))
            for c in root.findall("d:contributors/d:contributor", NS)
        ),
        "alternates": sorted(texts("d:alternateIdentifiers/d:alternateIdentifier")),
    }


def every_record():
    return [
        record
        for model in (Project, Dataset, Sample, Measurement)
        for record in getattr(model, "all_objects", model.objects).all()
    ]


@pytest.mark.slow
@pytest.mark.django_db
@pytest.mark.usefixtures("seeded")
class TestDevelopmentData:
    def test_every_record_is_valid_in_both_formats_and_the_two_agree(
        self, xml_schema, json_validator
    ):
        records = every_record()
        failures = []
        for record in records:
            writer = DataCite(record, a_request())
            data = json.loads(writer.to_json())
            xml = writer.to_xml()
            problems = [e.message for e in json_validator.iter_errors(data)]
            problems += [str(e.reason) for e in xml_schema.iter_errors(xml)]
            if not problems and values_of_json(data) != values_of_xml(fromstring(xml)):
                problems.append("the JSON and the XML differ")
            if problems:
                failures.append(f"{type(record).__name__} {record.pk}: {problems[:3]}")

        assert len(records) > 10
        assert not failures


@pytest.mark.django_db
class TestLandingPageUrl:
    @pytest.fixture
    def records(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        sample = RockSampleFactory(dataset=dataset)
        return [
            ProjectFactory(visibility=Visibility.PUBLIC),
            dataset,
            sample,
            XRFMeasurementFactory(dataset=dataset, sample=sample),
        ]

    def test_every_record_gives_its_page_as_url(self, records):
        for record in records:
            data = DataCite(record, a_request()).data

            assert data["url"] == f"http://testserver{record.get_absolute_url()}"

    def test_the_permalink_stays_a_variant_form(self, records):
        for record in records:
            data = DataCite(record, a_request()).data

            assert {
                "relatedIdentifier": DataCite(record, a_request()).permalink,
                "relatedIdentifierType": "URL",
                "relationType": "IsVariantFormOf",
            } in data["relatedIdentifiers"]

    def test_the_xml_has_no_url_element(self, records):
        for record in records:
            xml = DataCite(record, a_request()).to_xml()

            assert "<url>" not in xml


@pytest.mark.django_db
class TestPeople:
    @pytest.mark.parametrize("factory", [PersonFactory, OrganizationFactory])
    def test_a_person_or_organization_is_valid_as_a_creator(
        self, factory, json_validator
    ):
        creator = DataCite(factory(), a_request()).data
        record = {
            "identifiers": [{"identifier": "10.1234/x", "identifierType": "DOI"}],
            "creators": [creator],
            "titles": [{"title": "A title"}],
            "publisher": "A publisher",
            "publicationYear": "2024",
            "types": {"resourceTypeGeneral": "Dataset", "resourceType": "Dataset"},
            "schemaVersion": "http://datacite.org/schema/kernel-4",
        }

        assert not list(json_validator.iter_errors(record))

    def test_a_person_has_no_xml(self):
        with pytest.raises(ValueError, match="no DataCite XML"):
            DataCite(PersonFactory(), a_request()).to_xml()

    def test_no_output_carries_an_email_address(self):
        person = PersonFactory(email="private.person@example.org")
        project = ProjectFactory(funding=None)
        Contribution.add_to(person, project, roles=[CREATOR])

        written = [
            DataCite(person, a_request()).to_json(),
            DataCite(project, a_request()).to_json(),
            DataCite(project, a_request()).to_xml(),
        ]

        assert not any("private.person@example.org" in text for text in written)

    def test_a_withheld_name_is_the_placeholder(self):
        person = PersonFactory(last_name="Quillfeather", first_name="Ada")
        project = ProjectFactory(funding=None)
        Contribution.add_to(person, project, roles=[CREATOR])
        Withholding(person).withhold(by=PersonFactory())

        written = DataCite(project, a_request()).to_json()

        assert str(WITHHELD_NAME) in written
        assert "Quillfeather" not in written


@pytest.mark.django_db
class TestCitation:
    @pytest.mark.parametrize("factory", [ProjectFactory, DatasetFactory])
    def test_creators_year_and_publisher_are_the_citations(self, factory):
        record = factory(visibility=Visibility.PUBLIC)
        Contribution.add_to(PersonFactory(), record, roles=[CREATOR])
        Contribution.add_to(OrganizationFactory(), record, roles=[CREATOR])
        work = citation_of(record)

        data = DataCite(record, a_request()).data

        assert len(work.authors) == len(data["creators"]) == 2
        assert {c["name"] for c in data["creators"]} == {
            c.contributor.name for c in record.contributors.all()
        }
        assert data["publicationYear"] == str(work.year)
        assert data["publisher"] == work.publisher

    def test_a_project_credited_to_a_person_and_an_organization_gives_both(self):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        person = PersonFactory()
        organization = OrganizationFactory()
        project.add_contributor(person, with_roles=[CREATOR])
        project.add_contributor(organization, with_roles=[CREATOR])

        data = DataCite(project, a_request()).data

        assert {c["name"]: c["nameType"] for c in data["creators"]} == {
            person.name: "Personal",
            organization.name: "Organizational",
        }

    def test_a_doi_is_the_identifier(self):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        ProjectIdentifierFactory(related=project, value="10.1234/example")

        data = DataCite(project, a_request()).data

        assert data["identifiers"] == [
            {"identifier": "10.1234/example", "identifierType": "DOI"}
        ]
        assert "alternateIdentifiers" not in data

    def test_with_no_doi_the_permalink_is_the_identifier_as_a_url(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)

        data = DataCite(dataset, a_request()).data

        assert data["identifiers"] == [
            {
                "identifier": f"http://testserver/{dataset.uuid}/",
                "identifierType": "URL",
            }
        ]

    def test_a_sample_whose_citation_names_nobody_is_credited_to_its_datasets_creators(
        self,
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        creator = PersonFactory()
        Contribution.add_to(creator, dataset, roles=[CREATOR])
        sample = RockSampleFactory(dataset=dataset)
        assert citation_of(sample).authors == []

        data = DataCite(sample, a_request()).data

        assert [c["name"] for c in data["creators"]] == [creator.name]


@pytest.mark.django_db
class TestWhatTheRecordCarries:
    def test_a_datasets_other_identifiers_and_its_other_roles_are_carried(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        DatasetIdentifierFactory(related=dataset, value="10.1234/example")
        curator = PersonFactory()
        Contribution.add_to(
            curator, dataset, roles=[f"{CONTRIBUTOR_ROLES}/data-curator"]
        )
        Contribution.add_to(PersonFactory(), dataset, roles=[CREATOR])

        data = DataCite(dataset, a_request()).data

        assert [(c["name"], c["contributorType"]) for c in data["contributors"]] == [
            (curator.name, "DataCurator")
        ]
        assert data["identifiers"][0]["identifier"] == "10.1234/example"

    def test_a_datasets_dates_carry_datacites_types_and_one_collected_range(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        DatasetDateFactory(
            related=dataset, type=f"{DATE_TYPES}/available", value="2024-05-01"
        )
        DatasetDateFactory(
            related=dataset, type=DatasetDate.START_TYPE, value="2020-01-01"
        )
        DatasetDateFactory(
            related=dataset, type=DatasetDate.END_TYPE, value="2020-02-01"
        )

        data = DataCite(dataset, a_request()).data

        assert sorted((d["dateType"], d["date"]) for d in data["dates"]) == [
            ("Available", "2024-05-01"),
            ("Collected", "2020-01-01/2020-02-01"),
        ]

    def test_only_a_dataset_gives_its_file_format_and_a_version(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)

        by_dataset = DataCite(dataset, a_request()).data
        by_project = DataCite(project, a_request()).data

        assert by_dataset["formats"] == ["csv"]
        assert by_dataset["version"] == "1.0"
        assert "formats" not in by_project
        assert "version" not in by_project

    def test_a_datasets_recorded_version_is_given(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        dataset.version = "2.1"

        assert DataCite(dataset, a_request()).data["version"] == "2.1"

    def test_a_name_with_only_a_literal_is_a_creator_by_that_literal(self):
        assert DataCite.named(CitedName(literal="Geological Survey")) == {
            "name": "Geological Survey"
        }
        assert DataCite.named(CitedName(family="Curie", given="Marie")) == {
            "name": "Curie, Marie",
            "nameType": "Personal",
            "givenName": "Marie",
            "familyName": "Curie",
        }

    def test_a_sample_is_a_physical_object_of_its_sample_type(self):
        sample = RockSampleFactory(dataset=DatasetFactory(visibility=Visibility.PUBLIC))

        types = DataCite(sample, a_request()).data["types"]

        assert types == {
            "resourceTypeGeneral": "PhysicalObject",
            "resourceType": str(type(sample)._meta.verbose_name),
        }

    def test_a_measurement_is_a_dataset_of_its_measurement_type(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        measurement = XRFMeasurementFactory(
            dataset=dataset, sample=RockSampleFactory(dataset=dataset)
        )

        types = DataCite(measurement, a_request()).data["types"]

        assert types == {
            "resourceTypeGeneral": "Dataset",
            "resourceType": str(type(measurement)._meta.verbose_name),
        }


@pytest.mark.django_db
class TestLocationAndDataset:
    """A sample or measurement gives its own location and the dataset it is part of."""

    @pytest.fixture
    def dataset(self):
        return DatasetFactory(visibility=Visibility.PUBLIC)

    @staticmethod
    def check_valid(writer, xml_schema, json_validator):
        data = json.loads(writer.to_json())
        xml = writer.to_xml()
        assert [e.message for e in json_validator.iter_errors(data)] == []
        assert [str(e.reason) for e in xml_schema.iter_errors(xml)] == []
        return data, fromstring(xml)

    def test_a_sample_with_a_location_gives_it_as_a_point_in_both_formats(
        self, dataset, xml_schema, json_validator
    ):
        sample = RockSampleFactory(
            dataset=dataset,
            location=Point(10.5, 52.25, srid=4326),
            location_uncertainty=30,
        )

        data, root = self.check_valid(
            DataCite(sample, a_request()), xml_schema, json_validator
        )

        assert data["geoLocations"] == [
            {"geoLocationPoint": {"pointLongitude": 10.5, "pointLatitude": 52.25}}
        ]
        point = root.find("d:geoLocations/d:geoLocation/d:geoLocationPoint", NS)
        assert point.find("d:pointLongitude", NS).text == "10.5"
        assert point.find("d:pointLatitude", NS).text == "52.25"

    def test_a_sample_with_no_location_gives_none(
        self, dataset, xml_schema, json_validator
    ):
        sample = RockSampleFactory(dataset=dataset, location=None)

        data, root = self.check_valid(
            DataCite(sample, a_request()), xml_schema, json_validator
        )

        assert "geoLocations" not in data
        assert root.find("d:geoLocations", NS) is None

    def test_a_measurement_gives_its_own_location(
        self, dataset, xml_schema, json_validator
    ):
        measurement = XRFMeasurementFactory(
            dataset=dataset,
            sample=RockSampleFactory(dataset=dataset),
            location=Point(-3.0, 40.0, srid=4326),
        )

        data, root = self.check_valid(
            DataCite(measurement, a_request()), xml_schema, json_validator
        )

        assert data["geoLocations"] == [
            {"geoLocationPoint": {"pointLongitude": -3.0, "pointLatitude": 40.0}}
        ]
        assert root.find("d:geoLocations/d:geoLocation/d:geoLocationPoint", NS)

    def test_a_measurement_never_borrows_its_samples_location(self, dataset):
        sample = RockSampleFactory(
            dataset=dataset, location=Point(10.5, 52.25, srid=4326)
        )
        measurement = XRFMeasurementFactory(
            dataset=dataset, sample=sample, location=None
        )

        assert "geoLocations" not in DataCite(measurement, a_request()).data

    @pytest.mark.parametrize("kind", ["sample", "measurement"])
    def test_a_record_is_part_of_its_dataset_by_the_datasets_permalink(
        self, kind, dataset, xml_schema, json_validator
    ):
        record = self.record_of(kind, dataset)

        data, root = self.check_valid(
            DataCite(record, a_request()), xml_schema, json_validator
        )

        assert {
            "relatedIdentifier": f"http://testserver/{dataset.uuid}/",
            "relatedIdentifierType": "URL",
            "relationType": "IsPartOf",
        } in data["relatedIdentifiers"]
        parts = [
            (e.text, e.get("relatedIdentifierType"))
            for e in root.findall("d:relatedIdentifiers/d:relatedIdentifier", NS)
            if e.get("relationType") == "IsPartOf"
        ]
        assert parts == [(f"http://testserver/{dataset.uuid}/", "URL")]

    @pytest.mark.parametrize("kind", ["sample", "measurement"])
    def test_a_record_is_part_of_its_dataset_by_the_datasets_doi_when_it_has_one(
        self, kind, dataset, xml_schema, json_validator
    ):
        DatasetIdentifierFactory(related=dataset, value="10.1234/example")
        record = self.record_of(kind, dataset)

        data = self.check_valid(
            DataCite(record, a_request()), xml_schema, json_validator
        )[0]

        assert {
            "relatedIdentifier": "10.1234/example",
            "relatedIdentifierType": "DOI",
            "relationType": "IsPartOf",
        } in data["relatedIdentifiers"]

    def test_a_dataset_with_no_project_is_part_of_nothing(self, dataset):
        dataset.project = None
        dataset.save()

        relations = DataCite(dataset, a_request()).data["relatedIdentifiers"]

        assert [r["relationType"] for r in relations] == ["IsVariantFormOf"]

    def test_contributor_types_follow_the_roles_and_other_has_no_type_of_its_own(
        self, dataset, xml_schema, json_validator
    ):
        sample = RockSampleFactory(dataset=dataset)
        collector = PersonFactory()
        preparer = PersonFactory()
        Contribution.add_to(
            collector, sample, roles=[f"{CONTRIBUTOR_ROLES}/data-collector"]
        )
        Contribution.add_to(
            preparer, sample, roles=[f"{CONTRIBUTOR_ROLES}/preparation"]
        )

        data, root = self.check_valid(
            DataCite(sample, a_request()), xml_schema, json_validator
        )

        assert sorted(
            (c["name"], c["contributorType"]) for c in data["contributors"]
        ) == sorted([(collector.name, "DataCollector"), (preparer.name, "Other")])
        assert sorted(
            c.get("contributorType")
            for c in root.findall("d:contributors/d:contributor", NS)
        ) == ["DataCollector", "Other"]

    @staticmethod
    def record_of(kind, dataset):
        sample = RockSampleFactory(dataset=dataset)
        if kind == "sample":
            return sample
        return XRFMeasurementFactory(dataset=dataset, sample=sample)


@pytest.mark.django_db
class TestRegisteredFormats:
    def test_datacite_is_on_all_six_kinds_and_its_xml_on_the_four_works(self):
        person = PersonFactory()
        project = ProjectFactory(funding=None)

        assert formats.get("datacite") in formats.for_record(person)
        assert formats.get("datacite-xml") not in formats.for_record(person)
        assert formats.get("datacite") in formats.for_record(project)
        assert formats.get("datacite-xml") in formats.for_record(project)
        assert (
            formats.by_media_type("application/vnd.datacite.datacite+xml").key
            == "datacite-xml"
        )

    def test_the_writers_give_the_text_of_the_formats(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        request = a_request()

        as_json = formats.get("datacite").writer(dataset, request)
        as_xml = formats.get("datacite-xml").writer(dataset, request)

        assert json.loads(as_json)["titles"] == [{"title": dataset.name}]
        assert fromstring(as_xml).find("d:titles/d:title", NS).text == dataset.name


@pytest.mark.django_db
class TestCreditsReadAsTheBaseClass:
    @pytest.mark.parametrize("write", ["to_json", "to_xml"])
    @pytest.mark.parametrize("role", [CREATOR, f"{CONTRIBUTOR_ROLES}/editor"])
    def test_a_credit_read_as_the_base_class_names_the_person(self, write, role):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        person = PersonFactory()
        ContributorIdentifierFactory(related=person)
        project.add_contributor(person, with_roles=[role])
        record = Project.objects.prefetch_related(
            Prefetch("contributors", Contribution.objects.select_related("contributor"))
        ).get(pk=project.pk)
        assert type(record.contributors.all()[0].contributor) is Contributor

        assert person.name in getattr(DataCite(record, a_request()), write)()


@pytest.mark.django_db
class TestRelatedRecords:
    """A record names the records around it, as far as the reader may open them."""

    @staticmethod
    def related(record, relation, request=None):
        data = DataCite(record, request or a_request()).data
        return [
            (r["relatedIdentifier"], r["relatedIdentifierType"])
            for r in data["relatedIdentifiers"]
            if r["relationType"] == relation
        ]

    def test_a_dataset_names_its_project_by_the_projects_permalink(
        self, xml_schema, json_validator
    ):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, project=project)

        writer = DataCite(dataset, a_request())

        assert self.related(dataset, "IsPartOf") == [
            (f"http://testserver/{project.uuid}/", "URL")
        ]
        data = json.loads(writer.to_json())
        assert [e.message for e in json_validator.iter_errors(data)] == []
        assert [str(e.reason) for e in xml_schema.iter_errors(writer.to_xml())] == []

    def test_a_dataset_names_its_project_by_the_projects_doi_when_it_has_one(self):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        ProjectIdentifierFactory(related=project, value="10.1234/project")
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, project=project)

        assert self.related(dataset, "IsPartOf") == [("10.1234/project", "DOI")]

    def test_a_private_project_is_not_named_to_a_reader_who_may_not_open_it(self):
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, project=project)

        assert self.related(dataset, "IsPartOf") == []

    def test_a_measurement_names_its_sample_when_the_reader_may_open_it(
        self, xml_schema, json_validator
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=dataset)
        measurement = XRFMeasurementFactory(dataset=dataset, sample=sample)

        writer = DataCite(measurement, a_request())

        assert self.related(measurement, "IsDerivedFrom") == [
            (f"http://testserver/{sample.uuid}/", "URL")
        ]
        data = json.loads(writer.to_json())
        assert [e.message for e in json_validator.iter_errors(data)] == []
        assert [str(e.reason) for e in xml_schema.iter_errors(writer.to_xml())] == []

    def test_a_measurement_names_its_sample_by_the_samples_igsn_when_it_has_one(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=dataset)
        SampleIdentifierFactory(related=sample, type=IGSN, value="10.1234/sample")
        measurement = XRFMeasurementFactory(dataset=dataset, sample=sample)

        assert self.related(measurement, "IsDerivedFrom") == [("10.1234/sample", "DOI")]

    def test_a_measurement_never_names_a_sample_the_reader_may_not_open(self):
        sample = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PRIVATE)
        )
        measurement = XRFMeasurementFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC), sample=sample
        )

        assert self.related(measurement, "IsDerivedFrom") == []

    def test_a_sample_and_a_dataset_name_no_sample(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        sample = RockSampleFactory(dataset=dataset)

        assert self.related(sample, "IsDerivedFrom") == []
        assert self.related(dataset, "IsDerivedFrom") == []


@pytest.mark.django_db
class TestCreditOfAMeasurement:
    def test_a_measurement_with_nobody_cited_is_credited_to_its_datasets_creators(
        self,
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        creator = PersonFactory()
        Contribution.add_to(creator, dataset, roles=[CREATOR])
        measurement = XRFMeasurementFactory(
            dataset=dataset, sample=RockSampleFactory(dataset=dataset)
        )
        assert citation_of(measurement).authors == []

        data = DataCite(measurement, a_request()).data

        assert [c["name"] for c in data["creators"]] == [creator.name]

    def test_it_is_unavailable_only_when_the_dataset_has_no_creators_either(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        measurement = XRFMeasurementFactory(
            dataset=dataset, sample=RockSampleFactory(dataset=dataset)
        )

        data = DataCite(measurement, a_request()).data

        assert data["creators"] == [{"name": "(:unav)"}]
