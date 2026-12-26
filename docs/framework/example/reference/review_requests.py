"""Examples for the review requests reference page."""


def decide_waiting_claim(manager):
    from fairdm.contrib.onboarding.models import ProfileClaim
    from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused

    [claim] = ProfileClaim.objects.waiting()
    try:
        Reviewing(manager).approve_claim(claim)
    except ReviewRefused as refused:
        return str(refused)
    return None


def review_address():
    from django.urls import reverse

    return reverse("onboarding:review-requests")  # "/review/requests/"


def decline_reason(claim):
    from fairdm.contrib.onboarding.review_forms import DeclineForm

    form = DeclineForm({"pk": claim.pk, "reason": "Different person"})
    form.is_valid()
    return form.cleaned_data["reason"]


def decide_request(manager, organization_request):
    from fairdm.contrib.onboarding.reviewing import Reviewing

    return Reviewing(manager).decide_request(organization_request, approve=True)


def withhold_and_restore(ghost, manager):
    from fairdm.contrib.contributors.services.withholding import Withholding

    Withholding(ghost).withhold(manager)
    return Withholding(ghost).restore()
