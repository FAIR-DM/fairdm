"""The page where a community manager reviews what is waiting for them."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from fairdm.contrib.contributors.models import OrganizationRequest
from fairdm.portal_roles import PortalRoles
from fairdm.views import FairDMTemplateView

from .models import Invitation, ProfileClaim
from .review_forms import DeclineForm
from .reviewing import Reviewing, ReviewRefused


class ReviewRequestsView(LoginRequiredMixin, UserPassesTestMixin, FairDMTemplateView):
    """What waits for a community manager: claims, requests and invitation answers.

    It is open to active Community Managers and refused to everyone else, a superuser
    included. A posted ``action`` and ``pk`` run the handler registered for the action.

    Attributes:
        handlers: The posted action names, each with the name of the method that
            carries it out. A handler takes the request and the row's pk.
    """

    template_name = "onboarding/review/requests.html"
    page_lead = gettext_lazy(
        "People asking to join a profile that matches only by name, to manage an "
        "organisation nobody manages yet, or not to be listed."
    )
    handlers = {
        "approve-claim": "approve_claim",
        "decline-claim": "decline_claim",
        "approve-request": "approve_request",
        "decline-request": "decline_request",
        "withhold-name": "withhold_name",
        "keep-profile": "keep_profile",
        "deal-with": "deal_with",
    }

    def test_func(self):
        """Allow a person who holds the Community Manager role."""
        return PortalRoles.is_held_by(self.request.user, PortalRoles.COMMUNITY_MANAGER)

    def get_page_title(self):
        """Title the page."""
        return _("Requests to review")

    def get_context_data(self, **kwargs):
        """Add the claims, the requests and the answers that wait."""
        context = super().get_context_data(**kwargs)
        reviewing = Reviewing(self.request.user)
        context.update(
            claims=[
                {
                    "claim": claim,
                    "sides": reviewing.claim_sides(claim),
                    "form": DeclineForm(
                        initial={"pk": claim.pk}, auto_id=f"decline-{claim.pk}-%s"
                    ),
                }
                for claim in ProfileClaim.objects.waiting()
            ],
            requests=OrganizationRequest.objects.waiting_for(
                OrganizationRequest.GoesTo.COMMUNITY
            ),
            answers=Invitation.objects.waiting(),
        )
        return context

    def post(self, request, *args, **kwargs):
        """Run the handler for the posted action, then show the page again.

        Args:
            request: The current request.
            *args: Unused positional arguments.
            **kwargs: Unused keyword arguments.

        Returns:
            A redirect to the page.

        Raises:
            Http404: The pk is not a number or the action is not one of the handlers.
        """
        action = request.POST.get("action", "")
        try:
            pk = int(request.POST.get("pk", ""))
        except ValueError:
            raise Http404 from None
        if action not in self.handlers:
            raise Http404
        getattr(self, self.handlers[action])(request, pk)
        return redirect(request.path)

    def approve_claim(self, request, pk):
        """Join the claimed profile to the claimant and tell the manager how it went.

        Args:
            request: The current request.
            pk: The pk of the claim.
        """
        claim = get_object_or_404(ProfileClaim, pk=pk)
        try:
            Reviewing(request.user).approve_claim(claim)
        except ReviewRefused as refused:
            messages.error(request, str(refused))
        else:
            messages.success(
                request,
                _("%(profile)s is joined to %(claimant)s's profile.")
                % {"profile": claim.profile_name, "claimant": claim.claimant.name},
            )

    def decline_claim(self, request, pk):
        """Decline the claim with the reason the manager gave and say so.

        Args:
            request: The current request.
            pk: The pk of the claim.
        """
        claim = get_object_or_404(ProfileClaim, pk=pk)
        form = DeclineForm(request.POST)
        reason = form.cleaned_data["reason"] if form.is_valid() else ""
        try:
            Reviewing(request.user).decline_claim(claim, reason)
        except ReviewRefused as refused:
            messages.error(request, str(refused))
        else:
            messages.success(
                request,
                _("Declined. %(claimant)s is emailed the decision.")
                % {"claimant": claim.claimant.name},
            )

    def approve_request(self, request, pk):
        """Make the person a manager of the organization and say so.

        Args:
            request: The current request.
            pk: The pk of the organization request.
        """
        self.decide_request(request, pk, approve=True)

    def decline_request(self, request, pk):
        """Decline the request, granting nothing, and say so.

        Args:
            request: The current request.
            pk: The pk of the organization request.
        """
        self.decide_request(request, pk, approve=False)

    def decide_request(self, request, pk, approve):
        """Decide the request as the community and tell the manager how it went.

        Args:
            request: The current request.
            pk: The pk of the organization request.
            approve: True to approve it, False to decline it.
        """
        asked = get_object_or_404(OrganizationRequest, pk=pk)
        try:
            Reviewing(request.user).decide_request(asked, approve)
        except ReviewRefused as refused:
            messages.error(request, str(refused))
            return
        values = {"person": asked.person.name, "organization": asked.organization.name}
        if approve:
            text = _("%(person)s now manages %(organization)s.") % values
        else:
            text = _("Declined. %(person)s does not manage %(organization)s.") % values
        messages.success(request, text)

    def withhold_name(self, request, pk):
        """Withhold the name of the person who asked not to be listed and say so.

        Args:
            request: The current request.
            pk: The pk of the invitation.
        """
        invitation = get_object_or_404(Invitation, pk=pk)
        self.decide_answer(
            request,
            Reviewing(request.user).withhold,
            invitation,
            _("%(person)s's name is withheld."),
        )

    def keep_profile(self, request, pk):
        """Leave the profile as it is and say so.

        Args:
            request: The current request.
            pk: The pk of the invitation.
        """
        invitation = get_object_or_404(Invitation, pk=pk)
        self.decide_answer(
            request,
            Reviewing(request.user).keep,
            invitation,
            _("%(person)s's profile is kept as it is."),
        )

    def deal_with(self, request, pk):
        """Mark the answer dealt with and say so.

        Args:
            request: The current request.
            pk: The pk of the invitation.
        """
        invitation = get_object_or_404(Invitation, pk=pk)
        self.decide_answer(
            request,
            Reviewing(request.user).deal_with,
            invitation,
            _("The answer from %(person)s is dealt with."),
        )

    def decide_answer(self, request, decide, invitation, success):
        """Run a decision on an answer and tell the manager how it went.

        Args:
            request: The current request.
            decide: The `Reviewing` method that makes the decision.
            invitation: The `Invitation` decided.
            success: The sentence shown when it worked, with ``%(person)s`` for the
                name of the profile as the manager saw it.
        """
        person = invitation.profile.name
        try:
            decide(invitation)
        except ReviewRefused as refused:
            messages.error(request, str(refused))
        else:
            messages.success(request, success % {"person": person})
