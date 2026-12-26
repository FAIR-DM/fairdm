"""schema.org JSON-LD: one writer for six kinds, and the page head carries it."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.test import RequestFactory
from django.utils.text import capfirst

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Contribution
from fairdm.contrib.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
)
from fairdm.contrib.formats.registry import KINDS, formats
from fairdm.contrib.formats.writers import jsonld, overview_of
from fairdm.core.dataset.models import DatasetDate
from fairdm.core.vocabularies import (
    ABSTRACT,
    CONTRIBUTOR_ROLES,
    DESCRIPTION_TYPES,
    collection_members,
)
from fairdm.factories import (
    ContributionFactory,
    DatasetDateFactory,
    DatasetDescriptionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility

CREATOR = f"{CONTRIBUTOR_ROLES}/creator"


TESTS = Path(__file__).resolve().parents[3]
SCHEMA_ORG_CONTEXT = TESTS / "fixtures" / "vendor" / "schemaorg-context.jsonld"


@pytest.fixture
def schema_org_context(monkeypatch):
    """Serve schema.org's JSON-LD context from a file, and refuse any other fetch.

    ``rdflib`` fetches a document's remote ``@context`` while parsing, so a test that
    parses without this needs schema.org to be reachable. A missing file fails the
    test.
    """
    from rdflib.plugins.shared.jsonld import context as rdflib_context

    assert SCHEMA_ORG_CONTEXT.is_file(), f"{SCHEMA_ORG_CONTEXT} is missing"

    def from_file(source, *args, **kwargs):
        if str(source).rstrip("/") in {"https://schema.org", "http://schema.org"}:
            return json.loads(SCHEMA_ORG_CONTEXT.read_text()), None
        raise AssertionError(f"Parsing tried to fetch {source}")

    monkeypatch.setattr(rdflib_context, "source_to_json", from_file)


def a_request(user=None):
    request = RequestFactory().get("/")
    request.user = user or AnonymousUser()
    request.site = Site.objects.get_current()
    return request


def written(record, user=None):
    return json.loads(jsonld.write(record, a_request(user)))


def beyond_the_creators(record):
    """The last role the record's type offers, one that is not a creator's."""
    return collection_members(record.CONTRIBUTOR_ROLES)[-1].uri


def credited(record, role=None, **name):
    """Credit a new person on the record, by default under its type's first role."""
    role = role or collection_members(record.CONTRIBUTOR_ROLES)[0].uri
    person = PersonFactory(email=f"private-{uuid4().hex}@example.org", **name)
    Contribution.add_to(person, record, roles=[role])
    return person


