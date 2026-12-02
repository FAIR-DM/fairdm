"""The views that manage an organization."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views import View

from fairdm.contrib.contributors.models import (
    Affiliation,
    Organization,
    OrganizationRequest,
)
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused
from fairdm.contrib.contributors.services.registries import (
    RegistryUnavailable,
    Ror,
    count_search,
)
from fairdm.core.vocabularies import ROR
from fairdm.views import FairDMTemplateView

from .organization_forms import NewOrganizationForm, TakeControlForm
from .picker import MANAGE_PICKER, PARENT_PICKER, organization_results

Type = Affiliation.MembershipType


def registry_id_of(organization):
    """Return the registry ID an organization holds.

    Args:
        organization: The organization.

    Returns:
        The bare ROR ID, the identifier as stored when it is not in the form of one,
        or None when the organization holds none.
    """
    held = organization.identifiers.filter(type_id=ROR).first()
    if held is None:
        return None
    return Ror().identifier_in(held.value) or held.value


class ManageOrganizationsView(LoginRequiredMixin, FairDMTemplateView):
    """The organizations a person manages, their requests and a picker for more.

    ``stage=results`` answers with the picker's results alone, for htmx.

    Attributes:
        results_template: The picker's results component.
    """

    template_name = "onboarding/organizations/manage.html"
    results_template = "cotton/onboarding/organization_results.html"
    page_lead = gettext_lazy(
        "Look after an organisation's page in the portal: who belongs to it, and who "
        "else may manage it."
    )

    def get_page_title(self):
        """Title the page."""
        return _("Manage an organisation")

    def here(self):
        """Return the page's address with a query in it, which the picker extends."""
        return self.request.path + "?x=1"

    def picker_context(self):
        """Return what the picker's search and results read."""
        query = self.request.GET.get("aq", "")
        return {
            "here": self.here(),
            "picker": MANAGE_PICKER,
            **organization_results(self.request.user, query, self.here()),
        }

    def get_context_data(self, **kwargs):
        """Add what the person manages, their requests and the picker."""
        context = super().get_context_data(**kwargs)
        person = self.request.user
        affiliations = (
            person.affiliations.managers()
            .select_related("organization")
            .order_by("organization__name")
        )
        context["managed"] = [
            {
                "affiliation": affiliation,
                "organization": affiliation.organization,
                "ror": registry_id_of(affiliation.organization),
                "waiting": Managing(affiliation.organization, by=person)
                .people_waiting()
                .count,
            }
            for affiliation in affiliations
        ]
        context["requests"] = OrganizationRequest.objects.filter(
            person=person
        ).select_related("organization")
        context.update(self.picker_context())
        return context

    def get(self, request, *args, **kwargs):
        """Draw the page, or the picker's results when ``stage`` asks for them."""
        if request.GET.get("stage") == "results":
            return render(request, self.results_template, self.picker_context())
        return super().get(request, *args, **kwargs)


