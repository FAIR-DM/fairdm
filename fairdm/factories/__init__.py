"""FairDM Test Factories.

This package provides factory_boy factories for creating test instances of FairDM models.
All factories follow an **opt-in pattern** for related metadata objects.

Quick Start
-----------

Import factories from this module::

    from fairdm.factories import ProjectFactory, DatasetFactory, SampleFactory

Create instances with minimal fields::

    project = ProjectFactory()  # No descriptions/dates
    dataset = DatasetFactory(project=project)

Opt-in to metadata creation::

    project = ProjectFactory(
        descriptions=2,  # Create 2 descriptions
        dates=1,  # Create 1 date
    )

Specify custom types by address (validated against the model's collection)::

    project = ProjectFactory(
        descriptions=2,
        descriptions__types=[ABSTRACT, f"{DESCRIPTION_TYPES}/objectives"],
    )

Available Factories
-------------------

Core Models:
    - ProjectFactory - Create Project instances
    - DatasetFactory - Create Dataset instances
    - SampleFactory - Abstract. Subclass it to build a concrete specimen type, e.g.
      ``my_portal.factories.RockSampleFactory``, in the portal's own factories module.
    - MeasurementFactory - Abstract. Subclass it to build a concrete measurement type, e.g.
      ``my_portal.factories.ExampleMeasurementFactory``. ``sample`` has no default;
      pass a concrete specimen instance.

Contributors:
    - UserFactory - Create User instances
    - PersonFactory - Create Person contributor instances
    - OrganizationFactory - Create Organization contributor instances
    - OrganizationRequestFactory - Create requests to manage an organization
    - ContributorFactory - Generic contributor factory
    - ContributorIdentifierFactory - Create contributor identifiers (ORCID, ROR, ...)

Onboarding:
    - OnboardingFactory - Create the record of a person who has started setting up
    - ProfileClaimFactory - Create a claim by name alone that waits for review
    - InvitationFactory - Create an invitation nobody has answered

Relations:
    - SampleIdentifierFactory - Create sample identifiers
    - SampleRelationFactory - Create sample-to-sample relationships
    - MeasurementDescriptionFactory - Create measurement descriptions
    - MeasurementDateFactory - Create measurement dates
    - MeasurementIdentifierFactory - Create measurement identifiers

All core model factories support opt-in metadata via:
    - descriptions=<int>, descriptions__types=[...]
    - dates=<int>, dates__types=[...]

``ProjectFactory``, ``DatasetFactory``, ``PersonFactory`` and ``OrganizationFactory``
also take an opt-in image: omitted, no file is written; ``with_image=True`` generates
a placeholder; ``image=<file>`` uses that file directly.

Documentation
-------------

Portal Developers:
    See docs/portal-developers/guides/developing-and-testing.md

Framework Contributors:
    See docs/contributing/testing/

API Reference:
    See fairdm.factories.core module docstring
"""

from .contributors import (
    AffiliationFactory,
    ContributionFactory,
    ContributorFactory,
    ContributorIdentifierFactory,
    OrganizationFactory,
    OrganizationRequestFactory,
    PersonFactory,
    UserFactory,
)
from .core import (
    DatasetDateFactory,
    DatasetDescriptionFactory,
    DatasetFactory,
    DatasetIdentifierFactory,
    DatasetLiteratureRelationFactory,
    LiteratureItemFactory,
    MeasurementDateFactory,
    MeasurementDescriptionFactory,
    MeasurementFactory,
    MeasurementIdentifierFactory,
    ProjectDateFactory,
    ProjectDescriptionFactory,
    ProjectFactory,
    ProjectIdentifierFactory,
    SampleDateFactory,
    SampleDescriptionFactory,
    SampleFactory,
    SampleIdentifierFactory,
    SampleRelationFactory,
)
from .onboarding import InvitationFactory, OnboardingFactory, ProfileClaimFactory

__all__ = [
    "AffiliationFactory",
    "ContributionFactory",
    "ContributorFactory",
    "ContributorIdentifierFactory",
    "DatasetDateFactory",
    "DatasetDescriptionFactory",
    "DatasetFactory",
    "DatasetIdentifierFactory",
    "DatasetLiteratureRelationFactory",
    "InvitationFactory",
    "LiteratureItemFactory",
    "MeasurementDateFactory",
    "MeasurementDescriptionFactory",
    "MeasurementFactory",
    "MeasurementIdentifierFactory",
    "OnboardingFactory",
    "OrganizationFactory",
    "OrganizationRequestFactory",
    "PersonFactory",
    "ProfileClaimFactory",
    "ProjectDateFactory",
    "ProjectDescriptionFactory",
    "ProjectFactory",
    "ProjectIdentifierFactory",
    "SampleDateFactory",
    "SampleDescriptionFactory",
    "SampleFactory",
    "SampleIdentifierFactory",
    "SampleRelationFactory",
    "UserFactory",
]
