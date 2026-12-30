"""Tests for the merge_persons service."""

import pytest

from fairdm.core.vocabularies import IDENTIFIER_TYPES


@pytest.fixture
def keep_person(db):
    from fairdm.factories import PersonFactory

    return PersonFactory(
        first_name="Keep", last_name="Person", is_claimed=True, is_active=True
    )


@pytest.fixture
def discard_person(db):
    from fairdm.contributors.models import Person

    return Person.objects.create_unclaimed(first_name="Discard", last_name="Person")


class TestMergePersonsHappyPath:
    def test_discard_is_deleted_after_merge(self, keep_person, discard_person):
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        discard_pk = discard_person.pk
        merge_persons(keep_person, discard_person)
        assert not Person.objects.filter(pk=discard_pk).exists()

    def test_keep_person_is_claimed_after_merge(self, keep_person, discard_person):
        from fairdm.contributors.services.merge import merge_persons

        result = merge_persons(keep_person, discard_person)
        result.refresh_from_db()
        assert result.is_claimed is True
        assert result.is_active is True

    def test_returns_updated_keep_person(self, keep_person, discard_person):
        from fairdm.contributors.services.merge import merge_persons

        result = merge_persons(keep_person, discard_person)
        assert result.pk == keep_person.pk

    def test_audit_log_written_on_success(self, keep_person, discard_person):
        from fairdm.contributors.models import ClaimingAuditLog, ClaimMethod
        from fairdm.contributors.services.merge import merge_persons

        merge_persons(keep_person, discard_person)
        log = ClaimingAuditLog.objects.filter(method=ClaimMethod.ADMIN_MERGE).first()
        assert log is not None
        assert log.success is True


