"""Signal handlers for the contributors app."""

from __future__ import annotations

import logging

from django.conf import settings
from django.dispatch import Signal

from fairdm.contributors.exceptions import AccountCareNotRecorded, ClaimingError
from fairdm.contributors.models import Person
from fairdm.contributors.services.claiming import claim_via_email
from fairdm.contributors.services.identifying import Identifying

logger = logging.getLogger(__name__)

account_care_done = Signal()
"""Sent inside the transaction of each account-care action, with ``actor``, ``verb``,
``target`` and ``description``. A listener that raises undoes the action. Nothing
listens unless an addon such as the activity history subscribes."""


class AccountCare:
    """Announce what a person did to another person's account.

    Attributes:
        EMAIL_CHANGED: The verb for a changed email address.
        DEACTIVATED: The verb for a deactivated account.
        REACTIVATED: The verb for a reactivated account.
        MERGED: The verb for a person merged into another.
        CLAIM_APPROVED: The verb for an approved claim.
        CLAIM_DECLINED: The verb for a declined claim.
        ERASED: The verb for the kept details of a withheld name erased.
    """

    EMAIL_CHANGED = "changed the email address of"
    DEACTIVATED = "deactivated"
    REACTIVATED = "reactivated"
    MERGED = "merged into"
    CLAIM_APPROVED = "approved the claim of"
    CLAIM_DECLINED = "declined the claim of"
    ERASED = "erased the kept details of"

    @classmethod
    def record(cls, actor, verb, target, description=""):
        """Send :data:`account_care_done` and let a failure undo the action.

        Call it inside the transaction of the action.

        Args:
            actor: The person who acted.
            verb: One of the verbs of this class.
            target: The person acted on.
            description: A name that the actor and target do not carry, such as the
                profile merged away. Never an email address.

        Raises:
            AccountCareNotRecorded: A listener failed.
        """
        try:
            account_care_done.send(
                sender=type(target),
                actor=actor,
                verb=verb,
                target=target,
                description=description,
            )
        except Exception as failure:
            logger.exception("Could not record %r for %r", verb, actor)
            raise AccountCareNotRecorded from failure


def handle_email_confirmed(sender, request=None, email_address=None, **kwargs):
    """Claim the unclaimed person whose email was just confirmed.

    Does nothing unless ``ACCOUNT_EMAIL_VERIFICATION`` is ``mandatory`` and an unclaimed
    person has that email. A claiming failure is logged, not raised.

    Args:
        sender: The signal sender.
        request: The current request.
        email_address: The confirmed email address.
        **kwargs: Other signal arguments.

    Returns:
        None.
    """
    if getattr(settings, "ACCOUNT_EMAIL_VERIFICATION", "mandatory") != "mandatory":
        return

    if email_address is None:
        return

    email = getattr(email_address, "email", None)
    if not email:
        return

    person = Person.objects.claimable_by(email).first()
    if person is None:
        return

    from fairdm.contributors.adapters import apply_pending_password

    apply_pending_password(request, person, email)

    try:
        claim_via_email(person)
    except Exception:
        logger.exception("claim_via_email failed for email %s", email)


def claim_verified_sign_up(sender, request=None, user=None, **kwargs):
    """Claim the profile a sign-up took over when its email was already verified.

    An invitation opens allauth's sign-up with the invited address confirmed, so
    allauth sends no ``email_confirmed``. A sign-up that took over a credited profile
    and holds that address verified is claimed here, as the code would have claimed it.

    Args:
        sender: The signal sender.
        request: The sign-up request.
        user: The person who signed up.
        **kwargs: Other signal arguments.

    Returns:
        None.
    """
    from allauth.account.models import EmailAddress

    if user is None or user.is_claimed:
        return
    if not EmailAddress.objects.filter(
        user=user, verified=True, email__iexact=user.email
    ).exists():
        return
    try:
        claim_via_email(user)
    except ClaimingError:
        logger.warning("claim_via_email refused the sign-up of %s", user.pk)


def link_orcid_on_connect(sender, request=None, sociallogin=None, **kwargs):
    """Put a connected ORCID account's iD on its person's profile.

    Acts on the login's own user, never the request's: ``request`` is None when an
    ORCID sign-in claims an unclaimed profile.

    Args:
        sender: The signal sender.
        request: The current request, or None.
        sociallogin: The social login that was connected.
        **kwargs: Other signal arguments.

    Returns:
        None.
    """
    if sociallogin.account.provider != "orcid":
        return
    Identifying(sociallogin.user).link_orcid(sociallogin.account)


def unlink_orcid_on_disconnect(sender, request=None, socialaccount=None, **kwargs):
    """Take a removed ORCID account's iD off its person's profile.

    Args:
        sender: The signal sender.
        request: The current request, or None.
        socialaccount: The account allauth removed.
        **kwargs: Other signal arguments.

    Returns:
        None.
    """
    if socialaccount.provider != "orcid":
        return
    Identifying(socialaccount.user).unlink_orcid(socialaccount)


def record_impersonation_started(sender, hijacker=None, hijacked=None, **kwargs):
    """Record in the audit log that a person began acting as another.

    Connected to django-hijack's ``hijack_started`` signal.

    Args:
        sender: The signal sender.
        hijacker: The person who began impersonating.
        hijacked: The person being impersonated.
        **kwargs: Other signal arguments.
    """
    from fairdm.contributors.models import ClaimMethod
    from fairdm.contributors.utils.audit import log_claiming_event

    log_claiming_event(
        method=ClaimMethod.IMPERSONATION,
        source=hijacked,
        target=None,
        initiated_by=hijacker,
        details={"event": "started"},
    )


def record_impersonation_ended(sender, hijacker=None, hijacked=None, **kwargs):
    """Record in the audit log that a person stopped acting as another.

    Connected to django-hijack's ``hijack_ended`` signal.

    Args:
        sender: The signal sender.
        hijacker: The person who was impersonating.
        hijacked: The person who was being impersonated.
        **kwargs: Other signal arguments.
    """
    from fairdm.contributors.models import ClaimMethod
    from fairdm.contributors.utils.audit import log_claiming_event

    log_claiming_event(
        method=ClaimMethod.IMPERSONATION,
        source=hijacked,
        target=None,
        initiated_by=hijacker,
        details={"event": "ended"},
    )
