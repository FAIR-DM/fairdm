"""Tests for the ``seed_review_requests`` command: the data behind the review page."""

import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from demo.seed.review_requests import (
    CLAIMED_WITH_EVIDENCE,
    CLAIMED_WITHOUT_EVIDENCE,
    MANAGER_EMAIL,
)
from fairdm.contrib.contributors.models import (
    Contribution,
    Organization,
    OrganizationRequest,
    Person,
)
from fairdm.contrib.onboarding.models import Invitation, ProfileClaim
from fairdm.contrib.onboarding.reviewing import Reviewing
from fairdm.core.dataset.models import Dataset
from fairdm.management.commands.create_dev_accounts import DEV_ACCOUNT_PASSWORD
from fairdm.portal_roles import PortalRoles


def seed():
    call_command("seed_review_requests", verbosity=0)


def counts():
    """What the command leaves behind, one number for each kind of thing."""
    return {
        "people": Person.objects.count(),
        "organizations": Organization.objects.count(),
        "datasets": Dataset.all_objects.count(),
        "credits": Contribution.objects.count(),
        "claims": ProfileClaim.objects.count(),
        "requests": OrganizationRequest.objects.count(),
        "invitations": Invitation.objects.count(),
    }


def evidence_for(name):
    """Return what the page shows as evidence for the claim on the profile ``name``."""
    manager = Person.objects.get(email=MANAGER_EMAIL)
    claim = ProfileClaim.objects.get(profile_name=name)
    return Reviewing(manager).claim_sides(claim)["evidence"]


@pytest.mark.django_db
class TestSeedReviewRequests:
    @override_settings(DJANGO_ENV="production")
    def test_it_refuses_outside_development_and_creates_nothing(self):
        with pytest.raises(CommandError):
            seed()

        assert not ProfileClaim.objects.exists()

    def test_the_community_manager_signs_in_with_the_shared_password(self):
        seed()

        manager = Person.objects.get(email=MANAGER_EMAIL)
        assert manager.check_password(DEV_ACCOUNT_PASSWORD)
        assert manager.groups.filter(
            pk=Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name).pk
        ).exists()

    def test_the_page_has_two_claims_a_request_and_two_answers(self):
        seed()

        assert ProfileClaim.objects.waiting().count() == 2
        assert (
            OrganizationRequest.objects.waiting_for(
                OrganizationRequest.GoesTo.COMMUNITY
            ).count()
            == 1
        )
        assert set(Invitation.objects.waiting().values_list("answer", flat=True)) == {
            Invitation.Answer.OBJECTED,
            Invitation.Answer.NOT_ME,
        }

    def test_the_claimed_profiles_are_credited_on_a_record(self):
        seed()

        for name in (CLAIMED_WITH_EVIDENCE, CLAIMED_WITHOUT_EVIDENCE):
            claim = ProfileClaim.objects.get(profile_name=name)
            assert claim.profile.contributions.exists()

    def test_the_invited_profiles_are_credited_on_a_record(self):
        seed()

        for invitation in Invitation.objects.waiting():
            assert invitation.profile.contributions.exists()

    def test_only_the_first_claim_shows_the_claimant_at_the_organizations_domain(self):
        seed()

        assert evidence_for(CLAIMED_WITH_EVIDENCE)
        assert evidence_for(CLAIMED_WITHOUT_EVIDENCE) == []

    def test_run_twice_it_leaves_the_same_counts_and_evidence(self):
        seed()
        first = counts()

        seed()

        assert counts() == first
        assert evidence_for(CLAIMED_WITH_EVIDENCE)
        assert evidence_for(CLAIMED_WITHOUT_EVIDENCE) == []
