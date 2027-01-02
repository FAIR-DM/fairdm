"""Tests for PersonListView."""

import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestPersonListViewDrawsNoCreateAction:
    def test_the_people_list_page_renders(self, client):
        response = client.get(reverse("people-list"))

        assert response.status_code == 200

    def test_the_empty_state_offers_no_create_action(self, client):
        response = client.get(reverse("people-list"))

        assert response.context["empty_state"]["message"] is None


@pytest.mark.django_db
class TestPersonListViewLeavesOutDeactivatedAccounts:
    def test_a_deactivated_account_is_not_listed(self, client):
        from fairdm.factories import PersonFactory

        shown = PersonFactory()
        gone = PersonFactory(is_active=False)

        response = client.get(reverse("people-list"))

        listed = [person.pk for person in response.context["object_list"]]
        assert shown.pk in listed
        assert gone.pk not in listed


@pytest.mark.django_db
class TestPersonListViewQueryCount:
    @staticmethod
    def add_person_with_everything_a_card_shows():
        from allauth.socialaccount.models import SocialAccount
        from django.contrib.auth.models import Group

        from fairdm.factories import (
            AffiliationFactory,
            ContributorIdentifierFactory,
            PersonFactory,
        )
        from fairdm.portal_roles import PortalRoles

        person = PersonFactory()
        identifier = ContributorIdentifierFactory(related=person)
        SocialAccount.objects.create(
            user=person, provider="orcid", uid=identifier.value
        )
        AffiliationFactory(person=person, is_primary=True)
        person.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        return person

    def test_each_person_on_the_page_costs_no_extra_query(
        self, client, django_assert_num_queries
    ):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.add_person_with_everything_a_card_shows()
        client.get(reverse("people-list"))  # The first request fills per-site caches.
        with CaptureQueriesContext(connection) as one_person:
            client.get(reverse("people-list"))
        for _ in range(3):
            self.add_person_with_everything_a_card_shows()

        with django_assert_num_queries(len(one_person)):
            response = client.get(reverse("people-list"))

        assert response.status_code == 200


@pytest.mark.django_db
class TestPersonListToolbar:
    def test_every_filter_is_in_the_toolbar_and_nothing_names_account_state(
        self, client, filter_placement
    ):
        from fairdm.factories import PersonFactory

        PersonFactory()

        toolbar, panel = filter_placement(client.get(reverse("people-list")))

        assert {"q", "city", "country", "affiliation"} <= toolbar
        assert panel == set()
        assert not {"is_active", "is_staff"} & toolbar

    def test_the_affiliation_control_is_its_own_search(self, client):
        from fairdm.factories import PersonFactory

        PersonFactory()

        response = client.get(reverse("people-list"))
        drawn = str(response.context["filter"].form["affiliation"])

        assert "valueField: 'uuid'" in drawn
        assert "data-count-text" not in drawn
        assert "dropdown_input" not in drawn


@pytest.mark.django_db
class TestPersonListFilters:
    @pytest.fixture
    def people(self):
        from fairdm.factories import (
            AffiliationFactory,
            OrganizationFactory,
            PersonFactory,
        )

        berlin = OrganizationFactory(name="Berlin Lab", city="Berlin", country="DE")
        oslo = OrganizationFactory(name="Oslo Lab", city="Oslo", country="NO")
        anna = PersonFactory(name="Anna")
        AffiliationFactory(person=anna, organization=berlin)
        ola = PersonFactory(name="Ola")
        AffiliationFactory(person=ola, organization=oslo)
        staff = PersonFactory(name="Staffer", is_staff=True)
        AffiliationFactory(person=staff, organization=oslo)
        return {"berlin": berlin, "oslo": oslo}

    @staticmethod
    def names(client, **params):
        response = client.get(reverse("people-list"), params)
        assert response.status_code == 200
        return {person.name for person in response.context["filter"].qs}

    def test_city_keeps_the_people_of_organisations_there(self, client, people):
        assert self.names(client, city="berl") == {"Anna"}

    def test_country_keeps_the_people_of_organisations_there(self, client, people):
        assert self.names(client, country="NO") == {"Ola", "Staffer"}

    def test_affiliation_is_given_by_the_organisations_uuid(self, client, people):
        assert self.names(client, affiliation=people["berlin"].uuid) == {"Anna"}

    def test_affiliation_refuses_the_internal_number(self, client, people):
        response = client.get(
            reverse("people-list"), {"affiliation": people["berlin"].pk}
        )

        assert "affiliation" in response.context["filter"].errors

    def test_account_state_in_the_address_narrows_nothing(self, client, people):
        assert self.names(client, is_staff="true") == {"Anna", "Ola", "Staffer"}


