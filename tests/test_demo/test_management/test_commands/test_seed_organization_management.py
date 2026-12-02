"""Tests for the ``seed_organization_management`` command: its development data."""

import pytest
from allauth.account.models import EmailAddress
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from demo.seed.organization_management import (
    ALPINE,
    COASTAL,
    COMMUNITY,
    GFZ,
    MANAGED,
    OWNED,
    PEOPLE,
)
from fairdm.contrib.contributors.models import (
    Affiliation,
    Organization,
    OrganizationRequest,
    Person,
)
from fairdm.contrib.contributors.services.managing import Managing

REGULAR = "regular.user@example.com"


def seed():
    call_command("seed_organization_management", verbosity=0)


def counts():
    """What the command leaves behind: organizations, people, requests, addresses."""
    return {
        "organizations": sorted(Organization.objects.values_list("name", flat=True)),
        "people": Person.objects.count(),
        "affiliations": Affiliation.objects.count(),
        "requests": OrganizationRequest.objects.count(),
        "addresses": EmailAddress.objects.count(),
    }


def route(name):
    """Return the route ``regular.user`` takes to manage the organization ``name``."""
    regular = Person.objects.get(email=REGULAR)
    return Managing(Organization.objects.get(name=name)).route_for(regular).kind


@pytest.mark.django_db
class TestSeedOrganizationManagement:
    @override_settings(DJANGO_ENV="production")
    def test_it_refuses_outside_development_and_creates_nothing(self):
        with pytest.raises(CommandError):
            seed()

        assert not Organization.objects.filter(name=OWNED).exists()

    def test_the_owned_organization_has_every_state_for_its_people_page(self):
        seed()

        owned = Organization.objects.get(name=OWNED)
        affiliations = owned.affiliations
        assert route(OWNED) == "manager"
        assert (
            affiliations.get(person__email=REGULAR).type
            == Affiliation.MembershipType.OWNER
        )
        assert affiliations.filter(type=Affiliation.MembershipType.ADMIN).count() == 1
        assert affiliations.filter(type=Affiliation.MembershipType.MEMBER).count() == 1
        assert affiliations.filter(type=Affiliation.MembershipType.PENDING).count() == 1
        assert Managing(owned).people_waiting().count == 2
        assert owned.sub_organizations.count() == 1

    def test_the_other_organizations_send_regular_user_down_each_route(self):
        seed()

        assert route(GFZ) == "domain"
        assert route(MANAGED) == "managers"
        assert route(COMMUNITY) == "community"

    def test_regular_user_has_a_waiting_request_and_a_decided_one(self):
        seed()

        statuses = {
            request.organization.name: request.status
            for request in OrganizationRequest.objects.filter(person__email=REGULAR)
        }
        assert statuses == {
            ALPINE: OrganizationRequest.Status.PENDING,
            COASTAL: OrganizationRequest.Status.DECLINED,
        }

    def test_its_people_have_a_name_and_a_claimed_account(self):
        seed()

        people = Person.objects.filter(email__endswith=".seed@example.org")
        assert people.count() == len(PEOPLE)
        for person in people:
            assert person.name == person.get_full_name()
            assert person.name
            assert person.can_sign_in

    def test_run_twice_it_leaves_the_same_counts(self):
        seed()
        first = counts()

        seed()

        assert counts() == first
