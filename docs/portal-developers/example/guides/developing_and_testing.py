"""The code the developing and testing guide shows."""

from fairdm.core.vocabularies import ABSTRACT, DESCRIPTION_TYPES
from fairdm.factories import ProjectFactory


def project_with_metadata():
    """A project with an abstract, a statement of objectives and one date."""
    return ProjectFactory(
        descriptions=2,
        descriptions__types=[ABSTRACT, f"{DESCRIPTION_TYPES}/objectives"],
        dates=1,
    )
