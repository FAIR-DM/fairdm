"""Tests for the admin of invitations and profile claims."""

import pytest
from django.contrib import admin
from django.urls import reverse

from fairdm.contrib.onboarding.admin import InvitationAdmin, ProfileClaimAdmin
from fairdm.contrib.onboarding.models import Invitation, ProfileClaim


@pytest.mark.django_db
class TestListOnlyAdmin:
    @pytest.mark.parametrize("model", ["invitation", "profileclaim"])
    def test_the_lists_open(self, admin_client, model):
        response = admin_client.get(reverse(f"admin:onboarding_{model}_changelist"))

        assert response.status_code == 200

    @pytest.mark.parametrize(
        ("model", "model_admin"),
        [(Invitation, InvitationAdmin), (ProfileClaim, ProfileClaimAdmin)],
    )
    def test_nothing_is_added_changed_or_deleted_there(
        self, rf, admin_user, model, model_admin
    ):
        request = rf.get("/")
        request.user = admin_user
        site_admin = model_admin(model, admin.site)

        assert site_admin.has_add_permission(request) is False
        assert site_admin.has_change_permission(request) is False
        assert site_admin.has_delete_permission(request) is False

    @pytest.mark.parametrize(
        ("model", "model_admin"),
        [(Invitation, InvitationAdmin), (ProfileClaim, ProfileClaimAdmin)],
    )
    def test_no_action_is_offered(self, rf, admin_user, model, model_admin):
        request = rf.get("/")
        request.user = admin_user
        site_admin = model_admin(model, admin.site)

        assert dict(site_admin.get_actions(request)) == {}