class NewOrganizationView(LoginRequiredMixin, FairDMTemplateView):
    """The page that adds an organization the portal and the registry do not list.

    The person becomes its owner and lands on its people page. Its parent is chosen
    with the organization picker: ``stage=results`` answers with the picker's results,
    ``stage=search`` with the picker, and ``stage=parent`` with the parent a row chose.

    Attributes:
        results_template: The picker's results component.
        search_template: The picker component.
        chosen_template: The component that shows the chosen parent.
    """

    template_name = "onboarding/organizations/new.html"
    results_template = "cotton/onboarding/organization_results.html"
    search_template = "cotton/onboarding/affiliation_search.html"
    chosen_template = "cotton/onboarding/parent_chosen.html"
    page_lead = gettext_lazy(
        "For a research group, lab or organisation the Research Organization "
        "Registry doesn't list."
    )

    def get_page_title(self):
        """Title the page."""
        return _("Add an organisation")

    def here(self):
        """Return the page's address with a query in it, which the picker extends."""
        return self.request.path + "?x=1"

    def picker_context(self, retry=False):
        """Return what the parent picker reads.

        Args:
            retry: Whether to ask the person to try the registry again.
        """
        query = self.request.GET.get("aq", "")
        return {
            "here": self.here(),
            "retry": retry,
            "picker": PARENT_PICKER,
            **organization_results(self.request.user, query, self.here(), parent=True),
        }

    def search_context(self, retry=False):
        """Return what the picker component reads when it is drawn on its own.

        Args:
            retry: Whether to ask the person to try the registry again.
        """
        return {**PARENT_PICKER, **self.picker_context(retry=retry)}

    def get_form(self, data=None):
        """Return the form, with the searched name filled in on a first visit.

        Args:
            data: The posted values, or None.
        """
        initial = {"name": self.request.GET.get("name", "")}
        return NewOrganizationForm(data, initial=initial, person=self.request.user)

    def get_context_data(self, **kwargs):
        """Add the form, the parent picker and the parent already chosen."""
        context = super().get_context_data(**kwargs)
        form = kwargs.get("form") or self.get_form()
        context["form"] = form
        context.update(self.picker_context())
        context["chosen"] = form.chosen_parent()
        return context

    def get(self, request, *args, **kwargs):
        """Draw the page, or the part of the picker that ``stage`` names."""
        stage = request.GET.get("stage")
        if stage == "results":
            return render(request, self.results_template, self.picker_context())
        if stage == "search":
            return render(request, self.search_template, self.search_context())
        if stage == "parent":
            return self.chosen_parent()
        return super().get(request, *args, **kwargs)

    def chosen_parent(self):
        """Answer a row of the picker with the parent it chose.

        Returns:
            The chosen parent and a link to choose again, or the picker again with a
            request to try again when the registry cannot give the parent.
        """
        form = self.get_form()
        chosen = form.chosen_parent(self.request.GET.get("parent", ""))
        if chosen is None:
            return render(
                self.request, self.search_template, self.search_context(retry=True)
            )
        return render(
            self.request,
            self.chosen_template,
            {"here": self.here(), "chosen": chosen},
        )

    def post(self, request, *args, **kwargs):
        """Add the organization and go to its people page.

        Args:
            request: The request, with the organization's details.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            A redirect to the new organization's people page, or the form again with
            its errors.
        """
        form = self.get_form(request.POST)
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(form=form))
        organization = form.save()
        messages.success(
            request,
            _("%(name)s is in the portal, and you manage its page.")
            % {"name": organization.name},
        )
        return redirect("onboarding:organization-people", uuid=organization.uuid)


class OrganizationPickView(LoginRequiredMixin, View):
    """Lead a picked row on to the page for taking control of its organization.

    A portal organization is read by its uuid. A registry organization is read by its
    ID, fetched from the registry and added to the portal when it is not held. Either
    way the answer redirects the htmx request to the take-control page, reversed from
    the organization's uuid. A request without the htmx header is refused.
    """

    search_template = "cotton/onboarding/affiliation_search.html"

    def get(self, request, *args, **kwargs):
        """Answer a pick.

        Args:
            request: The request, which must carry the ``HX-Request`` header.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            An empty answer with ``HX-Redirect``; the picker again with ``retry`` set
            when the registry cannot be asked; a 400 without the htmx header.

        Raises:
            Http404: The portal has no such organization, or the registry has no such
                record or the ID is malformed.
        """
        if request.headers.get("HX-Request") != "true":
            return HttpResponseBadRequest(_("This is asked for by the picker."))
        if request.GET.get("org"):
            organization = get_object_or_404(Organization, uuid=request.GET["org"])
        else:
            try:
                organization = self.from_registry(request.GET.get("ror", ""))
            except RegistryUnavailable:
                return self.retry()
        response = HttpResponse()
        response["HX-Redirect"] = reverse(
            "onboarding:organization-take-control",
            kwargs={"uuid": organization.uuid},
        )
        return response

    def from_registry(self, identifier):
        """Return the portal's organization for a registry ID, adding it if needed.

        Args:
            identifier: The ROR ID given in the request, which is never trusted.

        Returns:
            The organization.

        Raises:
            Http404: The ID is malformed or the registry holds no such record.
            RegistryUnavailable: The registry could not be asked, or the person has
                asked too often this minute.
        """
        count_search(self.request.user)
        record = Ror().fetch(identifier)
        if record is None:
            raise Http404("The registry holds no such organization.")
        return Ror().profile(record)

    def retry(self):
        """Return the picker again with the request to try again."""
        here = reverse("onboarding:organization-manage") + "?x=1"
        context = {
            "here": here,
            **MANAGE_PICKER,
            **organization_results(self.request.user, "", here),
            "retry": True,
        }
        return render(self.request, self.search_template, context)


