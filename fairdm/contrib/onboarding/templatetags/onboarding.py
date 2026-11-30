from django import template
from django.urls import reverse

from fairdm.contrib.onboarding import services as s
from fairdm.contrib.onboarding.models import STEPS, Onboarding, ProfileClaim

register = template.Library()


@register.simple_tag
def onboarding_tasks(person):
    """What is left of setting up, for the home page's getting-started panel.

    Returns None once there is nothing left, so the panel draws nothing.
    """
    if not person.is_authenticated:
        return None
    ob = Onboarding.objects.filter(person=person).first()
    if ob is None:
        return None
    orcid = s.orcid_of(person)
    pending = ProfileClaim.objects.filter(claimant=person, status="pending").count()
    tasks = [
        {"label": "Tell us your name", "done": "name" in ob.done,
         "url": reverse("onboarding:welcome-name"), "why": "Every record you're credited on cites it."},
        {"label": "Link your ORCID iD", "done": bool(orcid),
         "url": reverse("onboarding:welcome-accounts"), "why": "It identifies you on every DOI the portal publishes."},
        {"label": "Add where you work", "done": person.affiliations.exists() or ob.independent,
         "url": reverse("onboarding:welcome-affiliations"), "why": "It goes into your credits with its ROR ID."},
        {"label": "Check your profile and finish", "done": bool(ob.completed),
         "url": reverse("onboarding:welcome-check"), "why": "Your profile goes live when you finish."},
    ]
    left = [t for t in tasks if not t["done"]]
    if not left and not pending:
        return None
    return {
        "tasks": tasks,
        "done": len(tasks) - len(left),
        "total": len(tasks),
        "pending": pending,
        "next": left[0] if left else None,
        "steps": len(STEPS),
    }


@register.simple_tag
def orcid_test_records():
    """FAKED: the made-up ORCID records allauth's test provider signs in as, numbered as its
    account IDs."""
    return [
        {"number": n, "orcid": orcid, **s.ORCID_RECORDS[orcid]}
        for n, orcid in enumerate(s.TEST_ORCID_IDS, start=1)
    ]
