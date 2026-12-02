"""Tests for ``Managing``, the one place who manages an organization is decided."""

from datetime import timedelta

import pytest
from allauth.account.models import EmailAddress
from django.utils import timezone

from fairdm.contrib.contributors.models import Affiliation, OrganizationRequest
from fairdm.contrib.contributors.services.managing import (
    Managing,
    ManagingRefused,
)
from fairdm.factories import (
    AffiliationFactory,
    OrganizationFactory,
    OrganizationRequestFactory,
    PersonFactory,
)

Type = Affiliation.MembershipType
Goes = OrganizationRequest.GoesTo
Evidence = OrganizationRequest.Evidence
Status = OrganizationRequest.Status


@pytest.fixture
def organization(db):
    return OrganizationFactory(synced_data={"domains": ["example.org"]})


@pytest.fixture
def person(db):
    return PersonFactory()


def confirm(person, address, verified=True):
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=False
    )


def manage(organization, person, kind=Type.ADMIN, **given):
    return AffiliationFactory(
        organization=organization, person=person, type=kind, **given
    )


class TestRouteFor:
    def test_a_person_who_manages_it_is_a_manager(self, organization, person):
        manage(organization, person, Type.OWNER)

        route = Managing(organization).route_for(person)

        assert route.kind == "manager"

    def test_there_are_managers_so_it_goes_to_them(self, organization, person):
        owner = manage(organization, PersonFactory(), Type.OWNER)
        admin = manage(organization, PersonFactory(), Type.ADMIN)
        manage(organization, PersonFactory(), Type.MEMBER)

        route = Managing(organization).route_for(person)

        assert route.kind == "managers"
        assert set(route.managers) == {owner, admin}

    def test_an_address_at_the_domain_is_evidence_and_never_decides(
        self, organization, person
    ):
        manage(organization, PersonFactory(), Type.OWNER)
        confirm(person, "me@example.org")

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("managers", "me@example.org")

    def test_nobody_manages_it_and_a_verified_address_at_the_domain_is_the_domain(
        self, organization, person
    ):
        confirm(person, "me@mail.example.org")

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("domain", "me@mail.example.org")
        assert list(route.managers) == []

    @pytest.mark.parametrize("verified", [True, False])
    def test_no_matching_verified_address_goes_to_the_community(
        self, organization, person, verified
    ):
        confirm(person, "me@example.org" if not verified else "me@other.org", verified)

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("community", None)

    def test_an_ended_manager_is_not_a_manager(self, organization, person):
        manage(organization, person, Type.OWNER, end_date="2019")
        manage(organization, PersonFactory(), Type.MEMBER)

        route = Managing(organization).route_for(person)

        assert route.kind == "community"
        assert list(route.managers) == []

    def test_a_pending_or_member_affiliation_does_not_manage(
        self, organization, person
    ):
        manage(organization, person, Type.MEMBER)

        assert Managing(organization).route_for(person).kind == "community"


class TestTakeControlByDomain:
    @pytest.fixture
    def verified(self, person):
        confirm(person, "me@example.org")
        return person

    def test_the_person_becomes_the_owner_and_the_request_is_approved(
        self, organization, verified
    ):
        before = timezone.now()

        Managing(organization, verified).take_control(
            verified, position="Librarian", note="Hello"
        )

        owner = organization.affiliations.get(person=verified)
        assert (owner.type, owner.end_date) == (Type.OWNER, None)
        assert organization.is_managed_by(verified)
        request = OrganizationRequest.objects.get(person=verified)
        assert (
            request.organization,
            request.evidence,
            request.evidence_detail,
            request.goes_to,
            request.status,
            request.decided_by,
            request.position,
            request.note,
        ) == (
            organization,
            Evidence.EMAIL_DOMAIN,
            "me@example.org",
            Goes.DOMAIN,
            Status.APPROVED,
            verified,
            "Librarian",
            "Hello",
        )
        assert request.decided >= before

    @pytest.mark.parametrize(
        ("kind", "end"),
        [(Type.PENDING, None), (Type.MEMBER, None), (Type.MEMBER, "2018")],
    )
    def test_an_existing_affiliation_is_raised_and_no_second_is_added(
        self, organization, verified, kind, end
    ):
        existing = manage(organization, verified, kind, end_date=end)

        Managing(organization, verified).take_control(verified)

        assert organization.affiliations.filter(person=verified).count() == 1
        existing.refresh_from_db()
        assert (existing.type, existing.end_date) == (Type.OWNER, None)
        assert organization.is_managed_by(verified)

    def test_an_ended_manager_takes_control_by_email(self, organization, verified):
        ended = manage(organization, verified, Type.ADMIN, end_date="2019")
        assert not organization.is_managed_by(verified)

        Managing(organization, verified).take_control(verified)

        ended.refresh_from_db()
        assert (ended.type, ended.end_date) == (Type.OWNER, None)
        assert organization.is_managed_by(verified)

    def test_raising_keeps_the_higher_type(self, organization, verified):
        # An ended owner stays an owner: the higher of the two types is kept.
        ended = manage(organization, verified, Type.OWNER, end_date="2019")

        Managing(organization, verified).take_control(verified)

        ended.refresh_from_db()
        assert (ended.type, ended.end_date) == (Type.OWNER, None)