class TakeControlView(LoginRequiredMixin, FairDMTemplateView):
    """How a person can manage an organization, and the form that does it.

    The route is read for the person: they already manage it, its email domain makes
    them the owner, its managers decide or a community manager decides. ``Managing``
    does what the route says.

    Attributes:
        organization: The organization, set when the request is dispatched.
    """

    template_name = "onboarding/organizations/take_control.html"

    def dispatch(self, request, *args, **kwargs):
        """Find the organization by its uuid, a 404 when there is none."""
        self.organization = get_object_or_404(Organization, uuid=kwargs["uuid"])
        return super().dispatch(request, *args, **kwargs)

    def get_page_title(self):
        """Title the page with the organization's name."""
        return _("Manage %(name)s") % {"name": self.organization.name}

    def get_page_lead(self):
        """Say the organization's registry ID, and what it is part of."""
        held = registry_id_of(self.organization)
        lead = (
            _("ROR %(id)s") % {"id": held}
            if held
            else _("Not in the Research Organization Registry")
        )
        if self.organization.parent_id:
            lead += " · " + _("part of %(parent)s") % {
                "parent": self.organization.parent.name
            }
        return lead

    def get_context_data(self, **kwargs):
        """Add the route, the waiting request, the domains and the form."""
        context = super().get_context_data(**kwargs)
        person = self.request.user
        managing = Managing(self.organization, by=person)
        route = managing.route_for(person)
        context.update(
            organization=self.organization,
            route=route,
            domains=self.organization.domains(),
            pending=OrganizationRequest.objects.filter(
                person=person,
                organization=self.organization,
                status=OrganizationRequest.Status.PENDING,
            ).first(),
        )
        context.setdefault("form", TakeControlForm(route=route.kind))
        return context

    def post(self, request, *args, **kwargs):
        """Follow the route and go to the page that shows the outcome.

        Args:
            request: The request, with the person's position and note.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            A redirect: to the people page when the person manages the organization,
            else back to this page, with a message when the service refuses.
        """
        managing = Managing(self.organization, by=request.user)
        route = managing.route_for(request.user)
        people = reverse(
            "onboarding:organization-people", kwargs={"uuid": self.organization.uuid}
        )
        if route.kind == "manager":
            return redirect(people)
        form = TakeControlForm(request.POST, route=route.kind)
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(form=form))
        try:
            asked = managing.take_control(request.user, **form.cleaned_data)
        except ManagingRefused as refused:
            messages.error(request, str(refused))
            return redirect(request.path)
        if asked.goes_to == OrganizationRequest.GoesTo.DOMAIN:
            messages.success(
                request,
                _(
                    "You now manage %(name)s's page. "
                    "Your email %(email)s showed you work there."
                )
                % {"name": self.organization.name, "email": asked.evidence_detail},
            )
            return redirect(people)
        who = (
            _("its managers")
            if asked.goes_to == OrganizationRequest.GoesTo.MANAGERS
            else _("the community")
        )
        messages.success(
            request,
            _("Your request is with %(who)s.") % {"who": who},
        )
        return redirect(request.path)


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
            gettext_lazy("%(person)s can now manage %(organization)s's page."),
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
        """Allow whoever may edit the organization: managers and community managers."""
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
        """Add who waits, who manages, who is listed and the hand-over offer."""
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
            groups=self.organization.sub_organizations.order_by("name"),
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
            messages.success(
                request,
                done % {"person": person, "organization": self.organization.name},
            )
        return redirect(request.path)
