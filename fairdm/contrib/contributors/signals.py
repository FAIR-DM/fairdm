"""Signal handlers for the contributors app."""

from __future__ import annotations

import logging

from django.conf import settings

from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import Person
from fairdm.contrib.contributors.services.claiming import claim_via_email
from fairdm.contrib.contributors.services.identifying import Identifying

logger = logging.getLogger(__name__)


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

    try:
        person = Person.objects.get(email=email, is_claimed=False)
    except Person.DoesNotExist:
        return

    from fairdm.contrib.contributors.adapters import apply_pending_password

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
