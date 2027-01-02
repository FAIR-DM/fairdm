"""Tests for Sync with ROR, the action that puts ROR's place back on an organization."""

import pytest
import requests
from django.contrib import messages
from django.contrib.gis.geos import Point
from django.contrib.messages import get_messages
from django.test import Client
from django.urls import reverse

from fairdm.contributors.models import Affiliation, ContributorIdentifier
from fairdm.core.vocabularies import IDENTIFIER_TYPES
from fairdm.factories import AffiliationFactory, OrganizationFactory, PersonFactory

ROR_ADDRESS = "https://api.ror.org/v2/organizations/04z8jg394"


def sync_url(organization):
    return reverse(
        "contributor:overview-sync-with-ror", kwargs={"uuid": organization.uuid}
    )


def person_of(organization, kind):
    person = PersonFactory(is_active=True, is_claimed=True, password="x")
    AffiliationFactory(person=person, organization=organization, type=kind)
    return person


def signed_in(person):
    browser = Client()
    browser.force_login(person)
    return browser


@pytest.fixture
def by_hand(db):
    """An organization with a ROR ID and a place set by hand, so it is not followed."""
    organization = OrganizationFactory(
        name="Hand Institute",
        city="Hand Town",
        country="FR",
        location=Point(2.35, 48.85, srid=4326),
        ror_sync=False,
    )
    ContributorIdentifier.objects.create(
        related=organization,
        type_id=f"{IDENTIFIER_TYPES}/ror",
        value="04z8jg394",
    )
    return organization


def stored_place(organization):
    organization.refresh_from_db()
    return (
        organization.city,
        organization.country,
        organization.location,
        organization.ror_sync,
    )


@pytest.mark.django_db
class TestSyncWithRor:
    # FS-005 US-13 scenario 5
    @pytest.mark.parametrize(
        "kind", [Affiliation.MembershipType.OWNER, Affiliation.MembershipType.ADMIN]
    )
    def test_a_manager_gets_rors_place_back_and_synchronisation_on(
        self, registry_network, recorded, by_hand, kind
    ):
        registry_network.answer(ROR_ADDRESS, recorded("ror-record"))
        manager = person_of(by_hand, kind)

        response = signed_in(manager).post(sync_url(by_hand))

        assert response.status_code == 302
        assert response.url == by_hand.get_absolute_url()
        by_hand.refresh_from_db()
        assert by_hand.city == "Potsdam"
        assert by_hand.country.code == "DE"
        assert by_hand.location.y == pytest.approx(52.39886)
        assert by_hand.location.x == pytest.approx(13.06566)
        assert by_hand.ror_sync is True
        assert by_hand.name == "Hand Institute"
        levels = [m.level for m in get_messages(response.wsgi_request)]
        assert levels == [messages.SUCCESS]

    def test_an_organization_that_already_follows_ror_is_left_as_it_is(
        self, registry_network, by_hand
    ):
        by_hand.ror_sync = True
        by_hand.save()
        before = stored_place(by_hand)
        manager = person_of(by_hand, Affiliation.MembershipType.OWNER)

        response = signed_in(manager).post(sync_url(by_hand))

        assert response.status_code == 302
        assert stored_place(by_hand) == before
        assert registry_network.calls == []

    def test_when_ror_cannot_be_reached_the_place_and_the_setting_are_kept(
        self, registry_network, by_hand
    ):
        registry_network.fail(ROR_ADDRESS, requests.ConnectionError("down"))
        before = stored_place(by_hand)
        manager = person_of(by_hand, Affiliation.MembershipType.OWNER)

        response = signed_in(manager).post(sync_url(by_hand))

        assert response.status_code == 302
        assert response.url == by_hand.get_absolute_url()
        assert stored_place(by_hand) == before
        levels = [m.level for m in get_messages(response.wsgi_request)]
        assert levels == [messages.ERROR]

    def test_an_organization_without_a_ror_id_has_no_such_action(self, db):
        organization = OrganizationFactory(city="Hand Town", ror_sync=False)
        manager = person_of(organization, Affiliation.MembershipType.OWNER)

        response = signed_in(manager).post(sync_url(organization))

        assert response.status_code == 404
        assert stored_place(organization)[3] is False

    @pytest.mark.parametrize(
        "kind", [Affiliation.MembershipType.MEMBER, Affiliation.MembershipType.PENDING]
    )
    def test_someone_who_does_not_manage_it_is_refused_and_nothing_changes(
        self, registry_network, by_hand, kind
    ):
        before = stored_place(by_hand)

        response = signed_in(person_of(by_hand, kind)).post(sync_url(by_hand))

        assert response.status_code == 403
        assert stored_place(by_hand) == before
        assert registry_network.calls == []

    def test_a_visitor_is_sent_to_sign_in_and_nothing_changes(
        self, registry_network, by_hand
    ):
        before = stored_place(by_hand)

        response = Client().post(sync_url(by_hand))

        assert response.status_code == 302
        assert response.url.startswith(reverse("account_login"))
        assert stored_place(by_hand) == before
        assert registry_network.calls == []

    def test_a_plain_visit_changes_nothing(self, registry_network, by_hand):
        before = stored_place(by_hand)
        manager = person_of(by_hand, Affiliation.MembershipType.OWNER)

        response = signed_in(manager).get(sync_url(by_hand))

        assert response.status_code == 405
        assert stored_place(by_hand) == before
        assert registry_network.calls == []