class TestTakeControlByRequest:
    def test_managers_get_a_waiting_request_and_no_affiliation_changes(
        self, organization, person
    ):
        manage(organization, PersonFactory(), Type.OWNER)
        confirm(person, "me@example.org")

        Managing(organization, person).take_control(
            person, position="Dean", note="Please"
        )

        request = OrganizationRequest.objects.get(person=person)
        assert (
            request.status,
            request.goes_to,
            request.evidence,
            request.evidence_detail,
            request.position,
            request.note,
            request.decided_by,
            request.decided,
        ) == (
            Status.PENDING,
            Goes.MANAGERS,
            Evidence.EMAIL_DOMAIN,
            "me@example.org",
            "Dean",
            "Please",
            None,
            None,
        )
        assert not organization.affiliations.filter(person=person).exists()

    def test_a_person_with_no_address_gives_their_word(self, organization, person):
        manage(organization, PersonFactory(), Type.ADMIN)
        existing = manage(organization, person, Type.PENDING)

        Managing(organization, person).take_control(person)

        request = OrganizationRequest.objects.get(person=person)
        assert (request.evidence, request.evidence_detail) == (Evidence.WORD, "")
        assert request.goes_to == Goes.MANAGERS
        existing.refresh_from_db()
        assert existing.type == Type.PENDING

    def test_nobody_manages_it_and_no_address_goes_to_the_community(
        self, organization, person
    ):
        Managing(organization, person).take_control(person, note="I work there")

        request = OrganizationRequest.objects.get(person=person)
        assert (
            request.status,
            request.goes_to,
            request.evidence,
            request.note,
        ) == (Status.PENDING, Goes.COMMUNITY, Evidence.WORD, "I work there")
        assert not organization.affiliations.filter(person=person).exists()


class TestTakeControlRefused:
    def test_a_person_who_manages_it_is_refused_and_nothing_is_saved(
        self, organization, person
    ):
        manage(organization, person, Type.ADMIN)

        with pytest.raises(ManagingRefused) as refused:
            Managing(organization, person).take_control(person)

        assert str(refused.value)
        assert not OrganizationRequest.objects.exists()

    def test_a_second_waiting_request_is_refused(self, organization, person):
        manage(organization, PersonFactory(), Type.OWNER)
        managing = Managing(organization, person)
        managing.take_control(person)

        with pytest.raises(ManagingRefused) as refused:
            managing.take_control(person, note="again")

        assert str(refused.value)
        assert OrganizationRequest.objects.filter(person=person).count() == 1

    def test_a_decided_request_does_not_stop_another(self, organization, person):
        OrganizationRequestFactory(
            organization=organization, person=person, status=Status.DECLINED
        )

        Managing(organization, person).take_control(person)

        assert OrganizationRequest.objects.filter(
            person=person, status=Status.PENDING
        ).exists()

    def test_the_database_constraint_is_a_refusal_too(
        self, organization, person, monkeypatch
    ):
        managing = Managing(organization, person)
        OrganizationRequestFactory(
            organization=organization, person=person, goes_to=Goes.COMMUNITY
        )
        # Another request slipped in after the check: the constraint answers.
        monkeypatch.setattr(managing, "has_waiting_request", lambda who: False)

        with pytest.raises(ManagingRefused):
            managing.take_control(person)

        assert OrganizationRequest.objects.filter(person=person).count() == 1

    def test_a_request_for_another_organization_does_not_count(
        self, organization, person
    ):
        OrganizationRequestFactory(person=person)

        Managing(organization, person).take_control(person)

        assert OrganizationRequest.objects.filter(person=person).count() == 2


class TestPeopleWaiting:
    def test_the_waiting_affiliations_and_requests_oldest_first(self, organization):
        later_request = OrganizationRequestFactory(organization=organization)
        pending = manage(organization, PersonFactory(), Type.PENDING)
        earlier_request = OrganizationRequestFactory(organization=organization)
        OrganizationRequest.objects.filter(pk=earlier_request.pk).update(
            created=later_request.created - timedelta(days=2)
        )
        manage(organization, PersonFactory(), Type.MEMBER)
        manage(organization, PersonFactory(), Type.PENDING, end_date="2018")
        OrganizationRequestFactory(organization=organization, goes_to=Goes.COMMUNITY)
        OrganizationRequestFactory(organization=organization, status=Status.APPROVED)
        OrganizationRequestFactory()
        manage(OrganizationFactory(), PersonFactory(), Type.PENDING)

        waiting = Managing(organization).people_waiting()

        assert list(waiting.affiliations) == [pending]
        assert list(waiting.requests) == [earlier_request, later_request]
        assert waiting.count == 3

    def test_nobody_waiting_counts_zero(self, organization):
        waiting = Managing(organization).people_waiting()

        assert (list(waiting.affiliations), list(waiting.requests), waiting.count) == (
            [],
            [],
            0,
        )
