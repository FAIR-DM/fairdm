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
