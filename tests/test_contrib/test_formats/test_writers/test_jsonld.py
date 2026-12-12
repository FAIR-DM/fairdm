"""schema.org JSON-LD: one writer for six kinds, and the page head carries its output."""

import json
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
from fairdm.contrib.formats.writers import jsonld
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility

CREATOR = f"{CONTRIBUTOR_ROLES}/creator"


def a_request(user=None):
    request = RequestFactory().get("/")
    request.user = user or AnonymousUser()
    request.site = Site.objects.get_current()
    return request


def written(record, user=None):
    return json.loads(jsonld.write(record, a_request(user)))


def credited(record, role=CREATOR, **name):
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
            "measurement": "Thing",
            "person": "Person",
            "organization": "Organization",
        }

    def test_it_parses_as_json_ld(self, every_kind):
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

    def test_a_measurement_is_a_thing_with_its_measurement_type(self, every_kind):
        measurement = every_kind["measurement"]

        data = written(measurement)

        assert data["@type"] == "Thing"
        real = measurement.get_real_instance()
        assert data["additionalType"] == capfirst(str(type(real)._meta.verbose_name))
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
