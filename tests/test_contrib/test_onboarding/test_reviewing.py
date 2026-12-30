"""Tests for a community manager's decisions on profile claims."""

import logging

import pytest
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from django.core import mail
from django.core.mail.backends.locmem import EmailBackend
from django.utils import timezone

from fairdm.contrib.onboarding.joining import credits_of
from fairdm.contrib.onboarding.models import Invitation, ProfileClaim
from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused
from fairdm.contributors.models import (
    Affiliation,
    ClaimingAuditLog,
    ClaimMethod,
    Contribution,
    ContributorIdentifier,
    OrganizationRequest,
    Person,
    WithheldProfile,
)
from fairdm.contributors.services.withholding import Withholding
from fairdm.factories import (
    AffiliationFactory,
    ContributorIdentifierFactory,
    DatasetFactory,
    InvitationFactory,
    OrganizationFactory,
    OrganizationRequestFactory,
    PersonFactory,
    ProfileClaimFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility

ORCID_UID = "0000-0002-1825-0097"


def confirm(person, address, verified=True):
    """Give a person an email address in the state allauth keeps it."""
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=False
    )


def organization_at(name, domain):
    """Build an organization whose email domain is known."""
    return OrganizationFactory(name=name, synced_data={"domains": [domain]})


@pytest.fixture
def manager(db):
    """The community manager who decides."""
    return PersonFactory(is_claimed=True)


@pytest.fixture
def reviewing(manager):
    """The review service as the community manager."""
    return Reviewing(manager)


@pytest.fixture
def claimant(db):
    """The person who says a profile is theirs."""
    return PersonFactory(is_claimed=True, email="claimant@example.com")


@pytest.fixture
def profile(db):
    """The unclaimed profile that was credited by name."""
    return Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")


@pytest.fixture
def claim(claimant, profile):
    """A claim by name alone that waits for a decision."""
    return ProfileClaimFactory(claimant=claimant, profile=profile)


class TestClaimSides:
    def test_each_side_gives_its_orcid_organizations_and_confirmed_emails(
        self, reviewing, claim, claimant, profile
    ):
        for person, uid in ((claimant, ORCID_UID), (profile, "0000-0001-5109-3700")):
            ContributorIdentifierFactory(related=person, value=uid)
            SocialAccount.objects.create(user=person, provider="orcid", uid=uid)
        for person, name in ((claimant, "Beta Lab"), (claimant, "Alpha Institute")):
            AffiliationFactory(
                person=person, organization=OrganizationFactory(name=name)
            )
        AffiliationFactory(
            person=profile, organization=OrganizationFactory(name="Gamma")
        )
        confirm(claimant, "b@example.com")
        confirm(claimant, "a@example.com")
        confirm(claimant, "unverified@example.com", verified=False)
        confirm(profile, "lena@example.org")

        sides = reviewing.claim_sides(claim)

        assert sides["claimant"] == {
            "orcid": ORCID_UID,
            "organizations": ["Alpha Institute", "Beta Lab"],
            "emails": ["a@example.com", "b@example.com"],
        }
        assert sides["profile"] == {
            "orcid": "0000-0001-5109-3700",
            "organizations": ["Gamma"],
            "emails": ["lena@example.org"],
        }

    def test_a_side_with_nothing_gives_empty_values(self, reviewing, claim):
        sides = reviewing.claim_sides(claim)

        assert sides["claimant"] == {"orcid": None, "organizations": [], "emails": []}
        assert sides["profile"] == {"orcid": None, "organizations": [], "emails": []}

    def test_the_profiles_credits_are_the_records_a_visitor_may_open(
        self, reviewing, claim, profile
    ):
        public = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        private = DatasetFactory(visibility=Visibility.PRIVATE)
        Contribution.add_to(profile, public)
        Contribution.add_to(profile, private)

        credits = reviewing.claim_sides(claim)["credits"]

        assert credits == credits_of(profile)
        assert (len(credits["rows"]), credits["hidden"]) == (1, 1)

    def test_a_public_project_is_listed_and_a_private_one_is_counted(
        self, reviewing, claim, profile
    ):
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        private = ProjectFactory(visibility=Visibility.PRIVATE)
        Contribution.add_to(profile, public)
        Contribution.add_to(profile, private)

        credits = reviewing.claim_sides(claim)["credits"]

        assert [row["name"] for row in credits["rows"]] == [str(public)]
        assert credits["hidden"] == 1

    def test_evidence_is_a_confirmed_email_at_each_organization_of_the_profile(
        self, reviewing, claim, claimant, profile
    ):
        affiliated = organization_at("Beta Lab", "beta.org")
        credited = organization_at("Alpha Institute", "alpha.org")
        both = organization_at("Gamma", "gamma.org")
        unverified = organization_at("Delta", "delta.org")
        elsewhere = organization_at("Epsilon", "epsilon.org")
        AffiliationFactory(person=profile, organization=affiliated)
        AffiliationFactory(person=profile, organization=both)
        AffiliationFactory(person=profile, organization=unverified)
        AffiliationFactory(person=profile, organization=elsewhere)
        Contribution.add_to(profile, ProjectFactory(), affiliation=credited)
        Contribution.add_to(profile, ProjectFactory(), affiliation=both)
        confirm(claimant, "me@beta.org")
        confirm(claimant, "me@alpha.org")
        confirm(claimant, "me@gamma.org")
        confirm(claimant, "also@mail.gamma.org")
        confirm(claimant, "me@delta.org", verified=False)
        confirm(claimant, "me@other.org")

        evidence = reviewing.claim_sides(claim)["evidence"]

        assert evidence == [
            ("me@alpha.org", credited),
            ("me@beta.org", affiliated),
            ("me@gamma.org", both),
        ]

    def test_a_claim_whose_profile_is_gone_has_a_profile_side_with_nothing(
        self, reviewing, claim, profile
    ):
        profile.delete()
        claim.refresh_from_db()

        sides = reviewing.claim_sides(claim)

        assert sides["profile"] == {"orcid": None, "organizations": [], "emails": []}
        assert sides["credits"] == {"rows": [], "hidden": 0}
        assert sides["evidence"] == []


