"""Fixtures for the onboarding tests."""

import pytest

from fairdm.factories import OnboardingFactory


@pytest.fixture
def onboarding(db):
    """A person who has started setting up, with a name and no step done."""
    return OnboardingFactory()
