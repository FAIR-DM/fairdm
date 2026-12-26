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


@pytest.mark.django_db
class TestOrganizationListSort:
    @pytest.fixture
    def organizations(self):
        from datetime import timedelta

        from django.utils import timezone

        from fairdm.contrib.contributors.models import Organization
        from fairdm.factories import OrganizationFactory

        # The countries' codes (CH, DE, GB) order differently from their names
        # (Germany, Switzerland, United Kingdom), and the organisations are added
        # in neither name nor country order.
        rows = [
            ("Zurich Lab", "CH"),
            ("Alpha Lab", "GB"),
            ("Mid Lab", "DE"),
            ("No Country Lab", ""),
        ]
        created = {
            name: OrganizationFactory(name=name, country=country)
            for name, country in rows
        }
        now = timezone.now()
        for age, name in enumerate(("Mid Lab", "Zurich Lab", "Alpha Lab"), start=1):
            Organization.objects.filter(pk=created[name].pk).update(
                added=now - timedelta(days=age)
            )
        Organization.objects.filter(pk=created["No Country Lab"].pk).update(
            added=now - timedelta(days=9)
        )

    @staticmethod
    def listed(client, **params):
        response = client.get(reverse("organization-list"), params)
        assert response.status_code == 200
        return [org.name for org in response.context["object_list"]]

    def test_the_sort_is_drawn_in_the_toolbar_controls_as_on_the_other_lists(
        self, client, organizations
    ):
        from bs4 import BeautifulSoup

        response = client.get(reverse("organization-list"))

        page = BeautifulSoup(response.content, "html.parser")
        sort = page.select_one('[name="o"]')
        assert sort is not None
        assert sort.find_parent(class_="mvp-list-toolbar-controls") is not None

    def test_name_sorts_both_ways(self, client, organizations):
        assert self.listed(client, o="name") == [
            "Alpha Lab",
            "Mid Lab",
            "No Country Lab",
            "Zurich Lab",
        ]
        assert self.listed(client, o="-name") == [
            "Zurich Lab",
            "No Country Lab",
            "Mid Lab",
            "Alpha Lab",
        ]

    def test_date_added_sorts_both_ways(self, client, organizations):
        assert self.listed(client, o="added") == [
            "No Country Lab",
            "Alpha Lab",
            "Zurich Lab",
            "Mid Lab",
        ]
        assert self.listed(client, o="-added") == [
            "Mid Lab",
            "Zurich Lab",
            "Alpha Lab",
            "No Country Lab",
        ]

    def test_country_sorts_by_the_countrys_name_with_none_last(
        self, client, organizations
    ):
        assert self.listed(client, o="country") == [
            "Mid Lab",
            "Zurich Lab",
            "Alpha Lab",
            "No Country Lab",
        ]
        assert self.listed(client, o="-country") == [
            "Alpha Lab",
            "Zurich Lab",
            "Mid Lab",
            "No Country Lab",
        ]

    def test_organisations_of_one_country_are_ordered_by_name(self, client):
        from fairdm.factories import OrganizationFactory

        for name in ("Beta Lab", "Alpha Lab"):
            OrganizationFactory(name=name, country="DE")

        assert self.listed(client, o="country") == ["Alpha Lab", "Beta Lab"]
        assert self.listed(client, o="-country") == ["Alpha Lab", "Beta Lab"]
