"""The examples the test factories reference page includes.

Each example starts after its `# Example:` comment and holds its own imports, so the
page can show it whole. The factories write to the database, so each example that
calls one is a function a test calls.
"""

# Each example's imports sit directly above it, so an example may import a name again.
# ruff: noqa: E402, F811

# Example: descriptions and dates
from sediments.factories import SedimentSampleFactory

from fairdm.core.vocabularies import ABSTRACT, DESCRIPTION_TYPES
from fairdm.factories import ProjectFactory


def described_records():
    project = ProjectFactory(
        descriptions=2,
        descriptions__types=[ABSTRACT, f"{DESCRIPTION_TYPES}/objectives"],
    )
    sample = SedimentSampleFactory(dates=1)  # one date, of the first sample date type
    return project, sample


# Example: images
from fairdm.factories import PersonFactory, ProjectFactory


def records_with_images():
    project = ProjectFactory(with_image=True)
    person = PersonFactory(with_image=True)  # 400 by 400 pixels
    return project, person


# Example: a dataset in a project
from fairdm.factories import DatasetFactory, ProjectFactory


def dataset_in_a_project():
    project = ProjectFactory(name="Lake Constance cores")
    return DatasetFactory(project=project, name="Core LC-1")


# Example: a person who may edit a dataset
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, PersonFactory


def editor_of(dataset):
    person = PersonFactory(is_active=True, is_claimed=True)
    ContributionFactory(
        content_object=dataset, contributor=person, level=ContributionLevel.EDIT
    )
    return person


# Example: a description and a relation
from fairdm.factories import SampleDescriptionFactory, SampleRelationFactory


def describe_and_relate(slice_, core):
    description = SampleDescriptionFactory(related=slice_)
    relation = SampleRelationFactory(source=slice_, target=core)
    return description, relation


# Example: the Faker generators
import factory
from sediments.factories import SedimentSampleFactory

from fairdm.factories.utils import randint


class RandomSedimentSampleFactory(SedimentSampleFactory):
    collected_on = factory.Faker("partial_date")
    depth = factory.LazyFunction(randint(0, 30))