@pytest.fixture
def every_kind(db):
    """One public record of each of the six kinds, with a person credited on each."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = RockSampleFactory(dataset=dataset, name="Basalt cobble")
    measurement = XRFMeasurementFactory(dataset=dataset, sample=sample)
    project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
    records = {
        "project": project,
        "dataset": dataset,
        "sample": sample,
        "measurement": measurement,
        "person": PersonFactory(email="private-person@example.org"),
        "organization": OrganizationFactory(),
    }
    for kind in ("project", "dataset", "sample", "measurement"):
        credited(records[kind])
    return records


@pytest.mark.django_db
class TestRegistration:
    def test_jsonld_is_registered_for_every_kind_as_schema_org(self):
        entry = formats.get("jsonld")

        assert entry.media_type == "application/ld+json"
        assert entry.profile == "https://schema.org/"
        assert entry.kinds == KINDS
        assert entry.writer is jsonld.write

    def test_json_is_registered_for_every_kind(self):
        entry = formats.get("json")

        assert entry.media_type == "application/json"
        assert entry.kinds == KINDS


@pytest.mark.django_db
class TestEachKind:
    @pytest.mark.parametrize("kind", KINDS)
    def test_it_is_schema_org_json_ld(self, every_kind, kind):
        data = written(every_kind[kind])

        assert "schema.org" in json.dumps(data["@context"])
        assert data["@type"]
        assert data["name"]

    @pytest.mark.parametrize("kind", KINDS)
    def test_it_carries_no_email_address(self, every_kind, kind):
        text = jsonld.write(every_kind[kind], a_request())

        assert "@example.org" not in text

    def test_each_kind_has_its_schema_org_type(self, every_kind):
        types = {kind: written(record)["@type"] for kind, record in every_kind.items()}

        assert types == {
            "project": "ResearchProject",
            "dataset": "Dataset",
            "sample": "Thing",
            "measurement": "Dataset",
            "person": "Person",
            "organization": "Organization",
        }

    def test_it_parses_as_json_ld(self, every_kind, schema_org_context):
        from rdflib import Graph

        for record in every_kind.values():
            graph = Graph()
            graph.parse(data=jsonld.write(record, a_request()), format="json-ld")

            assert len(graph) > 0


@pytest.mark.django_db
class TestSampleAndMeasurement:
    def test_a_sample_is_a_thing_with_its_sample_type(self, every_kind):
        sample = every_kind["sample"]

        data = written(sample)

        assert data["@type"] == "Thing"
        real = sample.get_real_instance()
        assert data["additionalType"] == capfirst(str(type(real)._meta.verbose_name))
        assert data["name"] == "Basalt cobble"
        assert data["isPartOf"]["@type"] == "Dataset"
        assert data["isPartOf"]["name"] == sample.dataset.name

    def test_a_measurement_is_a_dataset_with_its_measurement_type_as_technique(
        self, every_kind
    ):
        measurement = every_kind["measurement"]

        data = written(measurement)

        assert data["@type"] == "Dataset"
        real = measurement.get_real_instance()
        assert data["measurementTechnique"] == capfirst(
            str(type(real)._meta.verbose_name)
        )
        assert "additionalType" not in data
        assert data["isPartOf"]["name"] == measurement.dataset.name

    def test_a_sample_names_the_people_its_citation_names(self, every_kind):
        sample = every_kind["sample"]
        credited(
            sample,
            f"{CONTRIBUTOR_ROLES}/collection",
            last_name="Quillfeather",
            first_name="Ada",
        )

        data = written(sample)

        assert "Quillfeather" in json.dumps(data.get("creator"))


@pytest.fixture
def full_dataset(db):
    """A public dataset with an abstract, a keyword, dates, creators and a curator."""
    from controlled_vocabularies.models import Record

    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    DatasetDescriptionFactory(related=dataset, type=ABSTRACT, value="About rocks.")
    dataset.keywords.add(
        Record.objects.filter(
            scheme__uri=CONTRIBUTOR_ROLES, type=Record.Type.CONCEPT
        ).first()
    )
    DatasetDateFactory(related=dataset, type=DatasetDate.START_TYPE, value="2020-01-01")
    DatasetDateFactory(related=dataset, type=DatasetDate.END_TYPE, value="2020-02-01")
    credited(dataset, last_name="Curie", first_name="Marie")
    Contribution.add_to(OrganizationFactory(name="Survey"), dataset, roles=[CREATOR])
    credited(dataset, f"{CONTRIBUTOR_ROLES}/data-curator", last_name="Noether")
    return dataset


@pytest.mark.django_db
class TestADatasetThatHasEverything:
    def test_it_is_free_to_access_licensed_and_described(self, full_dataset):
        data = written(full_dataset)

        assert data["isAccessibleForFree"] is True
        assert data["license"] == (
            full_dataset.license.canonical_url or full_dataset.license.name
        )
        assert data["description"] == "About rocks."
        assert len(data["keywords"]) == 1

    def test_its_creators_are_the_cited_people_and_organizations_only(
        self, full_dataset
    ):
        data = written(full_dataset)

        by_type = {c["@type"]: c for c in data["creator"]}
        assert len(data["creator"]) == 2
        assert by_type["Organization"]["name"] == "Survey"
        assert (by_type["Person"]["givenName"], by_type["Person"]["familyName"]) == (
            "Marie",
            "Curie",
        )
        assert "Noether" not in json.dumps(data["creator"])

    def test_its_collection_dates_are_one_range_open_at_a_missing_end(
        self, full_dataset
    ):
        assert written(full_dataset)["temporalCoverage"] == "2020-01-01/2020-02-01"

        full_dataset.dates.filter(type_id=DatasetDate.END_TYPE).delete()

        assert written(full_dataset)["temporalCoverage"] == "2020-01-01/.."

    def test_it_names_its_project_and_the_catalogue_that_holds_it(self, full_dataset):
        data = written(full_dataset)

        assert data["isPartOf"]["@type"] == "ResearchProject"
        assert data["isPartOf"]["name"] == full_dataset.project.name
        assert data["includedInDataCatalog"] == {
            "@type": "DataCatalog",
            "name": Site.objects.get_current().name,
        }


@pytest.mark.django_db
class TestWhatASampleAndAProjectCarry:
    def test_a_samples_other_note_is_its_description(self, every_kind):
        from fairdm.factories import SampleDescriptionFactory

        sample = every_kind["sample"]
        assert "description" not in written(sample)
        SampleDescriptionFactory(
            related=sample, type=f"{DESCRIPTION_TYPES}/other", value="Found loose."
        )

        assert written(sample)["description"] == "Found loose."

    def test_a_project_names_its_abstract(self, every_kind):
        from fairdm.factories import ProjectDescriptionFactory

        project = every_kind["project"]
        ProjectDescriptionFactory(related=project, type=ABSTRACT, value="A study.")

        assert written(project)["description"] == "A study."


@pytest.mark.django_db
class TestAProjectsPeople:
    def test_its_creators_are_the_cited_creators_and_the_rest_contribute(
        self, every_kind
    ):
        project = every_kind["project"]
        Contribution.add_to(
            OrganizationFactory(name="Survey"), project, roles=[CREATOR]
        )
        credited(project, beyond_the_creators(project), last_name="Noether")
        uncited = PersonFactory(last_name="Hidden", email="hidden@example.org")
        contribution = Contribution.add_to(uncited, project, roles=[CREATOR])
        contribution.in_citation = False
        contribution.save()

        data = written(project)

        assert len(data["creator"]) == 2
        assert "Survey" in [c["name"] for c in data["creator"]]
        assert "Noether" not in json.dumps(data["creator"])
        assert sorted(c["familyName"] for c in data["contributor"]) == [
            "Hidden",
            "Noether",
        ]

    def test_it_names_the_publisher_its_citation_names(self, every_kind):
        project = every_kind["project"]

        data = written(project)

        assert data["publisher"] == {
            "@type": "Organization",
            "name": Site.objects.get_current().name,
        }

    def test_the_creators_are_the_citations_authors(self, every_kind):
        project = every_kind["project"]
        Contribution.add_to(
            OrganizationFactory(name="Survey"), project, roles=[CREATOR]
        )
        request = a_request()

        work = overview_of(project, request).get_context_data()["citation"]["work"]

        creators = [
            c.get("name") or c["familyName"] for c in written(project)["creator"]
        ]
        assert len(creators) == len(work.authors)

    def test_it_names_no_creator_when_nobody_is_credited(self, db):
        project = ProjectFactory(visibility=Visibility.PUBLIC)

        data = written(project)

        assert "creator" not in data


@pytest.mark.django_db
class TestPublicUnpublishedDataset:
    def test_it_names_its_variables_to_the_team_and_gives_no_values(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        sample = RockSampleFactory(dataset=dataset, name="Hidden basalt")
        measurement = XRFMeasurementFactory(dataset=dataset, sample=sample)
        member = UserFactory()
        ContributionFactory(
            content_object=dataset, contributor=member, level=ContributionLevel.VIEW
        )

        data = written(dataset, member)
        text = json.dumps(data)

        assert data["@type"] == "Dataset"
        assert data["variableMeasured"]
        assert "Hidden basalt" not in text
        assert str(measurement.concentration_ppm) not in text

    def test_a_visitor_gets_no_variables(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)
        sample = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=sample)

        assert "variableMeasured" not in written(dataset)


@pytest.mark.django_db
class TestWithheldName:
    def test_a_withheld_name_is_the_placeholder(self):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        person = credited(project, last_name="Quillfeather", first_name="Ada")
        Withholding(person).withhold(by=PersonFactory())

        text = jsonld.write(project, a_request())

        assert str(WITHHELD_NAME) in text
        assert "Quillfeather" not in text

    def test_a_withheld_person_is_the_placeholder(self):
        person = PersonFactory(last_name="Quillfeather", first_name="Ada")
        Withholding(person).withhold(by=PersonFactory())

        text = jsonld.write(person, a_request())

        assert str(WITHHELD_NAME) in text
        assert "Quillfeather" not in text


@pytest.mark.django_db
class TestPageHead:
    @pytest.mark.parametrize("kind", KINDS)
    def test_the_head_script_is_the_formats_output(self, client, every_kind, kind):
        record = every_kind[kind]

        response = client.get(record.get_absolute_url())
        page = BeautifulSoup(response.content, "html.parser")
        script = page.head.find("script", type="application/ld+json")

        assert response.status_code == 200
        assert json.loads(script.string) == json.loads(
            jsonld.write(record, response.wsgi_request)
        )


@pytest.mark.django_db
class TestChangingTheDescription:
    def test_a_subclass_changes_how_a_dataset_is_described(
        self, every_kind, monkeypatch
    ):
        class Renamed(jsonld.JsonLd):
            def dataset_data(self):
                data = super().dataset_data()
                data["name"] = "A portal's own name"
                return data

        before = written(every_kind["dataset"])["name"]
        monkeypatch.setattr(jsonld, "JsonLd", Renamed)

        assert written(every_kind["dataset"])["name"] == "A portal's own name"
        assert before != "A portal's own name"


@pytest.fixture
def people(db):
    """A person with an ORCID iD and an affiliation, and where they work."""
    from fairdm.factories import AffiliationFactory, ContributorIdentifierFactory

    person = PersonFactory(email="private-orcid@example.org")
    ContributorIdentifierFactory(related=person, value="0000-0002-1825-0097")
    organization = OrganizationFactory(name="Survey Institute")
    AffiliationFactory(person=person, organization=organization, is_primary=True)
    return person


def address_of(record):
    return f"http://testserver{record.get_absolute_url()}"


@pytest.mark.django_db
class TestTheRecordsOwnAddress:
    @pytest.mark.parametrize(
        "kind",
        ["project", "dataset", "sample", "measurement", "person", "organization"],
    )
    def test_every_kind_gives_its_page_address_as_id_and_url(self, every_kind, kind):
        record = every_kind[kind]

        data = written(record)

        assert data["@id"] == data["url"] == address_of(record)

    def test_a_persons_orcid_iD_is_the_same_as_the_page(self, every_kind, people):
        data = written(people)

        assert data["@id"] == address_of(people)
        assert "https://orcid.org/0000-0002-1825-0097" in data["sameAs"]


@pytest.mark.django_db
class TestThePeopleOfARecord:
    @pytest.mark.parametrize("kind", ["dataset", "sample", "measurement"])
    def test_a_creator_carries_the_orcid_iD_and_the_affiliation(
        self, every_kind, people, kind
    ):
        record = every_kind[kind]
        role = {
            "dataset": CREATOR,
            "sample": f"{CONTRIBUTOR_ROLES}/collection",
            "measurement": f"{CONTRIBUTOR_ROLES}/measurement-collection",
        }[kind]
        Contribution.add_to(people, record, roles=[role])

        data = written(record)

        entry = next(c for c in data["creator"] if "@id" in c)
        assert entry["@id"] == "https://orcid.org/0000-0002-1825-0097"
        assert entry["affiliation"]["name"] == "Survey Institute"
        assert "email" not in entry

    @pytest.mark.parametrize("kind", ["dataset", "sample", "measurement"])
    def test_someone_credited_beyond_the_creators_is_a_contributor(
        self, every_kind, kind
    ):
        record = every_kind[kind]
        credited(record, beyond_the_creators(record), last_name="Noether")

        data = written(record)

        assert "Noether" in [c["familyName"] for c in data["contributor"]]
        assert "Noether" not in json.dumps(data.get("creator"))


@pytest.mark.django_db
class TestTheRecordsItBelongsTo:
    @pytest.mark.parametrize("kind", ["dataset", "sample", "measurement"])
    def test_it_names_its_publisher_as_the_citation_does(self, every_kind, kind):
        data = written(every_kind[kind])

        assert data["publisher"]["@type"] == "Organization"
        assert data["publisher"]["name"]

    def test_a_dataset_links_its_project_by_address(self, full_dataset):
        data = written(full_dataset)

        project = data["isPartOf"]
        assert project["@id"] == project["url"] == address_of(full_dataset.project)

    @pytest.mark.parametrize("kind", ["sample", "measurement"])
    def test_a_sample_and_a_measurement_link_their_dataset_by_address(
        self, every_kind, kind
    ):
        data = written(every_kind[kind])

        dataset = every_kind["dataset"]
        assert data["isPartOf"]["@id"] == address_of(dataset)

    def test_a_private_project_is_not_named_to_a_reader_who_may_not_open_it(
        self, full_dataset
    ):
        full_dataset.project.visibility = Visibility.PRIVATE
        full_dataset.project.save()

        assert "isPartOf" not in written(full_dataset)

    def test_a_sample_with_a_location_gives_it_as_its_spatial_coverage(
        self, every_kind
    ):
        from django.contrib.gis.geos import Point

        sample = every_kind["sample"]
        assert "spatialCoverage" not in written(sample)
        sample.location = Point(7.8, 48.9, srid=4326)
        sample.save()

        geo = written(sample)["spatialCoverage"]["geo"]

        assert (geo["latitude"], geo["longitude"]) == (48.9, 7.8)


@pytest.mark.django_db
class TestTheCostOfThePeople:
    def test_the_queries_do_not_grow_with_the_people_credited(self, every_kind, people):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        from fairdm.factories import AffiliationFactory, ContributorIdentifierFactory

        dataset = every_kind["dataset"]
        Contribution.add_to(people, dataset, roles=[CREATOR])
        written(dataset)

        with CaptureQueriesContext(connection) as one:
            written(dataset)
        for _ in range(3):
            person = credited(dataset)
            ContributorIdentifierFactory(related=person)
            AffiliationFactory(person=person, is_primary=True)
        with CaptureQueriesContext(connection) as several:
            written(dataset)

        assert len(several) == len(one)
