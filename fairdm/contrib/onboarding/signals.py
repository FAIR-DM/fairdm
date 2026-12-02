"""Records how a person joined, from the signals allauth sends when they sign up."""

from allauth.account.signals import user_signed_up
from django.dispatch import receiver
from django.utils import timezone

from .models import Invitation, Onboarding


@receiver(user_signed_up)
def record_how_the_person_joined(sender, request, user, sociallogin=None, **kwargs):
    """Start the new account's setting up and record the route it joined by.

    Args:
        sender: The signal sender.
        request: The sign-up request.
        user: The person who signed up.
        sociallogin: The social login, when the person joined with ORCID.
        **kwargs: Other signal arguments.
    """
    record = Onboarding.objects.start(user)
    record.route = Onboarding.Route.ORCID if sociallogin else Onboarding.Route.EMAIL
    record.save(update_fields=["route"])


@receiver(user_signed_up)
def record_the_answer_of_an_invitation(sender, request, user, **kwargs):
    """Mark the invitations sent to a profile as answered once its person signs up.

    Args:
        sender: The signal sender.
        request: The sign-up request.
        user: The person who signed up.
        **kwargs: Other signal arguments.
    """
    Invitation.objects.filter(profile=user, answer="").update(
        answer=Invitation.Answer.JOINED, answered=timezone.now()
    )
