"""Factories for the onboarding app's models.

``OnboardingFactory`` builds the record of a person who has started setting up,
with a named person and no step done. ``ProfileClaimFactory`` builds a claim by
name alone that waits for a community manager, and ``InvitationFactory`` builds
an invitation nobody has answered.
"""

import factory
from factory.declarations import SubFactory
from factory.django import DjangoModelFactory

from fairdm.contrib.onboarding.models import Invitation, Onboarding, ProfileClaim

from .contributors import PersonFactory


class OnboardingFactory(DjangoModelFactory):
    """Factory for the record of a person who has started setting up."""

    class Meta:
        model = Onboarding

    person = SubFactory(PersonFactory)


class ProfileClaimFactory(DjangoModelFactory):
    """Factory for a claim by name alone that waits for a community manager."""

    class Meta:
        model = ProfileClaim

    claimant = SubFactory(PersonFactory)
    profile = SubFactory(PersonFactory)
    profile_name = factory.SelfAttribute("profile.name")
    evidence = ProfileClaim.Evidence.NAME
    status = ProfileClaim.Status.PENDING


class InvitationFactory(DjangoModelFactory):
    """Factory for an invitation sent to a credited profile and not yet answered."""

    class Meta:
        model = Invitation

    profile = SubFactory(PersonFactory)
    email = factory.Sequence(lambda n: f"invited{n}@example.org")
    invited_by = SubFactory(PersonFactory)