@pytest.mark.django_db
class TestPersonListSearch:
    def test_a_person_is_found_by_an_alternative_name(self, client):
        from fairdm.factories import PersonFactory

        person = PersonFactory(name="Anna Berg", alternative_names=["Anya Bergstrom"])
        PersonFactory(name="Ola Nord", alternative_names=[])

        response = client.get(reverse("people-list"), {"q": "Bergstrom"})

        assert [found.pk for found in response.context["filter"].qs] == [person.pk]


@pytest.mark.django_db
class TestPersonListSort:
    @pytest.fixture
    def people(self):
        from datetime import timedelta

        from django.utils import timezone

        from fairdm.contributors.models import Person
        from fairdm.factories import PersonFactory

        # Created out of name order, and added in neither creation nor name order, so
        # an ignored sort, a sort on the primary key and a sort on the name each fail.
        charlie, alpha, bravo = (
            PersonFactory(name=name) for name in ("Charlie", "Alpha", "Bravo")
        )
        now = timezone.now()
        for person, age in ((bravo, 1), (charlie, 2), (alpha, 3)):
            Person.objects.filter(pk=person.pk).update(added=now - timedelta(days=age))
        return {"alpha": alpha, "bravo": bravo, "charlie": charlie}

    @staticmethod
    def listed(client, **params):
        response = client.get(reverse("people-list"), params)
        assert response.status_code == 200
        return [person.name for person in response.context["object_list"]]

    def test_the_sort_is_drawn_in_the_toolbar_controls_as_on_the_other_lists(
        self, client, people
    ):
        from bs4 import BeautifulSoup

        response = client.get(reverse("people-list"))

        page = BeautifulSoup(response.content, "html.parser")
        sort = page.select_one('[name="o"]')
        assert sort is not None
        assert sort.find_parent(class_="mvp-list-toolbar-controls") is not None

    def test_name_sorts_both_ways(self, client, people):
        assert self.listed(client, o="name") == ["Alpha", "Bravo", "Charlie"]
        assert self.listed(client, o="-name") == ["Charlie", "Bravo", "Alpha"]

    def test_date_added_sorts_both_ways(self, client, people):
        assert self.listed(client, o="added") == ["Alpha", "Charlie", "Bravo"]
        assert self.listed(client, o="-added") == ["Bravo", "Charlie", "Alpha"]

    def test_people_of_one_name_are_ordered_by_primary_key_on_both_name_sorts(
        self, client
    ):
        from fairdm.factories import PersonFactory

        twins = [PersonFactory(name="Sam Twin") for _ in range(3)]
        expected = sorted(person.pk for person in twins)

        for key in ("name", "-name"):
            response = client.get(reverse("people-list"), {"o": key})
            ordered = [
                person.pk
                for person in response.context["object_list"]
                if person.name == "Sam Twin"
            ]
            assert ordered == expected

    def test_with_no_sort_chosen_people_are_listed_by_name(self, client, people):
        assert self.listed(client) == ["Alpha", "Bravo", "Charlie"]

    def test_people_of_one_name_are_ordered_by_primary_key_with_no_sort_chosen(
        self, client
    ):
        from fairdm.factories import PersonFactory

        twins = [PersonFactory(name="Sam Twin") for _ in range(3)]

        response = client.get(reverse("people-list"))

        ordered = [
            person.pk
            for person in response.context["object_list"]
            if person.name == "Sam Twin"
        ]
        assert ordered == sorted(person.pk for person in twins)

    def test_an_unknown_sort_leaves_the_default_order(self, client, people):
        assert self.listed(client, o="password") == ["Alpha", "Bravo", "Charlie"]
