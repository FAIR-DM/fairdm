"""What setting up needs to know from allauth: who just signed up, how, and which ORCID iD they
linked. allauth sends these signals; nothing here authenticates anyone."""

from allauth.account.signals import user_signed_up
from allauth.socialaccount.signals import social_account_added
from django.dispatch import receiver
from django.utils import timezone

from . import services as s
from .models import Invitation, Onboarding, ProfileClaim

INVITATION_SESSION_KEY = "onboarding_invitation"


@receiver(user_signed_up)
def start_setting_up(sender, request, user, sociallogin=None, **kwargs):
    invitation = None
    token = request.session.pop(INVITATION_SESSION_KEY, None) if request else None
    if token:
        invitation = Invitation.objects.filter(token=token, profile=user).first()

    if invitation:
        route = Onboarding.Route.INVITATION
    elif sociallogin is not None:
        route = Onboarding.Route.ORCID
    else:
        route = Onboarding.Route.EMAIL
    ob, _ = Onboarding.objects.get_or_create(person=user)
    ob.route = route
    ob.save()

    orcid = s.orcid_from_social(sociallogin.account.provider, sociallogin.account.uid) if sociallogin else None
    if orcid:
        s.add_orcid_identifier(user, orcid)

    # Signing up as a profile credited before the person joined: keep the record of the join.
    credits = s.credits_of(user)
    if credits:
        if invitation:
            evidence = ProfileClaim.Evidence.INVITATION
        elif orcid:
            evidence = ProfileClaim.Evidence.ORCID
        else:
            evidence = ProfileClaim.Evidence.EMAIL
        ProfileClaim.objects.create(
            claimant=user, profile_name=user.name,
            profile_summary="; ".join(c["name"] for c in credits),
            evidence=evidence, status=ProfileClaim.Status.APPROVED, decided=timezone.now(),
        )
    if invitation:
        user.is_claimed = True
        user.save(update_fields=["is_claimed"])
        invitation.answer = Invitation.Answer.JOINED
        invitation.answered = timezone.now()
        invitation.save()


@receiver(social_account_added)
def orcid_linked(sender, request, sociallogin, **kwargs):
    orcid = s.orcid_from_social(sociallogin.account.provider, sociallogin.account.uid)
    if orcid:
        s.add_orcid_identifier(sociallogin.user, orcid)
