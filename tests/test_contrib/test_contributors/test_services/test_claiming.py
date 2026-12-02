"""Tests for the claiming service functions."""

import pytest
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialLogin
from django.contrib.sites.models import Site

from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import ClaimingAuditLog, Person

ORCID_UID = "0000-0001-2345-6789"


@pytest.fixture
def unclaimed_person(db):
    return Person.objects.create_unclaimed(first_name="Ghost", last_name="User")


@pytest.fixture
def claimed_person(db):
    from fairdm.factories import PersonFactory

    p = PersonFactory(email="claimed@example.com", is_active=True, is_claimed=True)
    p.set_password("testpass123")
    p.save()
    return p


@pytest.fixture
def banned_person(db):
    from fairdm.factories import PersonFactory

    p = PersonFactory(email=None, is_active=False, is_claimed=False)
    return p


@pytest.fixture
def mock_sociallogin(unclaimed_person):
    """The ORCID sign-in that arrives for the unclaimed person, as allauth builds it."""
    app = SocialApp.objects.create(
        provider="orcid", name="ORCID", client_id="id", secret="secret"
    )
    app.sites.add(Site.objects.get_current())
    return SocialLogin(
        user=unclaimed_person,
        account=SocialAccount(provider="orcid", uid=ORCID_UID),
    )


