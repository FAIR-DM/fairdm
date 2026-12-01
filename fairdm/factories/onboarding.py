"""Factory for the onboarding app's model.

``OnboardingFactory`` builds the record of a person who has started setting up,
with a named person and no step done.
"""

from factory.declarations import SubFactory
from factory.django import DjangoModelFactory

from fairdm.contrib.onboarding.models import Onboarding

from .contributors import PersonFactory


class OnboardingFactory(DjangoModelFactory):
    """Factory for the record of a person who has started setting up."""

    class Meta:
        model = Onboarding

    person = SubFactory(PersonFactory)
