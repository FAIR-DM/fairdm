"""The views of the steps a person goes through to set up their profile."""

from urllib.parse import urlencode

from allauth.account.models import EmailAddress
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.models import SocialAccount
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import SuspiciousOperation, ValidationError
from django.db import transaction
from django.db.models import Case, F, Value, When
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import ngettext
from django.views import View
from django.views.generic import TemplateView

from fairdm.contributors.exceptions import ClaimingError
from fairdm.contributors.models import Affiliation, Organization
from fairdm.contributors.plugins.tab_base import initials_of
from fairdm.contributors.services.affiliating import (
    Affiliating,
    AffiliationRefused,
)
from fairdm.contributors.services.identifying import Identifying
from fairdm.contributors.services.matching import candidates_for
from fairdm.contributors.services.registries import (
    RegistryUnavailable,
    Ror,
    count_search,
)
from fairdm.core.vocabularies import ORCID
from fairdm.views import FairDMTemplateView

from . import invitations, joining
from .forms import (
    AboutForm,
    AffiliationDetailsForm,
    InvitationForm,
    NameForm,
    OtherNameFormSet,
    ProfilesForm,
    identifier_formset,
    link_formset_class,
)
from .models import NAME_KEY, Invitation, Onboarding, ProfileClaim
from .picker import affiliation_results
from .steps import STEPS

OTHER_NAMES_PREFIX = "others"
"""The prefix of the other names' rows in the name step's form."""
LINKS_PREFIX = "links"
"""The prefix of the links' rows in the about step's form."""
AFFILIATIONS_KEY = "affiliations"
"""The key of the where you work step."""
IDENTIFIERS_KEY = "identifiers"
"""The key of the personal identifiers step."""
PROFILES_KEY = "profiles"
"""The key of the is this you step."""
CLAIM_DOCS_URL = "https://docs.fairdm.org/latest/users/explanation/profile-claims.html"
"""The page that explains how a profile is claimed."""
ABOUT_KEY = "about"
"""The key of the about you step."""
CONFIRM_KEY = "confirm"
"""The key of the confirm step."""
RETURN_PARAM = "next"
"""The query parameter that sends a person back to where they came from."""
RETURN_VALUES = ("confirm", "profile")
"""The values of `RETURN_PARAM` that are followed; any other is ignored.

`confirm` returns to the confirm step and `profile` to the person's editing page.
They are compared with the query, never used as an address.
"""


class StepView(LoginRequiredMixin, TemplateView):
    """The frame every step is shown in.

    It starts the person's record and gives the template the run of steps, the
    number of the step, the address of Back and what the bar offers.

    Attributes:
        step_key: The key of the step the view shows.
        needs_name: Whether the step opens only once the person has a name.
        shown_without_name: Whether a person with no name may still look at the
            step. Saving it waits for the name.
        record: The signed-in person's `Onboarding` record.
    """

    step_key = None
    needs_name = False
    shown_without_name = False
    record = None

    def dispatch(self, request, *args, **kwargs):
        """Start the person's record and hold back a step that needs a name."""
        if request.user.is_authenticated:
            self.record = Onboarding.objects.start(request.user)
            looking = request.method == "GET" and self.shown_without_name
            if self.needs_name and not self.record.has_name and not looking:
                return redirect(STEPS[0].url_name)
        return super().dispatch(request, *args, **kwargs)

    def position(self):
        """Return the index of the step in `STEPS`.

        Returns:
            The index, or None when the view is not one of the steps.
        """
        keys = [step.key for step in STEPS]
        return keys.index(self.step_key) if self.step_key in keys else None

    @property
    def step(self):
        """The view's entry in `STEPS`, or None when it is not one of the steps."""
        index = self.position()
        return None if index is None else STEPS[index]

    def back_url(self):
        """Return the address of the step before this one.

        Returns:
            The address, keeping the way back, or None on the first step.
        """
        index = self.position()
        if not index:
            return None
        return reverse(STEPS[index - 1].url_name) + self.return_query()

    def return_value(self):
        """Return where the step was opened from, when it is somewhere to return to.

        Returns:
            `confirm` or `profile` when the query holds it, else None.
        """
        value = self.request.GET.get(RETURN_PARAM)
        return value if value in RETURN_VALUES else None

    def return_query(self):
        """Return the query string a step's form posts to, to keep the way back.

        Returns:
            `?next=confirm` or `?next=profile` when the step has a way back, else "".
        """
        value = self.return_value()
        return f"?{RETURN_PARAM}={value}" if value else ""

    def next_url(self):
        """Return the address that opens once the step is saved or skipped.

        Returns:
            The editing page when the step was opened from it, the confirm step
            when it was opened from there, else the next step in `STEPS`, and the
            confirm step after the last.
        """
        value = self.return_value()
        if value == "profile":
            return self.request.user.get_update_url()
        index = self.position()
        if value or index is None or index + 1 >= len(STEPS):
            return reverse(STEPS[-1].url_name)
        return reverse(STEPS[index + 1].url_name)

    def get_context_data(self, **kwargs):
        """Add the frame's run of steps, numbering, Back and bar choices."""
        context = super().get_context_data(**kwargs)
        index = self.position()
        record = self.record
        context.update(
            {
                "record": record,
                "step": self.step,
                "run": record.run_of_steps(self.step_key),
                "number": None if index is None else index + 1,
                "total": len(STEPS),
                "back_url": self.back_url(),
                "return_query": self.return_query(),
                "completed": record.completed is not None,
                "can_finish_later": record.completed is None and record.has_name,
                "can_sign_out": record.completed is None and not record.has_name,
            }
        )
        return context


