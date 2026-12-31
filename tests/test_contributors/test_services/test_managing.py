"""Tests for ``Managing``, the one place who manages an organization is decided."""

from datetime import timedelta

import pytest
from allauth.account.models import EmailAddress
from django.utils import timezone

from fairdm.contributors.models import (
    Affiliation,
    OrganizationRequest,
    Person,
)
from fairdm.contributors.services.managing import (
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
        confirm(person, "me@example.org")

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("domain", "me@example.org")
        assert list(route.managers) == []

    def test_an_address_beneath_the_domain_goes_to_the_community_with_the_address(
        self, organization, person
    ):
        confirm(person, "me@mail.example.org")

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("community", "me@mail.example.org")

    def test_an_exact_address_wins_over_one_beneath_the_domain(
        self, organization, person
    ):
        confirm(person, "me@mail.example.org")
        confirm(person, "me@example.org")

        route = Managing(organization).route_for(person)

        assert (route.kind, route.email) == ("domain", "me@example.org")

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


class TestTakeControlWithARequestWaiting:
    def test_a_verified_address_at_the_domain_decides_the_waiting_request(
        self, organization, person
    ):
        Managing(organization, person).take_control(person)
        waiting = OrganizationRequest.objects.get(person=person)
        assert (waiting.status, waiting.goes_to) == (Status.PENDING, Goes.COMMUNITY)
        confirm(person, "p@example.org")
        before = timezone.now()

        returned = Managing(organization, person).take_control(person)

        owner = organization.affiliations.get(person=person)
        assert (owner.type, owner.end_date) == (Type.OWNER, None)
        assert OrganizationRequest.objects.filter(person=person).count() == 1
        waiting.refresh_from_db()
        assert returned.pk == waiting.pk
        assert (
            waiting.status,
            waiting.goes_to,
            waiting.evidence_detail,
            waiting.decided_by,
        ) == (Status.APPROVED, Goes.DOMAIN, "p@example.org", person)
        assert waiting.decided >= before

    def test_a_request_left_waiting_when_every_manager_left_is_decided(
        self, organization, person
    ):
        owner = manage(organization, PersonFactory(), Type.OWNER)
        confirm(person, "p@example.org")
        OrganizationRequestFactory(
            organization=organization,
            person=person,
            goes_to=Goes.MANAGERS,
            evidence=Evidence.WORD,
            evidence_detail="",
        )
        owner.end_date = "2019"
        owner.save()

        Managing(organization, person).take_control(person)

        assert organization.is_managed_by(person)
        request = OrganizationRequest.objects.get(person=person)
        assert (request.status, request.goes_to) == (Status.APPROVED, Goes.DOMAIN)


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
            added=later_request.added - timedelta(days=2)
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


def joined(**given):
    return PersonFactory(is_claimed=True, **given)


def state(affiliation):
    row = Affiliation.objects.filter(pk=affiliation.pk).first()
    return (row.type, row.end_date) if row else None


def decision(request):
    request.refresh_from_db()
    return (request.status, request.decided_by, request.decided, request.decision_note)


@pytest.fixture
def owner(organization):
    return manage(organization, joined(), Type.OWNER)


@pytest.fixture
def managing(organization, owner):
    return Managing(organization, owner.person)


class TestListAsMember:
    def test_a_pending_person_becomes_a_current_member(self, organization, managing):
        pending = manage(organization, joined(), Type.PENDING)

        managing.list_as_member(pending)

        assert state(pending) == (Type.MEMBER, None)
        assert organization.has_member(pending.person)

    @pytest.mark.parametrize(
        ("kind", "end"), [(Type.MEMBER, None), (Type.PENDING, "2018")]
    )
    def test_only_a_current_pending_person_is_listed(
        self, organization, managing, kind, end
    ):
        row = manage(organization, joined(), kind, end_date=end)
        before = state(row)

        with pytest.raises(ManagingRefused) as refused:
            managing.list_as_member(row)

        assert str(refused.value)
        assert state(row) == before


class TestDecline:
    def test_a_pending_person_is_removed(self, organization, managing):
        pending = manage(organization, joined(), Type.PENDING)

        managing.decline(pending)

        assert not Affiliation.objects.filter(pk=pending.pk).exists()

    @pytest.mark.parametrize(
        ("kind", "end"), [(Type.MEMBER, None), (Type.PENDING, "2018")]
    )
    def test_only_a_current_pending_person_is_declined(
        self, organization, managing, kind, end
    ):
        row = manage(organization, joined(), kind, end_date=end)

        with pytest.raises(ManagingRefused):
            managing.decline(row)

        assert state(row) == (kind, row.end_date)

    def test_a_row_deleted_since_it_was_read_is_refused(self, organization, managing):
        pending = manage(organization, joined(), Type.PENDING)
        Affiliation.objects.filter(pk=pending.pk).delete()

        with pytest.raises(ManagingRefused):
            managing.decline(pending)


class TestRemove:
    @pytest.mark.parametrize("kind", [Type.MEMBER, Type.PENDING])
    def test_a_member_or_a_pending_person_is_removed(
        self, organization, managing, kind
    ):
        row = manage(organization, joined(), kind)

        managing.remove(row)

        assert not Affiliation.objects.filter(pk=row.pk).exists()

    @pytest.mark.parametrize(
        ("kind", "end"), [(Type.ADMIN, None), (Type.MEMBER, "2018")]
    )
    def test_a_manager_or_an_ended_member_is_not_removed(
        self, organization, managing, kind, end
    ):
        row = manage(organization, joined(), kind, end_date=end)

        with pytest.raises(ManagingRefused):
            managing.remove(row)

        assert state(row) == (kind, row.end_date)


class TestMakeManager:
    def test_a_member_who_has_joined_becomes_an_administrator(
        self, organization, managing
    ):
        member = manage(organization, joined(), Type.MEMBER)

        managing.make_manager(member)

        assert state(member) == (Type.ADMIN, None)
        assert organization.is_managed_by(member.person)

    @pytest.mark.parametrize(
        ("kind", "end"),
        [(Type.PENDING, None), (Type.MEMBER, "2018"), (Type.ADMIN, None)],
    )
    def test_only_a_current_member_is_made_a_manager(
        self, organization, managing, kind, end
    ):
        row = manage(organization, joined(), kind, end_date=end)

        with pytest.raises(ManagingRefused):
            managing.make_manager(row)

        assert state(row) == (kind, row.end_date)

    @pytest.mark.parametrize("profile", ["created_unclaimed", "deactivated"])
    def test_a_person_who_cannot_sign_in_is_refused(
        self, organization, managing, profile
    ):
        if profile == "created_unclaimed":
            person = Person.objects.create_unclaimed("Ghost", "Profile")
        else:
            person = joined(is_active=False)
        member = manage(organization, person, Type.MEMBER)

        with pytest.raises(ManagingRefused):
            managing.make_manager(member)

        assert state(member) == (Type.MEMBER, None)


class TestMakeMember:
    def test_an_administrator_becomes_a_member_and_stays(self, organization, managing):
        admin = manage(organization, joined(), Type.ADMIN)

        managing.make_member(admin)

        assert state(admin) == (Type.MEMBER, None)
        assert not organization.is_managed_by(admin.person)

    @pytest.mark.parametrize(
        ("kind", "end"),
        [(Type.MEMBER, None), (Type.PENDING, None), (Type.ADMIN, "2018")],
    )
    def test_only_a_current_administrator_is_made_a_member(
        self, organization, managing, kind, end
    ):
        row = manage(organization, joined(), kind, end_date=end)

        with pytest.raises(ManagingRefused):
            managing.make_member(row)

        assert state(row) == (kind, row.end_date)


class TestHandOver:
    def test_the_administrator_becomes_the_owner_and_the_owner_an_administrator(
        self, organization, owner, managing
    ):
        admin = manage(organization, joined(), Type.ADMIN)
        member = manage(organization, joined(), Type.MEMBER)
        pending = manage(organization, joined(), Type.PENDING)

        managing.hand_over(admin)

        assert state(admin) == (Type.OWNER, None)
        assert state(owner) == (Type.ADMIN, None)
        assert organization.affiliations.owners().count() == 1
        assert state(member) == (Type.MEMBER, None)
        assert state(pending) == (Type.PENDING, None)

    def test_only_the_owner_hands_ownership_on(self, organization, owner):
        admin = manage(organization, joined(), Type.ADMIN)
        other = manage(organization, joined(), Type.ADMIN)

        with pytest.raises(ManagingRefused):
            Managing(organization, admin.person).hand_over(other)

        assert state(other) == (Type.ADMIN, None)
        assert state(owner) == (Type.OWNER, None)

    def test_an_ended_owner_cannot_hand_ownership_on(self, organization):
        ended = manage(organization, joined(), Type.OWNER, end_date="2018")
        admin = manage(organization, joined(), Type.ADMIN)

        with pytest.raises(ManagingRefused):
            Managing(organization, ended.person).hand_over(admin)

        assert state(admin) == (Type.ADMIN, None)

    @pytest.mark.parametrize(
        ("kind", "end", "profile"),
        [
            (Type.MEMBER, None, "joined"),
            (Type.PENDING, None, "joined"),
            (Type.ADMIN, "2018", "joined"),
            (Type.ADMIN, None, "unclaimed"),
            (Type.ADMIN, None, "deactivated"),
        ],
    )
    def test_the_target_must_be_a_current_administrator_who_can_be_owner(
        self, organization, owner, managing, kind, end, profile
    ):
        person = {
            "joined": lambda: joined(),
            "unclaimed": lambda: Person.objects.create_unclaimed("Ghost", "Profile"),
            "deactivated": lambda: joined(is_active=False),
        }[profile]()
        target = manage(organization, person, kind, end_date=end)

        with pytest.raises(ManagingRefused) as refused:
            managing.hand_over(target)

        assert str(refused.value)
        assert state(target) == (kind, target.end_date)
        assert state(owner) == (Type.OWNER, None)


MANAGER_ACTIONS = {
    "list_as_member": Type.PENDING,
    "decline": Type.PENDING,
    "make_manager": Type.MEMBER,
    "make_member": Type.ADMIN,
    "remove": Type.MEMBER,
    "hand_over": Type.ADMIN,
}


class TestEveryMethodRefuses:
    @pytest.mark.parametrize("method", MANAGER_ACTIONS)
    def test_a_row_of_another_organization_is_refused_and_nothing_changes(
        self, managing, method
    ):
        kind = MANAGER_ACTIONS[method]
        other = manage(OrganizationFactory(), joined(), kind)

        with pytest.raises(ManagingRefused):
            getattr(managing, method)(other)

        assert state(other) == (kind, None)

    @pytest.mark.parametrize("method", MANAGER_ACTIONS)
    def test_the_acting_persons_own_row_is_refused(self, organization, owner, method):
        kind = MANAGER_ACTIONS[method]
        own = manage(organization, joined(), kind)

        with pytest.raises(ManagingRefused):
            getattr(Managing(organization, own.person), method)(own)

        assert state(own) == (kind, None)

    @pytest.mark.parametrize("method", MANAGER_ACTIONS)
    def test_the_owners_row_is_refused(self, organization, owner, method):
        acting = manage(organization, joined(), Type.ADMIN)

        with pytest.raises(ManagingRefused):
            getattr(Managing(organization, acting.person), method)(owner)

        assert state(owner) == (Type.OWNER, None)

    @pytest.mark.parametrize("method", ["list_as_member", "make_manager"])
    def test_a_community_manager_who_manages_nothing_may_act(
        self, organization, owner, method
    ):
        kind = MANAGER_ACTIONS[method]
        row = manage(organization, joined(), kind)

        getattr(Managing(organization, joined()), method)(row)

        assert state(row)[0] != kind


class TestApproveRequest:
    def test_the_person_becomes_the_owner_when_there_is_none(
        self, organization, person
    ):
        request = OrganizationRequestFactory(organization=organization)
        before = timezone.now()

        Managing(organization, person).approve_request(request)

        row = organization.affiliations.get(person=request.person)
        assert (row.type, row.end_date) == (Type.OWNER, None)
        assert decision(request)[0] == Status.APPROVED
        assert decision(request)[1] == person
        assert decision(request)[2] >= before

    def test_the_person_becomes_an_administrator_when_there_is_an_owner(
        self, organization, managing
    ):
        request = OrganizationRequestFactory(organization=organization)

        managing.approve_request(request)

        row = organization.affiliations.get(person=request.person)
        assert (row.type, row.end_date) == (Type.ADMIN, None)
        assert organization.affiliations.owners().count() == 1

    @pytest.mark.parametrize(
        ("kind", "end", "after"),
        [
            (Type.PENDING, None, Type.ADMIN),
            (Type.MEMBER, "2018", Type.ADMIN),
            (Type.OWNER, "2018", Type.OWNER),
        ],
    )
    def test_an_existing_affiliation_is_raised_and_no_second_is_added(
        self, organization, managing, kind, end, after
    ):
        existing = manage(organization, joined(), kind, end_date=end)
        request = OrganizationRequestFactory(
            organization=organization, person=existing.person
        )

        managing.approve_request(request)

        assert organization.affiliations.filter(person=existing.person).count() == 1
        assert state(existing) == (after, None)

    @pytest.mark.parametrize(
        "given",
        [
            {"status": Status.APPROVED},
            {"status": Status.DECLINED},
            {"goes_to": Goes.COMMUNITY},
            {"goes_to": Goes.DOMAIN},
        ],
    )
    def test_only_a_waiting_request_to_the_managers_is_decided(
        self, organization, managing, given
    ):
        request = OrganizationRequestFactory(organization=organization, **given)
        before = decision(request)

        with pytest.raises(ManagingRefused):
            managing.approve_request(request)

        assert decision(request) == before
        assert not organization.affiliations.filter(person=request.person).exists()


class TestDeclineRequest:
    def test_the_request_is_declined_and_the_person_gains_nothing(
        self, organization, managing, owner
    ):
        request = OrganizationRequestFactory(organization=organization)
        before = timezone.now()

        managing.decline_request(request, note="Not now")

        status, decider, decided, note = decision(request)
        assert (status, decider, note) == (Status.DECLINED, owner.person, "Not now")
        assert decided >= before
        assert not organization.affiliations.filter(person=request.person).exists()

    def test_the_note_is_optional(self, organization, managing):
        request = OrganizationRequestFactory(organization=organization)

        managing.decline_request(request)

        assert decision(request)[3] == ""

    @pytest.mark.parametrize(
        "given",
        [
            {"status": Status.APPROVED},
            {"status": Status.DECLINED},
            {"goes_to": Goes.COMMUNITY},
            {"goes_to": Goes.DOMAIN},
        ],
    )
    def test_only_a_waiting_request_to_the_managers_is_decided(
        self, organization, managing, given
    ):
        request = OrganizationRequestFactory(organization=organization, **given)
        before = decision(request)

        with pytest.raises(ManagingRefused):
            managing.decline_request(request, note="No")

        assert decision(request) == before


class TestRequestsRefused:
    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_a_request_for_another_organization_is_refused(self, managing, method):
        request = OrganizationRequestFactory(organization=OrganizationFactory())
        before = decision(request)

        with pytest.raises(ManagingRefused):
            getattr(managing, method)(request)

        assert decision(request) == before
        assert not Affiliation.objects.filter(person=request.person).exists()

    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_the_acting_persons_own_request_is_refused(
        self, organization, owner, method
    ):
        acting = joined()
        request = OrganizationRequestFactory(organization=organization, person=acting)
        before = decision(request)

        with pytest.raises(ManagingRefused):
            getattr(Managing(organization, acting), method)(request)

        assert decision(request) == before

    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_a_request_of_the_owner_is_refused(
        self, organization, owner, managing, method
    ):
        request = OrganizationRequestFactory(
            organization=organization, person=owner.person
        )
        acting = manage(organization, joined(), Type.ADMIN)

        with pytest.raises(ManagingRefused):
            getattr(Managing(organization, acting.person), method)(request)

        assert decision(request)[0] == Status.PENDING
        assert state(owner) == (Type.OWNER, None)


class TestCommunityDecider:
    def test_a_community_request_is_approved_as_owner_when_there_is_none(
        self, organization, person
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.COMMUNITY
        )
        before = timezone.now()

        Managing(organization, person).approve_request(request, decider=Goes.COMMUNITY)

        row = organization.affiliations.get(person=request.person)
        assert (row.type, row.end_date) == (Type.OWNER, None)
        status, decided_by, decided, _note = decision(request)
        assert (status, decided_by) == (Status.APPROVED, person)
        assert decided >= before

    def test_a_community_request_is_approved_as_administrator_otherwise(
        self, organization, managing
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.COMMUNITY
        )

        managing.approve_request(request, decider=Goes.COMMUNITY)

        row = organization.affiliations.get(person=request.person)
        assert (row.type, row.end_date) == (Type.ADMIN, None)
        assert organization.affiliations.owners().count() == 1

    def test_an_existing_affiliation_is_raised_and_no_second_is_added(
        self, organization, managing
    ):
        existing = manage(organization, joined(), Type.PENDING)
        request = OrganizationRequestFactory(
            organization=organization,
            person=existing.person,
            goes_to=Goes.COMMUNITY,
        )

        managing.approve_request(request, decider=Goes.COMMUNITY)

        assert organization.affiliations.filter(person=existing.person).count() == 1
        assert state(existing) == (Type.ADMIN, None)

    def test_a_community_request_is_declined_with_no_reason(
        self, organization, managing, owner
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.COMMUNITY
        )

        managing.decline_request(request, decider=Goes.COMMUNITY)

        status, decided_by, decided, note = decision(request)
        assert (status, decided_by, note) == (Status.DECLINED, owner.person, "")
        assert decided is not None
        assert not organization.affiliations.filter(person=request.person).exists()

    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_a_request_waiting_for_the_managers_is_refused_to_the_community(
        self, organization, managing, method
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.MANAGERS
        )
        before = decision(request)

        with pytest.raises(ManagingRefused):
            getattr(managing, method)(request, decider=Goes.COMMUNITY)

        assert decision(request) == before
        assert not organization.affiliations.filter(person=request.person).exists()

    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_a_community_request_is_refused_to_the_managers_by_default(
        self, organization, managing, method
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.COMMUNITY
        )
        before = decision(request)

        with pytest.raises(ManagingRefused):
            getattr(managing, method)(request)

        assert decision(request) == before

    @pytest.mark.parametrize("method", ["approve_request", "decline_request"])
    def test_a_second_decision_is_refused_and_changes_nothing(
        self, organization, managing, method
    ):
        request = OrganizationRequestFactory(
            organization=organization, goes_to=Goes.COMMUNITY
        )
        managing.decline_request(request, decider=Goes.COMMUNITY)
        before = decision(request)

        with pytest.raises(ManagingRefused, match="That request is decided."):
            getattr(managing, method)(request, decider=Goes.COMMUNITY)

        assert decision(request) == before
        assert not organization.affiliations.filter(person=request.person).exists()