class TestMergeContributions:
    def test_duplicate_contributions_not_duplicated(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        Contribution.add_to(keep_person, project)
        Contribution.add_to(discard_person, project)

        merge_persons(keep_person, discard_person)
        count = Contribution.objects.filter(contributor=keep_person).count()
        assert count == 1

        from fairdm.contributors.models import Person

        assert not Person.objects.filter(pk=discard_person.pk).exists()


class TestMergeLevels:
    @pytest.mark.parametrize(
        ("kept", "discarded", "expected"),
        [
            (1, 3, 3),
            (3, 1, 3),
            (2, 2, 2),
        ],
    )
    def test_the_higher_level_is_kept(
        self, db, keep_person, discard_person, kept, discarded, expected
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ContributionFactory, ProjectFactory

        project = ProjectFactory()
        ContributionFactory(content_object=project, contributor=keep_person, level=kept)
        ContributionFactory(
            content_object=project, contributor=discard_person, level=discarded
        )

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.level == expected
        assert Contribution.objects.filter(object_id=str(project.pk)).count() == 1

    def test_the_kept_organization_is_left_as_it_is(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import (
            ContributionFactory,
            OrganizationFactory,
            ProjectFactory,
        )

        project = ProjectFactory()
        kept_from, discarded_from = OrganizationFactory(), OrganizationFactory()
        ContributionFactory(
            content_object=project,
            contributor=keep_person,
            level=1,
            affiliation=kept_from,
        )
        ContributionFactory(
            content_object=project,
            contributor=discard_person,
            level=3,
            affiliation=discarded_from,
        )

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.level == 3
        assert entry.affiliation == kept_from

    def test_a_kept_entry_with_no_organization_stays_without_one(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import (
            ContributionFactory,
            OrganizationFactory,
            ProjectFactory,
        )

        project = ProjectFactory()
        ContributionFactory(content_object=project, contributor=keep_person, level=1)
        ContributionFactory(
            content_object=project,
            contributor=discard_person,
            level=3,
            affiliation=OrganizationFactory(),
        )

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.affiliation is None

    def test_a_contribution_only_the_discarded_person_held_moves_with_its_level(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ContributionFactory, ProjectFactory

        project = ProjectFactory()
        ContributionFactory(content_object=project, contributor=discard_person, level=3)

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.level == 3

    def test_a_contribution_only_the_kept_person_held_is_untouched(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ContributionFactory, ProjectFactory

        project = ProjectFactory()
        ContributionFactory(content_object=project, contributor=keep_person, level=2)

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.level == 2


class TestMergePermissions:
    def test_a_stored_row_on_a_core_record_is_not_copied(
        self, db, keep_person, discard_person
    ):
        from guardian.models import UserObjectPermission
        from guardian.shortcuts import assign_perm

        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        assign_perm("change_project", discard_person, project)

        merge_persons(keep_person, discard_person)

        assert not UserObjectPermission.objects.filter(user=keep_person).exists()

    def test_a_stored_row_on_another_object_is_copied(
        self, db, keep_person, discard_person
    ):
        from guardian.models import UserObjectPermission
        from guardian.shortcuts import assign_perm

        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import OrganizationFactory

        organization = OrganizationFactory()
        assign_perm("change_organization", discard_person, organization)

        merge_persons(keep_person, discard_person)

        assert UserObjectPermission.objects.filter(
            user=keep_person, object_pk=str(organization.pk)
        ).exists()


class TestMergeSessions:
    @staticmethod
    def sign_in(person):
        from importlib import import_module

        from allauth.usersessions.models import UserSession
        from django.conf import settings

        store = import_module(settings.SESSION_ENGINE).SessionStore()
        store["_auth_user_id"] = str(person.pk)
        store.create()
        UserSession.objects.create(
            user=person, session_key=store.session_key, ip="127.0.0.1"
        )
        return store

    def test_the_discarded_person_is_signed_out_and_the_kept_one_is_not(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.services.merge import merge_persons

        discarded = self.sign_in(discard_person)
        kept = self.sign_in(keep_person)

        merge_persons(keep_person, discard_person)

        assert not discarded.exists(discarded.session_key)
        assert kept.exists(kept.session_key)


class TestMergeIdentifiers:
    def test_identifiers_reassigned_to_keep(self, db, keep_person, discard_person):
        from fairdm.contributors.models import ContributorIdentifier
        from fairdm.contributors.services.merge import merge_persons

        ContributorIdentifier.objects.create(
            related=discard_person,
            type_id=f"{IDENTIFIER_TYPES}/orcid",
            value="0000-0000-0000-0001",
        )
        merge_persons(keep_person, discard_person)
        assert ContributorIdentifier.objects.filter(
            related=keep_person, type_id=f"{IDENTIFIER_TYPES}/orcid"
        ).exists()

    def test_an_identifier_of_a_type_the_kept_person_holds_is_not_copied(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import ContributorIdentifier
        from fairdm.contributors.services.merge import merge_persons

        ContributorIdentifier.objects.create(
            related=keep_person,
            type_id=f"{IDENTIFIER_TYPES}/orcid",
            value="0000-0000-0000-0002",
        )
        ContributorIdentifier.objects.create(
            related=discard_person,
            type_id=f"{IDENTIFIER_TYPES}/orcid",
            value="0000-0000-0000-9999",
        )

        merge_persons(keep_person, discard_person)

        held = ContributorIdentifier.objects.filter(related=keep_person)
        assert [i.value for i in held] == ["0000-0000-0000-0002"]


class TestMergeAffiliations:
    def test_affiliations_reassigned_to_keep(self, db, keep_person, discard_person):
        from fairdm.contributors.models import Affiliation
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import OrganizationFactory

        org = OrganizationFactory()
        Affiliation.objects.create(person=discard_person, organization=org)
        merge_persons(keep_person, discard_person)
        assert Affiliation.objects.filter(person=keep_person, organization=org).exists()


class TestMergeGuards:
    def test_merge_with_self_raises(self, db, keep_person):
        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.services.merge import merge_persons

        with pytest.raises(ClaimingError):
            merge_persons(keep_person, keep_person)

    def test_atomic_rollback_on_error(
        self, db, keep_person, discard_person, monkeypatch
    ):
        from fairdm.contributors.models import Person
        from fairdm.contributors.services import merge as merge_module

        def _raise(*args, **kwargs):
            raise RuntimeError("Simulated error")

        monkeypatch.setattr(merge_module, "_reassign_contributions", _raise)

        with pytest.raises(RuntimeError):
            merge_module.merge_persons(keep_person, discard_person)

        assert Person.objects.filter(pk=discard_person.pk).exists()


class TestMergeByARoleHolder:
    @pytest.fixture
    def account(self, db):
        from fairdm.factories import PersonFactory

        return PersonFactory(email="claimed@example.org", is_claimed=True, password="x")

    def test_a_community_manager_may_discard_an_account(
        self, db, keep_person, account, community_manager
    ):
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        merge_persons(keep_person, account, initiated_by=community_manager)

        assert not Person.objects.filter(pk=account.pk).exists()

    @pytest.mark.parametrize("kind", ["superuser", "role holder"])
    def test_a_community_manager_cannot_discard_a_superuser_or_a_role_holder(
        self, db, keep_person, community_manager, kind
    ):
        from django.contrib.auth.models import Group

        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import PersonFactory

        target = PersonFactory(
            email="target@example.org",
            is_claimed=True,
            password="x",
            is_superuser=kind == "superuser",
        )
        if kind == "role holder":
            target.groups.add(Group.objects.get(name="Data Curator"))

        with pytest.raises(ClaimingError):
            merge_persons(keep_person, target, initiated_by=community_manager)

        assert Person.objects.filter(pk=target.pk).exists()

    def test_a_role_holder_cannot_merge_a_profile_into_their_own_account(
        self, db, discard_person, community_manager
    ):
        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        with pytest.raises(ClaimingError):
            merge_persons(
                community_manager, discard_person, initiated_by=community_manager
            )

        assert Person.objects.filter(pk=discard_person.pk).exists()

    def test_a_person_may_still_join_a_profile_to_their_own_account_by_proof(
        self, db, discard_person, community_manager
    ):
        from fairdm.contributors.models import ClaimMethod, Person
        from fairdm.contributors.services.merge import merge_persons

        merge_persons(
            community_manager,
            discard_person,
            method=ClaimMethod.ORCID,
            initiated_by=community_manager,
        )

        assert not Person.objects.filter(pk=discard_person.pk).exists()

    def test_a_superuser_may_merge_a_profile_into_their_own_account(
        self, db, discard_person, superuser
    ):
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        merge_persons(superuser, discard_person, initiated_by=superuser)

        assert not Person.objects.filter(pk=discard_person.pk).exists()

    def test_the_merge_is_recorded_naming_who_did_it_and_on_whom(
        self, db, keep_person, discard_person, community_manager
    ):
        from actstream.models import Action

        from fairdm.contributors.services.merge import merge_persons
        from fairdm.contributors.signals import AccountCare

        merge_persons(keep_person, discard_person, initiated_by=community_manager)

        recorded = Action.objects.get(verb=AccountCare.MERGED)
        assert recorded.actor == community_manager
        assert recorded.target == keep_person
        assert recorded.public is False
        assert "Discard Person" in recorded.description


class TestMergeMovesWhatTheDiscardedPersonWaitedOn:
    def test_a_pending_claim_and_an_invitation_move_to_the_survivor(
        self, db, keep_person, discard_person
    ):
        from fairdm.contrib.onboarding.models import Invitation, ProfileClaim
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import PersonFactory

        other = PersonFactory(is_claimed=True, password="x")
        made = ProfileClaim.objects.create(
            claimant=discard_person,
            profile=other,
            profile_name="Other",
            evidence="name",
        )
        received = ProfileClaim.objects.create(
            claimant=other,
            profile=discard_person,
            profile_name="Discard",
            evidence="name",
        )
        invitation = Invitation.objects.create(
            profile=discard_person, email="discard@example.org"
        )

        merge_persons(keep_person, discard_person)

        made.refresh_from_db()
        received.refresh_from_db()
        invitation.refresh_from_db()
        assert made.claimant == keep_person
        assert received.profile == keep_person
        assert invitation.profile == keep_person

    def test_a_decided_claim_moves_too_so_the_history_is_kept(
        self, db, keep_person, discard_person
    ):
        from fairdm.contrib.onboarding.models import ProfileClaim
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import PersonFactory

        claim = ProfileClaim.objects.create(
            claimant=PersonFactory(),
            profile=discard_person,
            profile_name="D",
            evidence="name",
            status=ProfileClaim.Status.DECLINED,
        )

        merge_persons(keep_person, discard_person)

        claim.refresh_from_db()
        assert (claim.profile, claim.status) == (
            keep_person,
            ProfileClaim.Status.DECLINED,
        )

    def test_a_merge_that_fails_part_way_moves_nothing(
        self, db, keep_person, discard_person
    ):
        from unittest import mock

        from fairdm.contrib.onboarding.models import Invitation
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        Invitation.objects.create(profile=discard_person, email="lena@example.com")

        with (
            mock.patch(
                "fairdm.contributors.services.merge._invalidate_sessions",
                side_effect=RuntimeError("down"),
            ),
            pytest.raises(RuntimeError),
        ):
            merge_persons(keep_person, discard_person)

        assert Person.objects.filter(pk=discard_person.pk).exists()
        assert Invitation.objects.get().profile == discard_person

    def test_a_claim_the_survivor_made_on_the_discarded_person_is_left_without_a_profile(
        self, db, keep_person, discard_person
    ):
        from fairdm.contrib.onboarding.models import ProfileClaim
        from fairdm.contributors.services.merge import merge_persons

        claim = ProfileClaim.objects.create(
            claimant=keep_person,
            profile=discard_person,
            profile_name="D",
            evidence="name",
        )

        merge_persons(keep_person, discard_person)

        claim.refresh_from_db()
        assert (claim.claimant, claim.profile) == (keep_person, None)


class TestMergeLeavesTheAccountStateAlone:
    def test_two_profiles_nobody_holds_stay_unclaimed(self, db, discard_person):
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        survivor = Person.objects.create_unclaimed(first_name="Ghost", last_name="Two")

        merge_persons(survivor, discard_person)

        survivor.refresh_from_db()
        assert survivor.is_claimed is False
        assert survivor.can_sign_in() is False

    def test_a_deactivated_survivor_stays_deactivated(self, db, discard_person):
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import PersonFactory

        survivor = PersonFactory(is_claimed=True, is_active=False, password="x")

        merge_persons(survivor, discard_person)

        survivor.refresh_from_db()
        assert survivor.is_active is False


class TestMergeKeepsWhatBothHeld:
    def test_the_roles_of_both_are_kept_on_a_shared_record(
        self, db, keep_person, discard_person
    ):
        from controlled_vocabularies.models import Record

        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.core.vocabularies import CONTRIBUTOR_ROLES
        from fairdm.factories import ContributionFactory, ProjectFactory

        project = ProjectFactory()
        first, second = Record.objects.filter(scheme__uri=CONTRIBUTOR_ROLES).order_by(
            "pk"
        )[:2]
        kept = ContributionFactory(content_object=project, contributor=keep_person)
        kept.roles.set([first])
        discarded = ContributionFactory(
            content_object=project, contributor=discard_person
        )
        discarded.roles.set([second])

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert set(entry.roles.all()) == {first, second}

    def test_a_shared_record_names_the_survivor_when_either_was_named(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Contribution
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import ContributionFactory, ProjectFactory

        project = ProjectFactory()
        ContributionFactory(
            content_object=project, contributor=keep_person, in_citation=False
        )
        ContributionFactory(
            content_object=project, contributor=discard_person, in_citation=True
        )

        merge_persons(keep_person, discard_person)

        entry = Contribution.objects.get(
            object_id=str(project.pk), contributor=keep_person
        )
        assert entry.in_citation is True

    def test_the_owner_of_an_organisation_both_belong_to_stays_its_owner(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Affiliation
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import AffiliationFactory, OrganizationFactory

        org = OrganizationFactory()
        AffiliationFactory(
            person=keep_person, organization=org, type=Affiliation.MembershipType.MEMBER
        )
        AffiliationFactory(
            person=discard_person,
            organization=org,
            type=Affiliation.MembershipType.OWNER,
        )

        merge_persons(keep_person, discard_person)

        assert org.owner() == keep_person
        assert Affiliation.objects.filter(organization=org).count() == 1

    def test_the_survivors_primary_affiliation_stays_primary(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.models import Affiliation
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import AffiliationFactory, OrganizationFactory

        own = AffiliationFactory(
            person=keep_person, organization=OrganizationFactory(), is_primary=True
        )
        AffiliationFactory(
            person=discard_person, organization=OrganizationFactory(), is_primary=True
        )

        merge_persons(keep_person, discard_person)

        primaries = Affiliation.objects.filter(person=keep_person, is_primary=True)
        assert list(primaries) == [own]
        assert Affiliation.objects.filter(person=keep_person).count() == 2

    def test_the_survivor_keeps_one_primary_email_address(
        self, db, keep_person, discard_person
    ):
        from allauth.account.models import EmailAddress

        from fairdm.contributors.services.merge import merge_persons

        EmailAddress.objects.create(
            user=keep_person, email="keep@example.org", primary=True, verified=True
        )
        EmailAddress.objects.create(
            user=discard_person,
            email="discard@example.org",
            primary=True,
            verified=True,
        )

        merge_persons(keep_person, discard_person)

        addresses = EmailAddress.objects.filter(user=keep_person)
        assert {(a.email, a.primary) for a in addresses} == {
            ("keep@example.org", True),
            ("discard@example.org", False),
        }

    def test_the_discarded_persons_email_becomes_an_unconfirmed_address_of_the_survivor(
        self, db, keep_person
    ):
        from allauth.account.models import EmailAddress

        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import PersonFactory

        discard = PersonFactory(email="credited@example.org")

        merge_persons(keep_person, discard)

        address = EmailAddress.objects.get(email="credited@example.org")
        assert (address.user_id, address.primary, address.verified) == (
            keep_person.pk,
            False,
            False,
        )


class TestMergeRefusesWhatWouldBeLost:
    def test_a_discarded_person_holding_a_portal_role_is_refused(
        self, db, keep_person, discard_person, superuser
    ):
        from django.contrib.auth.models import Group

        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        discard_person.groups.add(Group.objects.create(name="A portal role"))

        with pytest.raises(ClaimingError):
            merge_persons(keep_person, discard_person, initiated_by=superuser)

        assert Person.objects.filter(pk=discard_person.pk).exists()

    def test_a_discarded_person_with_a_waiting_organisation_request_is_refused(
        self, db, keep_person, discard_person
    ):
        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons
        from fairdm.factories import OrganizationRequestFactory

        OrganizationRequestFactory(person=discard_person)

        with pytest.raises(ClaimingError):
            merge_persons(keep_person, discard_person)

        assert Person.objects.filter(pk=discard_person.pk).exists()


class TestMergeFailsClosed:
    def test_a_merge_that_cannot_be_recorded_is_not_done(
        self, db, keep_person, discard_person, community_manager
    ):
        from unittest import mock

        from fairdm.contrib.onboarding.models import Invitation
        from fairdm.contributors.exceptions import AccountCareNotRecorded
        from fairdm.contributors.models import Person
        from fairdm.contributors.services.merge import merge_persons

        Invitation.objects.create(profile=discard_person, email="lena@example.com")

        with (
            mock.patch(
                "fairdm.contrib.activity.receivers.action.send",
                side_effect=RuntimeError("down"),
            ),
            pytest.raises(AccountCareNotRecorded),
        ):
            merge_persons(keep_person, discard_person, initiated_by=community_manager)

        assert Person.objects.filter(pk=discard_person.pk).exists()
        assert Invitation.objects.get().profile == discard_person
