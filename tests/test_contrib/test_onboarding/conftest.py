"""Fixtures for the onboarding tests."""

import pytest

from fairdm.factories import InvitationFactory, OnboardingFactory, ProfileClaimFactory


@pytest.fixture
def onboarding(db):
    """A person who has started setting up, with a name and no step done."""
    return OnboardingFactory()


@pytest.fixture
def profile_claim(db):
    """A claim by name alone that waits for a community manager."""
    return ProfileClaimFactory()


@pytest.fixture
def invitation(db):
    """An invitation nobody has answered yet."""
    return InvitationFactory()
