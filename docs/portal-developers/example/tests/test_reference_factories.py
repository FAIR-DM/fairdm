"""The test factories reference page (`reference/factories.md`) holds.

Every value the page quotes is checked against the factories, every example the page
includes runs, and every file it includes is loaded.
"""

import importlib
import re
from pathlib import Path

import faker
import pytest
from django.conf import settings
from django.db import models
from factory.django import DjangoModelFactory
from PIL import Image
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import GrainSizeMeasurement, SedimentSample

import fairdm.factories as factories
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Organization, Person
from fairdm.contrib.onboarding.models import ProfileClaim
from fairdm.core.dataset.models import DatasetDate, DatasetDescription
from fairdm.core.measurement.models import MeasurementDate, MeasurementDescription
from fairdm.core.project.models import ProjectDate, ProjectDescription
from fairdm.core.sample.models import SampleDate, SampleDescription
from fairdm.core.vocabularies import DESCRIPTION_TYPES
from fairdm.factories.utils import FairDMProvider, randint
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "factories.md"
MODULE = EXAMPLE / "reference" / "factories.py"


def page():
    return PAGE.read_text(encoding="utf-8")


def entry(name):
    """The text of the `###` entry of the factory called `name`."""
    text = page()
    start = re.search(rf"\n### .*\.{name}`\n", text).end()
    return text[start : text.find("\n##", start)]


def table_rows(header):
    """The rows of the Markdown table whose header row starts with `header`."""
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", page(), re.M
    )
    return [
        [cell.strip() for cell in re.split(r"(?<!\\)\| ", line.strip()[1:-1])]
        for line in block.group(1).splitlines()
    ]


def identifier(value):
    """The last part of a concept's address, or the value itself."""
    uri = getattr(value, "uri", value)
    return str(uri).rstrip("/").rsplit("/", 1)[-1]


