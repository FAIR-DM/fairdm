"""Tests for the admin of invitations and profile claims."""

import pytest
from django.urls import reverse

from fairdm.contrib.onboarding.models import Invitation
from fairdm.factories import PersonFactory


@pytest.mark.django_db
class TestInvitationAdmin:
    def test_a_community_manager_marks_an_answer_as_dealt_with(self, admin_client):
        profile = PersonFactory(is_claimed=False)
        invitation = Invitation.objects.create(
            profile=profile, email="lena@example.com", answer=Invitation.Answer.NOT_ME
        )

        admin_client.post(
            reverse("admin:onboarding_invitation_changelist"),
            {"action": "mark_reviewed", "_selected_action": [invitation.pk]},
        )

        invitation.refresh_from_db()
        assert invitation.reviewed is True
        assert invitation.reviewed_by is not None

    @pytest.mark.parametrize("model", ["invitation", "profileclaim"])
    def test_the_lists_open(self, admin_client, model):
        response = admin_client.get(reverse(f"admin:onboarding_{model}_changelist"))

        assert response.status_code == 200


@pytest.mark.django_db
class TestProfileClaimAdmin:
    def claim(self):
        from fairdm.contrib.contributors.models import Contribution, Person
        from fairdm.contrib.onboarding.models import ProfileClaim
        from fairdm.factories import ProjectFactory

        profile = Person.objects.create_unclaimed(
            first_name="Lena", last_name="Hoffmann"
        )
        Contribution.add_to(profile, ProjectFactory())
        claimant = PersonFactory()
        claim = ProfileClaim.objects.create(
            claimant=claimant,
            profile=profile,
            profile_name=profile.name,
            evidence=ProfileClaim.Evidence.NAME,
        )
        return claim, claimant

    def run(self, admin_client, action, claim):
        return admin_client.post(
            reverse("admin:onboarding_profileclaim_changelist"),
            {"action": action, "_selected_action": [claim.pk]},
        )

    def test_approving_joins_the_profile_to_the_claimant(self, admin_client):
        claim, claimant = self.claim()

        self.run(admin_client, "approve", claim)

        claim.refresh_from_db()
        assert claim.status == "approved"
        assert claim.decided_by is not None
        assert claimant.contributions.count() == 1

    def test_declining_records_the_decision_and_joins_nothing(self, admin_client):
        claim, claimant = self.claim()

        self.run(admin_client, "decline", claim)

        claim.refresh_from_db()
        assert claim.status == "declined"
        assert claimant.contributions.count() == 0
