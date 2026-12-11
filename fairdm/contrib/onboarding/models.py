"""Where each person is in setting up their profile."""

import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.services.identifying import Identifying

from .steps import STEPS

NAME_KEY = "name"
AFFILIATIONS_KEY = "affiliations"
IDENTIFIERS_KEY = "identifiers"
CONFIRM_LABEL = _("Confirm your profile")
CONFIRM_WHY = _("Your profile goes live when you confirm it.")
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
            None when the person never started, or has confirmed and has nothing left
            and no claim waiting. Otherwise a dict with `parts` (the citable steps not
            yet done or skipped, then confirming, each a dict of `label`, `why` and
            `url_name`), `done`, `total` and `waiting`, the profiles the person said
            are theirs that a community manager has yet to check. The identifiers step
            is listed as linking an ORCID iD, whether it was done or skipped, until the
            person has linked one, and comes right after the name. A person who has
            confirmed is not asked to confirm again: their parts are the ORCID iD while
            none is linked, where they work while they have no organization and have
            not said they work independently, and any step they skipped.
        """
        record = self.filter(person=person).first()
        if record is None:
            return None
        waiting = ProfileClaim.objects.filter(
            claimant=person, status=ProfileClaim.Status.PENDING
        ).count()
        total = sum(step.citable for step in STEPS) + 1
        confirmed = record.completed is not None
        linked = Identifying(person).orcid() is not None

        def part_of(step):
            return {
                "label": step.task or step.label,
                "why": step.why,
                "url_name": step.url_name,
            }

        def left(step):
            if not confirmed:
                return step.key not in record.done or step.key in record.skipped
            if step.key == AFFILIATIONS_KEY:
                return not (person.affiliations.exists() or record.independent)
            return step.key in record.skipped

        parts = [
            part_of(step)
            for step in STEPS
            if step.citable and step.key != IDENTIFIERS_KEY and left(step)
        ]
        if not linked:
            # The ORCID iD is asked for right after the name.
            identifiers = next(step for step in STEPS if step.key == IDENTIFIERS_KEY)
            first = STEPS[0]
            after_name = bool(parts) and parts[0]["url_name"] == first.url_name
            parts.insert(int(after_name), part_of(identifiers))
        if confirmed:
            if not parts and not waiting:
                return None
            return {
                "parts": parts,
                "done": total - len(parts),
                "total": total,
                "waiting": waiting,
            }
        parts.append(
            {
                "label": CONFIRM_LABEL,
                "why": CONFIRM_WHY,
                "url_name": CONFIRM_URL_NAME,
            }
        )
        return {
            "parts": parts,
            "done": total - len(parts),
            "total": total,
            "waiting": waiting,
        }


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


class ProfileClaimManager(models.Manager):
    """Queries about claims on profiles."""

    def waiting(self):
        """Return the claims that wait for a community manager, the newest first.

        Returns:
            A queryset of pending claims with the claimant and the profile fetched.
        """
        return (
            self.filter(status=ProfileClaim.Status.PENDING)
            .select_related("claimant", "profile")
            .order_by("-created")
        )


class ProfileClaim(models.Model):
    """A person saying that a profile already in the portal is theirs.

    A claim is written when a profile joins the person's account, and when a name
    match waits for a community manager. The profile's name and the records it was
    credited on are kept here, because joining deletes the profile.
    """

    class Evidence(models.TextChoices):
        """What the person showed."""

        ORCID = "orcid", _("The same ORCID iD")
        EMAIL = "email", _("An email they confirmed")
        NAME = "name", _("The same name")

    class Status(models.TextChoices):
        """Where the claim stands."""

        PENDING = "pending", _("Waiting for review")
        APPROVED = "approved", _("Joined to their profile")
        DECLINED = "declined", _("Declined")

    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile_claims",
        verbose_name=_("claimant"),
        help_text=_("The person who says the profile is theirs."),
    )
    profile = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="claims_on",
        verbose_name=_("profile"),
        help_text=_("The profile claimed. Empty once it has joined the claimant."),
    )
    profile_name = models.CharField(
        max_length=512,
        verbose_name=_("profile name"),
        help_text=_("The name the profile had when it was claimed."),
    )
    profile_summary = models.TextField(
        blank=True,
        verbose_name=_("profile summary"),
        help_text=_("The records the profile was credited on when it was claimed."),
    )
    evidence = models.CharField(
        max_length=16,
        choices=Evidence.choices,
        verbose_name=_("evidence"),
        help_text=_("What the person showed."),
    )
    note = models.TextField(
        blank=True,
        verbose_name=_("note"),
        help_text=_("What the person told a community manager."),
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("status"),
        help_text=_("Where the claim stands."),
    )
    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("created"),
        help_text=_("When the claim was made."),
    )
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name=_("decided by"),
        help_text=_(
            "The community manager who decided the claim. Empty for a join at once."
        ),
    )
    decided = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("decided"),
        help_text=_("When the claim was decided. Empty while it waits."),
    )
    decision_note = models.TextField(
        blank=True,
        verbose_name=_("decision note"),
        help_text=_("What the community manager said about the decision."),
    )

    objects = ProfileClaimManager()

    class Meta:
        ordering = ["-created"]
        verbose_name = _("profile claim")
        verbose_name_plural = _("profile claims")

    def __str__(self):
        """Return who claimed which profile."""
        return f"{self.claimant} → {self.profile_name}"


class InvitationManager(models.Manager):
    """Queries about invitations and what people answered."""

    def waiting(self):
        """Return the answers a community manager has not yet dealt with.

        These are the answers "this isn't me" and "don't list me" that no community
        manager has reviewed, the newest first.

        Returns:
            A queryset of invitations with the profile and the sender fetched.
        """
        return (
            self.filter(
                answer__in=[Invitation.Answer.NOT_ME, Invitation.Answer.OBJECTED],
                reviewed=False,
            )
            .select_related("profile", "invited_by")
            .order_by("-created")
        )


class Invitation(models.Model):
    """The notice sent to a person credited on a record before they joined."""

    class Answer(models.TextChoices):
        """What the person did with the invitation."""

        JOINED = "joined", _("Set up an account")
        NOT_ME = "not-me", _("Said it isn't them")
        OBJECTED = "objected", _("Asked not to be listed")

    class Objection(models.TextChoices):
        """Why a person asked not to be listed."""

        WRONG_CREDIT = "wrong-credit", _("I didn't take part in this work")
        NO_NAME = "no-name", _("I took part, but I don't want my name shown")
        OTHER = "other", _("Something else")

    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name=_("token"),
        help_text=_("The secret in the address the invitation opens."),
    )
    profile = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="invitations",
        verbose_name=_("profile"),
        help_text=_("The credited profile the invitation is for."),
    )
    email = models.EmailField(
        verbose_name=_("email"),
        help_text=_("The address the invitation was sent to."),
    )
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="invitations_sent",
        verbose_name=_("invited by"),
        help_text=_("The person who sent the invitation."),
    )
    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("created"),
        help_text=_("When the invitation was sent."),
    )
    answer = models.CharField(
        max_length=16,
        choices=Answer.choices,
        blank=True,
        verbose_name=_("answer"),
        help_text=_(
            "What the person did with the invitation. Empty until they answer."
        ),
    )
    answered = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("answered"),
        help_text=_("When the person answered. Empty until then."),
    )
    objection = models.CharField(
        max_length=16,
        choices=Objection.choices,
        blank=True,
        verbose_name=_("objection"),
        help_text=_("Why the person asked not to be listed."),
    )
    note = models.TextField(
        blank=True,
        verbose_name=_("note"),
        help_text=_("What the person told a community manager."),
    )
    reviewed = models.BooleanField(
        default=False,
        verbose_name=_("reviewed"),
        help_text=_("Whether a community manager has dealt with the answer."),
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name=_("reviewed by"),
        help_text=_("The community manager who dealt with the answer."),
    )

    objects = InvitationManager()

    class Meta:
        ordering = ["-created"]
        verbose_name = _("invitation")
        verbose_name_plural = _("invitations")

    def __str__(self):
        """Return the profile and the address it was sent to."""
        return f"{self.profile} <{self.email}>"
