"""Admin for the answers a community manager decides: invitations and profile claims."""

from django.contrib import admin, messages
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import ClaimMethod
from fairdm.contrib.contributors.services.claiming import join_profile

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
    """Claims made in the "Is this you?" step, for a community manager to decide.

    Deciding needs the permission to change people, as merging does, because joining
    a profile destroys its record.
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
    actions = ["approve", "decline"]

    def get_actions(self, request):
        """Offer the decisions only to people who may change people."""
        actions = super().get_actions(request)
        if not request.user.has_perm("contributors.change_person"):
            actions.clear()
        return actions

    @admin.action(description=_("Join the profiles to the claimants"))
    def approve(self, request, queryset):
        """Join each pending claim's profile to its claimant and record the decision.

        Args:
            request: The current request.
            queryset: The selected claims.
        """
        for claim in queryset.filter(status=ProfileClaim.Status.PENDING):
            if claim.profile is None:
                self.message_user(
                    request,
                    _("%(name)s no longer exists.") % {"name": claim.profile_name},
                    level=messages.WARNING,
                )
                continue
            try:
                join_profile(
                    claim.claimant,
                    claim.profile,
                    ClaimMethod.ADMIN_MERGE,
                    initiated_by=request.user,
                )
            except ClaimingError as refusal:
                self.message_user(
                    request, f"{claim.profile_name}: {refusal}", level=messages.WARNING
                )
                continue
            self.decide(request, claim, ProfileClaim.Status.APPROVED)

    @admin.action(description=_("Decline the claims"))
    def decline(self, request, queryset):
        """Decline each pending claim and record the decision.

        Args:
            request: The current request.
            queryset: The selected claims.
        """
        for claim in queryset.filter(status=ProfileClaim.Status.PENDING):
            self.decide(request, claim, ProfileClaim.Status.DECLINED)

    def decide(self, request, claim, status):
        """Store a decision on a claim.

        Args:
            request: The current request.
            claim: The `ProfileClaim` decided.
            status: The `ProfileClaim.Status` it gets.
        """
        claim.status = status
        claim.decided = timezone.now()
        claim.decided_by = request.user
        claim.save(update_fields=["status", "decided", "decided_by"])