class StepsIndexView(StepView):
    """Send the person to the step they have left, or to the dashboard."""

    def get(self, request, *args, **kwargs):
        """Redirect to the dashboard once confirmed, else to the first step not done."""
        if self.record.completed is not None:
            return redirect("home")
        for step in STEPS:
            if step.key not in self.record.done:
                return redirect(step.url_name)
        return redirect("home")


class NameStepView(StepView):
    """The name step: the person's name in parts, and the names they published under."""

    step_key = NAME_KEY
    template_name = "onboarding/welcome/name.html"

    def other_names(self, data=None):
        """Return the other names formset, bound to `data` when there is any.

        Args:
            data: The posted data, or None.

        Returns:
            The formset.
        """
        if data is None:
            return OtherNameFormSet.for_names(
                self.request.user.alternative_names, prefix=OTHER_NAMES_PREFIX
            )
        return OtherNameFormSet(data, prefix=OTHER_NAMES_PREFIX)

    def get_context_data(self, **kwargs):
        """Add the name form and the other names, filled from what is stored."""
        context = super().get_context_data(**kwargs)
        context.setdefault(
            "form",
            NameForm(person=self.request.user, single_name=self.record.single_name),
        )
        context.setdefault("others", self.other_names())
        return context

    def post(self, request, *args, **kwargs):
        """Store the names and go on, or show the step again with the errors."""
        form = NameForm(request.POST)
        others = self.other_names(request.POST)
        if not (form.is_valid() and others.is_valid()):
            return self.render_to_response(
                self.get_context_data(form=form, others=others)
            )
        data = form.cleaned_data
        person = request.user
        with transaction.atomic():
            person.first_name = data["given_name"]
            person.last_name = data["family_name"]
            person.name = form.stored_name()
            person.alternative_names = others.names()
            person.save(
                update_fields=["first_name", "last_name", "name", "alternative_names"]
            )
            self.record.single_name = data["single_name"]
            self.record.save(update_fields=["single_name"])
            self.record.mark(NAME_KEY)
        return redirect(self.next_url())


