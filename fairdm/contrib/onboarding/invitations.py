"""Inviting a person credited before they joined, and recording how they answer."""

from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from fairdm.utils.context_processors import fairdm

from .joining import credits_of
from .models import Invitation


class InvitationRefused(ValueError):
    """The profile cannot be invited."""


def invite(profile, invited_by, request):
    """Email a credited profile a link to answer for the records it is credited on.

    Args:
        profile: The unclaimed profile.
        invited_by: The person who sends the invitation, or None.
        request: The request the invitation is sent from, which gives the address of
            the portal.

    Returns:
        The new `Invitation`.

    Raises:
        InvitationRefused: The profile is claimed, deactivated or has no email.
    """
    if profile.is_claimed or not profile.is_active:
        raise InvitationRefused(_("This profile already belongs to an account."))
    if not profile.email:
        raise InvitationRefused(_("This profile has no email address."))
    with transaction.atomic():
        invitation = Invitation.objects.create(
            profile=profile, email=profile.email, invited_by=invited_by
        )
        send(invitation, request)
    return invitation


def send(invitation, request):
    """Email an invitation's address the link to its page.

    Args:
        invitation: The `Invitation` to send.
        request: The request the invitation is sent from.
    """
    profile = invitation.profile
    invited_by = invitation.invited_by
    listed = credits_of(profile)
    context = {
        "invitation": invitation,
        "profile": profile,
        "inviter": invited_by.name if invited_by else "",
        "credits": listed,
        "portal": fairdm(request)["page_config"]["brand"]["text"],
        "url": request.build_absolute_uri(
            reverse("onboarding:invitation", kwargs={"token": invitation.token})
        ),
    }
    send_mail(
        render_to_string("onboarding/email/invitation_subject.txt", context).strip(),
        render_to_string("onboarding/email/invitation.txt", context),
        None,
        [invitation.email],
    )


def can_change_answer(invitation):
    """Say whether an invitation's answer, if it has one, may still be replaced.

    Args:
        invitation: The `Invitation` to check.

    Returns:
        True for an unanswered invitation, and for one answered "this isn't me" or
        "don't list me" that no community manager has reviewed.
    """
    return not invitation.answer or (
        invitation.answer != Invitation.Answer.JOINED and not invitation.reviewed
    )


def is_open(invitation):
    """Say whether an invitation can still be answered.

    An answer of "this isn't me" or "don't list me" can be changed until a community
    manager has dealt with it. The invitation is closed once it was set up as an
    account or reviewed, once the profile is claimed, deactivated or has signed in,
    and once ``CLAIM_TOKEN_MAX_AGE`` seconds have passed since it was sent.

    Args:
        invitation: The `Invitation` to check.

    Returns:
        True when the page may show the profile and take an answer.
    """
    profile = invitation.profile
    max_age = timedelta(seconds=getattr(settings, "CLAIM_TOKEN_MAX_AGE", 604800))
    return (
        can_change_answer(invitation)
        and not profile.is_claimed
        and profile.is_active
        and profile.last_login is None
        and timezone.now() - invitation.created <= max_age
    )


def masked(email):
    """Hide most of an email address, so a forwarded link does not give it away.

    Args:
        email: The address.

    Returns:
        The address with all but the first letter of its name replaced by dots.
    """
    name, domain = email.partition("@")[::2]
    return f"{name[:1]}…@{domain}"


def answer(invitation, answer, objection="", note=""):
    """Record what the person chose to do.

    Args:
        invitation: The `Invitation` answered.
        answer: An `Invitation.Answer` value.
        objection: Why the person asked not to be listed.
        note: What the person told a community manager.

    Raises:
        InvitationRefused: The invitation was set up as an account or reviewed.
    """
    if not can_change_answer(invitation):
        raise InvitationRefused(_("This invitation was answered already."))
    invitation.answer = answer
    invitation.objection = objection
    invitation.note = note
    invitation.answered = timezone.now()
    invitation.save(update_fields=["answer", "objection", "note", "answered"])