class TestClaimViaOrcid:
    def test_happy_path_activates_and_claims_person(
        self, db, unclaimed_person, mock_sociallogin
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        result = claim_via_orcid(unclaimed_person, mock_sociallogin)

        unclaimed_person.refresh_from_db()
        assert result.pk == unclaimed_person.pk
        assert unclaimed_person.is_claimed is True
        assert unclaimed_person.is_active is True

    def test_happy_path_connects_social_account(
        self, db, unclaimed_person, mock_sociallogin
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        claim_via_orcid(unclaimed_person, mock_sociallogin)

        account = SocialAccount.objects.get(provider="orcid", uid=ORCID_UID)
        assert account.user_id == unclaimed_person.pk

    def test_already_claimed_raises_claiming_error(
        self, db, claimed_person, mock_sociallogin
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        with pytest.raises(ClaimingError):
            claim_via_orcid(claimed_person, mock_sociallogin)

    def test_banned_person_raises_claiming_error(
        self, db, banned_person, mock_sociallogin
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        with pytest.raises(ClaimingError):
            claim_via_orcid(banned_person, mock_sociallogin)

    def test_audit_log_written_on_success(self, db, unclaimed_person, mock_sociallogin):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        before_count = ClaimingAuditLog.objects.count()
        claim_via_orcid(unclaimed_person, mock_sociallogin)

        assert ClaimingAuditLog.objects.count() == before_count + 1
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert log.method == "orcid"
        assert log.success is True
        assert log.source_person_id == unclaimed_person.pk

    def test_failed_claim_logged_with_failure_reason(
        self, db, claimed_person, mock_sociallogin
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_orcid

        before_count = ClaimingAuditLog.objects.count()
        with pytest.raises(ClaimingError):
            claim_via_orcid(claimed_person, mock_sociallogin)

        assert ClaimingAuditLog.objects.count() == before_count + 1
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert log.success is False
        assert log.failure_reason != ""


class TestClaimViaEmail:
    def test_happy_path_claims_person(self, db, unclaimed_person, settings):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        result = claim_via_email(unclaimed_person)

        unclaimed_person.refresh_from_db()
        assert result.pk == unclaimed_person.pk
        assert unclaimed_person.is_claimed is True
        assert unclaimed_person.is_active is True

    def test_mandatory_verification_guard_silent_noop(
        self, db, unclaimed_person, settings
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "optional"

        result = claim_via_email(unclaimed_person)

        unclaimed_person.refresh_from_db()
        assert unclaimed_person.is_claimed is False
        assert result is None

    def test_already_claimed_raises_claiming_error(self, db, claimed_person, settings):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        with pytest.raises(ClaimingError):
            claim_via_email(claimed_person)

    def test_banned_person_raises_claiming_error(self, db, banned_person, settings):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        with pytest.raises(ClaimingError):
            claim_via_email(banned_person)

    def test_audit_log_written_on_success(self, db, unclaimed_person, settings):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        before_count = ClaimingAuditLog.objects.count()
        claim_via_email(unclaimed_person)

        assert ClaimingAuditLog.objects.count() == before_count + 1
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert log.method == "email"
        assert log.success is True

    def test_failed_claim_logged_with_failure_reason(
        self, db, claimed_person, settings
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_email

        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        before_count = ClaimingAuditLog.objects.count()
        with pytest.raises(ClaimingError):
            claim_via_email(claimed_person)

        assert ClaimingAuditLog.objects.count() == before_count + 1
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert log.success is False
        assert log.failure_reason != ""


class TestClaimViaToken:
    def test_the_signed_in_account_ends_up_with_the_profiles_contributions(
        self, db, unclaimed_person, claimed_person
    ):
        from fairdm.contrib.contributors.models import Contribution
        from fairdm.contrib.contributors.services.claiming import claim_via_token
        from fairdm.contrib.contributors.utils.tokens import generate_claim_token
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        Contribution.add_to(unclaimed_person, project)
        token = generate_claim_token(unclaimed_person)

        result = claim_via_token(token, claimed_person)

        assert result.pk == claimed_person.pk
        assert Contribution.objects.filter(
            contributor=claimed_person, object_id=project.pk
        ).exists()
        assert not Person.objects.filter(pk=unclaimed_person.pk).exists()

    def test_banned_target_person_raises_claiming_error(
        self, db, banned_person, claimed_person
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_token
        from fairdm.contrib.contributors.utils.tokens import generate_claim_token

        token = generate_claim_token(banned_person)

        with pytest.raises(ClaimingError):
            claim_via_token(token, claimed_person)

    def test_a_refused_token_is_logged_with_its_reason(
        self, db, unclaimed_person, claimed_person
    ):
        from fairdm.contrib.contributors.services.claiming import claim_via_token

        before_count = ClaimingAuditLog.objects.count()
        with pytest.raises(ClaimingError):
            claim_via_token("tampered.token.string", claimed_person)

        assert ClaimingAuditLog.objects.count() == before_count + 1
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert log.success is False
        assert log.failure_reason != ""


class TestJoinProfile:
    def test_the_profiles_names_are_kept_and_the_join_is_logged(
        self, db, unclaimed_person, claimed_person
    ):
        from fairdm.contrib.contributors.models import ClaimMethod
        from fairdm.contrib.contributors.services.claiming import join_profile

        join_profile(claimed_person, unclaimed_person, ClaimMethod.ORCID)

        claimed_person.refresh_from_db()
        assert unclaimed_person.name in claimed_person.alternative_names
        log = ClaimingAuditLog.objects.latest("timestamp")
        assert (log.method, log.success) == (ClaimMethod.ORCID, True)
        assert log.target_person_id == claimed_person.pk

    def test_a_claimed_profile_is_refused_and_logged(self, db, claimed_person):
        from fairdm.contrib.contributors.models import ClaimMethod
        from fairdm.contrib.contributors.services.claiming import join_profile
        from fairdm.factories import PersonFactory

        other = PersonFactory(is_claimed=True, is_active=True)

        with pytest.raises(ClaimingError):
            join_profile(claimed_person, other, ClaimMethod.EMAIL)

        assert ClaimingAuditLog.objects.latest("timestamp").success is False
        assert Person.objects.filter(pk=other.pk).exists()

    def test_an_unclaimed_profile_that_has_signed_in_is_refused_and_logged(
        self, db, unclaimed_person, claimed_person
    ):
        from django.utils import timezone

        from fairdm.contrib.contributors.models import ClaimMethod
        from fairdm.contrib.contributors.services.claiming import join_profile

        Person.objects.filter(pk=unclaimed_person.pk).update(last_login=timezone.now())

        with pytest.raises(ClaimingError, match="already been claimed"):
            join_profile(claimed_person, unclaimed_person, ClaimMethod.ADMIN_MERGE)

        log = ClaimingAuditLog.objects.latest("timestamp")
        assert (log.success, log.failure_reason) == (
            False,
            "Person is already claimed.",
        )
        assert Person.objects.filter(pk=unclaimed_person.pk).exists()

    def test_a_profile_cannot_join_itself(self, db, claimed_person):
        from fairdm.contrib.contributors.models import ClaimMethod
        from fairdm.contrib.contributors.services.claiming import join_profile

        with pytest.raises(ClaimingError):
            join_profile(claimed_person, claimed_person, ClaimMethod.EMAIL)
