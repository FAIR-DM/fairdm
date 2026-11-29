"""What the onboarding prototype stores beside FairDM's own people and organisations.

People, organisations, affiliations, identifiers and email addresses stay in FairDM's
contributors app and allauth. This app adds only what those don't hold: where a person is in
setting up, the codes emailed to them, the accounts they linked, the profiles they claimed,
the organisations they asked to manage, and the invitations sent to people credited before
they joined.
"""

import secrets
import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

# The steps a signed-in person goes through, in order. Each key is a URL name in the
# `onboarding` namespace, `welcome-<key>`.
STEPS = [
    ("name", "Your name"),
    ("profiles", "Is this you?"),
    ("affiliations", "Where you work"),
    ("accounts", "Link your accounts"),
    ("about", "About you"),
    ("check", "Check your profile"),
]
REQUIRED_STEPS = {"name"}
OPTIONAL_STEPS = {"accounts", "about"}


class Onboarding(models.Model):
    """Where one person is in setting up their account and profile."""

    class Route(models.TextChoices):
        EMAIL = "email", "Email and password"
        ORCID = "orcid", "ORCID"
        INVITATION = "invitation", "An invitation"

    person = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="onboarding"
    )
    route = models.CharField(max_length=20, choices=Route.choices, default=Route.EMAIL)
    started = models.DateTimeField(auto_now_add=True)
    completed = models.DateTimeField(null=True, blank=True)
    done = models.JSONField(default=list, blank=True)
    skipped = models.JSONField(default=list, blank=True)
    single_name = models.BooleanField(default=False)
    independent = models.BooleanField(default=False)
    later = models.BooleanField(
        default=False, help_text="The person chose to finish setting up later."
    )

    def mark(self, step, skipped=False):
        """Record a step as done, or as skipped, and save."""
        self.done = [s for s in self.done if s != step] + [step]
        if skipped:
            self.skipped = [s for s in self.skipped if s != step] + [step]
        else:
            self.skipped = [s for s in self.skipped if s != step]
        self.save(update_fields=["done", "skipped"])

    @property
    def next_step(self):
        """The first step not yet done, or None."""
        for key, _label in STEPS:
            if key not in self.done:
                return key
        return None

    @property
    def required_done(self):
        return REQUIRED_STEPS.issubset(self.done)


class EmailCode(models.Model):
    """A six-digit code emailed to prove someone holds an address."""

    class Purpose(models.TextChoices):
        SIGNUP = "signup", "Creating an account"
        WORK = "work", "Adding an email"

    email = models.EmailField()
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=10, choices=Purpose.choices)
    person = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE
    )
    created = models.DateTimeField(auto_now_add=True)
    used = models.DateTimeField(null=True, blank=True)
    tries = models.PositiveSmallIntegerField(default=0)

    @classmethod
    def issue(cls, email, purpose, person=None):
        return cls.objects.create(
            email=email.lower(),
            code=f"{secrets.randbelow(1_000_000):06d}",
            purpose=purpose,
            person=person,
        )

    @property
    def expired(self):
        return timezone.now() - self.created > timedelta(minutes=30)


class LinkedAccount(models.Model):
    """An account elsewhere that the person signed in to, to prove it is theirs."""

    class Provider(models.TextChoices):
        ORCID = "orcid", "ORCID"
        INSTITUTION = "institution", "Your institution"
        GITHUB = "github", "GitHub"

    person = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="linked_accounts"
    )
    provider = models.CharField(max_length=20, choices=Provider.choices)
    uid = models.CharField(max_length=255)
    label = models.CharField(max_length=255, blank=True)
    data = models.JSONField(default=dict, blank=True)
    added = models.DateTimeField(auto_now_add=True)
    sign_in = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["provider", "uid"], name="onboarding_linked_once")
        ]


class ProfileClaim(models.Model):
    """A person saying a profile already in the portal is theirs."""

    class Evidence(models.TextChoices):
        ORCID = "orcid", "The same ORCID iD"
        EMAIL = "email", "An email they confirmed"
        INVITATION = "invitation", "The invitation sent to them"
        NAME = "name", "The same name"

    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for review"
        APPROVED = "approved", "Joined to their profile"
        DECLINED = "declined", "Declined"

    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile_claims"
    )
    profile = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="claims_on",
    )
    profile_name = models.CharField(max_length=512)
    profile_summary = models.TextField(blank=True)
    evidence = models.CharField(max_length=20, choices=Evidence.choices)
    note = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(auto_now_add=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    decided = models.DateTimeField(null=True, blank=True)
    decision_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created"]


class OrganizationRequest(models.Model):
    """A person asking to manage an organisation's page in the portal."""

    class Evidence(models.TextChoices):
        EMAIL_DOMAIN = "email-domain", "An email at one of its domains"
        NONE = "none", "Their word"

    class DecidedBy(models.TextChoices):
        MANAGERS = "managers", "Its managers"
        COMMUNITY = "community", "A community manager"
        DOMAIN = "domain", "Their email domain"

    class Status(models.TextChoices):
        PENDING = "pending", "Waiting"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    person = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization_requests"
    )
    organization = models.ForeignKey(
        "contributors.Organization", on_delete=models.CASCADE, related_name="manage_requests"
    )
    evidence = models.CharField(max_length=20, choices=Evidence.choices)
    evidence_detail = models.CharField(max_length=255, blank=True)
    position = models.CharField(max_length=255, blank=True)
    note = models.TextField(blank=True)
    goes_to = models.CharField(max_length=20, choices=DecidedBy.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(auto_now_add=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    decided = models.DateTimeField(null=True, blank=True)
    decision_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created"]


class Invitation(models.Model):
    """The notice sent to a person credited on a record before they joined the portal."""

    class Answer(models.TextChoices):
        NONE = "", "Not answered"
        JOINED = "joined", "Set up an account"
        NOT_ME = "not-me", "Said it isn't them"
        OBJECTED = "objected", "Asked not to be listed"

    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    profile = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="invitations"
    )
    email = models.EmailField()
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="invitations_sent",
    )
    created = models.DateTimeField(default=timezone.now)
    answer = models.CharField(max_length=10, choices=Answer.choices, blank=True, default="")
    answered = models.DateTimeField(null=True, blank=True)
    objection = models.CharField(max_length=20, blank=True)
    note = models.TextField(blank=True)
    reviewed = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    class Meta:
        ordering = ["-created"]
