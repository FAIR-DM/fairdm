"""Admin for the answers a community manager decides: invitations and profile claims."""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Invitation, ProfileClaim


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    """Invitations sent to credited profiles, with what each person answered."""

    list_display = ("profile", "email", "invited_by", "created", "answer", "reviewed")
    list_filter = ("answer", "reviewed")
    search_fields = ("profile__name", "email")
    readonly_fields = ("token", "profile", "email", "invited_by", "created", "answered")

    @admin.action(description=_("Mark the selected answers as dealt with"))
    def mark_reviewed(self, request, queryset):
        """Record that the selected answers were dealt with, and by whom.

        Args:
            request: The current request.
            queryset: The selected invitations.
        """
        queryset.update(reviewed=True, reviewed_by=request.user)

    actions = ["mark_reviewed"]


@admin.register(ProfileClaim)
class ProfileClaimAdmin(admin.ModelAdmin):
    """Claims made in the "Is this you?" step, for a community manager to read."""

    list_display = ("claimant", "profile_name", "evidence", "status", "created")
    list_filter = ("evidence", "status")
    search_fields = ("claimant__name", "profile_name")
