"""Tests for OrganizationListView."""

import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestOrganizationListFilters:
    @pytest.fixture
    def organizations(self):
        from fairdm.factories import OrganizationFactory

        OrganizationFactory(name="Berlin Lab", city="Berlin", country="DE")
        OrganizationFactory(name="Munich Lab", city="Munich", country="DE")
        OrganizationFactory(name="Oslo Lab", city="Oslo", country="NO")

    @staticmethod
    def names(client, **params):
        response = client.get(reverse("organization-list"), params)
        assert response.status_code == 200
        return {org.name for org in response.context["filter"].qs}

    def test_country_is_chosen_by_its_code(self, client, organizations):
        assert self.names(client, country="DE") == {"Berlin Lab", "Munich Lab"}

    def test_city_matches_part_of_the_name(self, client, organizations):
        assert self.names(client, city="osl") == {"Oslo Lab"}

    def test_both_filters_are_in_the_toolbar(
        self, client, organizations, filter_placement
    ):
        toolbar, panel = filter_placement(client.get(reverse("organization-list")))

        assert {"q", "city", "country"} <= toolbar
        assert panel == set()