def plain(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def factory_names():
    names = re.findall(r"`~fairdm\.factories\.\w+\.(\w+Factory)`", page())
    return list(dict.fromkeys(names))


class TestTheIncludedFiles:
    """Every file the page includes loads, and every included range exists."""

    def test_every_included_file_loads(self):
        included = re.findall(r"\{literalinclude\} \.\./example/(\S+)\.py", page())

        assert sorted(set(included)) == ["reference/factories", "sediments/factories"]
        for path in set(included):
            importlib.import_module(path.replace("/", "."))

    def test_every_marker_the_page_names_is_in_the_reference_module(self):
        module = MODULE.read_text(encoding="utf-8")
        markers = re.findall(r':(?:start-after|end-before): "(.*)"', page())

        assert markers
        for marker in markers:
            assert module.count(marker + "\n") == 1, marker

    def test_no_python_is_pasted_on_the_page(self):
        assert "```python" not in page()


class TestEveryFactory:
    """Each factory on the page is a model factory imported from `fairdm.factories`."""

    def test_every_factory_on_the_page_is_exported(self):
        names = factory_names()

        assert len(names) == 30
        for name in names:
            cls = getattr(factories, name)
            assert issubclass(cls, DjangoModelFactory), name

    def test_each_heading_names_the_module_the_factory_lives_in(self):
        for module, name in re.findall(
            r"`~(fairdm\.factories\.\w+)\.(\w+Factory)`", page()
        ):
            assert getattr(factories, name).__module__ == module

    def test_each_entry_names_the_model_its_factory_returns(self):
        for name in re.findall(r"\n### \{py:class\}`~[\w.]+\.(\w+Factory)`", page()):
            model = getattr(factories, name)._meta.model
            text = entry(name)
            if name in {"SampleFactory", "MeasurementFactory"}:
                assert "of the subclass's model" in text
            else:
                assert f"`{model.__name__}`" in text, name


@pytest.mark.django_db
class TestTheRecordArguments:
    """The opt-in descriptions and dates, and the types each record kind takes."""

    def test_the_example_creates_two_descriptions_and_one_date(self):
        from reference.factories import described_records

        project, sample = described_records()

        assert [identifier(d.type) for d in project.descriptions.all()] == [
            "abstract",
            "objectives",
        ]
        assert [identifier(d.type) for d in sample.dates.all()] == ["created"]

    def test_without_types_the_kinds_types_are_taken_in_order(self):
        project = factories.ProjectFactory(descriptions=2)

        assert [identifier(d.type) for d in project.descriptions.all()] == [
            "abstract",
            "introduction",
        ]

    def test_nothing_is_created_unless_asked(self):
        project = factories.ProjectFactory()

        assert not project.descriptions.exists()
        assert not project.dates.exists()
        assert not project.image

    def test_a_count_that_is_not_an_int_is_refused(self):
        with pytest.raises(TypeError):
            factories.ProjectFactory(descriptions="2")

    def test_a_type_outside_the_collection_is_refused_with_the_valid_types(self):
        with pytest.raises(ValueError, match="abstract"):
            factories.ProjectFactory(
                descriptions=1, descriptions__types=[f"{DESCRIPTION_TYPES}/methods"]
            )

    def test_more_than_there_are_types_is_refused(self):
        with pytest.raises(ValueError):
            factories.ProjectFactory(dates=3)

    def test_the_valid_types_table_matches_each_collection(self):
        models_for = {
            "Project": (ProjectDescription, ProjectDate),
            "Dataset": (DatasetDescription, DatasetDate),
            "Sample": (SampleDescription, SampleDate),
            "Measurement": (MeasurementDescription, MeasurementDate),
        }
        rows = table_rows("Record | `descriptions__types` | `dates__types`")

        assert [row[0] for row in rows] == list(models_for)
        for kind, descriptions, dates in rows:
            for cell, model in zip(
                (descriptions, dates), models_for[kind], strict=True
            ):
                expected = [identifier(c) for c in model.get_type_concepts()]
                assert re.findall(r"`([\w-]+)`", cell) == expected, kind

    def test_a_concept_or_its_address_is_taken(self):
        concept = ProjectDescription.get_type_concepts()[0]
        project = factories.ProjectFactory()

        by_concept = factories.ProjectDescriptionFactory(related=project, type=concept)

        assert identifier(by_concept.type) == identifier(concept)


@pytest.mark.django_db
class TestTheImages:
    """The image arguments and the sizes the page gives."""

    def test_the_example_writes_the_sizes_the_page_gives(self):
        from reference.factories import records_with_images

        project, person = records_with_images()

        assert Image.open(project.image).size == (800, 600)
        assert Image.open(person.image).size == (400, 400)
        assert "# 400 by 400 pixels" in MODULE.read_text()

    def test_a_dataset_and_an_organization_take_the_same_argument(self):
        assert Image.open(factories.DatasetFactory(with_image=True).image).size == (
            800,
            600,
        )
        organization = factories.OrganizationFactory(with_image=True)
        assert Image.open(organization.image).size == (400, 400)
        assert not factories.PersonFactory().image


@pytest.mark.django_db
class TestTheCoreRecords:
    """What each record factory fills in."""

    def test_the_project_factory(self):
        project = factories.ProjectFactory()

        assert project.name
        assert project.status is not None
        assert len(project.funding) == 1
        assert isinstance(project.owner, Organization)
        assert project.visibility == Visibility.PRIVATE

    def test_the_dataset_factory(self):
        dataset = factories.DatasetFactory()

        assert dataset.project_id
        assert dataset.license.name == settings.FAIRDM_DEFAULT_LICENSE
        assert dataset.visibility == Visibility.PRIVATE

    def test_the_example_puts_a_dataset_in_a_project(self):
        from reference.factories import dataset_in_a_project

        dataset = dataset_in_a_project()

        assert dataset.project.name == "Lake Constance cores"

    def test_the_sample_factory(self):
        sample = SedimentSampleFactory()

        assert re.fullmatch(r"SAMPLE-\d{4}", sample.local_id)
        assert identifier(sample.status) == "unknown"
        assert sample.location is None
        assert sample.dataset_id

    def test_the_record_factories_for_the_bases_are_abstract(self):
        for cls in (factories.SampleFactory, factories.MeasurementFactory):
            assert cls._meta.abstract

    def test_the_measurement_factory_gives_sample_no_default(self):
        assert "sample" not in factories.MeasurementFactory._meta.declarations
        assert "sample" in GrainSizeMeasurementFactory._meta.declarations

    def test_the_example_factories_build_their_own_types(self):
        assert isinstance(GrainSizeMeasurementFactory(), GrainSizeMeasurement)
        assert isinstance(SedimentSampleFactory(), SedimentSample)


@pytest.mark.django_db
class TestTheContributorFactories:
    """What each contributor factory fills in."""

    def test_the_user_factory(self):
        user = factories.UserFactory()

        assert re.fullmatch(r"user\d+@example\.com", user.email)
        assert (user.first_name, user.last_name) == ("Test", "User")
        assert user.is_active and not user.is_staff and not user.is_superuser
        assert user.check_password("password123")
        assert factories.UserFactory(password="other").check_password("other")
        assert isinstance(user, Person)

    def test_the_contributor_factory(self):
        contributor = factories.ContributorFactory()

        assert re.fullmatch(r"Contributor \d+", contributor.name)
        assert contributor.profile

    def test_the_person_factory(self):
        person = factories.PersonFactory()

        assert re.fullmatch(r"person\d+@fakeuser\.org", person.email)
        assert person.first_name and person.last_name and person.is_active
        assert not person.has_usable_password()
        assert factories.PersonFactory(email=person.email) == person
        assert not hasattr(Person, "username") or Person.USERNAME_FIELD == "email"

    def test_the_identifier_and_affiliation_factories(self):
        person = factories.PersonFactory()
        identifier_row = factories.ContributorIdentifierFactory(related=person)
        affiliation = factories.AffiliationFactory()

        assert identifier(identifier_row.type).lower() == "orcid"
        assert identifier_row.value
        assert str(affiliation.start_date) == "2020"
        assert affiliation.end_date is None

    def test_the_contribution_factory_credits_a_project_with_no_level(self):
        from fairdm.core.project.models import Project

        contribution = factories.ContributionFactory()

        assert isinstance(contribution.content_object, Project)
        assert isinstance(contribution.contributor, Person)
        assert {level.name for level in ContributionLevel} >= {"VIEW", "EDIT", "MANAGE"}

    def test_the_example_gives_a_person_the_edit_level(self):
        from reference.factories import editor_of

        dataset = factories.DatasetFactory()
        person = editor_of(dataset)

        assert person.contributions.get().level == ContributionLevel.EDIT

    def test_the_onboarding_factories(self):
        claim = factories.ProfileClaimFactory()
        invitation = factories.InvitationFactory()

        assert factories.OnboardingFactory().person_id
        assert claim.profile_name == claim.profile.name
        assert claim.evidence == ProfileClaim.Evidence.NAME
        assert claim.status == ProfileClaim.Status.PENDING
        assert invitation.profile_id and invitation.invited_by_id


@pytest.mark.django_db
class TestTheMetadataFactories:
    """The default type of each metadata factory."""

    def test_the_default_type_column(self):
        sample, core = SedimentSampleFactory(), SedimentSampleFactory()
        related = {
            "Project": factories.ProjectFactory(),
            "Dataset": factories.DatasetFactory(),
            "Sample": sample,
            "Measurement": GrainSizeMeasurementFactory(),
        }
        rows = table_rows("Factory | Model | Default `type`")

        assert len(rows) == 15
        for name_cell, default in [(row[0], row[2]) for row in rows]:
            name = re.search(r"(\w+Factory)", name_cell).group(1)
            cls = getattr(factories, name)
            kind = next((k for k in related if name.startswith(k)), None)
            if name == "SampleRelationFactory":
                row = cls(source=sample, target=core)
            elif kind and "Literature" not in name:
                row = cls(related=related[kind])
            else:
                row = cls()
            value = getattr(row, "type", None) or getattr(row, "relationship_type", "")
            if default:
                assert plain(identifier(value)) == plain(default.strip("`")), name

    def test_the_example_describes_and_relates_two_samples(self):
        from reference.factories import describe_and_relate

        slice_, core = SedimentSampleFactory(), SedimentSampleFactory()
        description, relation = describe_and_relate(slice_, core)

        assert description.related == slice_
        assert (relation.source, relation.target) == (slice_, core)


class TestTheFakerProvider:
    """The generators `FairDMProvider` adds, and `randint`."""

    def test_the_generator_table_names_the_providers_methods(self):
        names = [
            re.search(r"\.(\w+)`", row[0]).group(1)
            for row in table_rows("Generator | Returns")
        ]

        assert names == [
            "geo_point",
            "html_paragraphs",
            "multiline_text",
            "partial_date",
            "random_instance",
        ]
        for name in names:
            assert callable(getattr(FairDMProvider, name))

    def test_the_generators_return_what_the_page_says(self):
        fake = faker.Faker()
        fake.add_provider(FairDMProvider)

        assert re.fullmatch(r"POINT\(-?[\d.]+ -?[\d.]+\)", fake.geo_point())
        assert fake.html_paragraphs(nb=2).count("<p>") == 2
        assert fake.multiline_text(nb=3).count("\n\n") == 2
        assert re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", str(fake.partial_date()))

    @pytest.mark.django_db
    def test_random_instance_returns_none_when_there_are_none(self):
        fake = faker.Faker()
        fake.add_provider(FairDMProvider)

        assert fake.random_instance(model=SedimentSample) is None

    def test_randint_returns_a_function_in_the_range(self):
        roll = randint(0, 30)

        assert all(0 <= roll() <= 30 for _ in range(20))

    @pytest.mark.django_db
    def test_the_example_factory_builds_with_the_generators(self):
        from reference.factories import RandomSedimentSampleFactory

        sample = RandomSedimentSampleFactory()

        assert 0 <= sample.depth <= 30
        assert isinstance(SedimentSample._meta.get_field("depth"), models.Field)