class AffiliationsStepView(StepView):
    """The where you work step: the person picks an organization and says what they do.

    The page draws the organization picker. The parts of the picker (``stage`` of
    ``results``, ``search`` and ``details``) are returned alone for htmx to swap in.
    Opening the step needs a name.
    """

    step_key = AFFILIATIONS_KEY
    needs_name = True
    template_name = "onboarding/welcome/affiliations.html"
    results_template = "cotton/contributor/tab/affiliation_results.html"
    search_template = "cotton/onboarding/affiliation_search.html"
    details_template = "cotton/onboarding/affiliation_details.html"
    changes = {"primary": "make_primary", "ended": "end", "remove": "remove"}

    def next_url(self):
        """Return the editing page for a person who has finished setting up.

        Returns:
            The editing page when the person confirmed before, else the address
            the frame gives.
        """
        if self.record.completed is not None:
            return self.request.user.get_update_url()
        return super().next_url()

    def here(self):
        """Return the address of the step that the picker's addresses extend.

        Returns:
            The step's path with a query in it, keeping the way back to the confirm
            step.
        """
        return self.request.path + (self.return_query() or "?x=1")

    def picker_context(self):
        """Return what the picker's search and results read.

        Returns:
            The results for what was typed, and the address ``here``.
        """
        here = self.here()
        query = self.request.GET.get("aq", "")
        return {"here": here, **affiliation_results(self.request.user, query, here)}

    def get_context_data(self, **kwargs):
        """Add the picker, whether the person has an affiliation and the scripts."""
        context = super().get_context_data(**kwargs)
        context.update(self.picker_context())
        context["affiliations"] = self.listed()
        context["has_affiliation"] = bool(context["affiliations"])
        context["details_media"] = AffiliationDetailsForm().media
        return context

    def listed(self):
        """Return the person's affiliations as the page lists them.

        Pending and ended ones are listed too. The primary one comes first, then the
        current ones before the ended ones, each by the organization's name.

        Returns:
            A list of the person's affiliations with their organizations.
        """
        return list(
            self.request.user.affiliations.select_related("organization")
            .annotate(
                has_ended=Case(
                    When(end_date__isnull=False, then=Value(1)), default=Value(0)
                )
            )
            .order_by("-is_primary", "has_ended", F("organization__name"))
        )

    def get(self, request, *args, **kwargs):
        """Draw the page, or one part of the picker when ``stage`` names it."""
        stage = request.GET.get("stage", "")
        if stage == "results":
            return render(request, self.results_template, self.picker_context())
        if stage == "search":
            return render(request, self.search_template, self.picker_context())
        if stage == "details":
            return self.details(request.GET)
        return super().get(request, *args, **kwargs)

    def retry(self):
        """Return the picker again with the request to try again, for a ROR failure.

        Returns:
            The search component, which shows the request when ``retry`` is set.
        """
        context = {**self.picker_context(), "retry": True}
        return render(self.request, self.search_template, context)

    def ror_record(self, identifier):
        """Fetch the ROR record of an ID, which is always checked and never trusted.

        Args:
            identifier: The ROR ID given in the request.

        Returns:
            The record, or None when the ID is malformed, ROR has no such record, ROR
            could not be asked or the person has asked too often this minute.
        """
        try:
            count_search(self.request.user)
            return Ror().fetch(identifier)
        except RegistryUnavailable:
            return None

    def pick(self, data):
        """Read which organization is picked from a query or a posted form.

        Args:
            data: The query or the posted data.

        Returns:
            ``(organization, record, name)``. One is set: a portal organization, a ROR
            record, or the name of an organization to add. ``record`` is None for a
            ROR pick that could not be fetched, with ``ror`` set in ``data``.

        Raises:
            Http404: The portal has no organization with the ID.
            SuspiciousOperation: Nothing is picked.
        """
        if data.get("org"):
            return get_object_or_404(Organization, uuid=data["org"]), None, ""
        if data.get("ror"):
            return None, self.ror_record(data["ror"]), ""
        name = data.get("org_name", "").strip()
        if not name:
            raise SuspiciousOperation("No organization is picked.")
        return None, None, name

    def form_for(self, data=None, *, new_org, initial=None):
        """Return the details form for the person.

        Args:
            data: The posted data, or None.
            new_org: Whether the organization is added by name.
            initial: The values the form starts with.

        Returns:
            The form.
        """
        first = not self.request.user.affiliations.current().exists()
        return AffiliationDetailsForm(
            data, new_org=new_org, first=first, initial=initial
        )

    def details(self, data, form=None):
        """Return the details of the picked organization, for htmx to swap in.

        Args:
            data: The query or the posted data that holds the pick.
            form: The form to show, or None to start one from the query's start, end
                and department.

        Returns:
            The details component, or the picker again for a ROR pick that could not
            be fetched.
        """
        organization, record, name = self.pick(data)
        if not (organization or name or record):
            return self.retry()
        if form is None:
            form = self.form_for(
                new_org=bool(name),
                initial={k: data.get(k, "") for k in ("start", "end", "department")},
            )
        shown = name or (record or {}).get("name", "")
        context = {
            "organization": organization,
            "record": record,
            "name": name,
            "form": form,
            "return_query": self.return_query(),
            "initials": initials_of({"name": shown}, True)[:3],
            "foot": {
                "back": self.here() + "&stage=search",
                "submit": _("Add"),
                "icon": "plus",
                "form": "ob-affiliation-add",
            },
        }
        return render(self.request, self.details_template, context)

    def post(self, request, *args, **kwargs):
        """Add an organization, or go on to the next step."""
        action = request.POST.get("action", "")
        if action == "add":
            return self.add(request.POST)
        verb, _sep, pk = action.partition(":")
        if verb in self.changes and pk.isdigit():
            return self.change(verb, int(pk))
        if action == "independent":
            return self.answer_independent()
        if action == "continue":
            return self.go_on()
        return redirect(request.get_full_path())

    def change(self, verb, pk):
        """Make one of the person's affiliations primary, end it or remove it.

        Args:
            verb: ``primary``, ``ended`` or ``remove``.
            pk: The primary key of the affiliation.

        Returns:
            A redirect back to the step, with an error message when it was refused.

        Raises:
            Http404: The affiliation is not the person's.
        """
        affiliation = get_object_or_404(Affiliation, pk=pk, person=self.request.user)
        try:
            getattr(Affiliating(self.request.user), self.changes[verb])(affiliation)
        except AffiliationRefused as refusal:
            messages.error(self.request, str(refusal))
        return redirect(self.request.get_full_path())

    def answer_independent(self):
        """Record that the person works at no organization and finish the step.

        Returns:
            A redirect to the next step.
        """
        self.record.independent = True
        self.record.save(update_fields=["independent"])
        self.record.mark(AFFILIATIONS_KEY)
        return redirect(self.next_url())

    def go_on(self):
        """Finish the step, or show it again when there is no answer yet.

        An affiliation of any type or state is an answer, and so is having said
        the person works at no organization.

        Returns:
            A redirect to the next step, or the page with an error and status 400.
        """
        record = self.record
        has_affiliation = self.request.user.affiliations.exists()
        if not (has_affiliation or record.independent):
            context = self.get_context_data(
                error=_(
                    "Add where you work, or choose that you're not affiliated "
                    "with an organization."
                )
            )
            return self.render_to_response(context, status=400)
        if has_affiliation and record.independent:
            record.independent = False
            record.save(update_fields=["independent"])
        record.mark(AFFILIATIONS_KEY)
        return redirect(self.next_url())

    def add(self, data):
        """Add the picked organization to the person's affiliations.

        Args:
            data: The posted data.

        Returns:
            An empty response that sends htmx back to the step, or the details with
            what was entered and the reason it was refused.
        """
        organization, record, name = self.pick(data)
        if not (organization or name or record):
            return self.retry()
        form = self.form_for(data, new_org=bool(name))
        if not form.is_valid():
            return self.details(data, form)
        longest = Organization._meta.get_field("name").max_length
        if len(name) > longest:
            form.add_error(
                None,
                _("The name is longer than %(longest)d characters.")
                % {"longest": longest},
            )
            return self.details(data, form)
        try:
            organization = self.affiliate(form, organization, record, name)
        except RegistryUnavailable:
            return self.retry()
        except AffiliationRefused as refusal:
            form.add_error("end" if name else None, str(refusal))
            return self.details(data, form)
        if self.record.independent:
            self.record.independent = False
            self.record.save(update_fields=["independent"])
        messages.success(
            self.request,
            _("Added %(organization)s.") % {"organization": organization},
        )
        response = HttpResponse()
        response["HX-Redirect"] = self.request.path + self.return_query()
        return response

    def affiliate(self, form, organization, record, name):
        """Make the person's affiliation from a valid form.

        Args:
            form: The valid details form.
            organization: The portal organization picked, or None.
            record: The ROR record picked, or None.
            name: The name of the organization to add, or an empty string.

        Returns:
            The organization the person is now affiliated with.

        Raises:
            AffiliationRefused: The affiliation is not allowed.
            RegistryUnavailable: The ROR record could not be used.
        """
        data = form.cleaned_data
        details = {
            "department": data["department"],
            "start": data["start"],
            "end": data["end"],
            "primary": data.get("main", False),
        }
        affiliating = Affiliating(self.request.user)
        if name:
            return affiliating.create_organization(
                name, data["type"], data["city"], **details
            )
        with transaction.atomic():
            organization = organization or Ror().profile(record)
            affiliating.affiliate(organization, **details)
        return organization


