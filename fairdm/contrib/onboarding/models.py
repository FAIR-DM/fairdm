"""Where each person is in setting up their profile."""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.services.identifying import Identifying

from .steps import STEPS

NAME_KEY = "name"
IDENTIFIERS_KEY = "identifiers"
IDENTIFIERS_LABEL = _("Link your ORCID iD")
CONFIRM_LABEL = _("Confirm your profile")
CONFIRM_URL_NAME = "onboarding:confirm"


class OnboardingManager(models.Manager):
    """Queries and rules about who is setting up their profile."""

    def start(self, person):
        """Return the person's record, creating it the first time.

        Args:
            person: The person who is setting up.

        Returns:
            The person's `Onboarding` record.
        """
        return self.get_or_create(person=person)[0]

    def is_held(self, user):
        """Say whether a user must stay at the name step.

        A signed-in account is held when its public name is empty, or when it has
        started setting up, has not confirmed and has not saved the name step.
        A superuser is never held.

        Args:
            user: The signed-in user, or an anonymous one.

        Returns:
            True when the user is held at the name step.
        """
        if not getattr(user, "is_authenticated", False) or user.is_superuser:
            return False
        if not user.name:
            return True
        record = self.filter(person=user).only("done", "completed").first()
        if record is None or record.completed is not None:
            return False
        return NAME_KEY not in record.done

    def status_for(self, person):
        """Say what a person has left to do before their profile is set up.

        Args:
            person: The person to describe.

        Returns:
            None when the person never started or has confirmed. Otherwise a
            dict with `parts` (the citable steps not yet done or skipped, then
            confirming, each a dict of `label` and `url_name`), `done` and
            `total`. The identifiers step is listed as linking an ORCID iD,
            whether it was done or skipped, until the person has linked one.
        """
        record = self.filter(person=person).first()
        if record is None or record.completed is not None:
            return None
        linked = Identifying(person).orcid() is not None
        parts = []
        for step in STEPS:
            if not step.citable:
                continue
            if step.key == IDENTIFIERS_KEY:
                if not linked:
                    parts.append(
                        {"label": IDENTIFIERS_LABEL, "url_name": step.url_name}
                    )
            elif step.key not in record.done or step.key in record.skipped:
                parts.append({"label": step.label, "url_name": step.url_name})
        total = sum(step.citable for step in STEPS) + 1
        parts.append({"label": CONFIRM_LABEL, "url_name": CONFIRM_URL_NAME})
        return {"parts": parts, "done": total - len(parts), "total": total}


class Onboarding(models.Model):
    """Where one person is in setting up their profile."""

    class Route(models.TextChoices):
        """The ways a person can join a portal."""

        EMAIL = "email", _("Email and password")
        ORCID = "orcid", _("ORCID")

    person = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="onboarding",
        verbose_name=_("person"),
        help_text=_("The person who is setting up their profile."),
    )
    started = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("started"),
        help_text=_("When the person started setting up."),
    )
    completed = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("completed"),
        help_text=_("When the person confirmed their profile. Empty until then."),
    )
    done = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_("steps done"),
        help_text=_("The keys of the steps the person has finished or skipped."),
    )
    skipped = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_("steps skipped"),
        help_text=_("The keys of the steps the person skipped."),
    )
    route = models.CharField(
        max_length=16,
        choices=Route.choices,
        blank=True,
        verbose_name=_("how they joined"),
        help_text=_("How the person signed up. Empty for an account made another way."),
    )
    single_name = models.BooleanField(
        default=False,
        verbose_name=_("single name"),
        help_text=_("Whether the person said they have only one name."),
    )
    independent = models.BooleanField(
        default=False,
        verbose_name=_("independent"),
        help_text=_("Whether the person said they work at no organization."),
    )

    objects = OnboardingManager()

    class Meta:
        verbose_name = _("onboarding")
        verbose_name_plural = _("onboardings")

    def __str__(self):
        """Return the person's name."""
        return str(self.person)

    @property
    def has_name(self):
        """Whether the public name is not empty and the name step is done."""
        return bool(self.person.name) and NAME_KEY in self.done

    def mark(self, key, skipped=False):
        """Record a step as done, and as skipped when it was, then save.

        Args:
            key: The key of the step.
            skipped: Whether the person skipped the step instead of filling it.
        """
        self.done = [k for k in self.done if k != key] + [key]
        self.skipped = [k for k in self.skipped if k != key]
        if skipped:
            self.skipped.append(key)
        self.save(update_fields=["done", "skipped"])

    def run_of_steps(self, current):
        """List every step with its place in the run and whether it opens.

        A step opens once the person has done, skipped or reached it, and every
        step opens once they have a name. Without one only the name step does.

        Args:
            current: The key of the step being shown, or None.

        Returns:
            A list of dicts with `number`, `label`, `url_name`, `state`
            (`done`, `skipped`, `current` or `to_come`) and `can_open`.
        """
        run = []
        for number, step in enumerate(STEPS, start=1):
            if step.key == current:
                state = "current"
            elif step.key in self.skipped:
                state = "skipped"
            elif step.key in self.done:
                state = "done"
            else:
                state = "to_come"
            run.append(
                {
                    "number": number,
                    "label": step.label,
                    "url_name": step.url_name,
                    "state": state,
                    "can_open": self.has_name
                    or step.key == NAME_KEY
                    or state != "to_come",
                }
            )
        return run