class TestApproveClaim:
    def test_the_profiles_records_move_to_the_claimant_and_the_profile_goes(
        self, reviewing, manager, claim, claimant, profile
    ):
        project = ProjectFactory()
        Contribution.add_to(profile, project)
        identifier = ContributorIdentifierFactory(related=profile)
        organization = OrganizationFactory()
        AffiliationFactory(person=profile, organization=organization)
        confirm(profile, "lena@example.org")

        reviewing.approve_claim(claim)

        assert not Person.objects.filter(pk=profile.pk).exists()
        assert Contribution.objects.filter(
            contributor=claimant, object_id=project.pk
        ).exists()
        assert ContributorIdentifier.objects.filter(
            related=claimant, value=identifier.value
        ).exists()
        assert Affiliation.objects.filter(
            person=claimant, organization=organization
        ).exists()
        assert EmailAddress.objects.filter(
            user=claimant, email="lena@example.org"
        ).exists()

    def test_the_claim_is_approved_with_who_and_when(self, reviewing, manager, claim):
        before = timezone.now()

        reviewing.approve_claim(claim)

        decided = ProfileClaim.objects.get(pk=claim.pk)
        assert decided.status == ProfileClaim.Status.APPROVED
        assert decided.decided_by == manager
        assert decided.decided >= before
        assert decided.profile is None

    def test_the_join_is_logged_as_the_managers_decision(
        self, reviewing, manager, claim, claimant
    ):
        reviewing.approve_claim(claim)

        log = ClaimingAuditLog.objects.latest("timestamp")
        assert (log.method, log.success) == (ClaimMethod.ADMIN_MERGE, True)
        assert (log.initiated_by, log.target_person) == (manager, claimant)

    def test_the_claimant_is_emailed_once_when_the_decision_commits(
        self, reviewing, claim, claimant, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            reviewing.approve_claim(claim)

        assert len(mail.outbox) == 1
        assert mail.outbox[0].to == [claimant.email]

    def test_the_email_names_the_profile(
        self, reviewing, claim, profile, django_capture_on_commit_callbacks
    ):
        name = claim.profile_name

        with django_capture_on_commit_callbacks(execute=True):
            reviewing.approve_claim(claim)

        (sent,) = mail.outbox
        assert f'"{name}"' in sent.body

    def test_a_claim_whose_profile_is_gone_is_refused_and_stays_waiting(
        self, reviewing, claim, profile
    ):
        profile.delete()

        with pytest.raises(ReviewRefused):
            reviewing.approve_claim(claim)

        assert ProfileClaim.objects.get(pk=claim.pk).status == (
            ProfileClaim.Status.PENDING
        )

    def test_a_profile_claimed_since_is_refused_and_the_failure_is_kept(
        self, reviewing, claim, profile, django_capture_on_commit_callbacks
    ):
        Person.objects.filter(pk=profile.pk).update(is_claimed=True)

        with (
            django_capture_on_commit_callbacks(execute=True),
            pytest.raises(ReviewRefused),
        ):
            reviewing.approve_claim(claim)

        assert ProfileClaim.objects.get(pk=claim.pk).status == (
            ProfileClaim.Status.PENDING
        )
        assert Person.objects.filter(pk=profile.pk).exists()
        log = ClaimingAuditLog.objects.get(method=ClaimMethod.ADMIN_MERGE)
        assert log.success is False
        assert mail.outbox == []

    def test_a_profile_that_has_signed_in_since_is_refused_and_the_failure_is_kept(
        self, reviewing, claim, profile
    ):
        Person.objects.filter(pk=profile.pk).update(last_login=timezone.now())

        with pytest.raises(ReviewRefused):
            reviewing.approve_claim(claim)

        assert ProfileClaim.objects.get(pk=claim.pk).status == (
            ProfileClaim.Status.PENDING
        )
        assert Person.objects.filter(pk=profile.pk).exists()
        assert ClaimingAuditLog.objects.get(method=ClaimMethod.ADMIN_MERGE).success is (
            False
        )

    def test_a_second_decision_is_refused_and_changes_nothing(
        self, reviewing, claim, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            reviewing.approve_claim(claim)
        first = ProfileClaim.objects.get(pk=claim.pk)

        with django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ReviewRefused):
                reviewing.approve_claim(claim)
            with pytest.raises(ReviewRefused):
                reviewing.decline_claim(claim, reason="Changed my mind")

        again = ProfileClaim.objects.get(pk=claim.pk)
        assert (again.status, again.decided, again.decision_note) == (
            first.status,
            first.decided,
            "",
        )
        assert len(mail.outbox) == 1


class TestDecisionsAreRecorded:
    def test_an_approval_is_recorded_with_who_decided_and_on_whose_claim(
        self, reviewing, manager, claim, claimant
    ):
        from actstream.models import Action

        from fairdm.contributors.signals import AccountCare

        reviewing.approve_claim(claim)

        recorded = Action.objects.get(verb=AccountCare.CLAIM_APPROVED)
        assert (recorded.actor, recorded.target) == (manager, claimant)
        assert "Lena Hoffmann" in recorded.description

    def test_a_decline_is_recorded_and_a_refused_decision_is_not(
        self, reviewing, manager, claim, claimant
    ):
        from actstream.models import Action

        from fairdm.contributors.signals import AccountCare

        reviewing.decline_claim(claim)
        with pytest.raises(ReviewRefused):
            reviewing.approve_claim(claim)

        recorded = Action.objects.get(verb=AccountCare.CLAIM_DECLINED)
        assert (recorded.actor, recorded.target) == (manager, claimant)
        assert not Action.objects.filter(verb=AccountCare.CLAIM_APPROVED).exists()


class TestDeclineClaim:
    def test_the_claim_is_declined_with_who_when_and_why_and_the_profile_stays(
        self, reviewing, manager, claim, profile
    ):
        before = timezone.now()

        reviewing.decline_claim(claim, reason="The names only look alike.")

        decided = ProfileClaim.objects.get(pk=claim.pk)
        assert decided.status == ProfileClaim.Status.DECLINED
        assert decided.decided_by == manager
        assert decided.decided >= before
        assert decided.decision_note == "The names only look alike."
        assert decided.profile == profile
        assert Person.objects.filter(pk=profile.pk).exists()

    def test_the_email_carries_the_reason_when_one_was_given(
        self, reviewing, claim, claimant, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            reviewing.decline_claim(claim, reason="The names only look alike.")

        assert len(mail.outbox) == 1
        assert mail.outbox[0].to == [claimant.email]
        assert "The names only look alike." in mail.outbox[0].body

    def test_a_decline_without_a_reason_is_emailed_and_records_none(
        self, reviewing, claim, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            reviewing.decline_claim(claim)

        assert len(mail.outbox) == 1
        assert ProfileClaim.objects.get(pk=claim.pk).decision_note == ""
        (sent,) = mail.outbox
        assert not sent.body.rstrip().endswith(":")
        assert len([line for line in sent.body.splitlines() if line.strip()]) == 3
        assert "None" not in sent.body

    def test_a_second_decision_is_refused_and_changes_nothing(
        self, reviewing, claim, profile, django_capture_on_commit_callbacks
    ):
        with django_capture_on_commit_callbacks(execute=True):
            reviewing.decline_claim(claim, reason="First reason")
        first = ProfileClaim.objects.get(pk=claim.pk)

        with django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(ReviewRefused):
                reviewing.decline_claim(claim, reason="Second reason")
            with pytest.raises(ReviewRefused):
                reviewing.approve_claim(claim)

        again = ProfileClaim.objects.get(pk=claim.pk)
        assert (again.status, again.decided, again.decision_note) == (
            first.status,
            first.decided,
            "First reason",
        )
        assert Person.objects.filter(pk=profile.pk).exists()
        assert len(mail.outbox) == 1


class TestMailFailure:
    @pytest.fixture
    def broken_mail(self, monkeypatch):
        """A mail backend that cannot send."""

        send = EmailBackend.send_messages

        def refuse(self, messages):
            if any("claimant@example.com" in message.to for message in messages):
                raise OSError("The mail server is down.")
            return send(self, messages)

        monkeypatch.setattr(EmailBackend, "send_messages", refuse)
        # The project's logging setup disables the logger the test helper reports to,
        # and what it logs reaches the administrators by mail.
        monkeypatch.setattr(logging.getLogger("django.test"), "disabled", False)

    def test_an_approval_stands_and_the_failure_is_logged(
        self,
        reviewing,
        claim,
        profile,
        broken_mail,
        caplog,
        django_capture_on_commit_callbacks,
    ):
        with (
            caplog.at_level(logging.ERROR),
            django_capture_on_commit_callbacks(execute=True),
        ):
            reviewing.approve_claim(claim)

        assert ProfileClaim.objects.get(pk=claim.pk).status == (
            ProfileClaim.Status.APPROVED
        )
        assert not Person.objects.filter(pk=profile.pk).exists()
        assert any(record.levelno >= logging.ERROR for record in caplog.records)

    def test_a_decline_stands_and_the_failure_is_logged(
        self,
        reviewing,
        claim,
        broken_mail,
        caplog,
        django_capture_on_commit_callbacks,
    ):
        with (
            caplog.at_level(logging.ERROR),
            django_capture_on_commit_callbacks(execute=True),
        ):
            reviewing.decline_claim(claim, reason="No match")

        assert ProfileClaim.objects.get(pk=claim.pk).status == (
            ProfileClaim.Status.DECLINED
        )
        assert any(record.levelno >= logging.ERROR for record in caplog.records)


class TestDecideRequest:
    @pytest.fixture
    def asked(self, db):
        """A request to manage an organization nobody manages, for the community."""
        return OrganizationRequestFactory(goes_to=OrganizationRequest.GoesTo.COMMUNITY)

    def test_approving_makes_the_person_the_owner_and_records_the_decision(
        self, reviewing, manager, asked
    ):
        before = timezone.now()

        reviewing.decide_request(asked, approve=True)

        asked.refresh_from_db()
        row = asked.organization.affiliations.get(person=asked.person)
        assert (row.type, row.end_date) == (Affiliation.MembershipType.OWNER, None)
        assert asked.status == OrganizationRequest.Status.APPROVED
        assert asked.decided_by == manager
        assert asked.decided >= before

    def test_approving_makes_an_administrator_when_there_is_an_owner(
        self, reviewing, asked
    ):
        AffiliationFactory(
            organization=asked.organization,
            type=Affiliation.MembershipType.OWNER,
        )

        reviewing.decide_request(asked, approve=True)

        row = asked.organization.affiliations.get(person=asked.person)
        assert row.type == Affiliation.MembershipType.ADMIN

    def test_declining_grants_nothing_and_records_the_decision(
        self, reviewing, manager, asked
    ):
        reviewing.decide_request(asked, approve=False)

        asked.refresh_from_db()
        assert asked.status == OrganizationRequest.Status.DECLINED
        assert asked.decided_by == manager
        assert asked.decided is not None
        assert asked.decision_note == ""
        assert not asked.organization.affiliations.filter(person=asked.person).exists()

    @pytest.mark.parametrize("approve", [True, False])
    def test_a_request_that_goes_to_the_managers_is_refused(self, reviewing, approve):
        request = OrganizationRequestFactory(
            goes_to=OrganizationRequest.GoesTo.MANAGERS
        )

        with pytest.raises(ReviewRefused):
            reviewing.decide_request(request, approve=approve)

        request.refresh_from_db()
        assert request.status == OrganizationRequest.Status.PENDING
        assert request.decided_by is None

    @pytest.mark.parametrize("approve", [True, False])
    def test_a_second_decision_is_refused_and_changes_nothing(
        self, reviewing, asked, approve
    ):
        reviewing.decide_request(asked, approve=False)
        asked.refresh_from_db()
        decided, decided_by = asked.decided, asked.decided_by

        with pytest.raises(ReviewRefused):
            reviewing.decide_request(asked, approve=approve)

        asked.refresh_from_db()
        assert asked.status == OrganizationRequest.Status.DECLINED
        assert (asked.decided, asked.decided_by) == (decided, decided_by)
        assert not asked.organization.affiliations.filter(person=asked.person).exists()


@pytest.fixture
def objection(db):
    """An answer asking not to be listed, from a profile nobody can sign in to."""
    profile = Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")
    return InvitationFactory(profile=profile, answer=Invitation.Answer.OBJECTED)


@pytest.fixture
def not_me(db):
    """An answer saying the credited profile is not the person."""
    return InvitationFactory(answer=Invitation.Answer.NOT_ME)


def reviewed_by(invitation):
    """Return what an invitation records about its review."""
    invitation.refresh_from_db()
    return invitation.reviewed, invitation.reviewed_by


class TestWithhold:
    def test_the_name_is_withheld_and_the_answer_records_who_reviewed_it(
        self, reviewing, manager, objection
    ):
        reviewing.withhold(objection)

        assert WithheldProfile.objects.filter(person=objection.profile).exists()
        assert reviewed_by(objection) == (True, manager)

    @pytest.mark.parametrize(
        "make",
        [
            lambda: InvitationFactory(answer=Invitation.Answer.NOT_ME),
            lambda: InvitationFactory(answer=Invitation.Answer.JOINED),
            lambda: InvitationFactory(answer=""),
        ],
        ids=["not-me", "joined", "unanswered"],
    )
    def test_an_answer_that_is_not_an_objection_is_refused_and_changes_nothing(
        self, reviewing, make
    ):
        invitation = make()

        with pytest.raises(ReviewRefused):
            reviewing.withhold(invitation)

        assert reviewed_by(invitation) == (False, None)
        assert not WithheldProfile.objects.exists()

    def test_an_answer_already_reviewed_is_refused_and_changes_nothing(
        self, reviewing, manager, objection
    ):
        reviewing.keep(objection)

        with pytest.raises(ReviewRefused, match="already"):
            reviewing.withhold(objection)

        assert reviewed_by(objection) == (True, manager)
        assert not WithheldProfile.objects.exists()

    def test_a_profile_somebody_can_sign_in_to_is_refused_and_changes_nothing(
        self, reviewing, objection
    ):
        Person.objects.filter(pk=objection.profile.pk).update(
            is_active=True, is_claimed=True
        )

        with pytest.raises(ReviewRefused, match="sign in"):
            reviewing.withhold(objection)

        assert reviewed_by(objection) == (False, None)
        assert not WithheldProfile.objects.exists()

    def test_a_profile_already_withheld_is_refused_and_changes_nothing(
        self, reviewing, manager, objection
    ):
        Withholding(objection.profile).withhold(manager)

        with pytest.raises(ReviewRefused, match="already withheld"):
            reviewing.withhold(objection)

        assert reviewed_by(objection) == (False, None)


class TestKeep:
    def test_the_answer_records_who_reviewed_it_and_the_profile_is_untouched(
        self, reviewing, manager, objection
    ):
        name = objection.profile.name

        reviewing.keep(objection)

        assert reviewed_by(objection) == (True, manager)
        objection.profile.refresh_from_db()
        assert objection.profile.name == name
        assert not WithheldProfile.objects.exists()

    @pytest.mark.parametrize(
        "make",
        [
            lambda: InvitationFactory(answer=Invitation.Answer.NOT_ME),
            lambda: InvitationFactory(answer=Invitation.Answer.JOINED),
        ],
        ids=["not-me", "joined"],
    )
    def test_an_answer_that_is_not_an_objection_is_refused_and_changes_nothing(
        self, reviewing, make
    ):
        invitation = make()

        with pytest.raises(ReviewRefused):
            reviewing.keep(invitation)

        assert reviewed_by(invitation) == (False, None)

    def test_a_second_decision_is_refused_and_changes_nothing(
        self, reviewing, manager, objection
    ):
        reviewing.keep(objection)
        reviewed = Invitation.objects.get(pk=objection.pk)

        with pytest.raises(ReviewRefused, match="already"):
            reviewing.keep(objection)

        assert reviewed_by(objection) == (True, manager)
        assert objection.answered == reviewed.answered


class TestDealWith:
    def test_the_answer_records_who_reviewed_it_and_the_profile_is_untouched(
        self, reviewing, manager, not_me
    ):
        name = not_me.profile.name

        reviewing.deal_with(not_me)

        assert reviewed_by(not_me) == (True, manager)
        not_me.profile.refresh_from_db()
        assert not_me.profile.name == name

    @pytest.mark.parametrize(
        "make",
        [
            lambda: InvitationFactory(answer=Invitation.Answer.OBJECTED),
            lambda: InvitationFactory(answer=Invitation.Answer.JOINED),
        ],
        ids=["objected", "joined"],
    )
    def test_an_answer_that_is_not_a_not_me_is_refused_and_changes_nothing(
        self, reviewing, make
    ):
        invitation = make()

        with pytest.raises(ReviewRefused):
            reviewing.deal_with(invitation)

        assert reviewed_by(invitation) == (False, None)

    def test_a_second_decision_is_refused_and_changes_nothing(
        self, reviewing, manager, not_me
    ):
        reviewing.deal_with(not_me)

        with pytest.raises(ReviewRefused, match="already"):
            reviewing.deal_with(not_me)

        assert reviewed_by(not_me) == (True, manager)


class TestDecidingOnesOwnClaim:
    @pytest.mark.parametrize("decide", ["approve", "decline"])
    def test_the_claimant_cannot_decide_their_own_claim(self, claimant, claim, decide):
        own = Reviewing(claimant)

        with pytest.raises(ReviewRefused):
            if decide == "approve":
                own.approve_claim(claim)
            else:
                own.decline_claim(claim)

        claim.refresh_from_db()
        assert claim.status == ProfileClaim.Status.PENDING
        assert Person.objects.filter(pk=claim.profile_id).exists()


class TestDecisionsFailClosed:
    @pytest.mark.parametrize("decision", ["approve_claim", "decline_claim"])
    def test_a_decision_that_cannot_be_recorded_is_not_made(
        self, reviewing, claim, profile, decision
    ):
        from unittest import mock

        with (
            mock.patch(
                "fairdm.contrib.activity.receivers.action.send",
                side_effect=RuntimeError("down"),
            ),
            pytest.raises(ReviewRefused, match="could not be recorded"),
        ):
            getattr(reviewing, decision)(claim)

        claim.refresh_from_db()
        assert claim.status == ProfileClaim.Status.PENDING
        assert Person.objects.filter(pk=profile.pk).exists()