class IdentityContext:
    """Give a view's template the person's ORCID iD and whether one can be linked.

    List it before the view class it extends, so that it adds to that view's context.
    """

    def get_context_data(self, **kwargs):
        """Add `orcid`, `orcid_account` and `orcid_available` to the context.

        `orcid_available` is False when the portal has no ORCID application, as
        then no one can sign in to ORCID.
        """
        context = super().get_context_data(**kwargs)
        identifying = Identifying(self.request.user)
        context["orcid"] = identifying.orcid()
        context["orcid_account"] = identifying.orcid_account()
        context["orcid_available"] = bool(
            get_adapter().list_apps(self.request, provider="orcid")
        )
        return context


class IdentifiersStepView(IdentityContext, StepView):
    """The personal identifiers step: an ORCID iD, and a ResearcherID and ISNI.

    Skipping saves nothing and marks the step skipped. Continuing saves the rows
    of other identifiers and marks the step done, also when there are none.
    Opening the step needs a name.
    """

    step_key = IDENTIFIERS_KEY
    needs_name = True
    template_name = "onboarding/welcome/identifiers.html"

    def next_url(self):
        """Return the editing page for a person who has finished setting up.

        Returns:
            The editing page when the person confirmed before, else the address
            the frame gives.
        """
        if self.record.completed is not None:
            return self.request.user.get_update_url()
        return super().next_url()

    def get_context_data(self, **kwargs):
        """Add `ids`, the rows of the person's other identifiers, and `refused`."""
        context = super().get_context_data(**kwargs)
        context.setdefault("ids", identifier_formset(self.request.user))
        context.setdefault("refused", [])
        return context

    def post(self, request, *args, **kwargs):
        """Skip the step, or save the rows and go on, or show the page again.

        A post without the rows saves nothing and leaves what the person holds.

        Args:
            request: The request.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            A redirect, or the page again when a row is refused.
        """
        if request.POST.get("action") == "skip" and self.step.skippable:
            self.record.mark(IDENTIFIERS_KEY, skipped=True)
            return redirect(self.next_url())
        ids = identifier_formset(request.user, request.POST)
        if f"{ids.prefix}-TOTAL_FORMS" not in request.POST:
            self.record.mark(IDENTIFIERS_KEY)
            return redirect(self.next_url())
        refused = []
        if ids.is_valid():
            try:
                with transaction.atomic():
                    Identifying(request.user).save_other_identifiers(ids.rows())
                    self.record.mark(IDENTIFIERS_KEY)
            except ValidationError as error:
                refused = error.messages
            else:
                return redirect(self.next_url())
        return self.render_to_response(self.get_context_data(ids=ids, refused=refused))


