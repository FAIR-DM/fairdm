"""The page where a community manager reviews what is waiting for them."""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from fairdm.contrib.contributors.models import OrganizationRequest
from fairdm.portal_roles import PortalRoles
from fairdm.views import FairDMTemplateView

from .models import Invitation, ProfileClaim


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
    handlers = {}

    def test_func(self):
        """Allow a person who holds the Community Manager role."""
        return PortalRoles.is_held_by(self.request.user, PortalRoles.COMMUNITY_MANAGER)

    def get_page_title(self):
        """Title the page."""
        return _("Requests to review")

    def get_context_data(self, **kwargs):
        """Add the claims, the requests and the answers that wait."""
        context = super().get_context_data(**kwargs)
        context.update(
            claims=ProfileClaim.objects.waiting(),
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
