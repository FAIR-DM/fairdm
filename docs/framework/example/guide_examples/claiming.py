"""Joining a profile to an account and deciding a claim, with the refusal read."""


def join(account, profile):
    """Join an unclaimed profile to a signed-in account and read a refusal."""
    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.services.claiming import join_profile

    try:
        join_profile(account, profile, ClaimMethod.EMAIL)
    except ClaimingError as refused:
        message = str(refused)
        return message


def approve_the_waiting_claim(manager):
    """Approve the one claim waiting for a community manager and read a refusal."""
    from fairdm.contrib.onboarding.models import ProfileClaim
    from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused

    [claim] = ProfileClaim.objects.waiting()
    try:
        Reviewing(manager).approve_claim(claim)
    except ReviewRefused as refused:
        message = str(refused)
        return message