class ProfilesStepView(StepView):
    """The is this you step: the unclaimed profiles that may be the person's.

    Profiles that matched by ORCID iD or a confirmed email join the person at once. A
    profile that matched only by name becomes a claim for a community manager. Profiles
    not selected record nothing and are offered again later. The step is shown
    without a name, and saving it needs one.
    """

    step_key = PROFILES_KEY
    needs_name = True
    shown_without_name = True
    template_name = "onboarding/welcome/profiles.html"

    def next_url(self):
        """Return the editing page for a person who has finished setting up.

        Returns:
            The editing page when the person confirmed before, else the address
            the frame gives.
        """
        if self.record.completed is not None:
            return self.request.user.get_update_url()
        return super().next_url()

    def candidates(self):
        """Find the profiles to offer: those the person has not already decided.

        Returns:
            The `Candidate` list, strongest evidence first.
        """
        decided = ProfileClaim.objects.filter(
            claimant=self.request.user, profile__isnull=False
        ).values_list("profile_id", flat=True)
        return candidates_for(self.request.user, exclude=decided)

    def get_context_data(self, **kwargs):
        """Add the form, the cards, the profiles already joined or waiting and ORCID."""
        context = super().get_context_data(**kwargs)
        person = self.request.user
        form = context.setdefault("form", ProfilesForm(candidates=self.candidates()))
        claims = ProfileClaim.objects.filter(claimant=person)
        context.update(
            {
                "candidates": list(form.candidates.values()),
                "joined": claims.filter(status=ProfileClaim.Status.APPROVED),
                "pending": claims.filter(status=ProfileClaim.Status.PENDING),
                "orcid_linked": Identifying(person).orcid_account() is not None,
                "other_names": bool(person.alternative_names),
                "claim_docs_url": CLAIM_DOCS_URL,
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        """Join and ask for the selected profiles, or show the step again."""
        form = ProfilesForm(request.POST, candidates=self.candidates())
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(form=form))
        joined = asked = 0
        for candidate in form.chosen():
            if candidate.strong:
                try:
                    joining.join(request.user, candidate)
                except ClaimingError:
                    messages.error(
                        request,
                        _("%(name)s can no longer be joined to your profile.")
                        % {"name": candidate.profile.name},
                    )
                    continue
                joined += 1
            else:
                joining.ask(request.user, candidate, form.cleaned_data["note"])
                asked += 1
        if joined:
            messages.success(
                request,
                ngettext(
                    "%(count)d profile joined to yours. Its credits are now yours.",
                    "%(count)d profiles joined to yours. Their credits are now yours.",
                    joined,
                )
                % {"count": joined},
            )
        if asked:
            messages.info(
                request,
                ngettext(
                    "A community manager will check that profile "
                    "and tell you by email.",
                    "A community manager will check these profiles "
                    "and tell you by email.",
                    asked,
                ),
            )
        self.record.mark(PROFILES_KEY)
        return redirect(self.next_url())


class AboutStepView(StepView):
    """The about you step: the profile image, a few lines and up to three links.

    Skipping is a POST that stores nothing. Opening the step needs a name.
    """

    step_key = ABOUT_KEY
    needs_name = True
    template_name = "onboarding/welcome/about.html"

    def links_formset(self, data=None):
        """Return the links formset, bound to `data` when there is any.

        The number of rows it allows is read from the stored profile, so a
        profile with more links than rows offered keeps them all.

        Args:
            data: The posted data, or None.

        Returns:
            The formset.
        """
        stored = self.request.user.links or []
        formset_class = link_formset_class(len(stored))
        if data is None:
            return formset_class(
                prefix=LINKS_PREFIX, initial=[{"url": url} for url in stored]
            )
        return formset_class(data, prefix=LINKS_PREFIX)

    def get_context_data(self, **kwargs):
        """Add the about form and the links, filled from what is stored."""
        context = super().get_context_data(**kwargs)
        context.setdefault("form", AboutForm(instance=self.request.user))
        context.setdefault("links", self.links_formset())
        return context

    def post(self, request, *args, **kwargs):
        """Store the answers and go on, skip the step, or show it with the errors."""
        if request.POST.get("action") == "skip" and self.step.skippable:
            self.record.mark(ABOUT_KEY, skipped=True)
            return redirect(self.next_url())
        form = AboutForm(request.POST, request.FILES, instance=request.user)
        links = self.links_formset(request.POST)
        if not (form.is_valid() and links.is_valid()):
            return self.render_to_response(
                self.get_context_data(form=form, links=links)
            )
        with transaction.atomic():
            person = form.save(commit=False)
            person.links = links.links()
            person.save(update_fields=["image", "profile", "links"])
            self.record.mark(ABOUT_KEY)
        return redirect(self.next_url())


class ConfirmStepView(IdentityContext, StepView):
    """The confirm step: what a visitor to the profile sees, and a way to confirm.

    It is shown without a name, and confirming needs one. Confirming is a POST
    that records the time and changes nothing on the person.
    """

    step_key = CONFIRM_KEY
    needs_name = True
    shown_without_name = True
    template_name = "onboarding/welcome/confirm.html"

    def get_context_data(self, **kwargs):
        """Add the person whose profile is shown and their current organizations."""
        context = super().get_context_data(**kwargs)
        context["person"] = self.request.user
        held = list(Identifying(self.request.user).other_identifiers())
        context["identifiers_shown"] = [
            (
                Identifying.FORMATS[row.type_id]["label"],
                Identifying.shown(row.type_id, row.value),
            )
            for row in held
        ]
        context["organizations"] = (
            self.request.user.affiliations.filter(end_date__isnull=True)
            .select_related("organization")
            .order_by("-is_primary", "organization__name")
        )
        return context

    def post(self, request, *args, **kwargs):
        """Record that the person confirmed and go to the dashboard."""
        if self.record.completed is None:
            self.record.completed = timezone.now()
            self.record.save(update_fields=["completed"])
        messages.success(request, _("Your profile is live."))
        return redirect("home")


class IdentityView(LoginRequiredMixin, IdentityContext, FairDMTemplateView):
    """Your identity: how a person signs in, their emails and other identifiers.

    The page is in the Account Center. Signing in and emails are changed on
    allauth's own pages; the rows of other identifiers are saved here. It acts
    only on the signed-in person.
    """

    template_name = "onboarding/identity/identity.html"
    page_title = _("Your identity")
    page_lead = _(
        "How you sign in, the identifiers that go into published metadata with "
        "your name, and your email addresses."
    )

    def email_rows(self):
        """Return the person's email addresses with where each shows they work.

        Each current organization's domains are read once, however many addresses
        the person has.

        Returns:
            One dict per address, the primary one first, with the ``email`` row and
            ``orgs``, the current organizations a confirmed address is at.
        """
        organizations = [
            affiliation.organization
            for affiliation in self.request.user.affiliations.current()
            .select_related("organization")
            .order_by("organization__name")
        ]
        domains = {
            organization.pk: organization.domains() for organization in organizations
        }
        return [
            {
                "email": email,
                "orgs": [
                    organization
                    for organization in organizations
                    if email.verified
                    and organization.has_email_at(email.email, domains[organization.pk])
                ],
            }
            for email in EmailAddress.objects.filter(user=self.request.user).order_by(
                "-primary", "email"
            )
        ]

    def get_context_data(self, **kwargs):
        """Add the ways to sign in, the email rows and the identifier rows."""
        context = super().get_context_data(**kwargs)
        person = self.request.user
        orcid_account = context["orcid_account"]
        context.setdefault("ids", identifier_formset(person))
        context.setdefault("refused", [])
        context["has_password"] = person.has_usable_password()
        context["other_accounts"] = SocialAccount.objects.filter(user=person).exclude(
            pk=getattr(orcid_account, "pk", None)
        )
        context["email_rows"] = self.email_rows()
        return context

    def post(self, request, *args, **kwargs):
        """Save the rows of other identifiers, or show the page with what is wrong.

        Args:
            request: The request.
            *args: Passed on.
            **kwargs: Passed on.

        Returns:
            A redirect to the rows once saved, or the page again, with what was
            typed, when a row is refused.
        """
        ids = identifier_formset(request.user, request.POST)
        refused = []
        if ids.is_valid():
            try:
                Identifying(request.user).save_other_identifiers(ids.rows())
            except ValidationError as error:
                refused = error.messages
            else:
                messages.success(request, _("Your identifiers are saved."))
                return redirect(reverse("onboarding:identity") + "#identifiers")
        return self.render_to_response(self.get_context_data(ids=ids, refused=refused))


class FinishLaterView(LoginRequiredMixin, View):
    """Leave the steps to pick them up again from the home page."""

    http_method_names = ["post", "options"]

    def post(self, request, *args, **kwargs):
        """Go home once the person has a name, else back to the name step."""
        record = Onboarding.objects.start(request.user)
        if not record.has_name:
            messages.info(
                request, _("Tell us your name first. Everything after it can wait.")
            )
            return redirect(STEPS[0].url_name)
        messages.info(
            request,
            _(
                "Your profile is saved as it is. "
                "Pick up where you left off from your home page."
            ),
        )
        return redirect("home")


class InvitationView(View):
    """The page an invitation's link opens: the credits and three answers.

    Setting up an account opens allauth's own sign-up with the invited address already
    confirmed. The other two answers are recorded for a community manager.
    """

    template = "onboarding/join/invitation.html"

    def context(self, invitation, form=None):
        """Collect what the page shows.

        Args:
            invitation: The `Invitation` the link belongs to.
            form: The bound form of a refused answer, if any.

        Returns:
            The template context.
        """
        profile = invitation.profile
        return {
            "invitation": invitation,
            "email": invitations.masked(invitation.email),
            "profile": profile,
            "credits": joining.credits_of(profile),
            "affiliations": [
                a.organization
                for a in profile.affiliations.select_related("organization")
            ],
            "orcid": profile.identifiers.filter(type_id=ORCID)
            .values_list("value", flat=True)
            .first(),
            "form": form or InvitationForm(),
        }

    closed_template = "onboarding/join/invitation_closed.html"

    def dispatch(self, request, *args, **kwargs):
        """Keep the secret in the address out of the Referer header."""
        response = super().dispatch(request, *args, **kwargs)
        response["Referrer-Policy"] = "same-origin"
        return response

    def get(self, request, token):
        """Show the invitation, or say it is closed."""
        invitation = get_object_or_404(Invitation, token=token)
        if not invitations.is_open(invitation):
            return render(request, self.closed_template)
        return render(request, self.template, self.context(invitation))

    def post(self, request, token):
        """Take the person's answer."""
        invitation = get_object_or_404(Invitation, token=token)
        if not invitations.is_open(invitation):
            return render(request, self.closed_template)
        form = InvitationForm(request.POST)
        if not form.is_valid():
            return render(request, self.template, self.context(invitation, form))
        choice = form.cleaned_data["answer"]
        if choice == InvitationForm.JOIN:
            request.session["account_verified_email"] = invitation.email
            return redirect(
                f"{reverse('account_signup')}?{urlencode({'email': invitation.email})}"
            )
        if choice == InvitationForm.NOT_ME:
            invitations.answer(invitation, Invitation.Answer.NOT_ME)
        else:
            invitations.answer(
                invitation,
                Invitation.Answer.OBJECTED,
                form.cleaned_data["objection"],
                form.cleaned_data["note"],
            )
        return redirect("onboarding:invitation-answered", token=invitation.token)


class InvitationAnsweredView(TemplateView):
    """The thank-you page after a person says it is not them or asks to be unlisted.

    It is served while the invitation is open, and names the address masked, so a
    forwarded link gives away neither the page nor the whole address.
    """

    template_name = "onboarding/join/invitation_answered.html"

    def dispatch(self, request, *args, **kwargs):
        """Keep the secret in the address out of the Referer header."""
        response = super().dispatch(request, *args, **kwargs)
        response["Referrer-Policy"] = "same-origin"
        return response

    def get(self, request, *args, **kwargs):
        """Show the thank-you, or say the invitation is closed."""
        invitation = get_object_or_404(Invitation, token=kwargs["token"])
        if not invitations.is_open(invitation):
            return render(request, InvitationView.closed_template)
        if not invitation.answer:
            return redirect("onboarding:invitation", token=invitation.token)
        return self.render_to_response(
            self.get_context_data(invitation=invitation, **kwargs)
        )

    def get_context_data(self, invitation, **kwargs):
        """Add the invitation and the masked address its reply goes to."""
        context = super().get_context_data(**kwargs)
        context["invitation"] = invitation
        context["email"] = invitations.masked(invitation.email)
        return context
