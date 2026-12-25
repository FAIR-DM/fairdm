"""Tests for FairDM API pagination (FS-020 US-3 scenario 1 and US-14 scenario 3)."""

import pytest
from django.urls import reverse

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, ProjectFactory
from fairdm.utils.choices import Visibility


@pytest.fixture
def many_public_projects(db):
    return ProjectFactory.create_batch(3, visibility=Visibility.PUBLIC)


@pytest.mark.django_db
class TestPagination:
    def test_custom_page_size_respected(self, api_client, many_public_projects):
        response = api_client.get(reverse("api:project-list"), {"page_size": 2})
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) == 2

    def test_count_reflects_accessible_records(self, api_client, db):
        public_count = 3
        ProjectFactory.create_batch(public_count, visibility=Visibility.PUBLIC)
        ProjectFactory(visibility=Visibility.PRIVATE)
        response = api_client.get(reverse("api:project-list"))
        data = response.json()
        assert data["count"] == public_count

    def test_count_increases_for_authenticated_user_with_permissions(
        self, authenticated_client, user, db
    ):

        public = ProjectFactory.create_batch(3, visibility=Visibility.PUBLIC)
        private = ProjectFactory(visibility=Visibility.PRIVATE)
        ContributionFactory(
            content_object=private, contributor=user, level=ContributionLevel.VIEW
        )

        response = authenticated_client.get(reverse("api:project-list"))
        data = response.json()
        assert data["count"] == 4


@pytest.mark.django_db
class TestPageSizes:
    @pytest.fixture
    def projects(self, db):
        return ProjectFactory.create_batch(5, visibility=Visibility.PUBLIC)

    @pytest.fixture
    def set_sizes(self, settings):
        """Return a function that changes the default and the largest page size."""

        def set_sizes(default=None, largest=None):
            if default is not None:
                settings.REST_FRAMEWORK = {
                    **settings.REST_FRAMEWORK,
                    "PAGE_SIZE": default,
                }
            if largest is not None:
                settings.FAIRDM_API_MAX_PAGE_SIZE = largest

        return set_sizes

    @staticmethod
    def listed(client, **query):
        response = client.get(reverse("api:project-list"), query)
        assert response.status_code == 200
        return response.json()

    def test_a_larger_size_is_honoured_up_to_the_ceiling(
        self, api_client, projects, set_sizes
    ):
        set_sizes(default=1, largest=3)

        assert len(self.listed(api_client, page_size=2)["results"]) == 2
        data = self.listed(api_client, page_size=50)

        assert len(data["results"]) == 3
        assert data["next"] is not None

    def test_a_changed_default_is_followed(self, api_client, projects, set_sizes):
        set_sizes(default=2, largest=20)

        assert len(self.listed(api_client)["results"]) == 2

        set_sizes(default=4)

        assert len(self.listed(api_client)["results"]) == 4

    def test_following_next_walks_every_record_once(
        self, api_client, projects, set_sizes
    ):
        set_sizes(default=2)
        seen = []

        response = api_client.get(reverse("api:project-list"))
        while True:
            data = response.json()
            seen += [record["uuid"] for record in data["results"]]
            if data["next"] is None:
                break
            response = api_client.get(data["next"])

        assert sorted(seen) == sorted(project.uuid for project in projects)


@pytest.mark.django_db
class TestAnonymousPageSize:
    @pytest.fixture
    def projects(self, db):
        return ProjectFactory.create_batch(5, visibility=Visibility.PUBLIC)

    @staticmethod
    def listed(client, **query):
        response = client.get(reverse("api:project-list"), query)
        assert response.status_code == 200
        return response.json()

    def test_a_visitor_is_held_to_the_lower_ceiling_and_a_signed_in_caller_is_not(
        self, api_client, authenticated_client, projects, settings
    ):
        settings.FAIRDM_API_MAX_PAGE_SIZE = 4
        settings.FAIRDM_API_ANON_MAX_PAGE_SIZE = 2

        visitor = self.listed(api_client, page_size=50)
        signed_in = self.listed(authenticated_client, page_size=50)

        assert len(visitor["results"]) == 2
        assert visitor["next"] is not None
        assert len(signed_in["results"]) == 4

    def test_the_general_ceiling_wins_when_the_visitor_ceiling_is_higher(
        self, api_client, projects, settings
    ):
        settings.FAIRDM_API_MAX_PAGE_SIZE = 3
        settings.FAIRDM_API_ANON_MAX_PAGE_SIZE = 50

        assert len(self.listed(api_client, page_size=50)["results"]) == 3
