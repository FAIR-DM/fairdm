"""The steps a person goes through to set up their profile."""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _


@dataclass(frozen=True)
class Step:
    """One step of setting up a profile.

    Attributes:
        key: The name stored in the person's record when the step is done.
        label: What the person reads for the step.
        url_name: The name of the step's URL, to reverse.
        required: Whether the person cannot go on without finishing the step.
        skippable: Whether the person may skip the step.
        citable: Whether the step is one of the parts that make the person
            citable, and so is listed on the home page while it is left.
        task: What the home page asks of the person, when it differs from the label.
        why: The line under the task on the home page, saying why it matters.
    """

    key: str
    label: str
    url_name: str
    required: bool = False
    skippable: bool = True
    citable: bool = False
    task: str = ""
    why: str = ""


STEPS = (
    Step(
        key="name",
        label=_("Your name"),
        url_name="onboarding:name",
        required=True,
        skippable=False,
        citable=True,
        task=_("Tell us your name"),
        why=_("Every record you're credited on cites it."),
    ),
    Step(
        key="affiliations",
        label=_("Where you work"),
        url_name="onboarding:affiliations",
        skippable=False,
        citable=True,
        task=_("Add where you work"),
        why=_("It goes into your credits with its ROR ID."),
    ),
    Step(
        key="identifiers",
        label=_("Personal identifiers"),
        url_name="onboarding:identifiers",
        citable=True,
        task=_("Link your ORCID iD"),
        why=_("It identifies you on every DOI the portal publishes."),
    ),
    Step(
        key="profiles",
        label=_("Is this you?"),
        url_name="onboarding:profiles",
        skippable=False,
    ),
    Step(
        key="about",
        label=_("About you"),
        url_name="onboarding:about",
    ),
    Step(
        key="confirm",
        label=_("Confirm"),
        url_name="onboarding:confirm",
        required=True,
        skippable=False,
    ),
)
