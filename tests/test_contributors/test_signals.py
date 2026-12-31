"""Tests for the email_confirmed signal handler."""

import pytest
from allauth.account.models import EmailAddress
from allauth.account.signals import email_confirmed, user_signed_up
from allauth.socialaccount.models import SocialAccount, SocialLogin
from allauth.socialaccount.signals import (
    social_account_added,
    social_account_removed,
)

from fairdm.contributors.models import ContributorIdentifier, Person
from fairdm.core.vocabularies import ORCID
from fairdm.factories import ContributorIdentifierFactory, PersonFactory

EMAIL = "signal_test@example.com"


@pytest.fixture
def unclaimed_person_with_email(db):
    person = Person.objects.create_unclaimed(first_name="Signal", last_name="Test")
    person.email = EMAIL
    person.save()
    return person


def confirm(email):
    address = EmailAddress(email=email)
    email_confirmed.send(sender=EmailAddress, request=None, email_address=address)


class TestClaimVerifiedSignUp:
    def test_a_sign_up_with_a_verified_address_claims_the_profile(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        EmailAddress.objects.create(
            user=unclaimed_person_with_email, email=EMAIL, verified=True, primary=True
        )

        user_signed_up.send(
            sender=Person, request=None, user=unclaimed_person_with_email
        )

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is True

    def test_a_sign_up_whose_address_is_not_verified_claims_nothing(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        EmailAddress.objects.create(
            user=unclaimed_person_with_email, email=EMAIL, verified=False, primary=True
        )

        user_signed_up.send(
            sender=Person, request=None, user=unclaimed_person_with_email
        )

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is False

    def test_a_verified_address_that_is_not_the_profiles_own_claims_nothing(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        EmailAddress.objects.create(
            user=unclaimed_person_with_email,
            email="someone.else@example.org",
            verified=True,
            primary=True,
        )

        user_signed_up.send(
            sender=Person, request=None, user=unclaimed_person_with_email
        )

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is False


class TestHandleEmailConfirmed:
    def test_confirming_an_unclaimed_persons_email_claims_them(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"

        confirm(EMAIL)

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is True

    def test_confirming_an_email_claims_nobody_when_verification_is_not_mandatory(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "optional"

        confirm(EMAIL)

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is False

    def test_confirming_an_unknown_email_leaves_other_people_unclaimed(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"

        confirm("no_such_person@example.com")

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is False

    def test_a_claim_that_fails_is_swallowed_and_leaves_the_person_unclaimed(
        self, unclaimed_person_with_email, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        Person.objects.filter(pk=unclaimed_person_with_email.pk).update(is_active=False)

        confirm(EMAIL)

        unclaimed_person_with_email.refresh_from_db()
        assert unclaimed_person_with_email.is_claimed is False


ORCID_ID = "0000-0002-1825-0097"


def orcid_values(person):
    return list(
        ContributorIdentifier.objects.filter(related=person, type_id=ORCID).values_list(
            "value", flat=True
        )
    )


class TestOrcidReceivers:
    def test_connecting_an_orcid_account_puts_its_id_on_the_profile(self, db):
        person = PersonFactory(is_claimed=True)
        account = SocialAccount.objects.create(
            user=person, provider="orcid", uid=ORCID_ID
        )
        sociallogin = SocialLogin(user=person, account=account)

        social_account_added.send(
            sender=SocialLogin, request=None, sociallogin=sociallogin
        )

        assert orcid_values(person) == [ORCID_ID]

    def test_removing_an_orcid_account_takes_its_id_off_the_profile(self, db):
        person = PersonFactory(is_claimed=True)
        account = SocialAccount.objects.create(
            user=person, provider="orcid", uid=ORCID_ID
        )
        ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)
        account.delete()

        social_account_removed.send(
            sender=SocialAccount, request=None, socialaccount=account
        )

        assert orcid_values(person) == []

    def test_another_provider_is_ignored(self, db):
        person = PersonFactory(is_claimed=True)
        account = SocialAccount.objects.create(
            user=person, provider="github", uid=ORCID_ID
        )
        ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)
        sociallogin = SocialLogin(user=person, account=account)

        social_account_added.send(
            sender=SocialLogin, request=None, sociallogin=sociallogin
        )
        social_account_removed.send(
            sender=SocialAccount, request=None, socialaccount=account
        )

        assert orcid_values(person) == [ORCID_ID]


@pytest.mark.django_db
class TestImpersonationIsRecorded:
    def test_starting_and_ending_each_write_a_row(self):
        from hijack.signals import hijack_ended, hijack_started

        from fairdm.contributors.models import ClaimingAuditLog, ClaimMethod
        from fairdm.factories import PersonFactory

        staff = PersonFactory()
        target = PersonFactory()

        hijack_started.send(sender=None, hijacker=staff, hijacked=target, request=None)
        hijack_ended.send(sender=None, hijacker=staff, hijacked=target, request=None)

        rows = ClaimingAuditLog.objects.filter(method=ClaimMethod.IMPERSONATION)
        assert [
            (r.initiated_by, r.source_person, r.details["event"])
            for r in rows.order_by("pk")
        ] == [
            (staff, target, "started"),
            (staff, target, "ended"),
        ]
