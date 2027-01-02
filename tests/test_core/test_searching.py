"""Tests for the one search every list, the site search and the API share."""

from types import SimpleNamespace

import pytest
from django.contrib.auth.models import AnonymousUser
from django.urls import reverse
from mvp.search import registry
from rest_framework.test import APIClient

from demo.factories import RockSampleFactory
from fairdm.contributors.models import Person
from fairdm.core.dataset.filters import DatasetFilter
from fairdm.core.project.filters import ProjectFilter
from fairdm.core.project.models import Project
from fairdm.core.sample.filters import SampleFilter
from fairdm.core.vocabularies import DESCRIPTION_TYPES
from fairdm.factories import (
    DatasetDescriptionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility
from tests.factories import ConcreteSampleFactory
from tests.registry_models.models import ConcreteSample

pytestmark = pytest.mark.django_db


def public_project(name, **fields):
    """Create a project everyone may open."""
    return ProjectFactory(name=name, visibility=Visibility.PUBLIC, **fields)


def names(records):
    """Return the names of the records, in the order given."""
    return [record.name for record in records]


def listed(filterset_class, queryset, term, **data):
    """Run a list's own filter set over the queryset and return its records in order."""
    filterset = filterset_class(data={"q": term, **data}, queryset=queryset)
    assert filterset.is_valid()
    return list(filterset.qs)


def kind_results(kind_name, term, user=None):
    """Return the records the site search finds of one kind, in order."""
    kind = registry.default_registry.kinds[kind_name]
    request = SimpleNamespace(user=user or AnonymousUser())
    return list(kind.find(term, request))


class TestMatchingWordsMistypedOrCutShort:
    @pytest.fixture
    def projects(self):
        # A portal ID is random letters and digits, and a search also reads it. Fixed
        # IDs keep a short term such as "lt" from finding a project by chance.
        return [
            public_project("Sediment cores of the northern lakes", uuid="P-0001"),
            public_project("Basalt flows", uuid="P-0002"),
        ]

    @pytest.mark.parametrize("term", ["sedim", "sedimnt", "SEDIMENT", "lakes cores"])
    def test_a_project_is_found_by_the_start_of_a_word_or_a_word_with_a_letter_wrong(
        self, projects, term
    ):
        found = listed(ProjectFilter, Project.all_objects.all(), term)

        assert names(found) == ["Sediment cores of the northern lakes"]

    def test_a_term_that_resembles_no_word_finds_nothing(self, projects):
        assert listed(ProjectFilter, Project.all_objects.all(), "quartzite") == []

    def test_a_short_term_still_matches_inside_a_word(self, projects):
        found = listed(ProjectFilter, Project.all_objects.all(), "lt")

        assert names(found) == ["Basalt flows"]

    def test_a_project_is_found_by_a_term_inside_its_portal_id(self):
        project = public_project("Unrelated", uuid="P-ltx-0003")

        assert project in listed(ProjectFilter, Project.all_objects.all(), "lt")

    def test_a_sample_is_found_by_its_local_id_cut_short(self):
        sample = ConcreteSampleFactory(
            name="Unrelated", local_id="CORE-0042", dataset=DatasetFactory()
        )

        assert sample in listed(SampleFilter, type(sample).all_objects.all(), "core-00")

    def test_an_identifier_one_letter_off_finds_no_other_record(self):
        dataset = DatasetFactory()
        ConcreteSampleFactory(name="One", local_id="ROCK-001", dataset=dataset)

        found = listed(SampleFilter, ConcreteSample.all_objects.all(), "ROCK-002")

        assert found == []

    def test_a_dataset_is_found_by_a_word_of_its_description_as_before(self):
        dataset = DatasetFactory(
            name="Dataset one",
            project=ProjectFactory(visibility=Visibility.PUBLIC),
            visibility=Visibility.PUBLIC,
        )
        DatasetDescriptionFactory(
            related=dataset,
            type_id=f"{DESCRIPTION_TYPES}/abstract",
            value="Cores from the fjord",
        )

        found = listed(DatasetFilter, type(dataset).objects.all(), "fjord")

        assert dataset in found


class TestClosestMatchesFirst:
    def test_a_list_puts_the_closest_match_ahead_of_a_name_that_sorts_first(self):
        public_project("Aa granitic gneiss")
        public_project("Granite")

        found = listed(ProjectFilter, Project.all_objects.all(), "granite")

        assert names(found) == ["Granite", "Aa granitic gneiss"]

    def test_records_that_match_equally_stay_in_the_lists_order(self):
        for name in ("c granite", "a granite", "b granite"):
            public_project(name)

        found = listed(ProjectFilter, Project.all_objects.all(), "granite")

        assert names(found) == ["a granite", "b granite", "c granite"]

    def test_a_sort_the_person_chose_overrides_the_closeness(self):
        public_project("Aa granitic gneiss")
        public_project("Granite")

        found = listed(ProjectFilter, Project.all_objects.all(), "granite", o="-name")

        assert names(found) == ["Granite", "Aa granitic gneiss"]

    def test_a_sort_by_name_ascending_overrides_the_closeness(self):
        public_project("Aa granitic gneiss")
        public_project("Granite")

        found = listed(ProjectFilter, Project.all_objects.all(), "granite", o="name")

        assert names(found) == ["Aa granitic gneiss", "Granite"]


class TestTheHeaderAndTheListAgree:
    def test_the_header_search_finds_the_same_projects_in_the_same_order(self):
        for name in ("Aa granitic gneiss", "Granite", "Basalt", "Granit quarry"):
            ProjectFactory(name=name, visibility=Visibility.PUBLIC)

        from_list = listed(ProjectFilter, Project.all_objects.released(), "granite")

        assert kind_results("projects", "granite") == from_list

    def test_the_header_search_finds_a_person_by_a_cut_short_name_closest_first(self):
        PersonFactory(name="Ada Granitson")
        PersonFactory(name="Granite")
        found = kind_results("people", "granite")

        assert found[0].name == "Granite"
        assert all(isinstance(person, Person) for person in found)

    def test_the_header_search_finds_an_organization_with_a_letter_wrong(self):
        OrganizationFactory(name="Geological Survey")

        found = kind_results("organizations", "geologial")

        assert [organization.name for organization in found] == ["Geological Survey"]


class TestTheApiSearch:
    @pytest.fixture
    def client(self):
        return APIClient()

    def search(self, client, route, term, **params):
        response = client.get(reverse(route), {"q": term, **params})
        assert response.status_code == 200, response.content[:300]
        return [record["name"] for record in response.json()["results"]]

    def test_the_project_list_answers_what_the_portal_list_answers(self, client):
        for name in ("Aa granitic gneiss", "Granite", "Basalt flows"):
            ProjectFactory(name=name, visibility=Visibility.PUBLIC)

        from_api = self.search(client, "api:project-list", "granite")

        assert from_api == ["Granite", "Aa granitic gneiss"]
        portal = listed(ProjectFilter, Project.all_objects.released(), "granite")
        assert from_api == names(portal)

    def test_the_answer_holds_only_what_the_caller_may_see(self, client):
        ProjectFactory(name="Granite public", visibility=Visibility.PUBLIC)
        ProjectFactory(name="Granite private", visibility=Visibility.PRIVATE)

        assert self.search(client, "api:project-list", "granite") == ["Granite public"]

    def test_the_search_can_be_sorted_and_paged_as_any_list_can(self, client):
        for name in ("granite b", "granite a", "granite c"):
            ProjectFactory(name=name, visibility=Visibility.PUBLIC)

        found = self.search(
            client, "api:project-list", "granite", ordering="-name", page_size=2
        )

        assert found == ["granite c", "granite b"]

    def test_the_dataset_list_takes_the_search(self, client):
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        DatasetFactory(
            name="Sediment cores", project=public, visibility=Visibility.PUBLIC
        )
        DatasetFactory(name="Basalt", project=public, visibility=Visibility.PUBLIC)

        assert self.search(client, "api:dataset-list", "sedimnt") == ["Sediment cores"]

    def test_the_people_and_organization_lists_take_the_search(self, client):
        PersonFactory(name="Ada Lovelace")
        OrganizationFactory(name="Geological Survey")

        assert self.search(client, "api:person-list", "lovelac") == ["Ada Lovelace"]
        assert self.search(client, "api:organization-list", "geologial") == [
            "Geological Survey"
        ]

    def test_a_registered_samples_list_takes_the_search(self, client):
        dataset = DatasetFactory(
            project=ProjectFactory(visibility=Visibility.PUBLIC),
            visibility=Visibility.PUBLIC,
            published=True,
        )
        for name, local_id in (("Aa corestone", "Y-1"), ("Core drill", "X-2")):
            RockSampleFactory(name=name, local_id=local_id, dataset=dataset)

        assert self.search(client, "api:samples-rock-samples-list", "core") == [
            "Core drill",
            "Aa corestone",
        ]

    def test_the_documentation_names_the_parameter_and_its_fields(self, client):
        response = client.get(reverse("api:api-schema"), {"format": "json"})
        document = response.json()

        for path in ("/api/v1/projects/", "/api/v1/datasets/"):
            parameters = document["paths"][path]["get"]["parameters"]
            search = next(item for item in parameters if item["name"] == "q")
            assert "name" in search["description"]
