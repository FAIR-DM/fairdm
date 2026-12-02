"""The views that manage an organization."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from fairdm.contrib.contributors.models import (
    Affiliation,
    Organization,
    OrganizationRequest,
)
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused
from fairdm.core.vocabularies import ROR
from fairdm.views import FairDMTemplateView

Type = Affiliation.MembershipType


class OrganizationPeopleView(
    LoginRequiredMixin, UserPassesTestMixin, FairDMTemplateView
):
    """Who is waiting, who manages and who is listed as a member of an organization.

    It is open to the organization's current owner and administrators and to community
    managers, and refused to everyone else. Every change is made by ``Managing``, which
    says in a sentence when it refuses one.

    Attributes:
        row_actions: The posted action names that act on an affiliation, each with the
            ``Managing`` method that does it and the message shown when it is done.
        request_actions: The same for the actions that act on a request to manage.
        organization: The organization, set when the request is dispatched.
    """

    template_name = "onboarding/organizations/people.html"

    row_actions = {
        "list-join": (
            "list_as_member",
            gettext_lazy("%(person)s is listed as a member."),
        ),
        "decline-join": ("decline", gettext_lazy("%(person)s is not listed.")),
        "make-member": ("make_member", gettext_lazy("%(person)s is now a member.")),
        "make-manager": ("make_manager", gettext_lazy("%(person)s is now a manager.")),
        "transfer": ("hand_over", gettext_lazy("%(person)s now owns the page.")),
        "remove": ("remove", gettext_lazy("%(person)s is no longer listed.")),
    }
    request_actions = {
        "approve-manage": (
            "approve_request",
            gettext_lazy("%(person)s can now manage the page."),
        ),
        "decline-manage": (
            "decline_request",
            gettext_lazy("%(person)s's request is declined."),
        ),
    }

    def dispatch(self, request, *args, **kwargs):
        """Find the organization by its uuid, a 404 when there is none."""
        self.organization = get_object_or_404(Organization, uuid=kwargs["uuid"])
        return super().dispatch(request, *args, **kwargs)

    def test_func(self):
        """Allow whoever may edit the organization: its managers and community managers."""
        return self.organization.is_editable_by(self.request.user)

    def get_page_title(self):
        """Title the page with the organization's name."""
        return _("%(name)s: people") % {"name": self.organization.name}

    def get_page_lead(self):
        """Say the organization's registry ID and email domains."""
        held = self.organization.identifiers.filter(type_id=ROR).first()
        lead = (
            _("ROR %(id)s") % {"id": held.value}
            if held
            else _("Not in the Research Organization Registry")
        )
        domains = self.organization.domains()
        if domains:
            lead += " · " + _("email domains %(domains)s") % {
                "domains": ", ".join(domains)
            }
        return lead

    def get_page_actions(self):
        """Offer the organization's public page."""
        return [
            {
                "text": _("Its public page"),
                "href": self.organization.get_absolute_url(),
            }
        ]

    def get_context_data(self, **kwargs):
        """Add who waits, who manages, who is listed and whether to offer the hand-over."""
        context = super().get_context_data(**kwargs)
        user = self.request.user
        affiliations = self.organization.affiliations
        waiting = Managing(self.organization, by=user).people_waiting()
        context.update(
            organization=self.organization,
            joining=[
                {
                    "affiliation": affiliation,
                    "email": Affiliating(affiliation.person).confirmed_email_at(
                        self.organization
                    ),
                }
                for affiliation in waiting.affiliations
            ],
            asking=waiting.requests,
            managers=affiliations.managers()
            .select_related("person")
            .order_by("-type", "person__name"),
            members=affiliations.current()
            .filter(type=Type.MEMBER)
            .select_related("person")
            .order_by("person__name"),
            can_hand_over=affiliations.owners().filter(person_id=user.pk).exists(),
        )
        return context

    def post(self, request, *args, **kwargs):
        """Do the posted action through ``Managing`` and go back to the page.

        The action names the one ``Managing`` method that runs. The affiliation or
        request it acts on is fetched among the organization's own, so another
        organization's row is a 404. A refusal is shown as an error message.

        Args:
            request: The request.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            A redirect to the page.
        """
        action = request.POST.get("action")
        managing = Managing(self.organization, by=request.user)
        if action in self.row_actions:
            method, done = self.row_actions[action]
            row = get_object_or_404(
                Affiliation,
                pk=request.POST.get("aff"),
                organization=self.organization,
            )
        elif action in self.request_actions:
            method, done = self.request_actions[action]
            row = get_object_or_404(
                OrganizationRequest,
                pk=request.POST.get("req"),
                organization=self.organization,
            )
        else:
            return redirect(request.path)
        person = row.person
        try:
            getattr(managing, method)(row)
        except ManagingRefused as refused:
            messages.error(request, str(refused))
        else:
            messages.success(request, done % {"person": person})
        return redirect(request.path)
