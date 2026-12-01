"""The views of the steps a person goes through to set up their profile."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views import View
from django.views.generic import TemplateView

from .forms import NameForm, OtherNameFormSet
from .models import NAME_KEY, Onboarding
from .steps import STEPS

OTHER_NAMES_PREFIX = "others"
"""The prefix of the other names' rows in the name step's form."""


class StepView(LoginRequiredMixin, TemplateView):
    """The frame every step is shown in.

    It starts the person's record and gives the template the run of steps, the
    number of the step, the address of Back and what the bar offers.

    Attributes:
        step_key: The key of the step the view shows.
        record: The signed-in person's `Onboarding` record.
    """

    step_key = None
    record = None

    def dispatch(self, request, *args, **kwargs):
        """Start the signed-in person's record before the step is handled."""
        if request.user.is_authenticated:
            self.record = Onboarding.objects.start(request.user)
        return super().dispatch(request, *args, **kwargs)

    def position(self):
        """Return the index of the step in `STEPS`.

        Returns:
            The index, or None when the view is not one of the steps.
        """
        keys = [step.key for step in STEPS]
        return keys.index(self.step_key) if self.step_key in keys else None

    def back_url(self):
        """Return the address of the step before this one.

        Returns:
            The address, or None on the first step.
        """
        index = self.position()
        if not index:
            return None
        return reverse(STEPS[index - 1].url_name)

    def next_url(self):
        """Return the address that opens once the step is saved.

        Returns:
            The address of the next step in `STEPS`, or the home page on the last.
        """
        index = self.position()
        if index is not None and index + 1 < len(STEPS):
            return reverse(STEPS[index + 1].url_name)
        return reverse("home")

    def get_context_data(self, **kwargs):
        """Add the frame's run of steps, numbering, Back and bar choices."""
        context = super().get_context_data(**kwargs)
        index = self.position()
        record = self.record
        context.update(
            {
                "record": record,
                "run": record.run_of_steps(self.step_key),
                "number": None if index is None else index + 1,
                "total": len(STEPS),
                "back_url": self.back_url(),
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
        messages.success(
            request,
            _(
                "Your profile is saved as it is. "
                "Pick up where you left off from your home page."
            ),
        )
        return redirect("home")
