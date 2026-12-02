"""Admin lists of invitations and profile claims, decided on the review page."""

from django.contrib import admin

from .models import Invitation, ProfileClaim


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    """Invitations sent to credited profiles, with what each person answered."""

    list_display = ("profile", "email", "invited_by", "created", "answer", "reviewed")
    list_filter = ("answer", "reviewed")
    search_fields = ("profile__name", "email")
    readonly_fields = ("token", "profile", "email", "invited_by", "created", "answered")

    actions = None

    def has_add_permission(self, request):
        """Refuse: invitations are made by the invitation flow only."""
        return False

    def has_change_permission(self, request, obj=None):
        """Refuse: answers are dealt with on the review page."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Refuse: an invitation is a record of what was asked."""
        return False


@admin.register(ProfileClaim)
class ProfileClaimAdmin(admin.ModelAdmin):
    """Claims made in the "Is this you?" step, listed for reading.

    A community manager decides them on the review page.
    """

    list_display = ("claimant", "profile_name", "evidence", "status", "created")
    list_filter = ("evidence", "status")
    search_fields = ("claimant__name", "profile_name")
    readonly_fields = (
        "claimant",
        "profile",
        "profile_name",
        "profile_summary",
        "evidence",
        "note",
        "status",
        "created",
        "decided",
        "decided_by",
    )
    actions = None

    def has_add_permission(self, request):
        """Refuse: claims are made in the "Is this you?" step only."""
        return False

    def has_change_permission(self, request, obj=None):
        """Refuse: claims are decided on the review page."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Refuse: a claim is a record of what was decided."""
        return False
