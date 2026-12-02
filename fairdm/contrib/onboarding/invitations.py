"""Inviting a person credited before they joined, and recording how they answer."""

from django.core.mail import send_mail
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
    invitation = Invitation.objects.create(
        profile=profile, email=profile.email, invited_by=invited_by
    )
    credits = credits_of(profile)
    context = {
        "invitation": invitation,
        "profile": profile,
        "inviter": invited_by.name if invited_by else "",
        "credits": credits,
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
        html_message=render_to_string("onboarding/email/invitation.html", context),
    )
    return invitation


def answer(invitation, answer, objection="", note=""):
    """Record what the person chose to do.

    Args:
        invitation: The `Invitation` answered.
        answer: An `Invitation.Answer` value.
        objection: Why the person asked not to be listed.
        note: What the person told a community manager.
    """
    invitation.answer = answer
    invitation.objection = objection
    invitation.note = note
    invitation.answered = timezone.now()
    invitation.save(update_fields=["answer", "objection", "note", "answered"])
