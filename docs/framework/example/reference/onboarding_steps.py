"""Examples for the onboarding steps reference page."""

from django.views.generic import TemplateView

from fairdm.contrib.onboarding import views


class LoansStepView(views.StepView):
    needs_name = True
    step_key = "loans"
    template_name = "loans/onboarding_loans.html"


class LoansIdentityView(views.IdentityContext, TemplateView):
    template_name = "loans/identity.html"


def step_keys():
    from fairdm.contrib.onboarding.steps import STEPS

    return [step.key for step in STEPS]


def declare_step():
    from django.utils.translation import gettext_lazy as _

    from fairdm.contrib.onboarding.steps import Step

    return Step(key="loans", label=_("Lending"), url_name="onboarding:loans")


def step_addresses():
    from django.urls import reverse

    from fairdm.contrib.onboarding.steps import STEPS

    return {step.key: reverse(step.url_name) for step in STEPS}


def step_address():
    from django.urls import reverse

    return reverse("onboarding:name")


def skip_identifiers(ada):
    from fairdm.contrib.onboarding.models import Onboarding

    record = Onboarding.objects.start(ada)
    record.mark("identifiers", skipped=True)
    return record


def progress(ada):
    from fairdm.contrib.onboarding.models import Onboarding

    return Onboarding.objects.status_for(ada)


def invitation_address(invitation):
    from django.urls import reverse

    return reverse("onboarding:invitation", kwargs={"token": invitation.token})


def how_the_person_joined(ada):
    return ada.onboarding.route


def identifier_value(ada, researcher_id):
    from fairdm.contrib.onboarding.forms import IdentifierForm

    form = IdentifierForm({"type": researcher_id, "value": "a-1234-2008"}, person=ada)
    form.is_valid()
    return form.cleaned_data["value"]  # "A-1234-2008"


def new_organization_row(ada):
    from fairdm.contrib.onboarding.picker import affiliation_results

    results = affiliation_results(ada, "Geological", "/welcome/where-you-work/?x=1")
    return results["new_row"]


MIDDLEWARE = [
    "allauth.account.middleware.AccountMiddleware",
    "fairdm.contrib.onboarding.middleware.OnboardingMiddleware",
]
