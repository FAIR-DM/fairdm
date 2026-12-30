"""Tests for the visibility rules samples and measurements share."""

import pytest
from django.contrib.auth.models import AnonymousUser, Group, Permission

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contributors.choices import ContributionLevel
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample
from fairdm.core.utils import assign_perm
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

VIEW, EDIT, MANAGE = (
    ContributionLevel.VIEW,
    ContributionLevel.EDIT,
    ContributionLevel.MANAGE,
)


def _sample(dataset):
    return RockSampleFactory(dataset=dataset)


def _measurement(dataset):
    return XRFMeasurementFactory(dataset=dataset, sample=_sample(dataset))


@pytest.mark.django_db
class TestRecordVisibilityMixin:
    """Both querysets decide by the record's own dataset.

    The mixin is shared, so its rules are checked on samples. A measurement differs
    only in which dataset decides, which the last test checks.
    """

    @pytest.fixture
    def model(self):
        return Sample

    @pytest.fixture
    def make(self):
        return _sample

    def test_a_visitor_sees_only_records_in_public_published_datasets(
        self, model, make
    ):
        released = make(DatasetFactory(visibility=Visibility.PUBLIC, published=True))
        make(DatasetFactory(visibility=Visibility.PUBLIC, published=False))

        assert set(model.all_objects.visible_to(AnonymousUser())) == {released}

    def test_a_private_project_does_not_hide_its_public_published_datasets_records(
        self, model, make
    ):
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        released = make(
            DatasetFactory(
                project=project, visibility=Visibility.PUBLIC, published=True
            )
        )

        assert set(model.all_objects.visible_to(AnonymousUser())) == {released}

    def test_a_visitor_sees_no_record_of_a_private_published_dataset(self, model, make):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        Dataset.all_objects.filter(pk=dataset.pk).update(
            visibility=Visibility.PRIVATE, published=True
        )
        make(Dataset.all_objects.get(pk=dataset.pk))

        assert not model.all_objects.visible_to(AnonymousUser()).exists()

    def test_a_team_member_also_sees_their_datasets_records(self, model, make):
        held = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        mine = make(held)
        make(DatasetFactory(visibility=Visibility.PRIVATE, published=False))
        user = PersonFactory(is_active=True)
        ContributionFactory(content_object=held, contributor=user, level=VIEW)

        assert set(model.all_objects.visible_to(user)) == {mine}

    def test_a_level_on_the_project_above_the_dataset_shows_its_records(
        self, model, make
    ):
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        held = DatasetFactory(
            project=project, visibility=Visibility.PRIVATE, published=False
        )
        mine = make(held)
        make(DatasetFactory(visibility=Visibility.PRIVATE, published=False))
        user = PersonFactory(is_active=True)
        ContributionFactory(content_object=project, contributor=user, level=VIEW)

        assert set(model.all_objects.visible_to(user)) == {mine}

    def test_a_person_listed_only_on_one_record_sees_it_and_not_its_siblings(
        self, model, make
    ):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        mine = make(dataset)
        make(dataset)
        user = PersonFactory(is_active=True)
        ContributionFactory(content_object=mine, contributor=user, level=VIEW)

        assert set(model.all_objects.visible_to(user)) == {mine}

    def test_a_stored_guardian_row_alone_shows_nothing(self, model, make):
        held = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        make(held)
        user = PersonFactory(is_active=True)
        assign_perm("view_dataset", user, held)
        assign_perm("change_dataset", user, held)

        assert not model.all_objects.visible_to(user).exists()

    def test_published_keeps_the_records_of_published_datasets(self, model, make):
        kept = make(DatasetFactory(published=True))
        make(DatasetFactory(published=False))

        assert set(model.objects.published()) == {kept}

    def test_a_measurement_follows_its_own_dataset_and_not_its_samples(
        self, model, make
    ):
        released = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        private = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        measured = XRFMeasurementFactory(dataset=released, sample=_sample(private))
        XRFMeasurementFactory(dataset=private, sample=_sample(released))

        assert set(Measurement.all_objects.visible_to(AnonymousUser())) == {measured}


@pytest.fixture
def tree(db):
    """A private project with a dataset holding a sample and a measurement, and another dataset."""
    project = ProjectFactory(visibility=Visibility.PRIVATE)
    dataset = DatasetFactory(project=project, visibility=Visibility.PRIVATE)
    other = DatasetFactory(project=project, visibility=Visibility.PRIVATE)
    sample = _sample(dataset)
    return {
        "project": project,
        "dataset": dataset,
        "other_dataset": other,
        "sample": sample,
        "sibling": _sample(dataset),
        "measurement": XRFMeasurementFactory(dataset=other, sample=sample),
        "loose": DatasetFactory(project=None, visibility=Visibility.PRIVATE),
    }


@pytest.fixture
def holder(db):
    return PersonFactory(is_active=True, is_claimed=True, password="x")


def listed(model, user, level):
    manager = getattr(model, "all_objects", model.objects)
    return {record.pk for record in manager.with_level(user, level)}


@pytest.mark.django_db
class TestWithLevel:
    def test_a_level_on_a_project_is_held_on_the_project(self, tree, holder):
        ContributionFactory(
            content_object=tree["project"], contributor=holder, level=EDIT
        )

        assert listed(Project, holder, EDIT) == {tree["project"].pk}

    def test_a_level_on_a_dataset_is_held_on_it_and_not_on_the_project(
        self, tree, holder
    ):
        ContributionFactory(
            content_object=tree["dataset"], contributor=holder, level=VIEW
        )

        assert listed(Dataset, holder, VIEW) == {tree["dataset"].pk}
        assert listed(Project, holder, VIEW) == set()

    def test_a_level_on_a_project_reaches_every_dataset_in_it_and_not_others(
        self, tree, holder
    ):
        ContributionFactory(
            content_object=tree["project"], contributor=holder, level=VIEW
        )

        assert listed(Dataset, holder, VIEW) == {
            tree["dataset"].pk,
            tree["other_dataset"].pk,
        }

    def test_a_level_on_a_project_reaches_the_samples_and_measurements_beneath(
        self, tree, holder
    ):
        ContributionFactory(
            content_object=tree["project"], contributor=holder, level=VIEW
        )

        assert listed(Sample, holder, VIEW) == {
            tree["sample"].pk,
            tree["sibling"].pk,
        }
        assert listed(Measurement, holder, VIEW) == {tree["measurement"].pk}

    def test_a_level_on_a_dataset_reaches_its_samples_and_measurements(
        self, tree, holder
    ):
        ContributionFactory(
            content_object=tree["dataset"], contributor=holder, level=EDIT
        )

        assert listed(Sample, holder, EDIT) == {tree["sample"].pk, tree["sibling"].pk}
        assert listed(Measurement, holder, EDIT) == set()

    def test_a_measurement_follows_its_own_dataset_not_its_samples(self, tree, holder):
        ContributionFactory(
            content_object=tree["other_dataset"], contributor=holder, level=EDIT
        )

        assert listed(Measurement, holder, EDIT) == {tree["measurement"].pk}
        assert listed(Sample, holder, EDIT) == set()

    def test_a_person_listed_on_one_sample_holds_it_and_not_its_sibling(
        self, tree, holder
    ):
        ContributionFactory(
            content_object=tree["sample"], contributor=holder, level=VIEW
        )

        assert listed(Sample, holder, VIEW) == {tree["sample"].pk}
        assert listed(Dataset, holder, VIEW) == set()

    def test_a_person_listed_on_one_measurement_holds_it_alone(self, tree, holder):
        ContributionFactory(
            content_object=tree["measurement"], contributor=holder, level=MANAGE
        )

        assert listed(Measurement, holder, MANAGE) == {tree["measurement"].pk}

    def test_a_dataset_with_no_project_holds_its_own_levels(self, tree, holder):
        ContributionFactory(
            content_object=tree["loose"], contributor=holder, level=VIEW
        )

        assert listed(Dataset, holder, VIEW) == {tree["loose"].pk}

    def test_only_levels_at_least_the_one_asked_for_count(self, tree, holder):
        ContributionFactory(
            content_object=tree["dataset"], contributor=holder, level=VIEW
        )
        ContributionFactory(
            content_object=tree["other_dataset"], contributor=holder, level=EDIT
        )

        assert listed(Dataset, holder, VIEW) == {
            tree["dataset"].pk,
            tree["other_dataset"].pk,
        }
        assert listed(Dataset, holder, EDIT) == {tree["other_dataset"].pk}
        assert listed(Dataset, holder, MANAGE) == set()

    def test_another_persons_level_is_not_held(self, tree, holder):
        ContributionFactory(content_object=tree["dataset"], level=MANAGE)

        assert listed(Dataset, holder, VIEW) == set()

    def test_a_listing_with_no_level_holds_nothing(self, tree, holder):
        ContributionFactory(
            content_object=tree["dataset"], contributor=holder, level=None
        )

        assert listed(Dataset, holder, VIEW) == set()

    def test_a_stored_guardian_row_holds_nothing(self, tree, holder):
        assign_perm("change_dataset", holder, tree["dataset"])

        assert listed(Dataset, holder, VIEW) == set()
        assert listed(Sample, holder, VIEW) == set()

    def test_a_visitor_and_an_inactive_user_hold_nothing(self, tree, holder):
        ContributionFactory(
            content_object=tree["project"], contributor=holder, level=MANAGE
        )
        holder.is_active = False
        holder.save()

        assert listed(Dataset, AnonymousUser(), VIEW) == set()
        assert listed(Dataset, None, VIEW) == set()
        assert listed(Dataset, holder, VIEW) == set()


def direct_grant(person, *codenames):
    """Grant model-wide permissions straight to a person, and return a fresh copy of them."""
    person.user_permissions.add(*Permission.objects.filter(codename__in=codenames))
    return type(person).objects.get(pk=person.pk)


def curator(person):
    """Put a person in the Data Curator role."""
    person.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
    return person


@pytest.mark.django_db
class TestModelWideRights:
    """Only a shipped portal role or a superuser reaches every record."""

    @pytest.mark.parametrize("codename", ["view_dataset", "change_dataset"])
    def test_a_direct_grant_shows_no_private_sample(self, tree, holder, codename):
        person = direct_grant(holder, codename)

        assert tree["sample"] not in Sample.all_objects.visible_to(person)

    def test_a_data_curator_sees_every_sample(self, tree, holder):
        assert tree["sample"] in Sample.all_objects.visible_to(curator(holder))

    def test_a_direct_grant_shows_no_private_dataset(self, tree, holder):
        person = direct_grant(holder, "view_dataset")

        assert tree["loose"] not in Dataset.all_objects.visible_to(person)

    def test_a_data_curator_sees_every_dataset(self, tree, holder):
        assert tree["loose"] in Dataset.all_objects.visible_to(curator(holder))

    @pytest.mark.parametrize("level", [VIEW, EDIT])
    def test_a_direct_grant_offers_no_record_in_a_choice_list(
        self, tree, holder, level
    ):
        person = direct_grant(holder, "view_dataset", "change_dataset")

        assert not Dataset.all_objects.accessible_to(person, level).exists()

    @pytest.mark.parametrize("level", [VIEW, EDIT])
    def test_a_data_curator_is_offered_every_record(self, tree, holder, level):
        offered = Dataset.all_objects.accessible_to(curator(holder), level)

        assert tree["loose"] in offered


@pytest.mark.django_db
class TestDatasetQuerySetVisibleTo:
    def _held_at_view(self, record):
        person = PersonFactory(is_active=True, is_claimed=True)
        ContributionFactory(
            content_object=record, contributor=person, level=ContributionLevel.VIEW
        )
        return person

    def test_a_visitor_sees_a_public_dataset_and_not_a_private_one(self):
        public = DatasetFactory(project=None, visibility=Visibility.PUBLIC)
        DatasetFactory(project=None, visibility=Visibility.PRIVATE)

        assert list(Dataset.all_objects.visible_to(AnonymousUser())) == [public]

    def test_none_counts_as_a_visitor(self):
        public = DatasetFactory(project=None, visibility=Visibility.PUBLIC)
        DatasetFactory(project=None, visibility=Visibility.PRIVATE)

        assert list(Dataset.all_objects.visible_to(None)) == [public]

    def test_a_private_project_does_not_hide_a_public_dataset_from_a_visitor(self):
        public = DatasetFactory(
            visibility=Visibility.PUBLIC,
            project=ProjectFactory(visibility=Visibility.PRIVATE),
        )

        assert list(Dataset.all_objects.visible_to(None)) == [public]

    def test_a_public_project_does_not_show_a_private_dataset_to_a_visitor(self):
        DatasetFactory(
            visibility=Visibility.PRIVATE,
            project=ProjectFactory(visibility=Visibility.PUBLIC),
        )

        assert not Dataset.all_objects.visible_to(None).exists()

    def test_a_level_on_a_private_dataset_makes_it_visible(self):
        held = DatasetFactory(visibility=Visibility.PRIVATE)
        DatasetFactory(visibility=Visibility.PRIVATE)

        visible = Dataset.all_objects.visible_to(self._held_at_view(held))

        assert list(visible) == [held]

    def test_a_level_on_the_project_makes_its_datasets_visible(self):
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(project=project, visibility=Visibility.PRIVATE)

        visible = Dataset.all_objects.visible_to(self._held_at_view(project))

        assert list(visible) == [dataset]

    def test_a_portal_wide_right_shows_every_dataset(self):
        private = DatasetFactory(visibility=Visibility.PRIVATE)
        superuser = UserFactory(is_superuser=True)

        assert private in Dataset.all_objects.visible_to(superuser)

    def test_it_never_widens_a_narrowed_query(self):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        inside = DatasetFactory(project=project, visibility=Visibility.PUBLIC)
        DatasetFactory(visibility=Visibility.PRIVATE)
        superuser = UserFactory(is_superuser=True)

        visible = Dataset.all_objects.filter(project=project).visible_to(superuser)

        assert list(visible) == [inside]


@pytest.mark.django_db
class TestProjectQuerySetVisibleTo:
    def test_a_visitor_sees_a_public_project_and_not_a_private_one(self):
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        ProjectFactory(visibility=Visibility.PRIVATE)

        assert list(Project.all_objects.visible_to(None)) == [public]

    def test_a_level_on_a_private_project_makes_it_visible(self):
        held = ProjectFactory(visibility=Visibility.PRIVATE)
        ProjectFactory(visibility=Visibility.PRIVATE)
        person = PersonFactory(is_active=True)
        ContributionFactory(content_object=held, contributor=person, level=VIEW)

        assert list(Project.all_objects.visible_to(person)) == [held]

    def test_a_level_on_a_dataset_alone_does_not_show_its_private_project(self):
        project = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(project=project, visibility=Visibility.PRIVATE)
        person = PersonFactory(is_active=True)
        ContributionFactory(content_object=dataset, contributor=person, level=VIEW)

        assert not Project.all_objects.visible_to(person).exists()

    def test_a_portal_wide_right_shows_every_project(self):
        private = ProjectFactory(visibility=Visibility.PRIVATE)

        assert private in Project.all_objects.visible_to(UserFactory(is_superuser=True))


@pytest.mark.django_db
class TestDefaultManagersHidePrivateRows:
    """``objects`` holds what everyone may see; ``all_objects`` holds every row."""

    def test_projects(self):
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        private = ProjectFactory(visibility=Visibility.PRIVATE)

        assert list(Project.objects.all()) == [public]
        assert set(Project.all_objects.all()) == {public, private}

    def test_datasets_whatever_their_projects_visibility(self):
        public = DatasetFactory(
            visibility=Visibility.PUBLIC,
            project=ProjectFactory(visibility=Visibility.PRIVATE),
        )
        DatasetFactory(visibility=Visibility.PRIVATE)

        assert list(Dataset.objects.all()) == [public]
        assert Dataset.all_objects.count() == 2

    @pytest.mark.parametrize("make", [_sample, _measurement])
    def test_samples_and_measurements_of_public_published_datasets_only(self, make):
        released = make(DatasetFactory(visibility=Visibility.PUBLIC, published=True))
        unpublished = make(
            DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        )
        private = make(DatasetFactory(visibility=Visibility.PRIVATE, published=False))
        model = type(released).type_of

        assert list(model.objects.all()) == [released]
        assert set(model.all_objects.all()) == {released, unpublished, private}

    def test_a_datasets_samples_follow_the_default_manager(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        _sample(dataset)

        assert not dataset.samples.exists()
        assert Sample.all_objects.filter(dataset=dataset).count() == 1


@pytest.mark.django_db
class TestIsVisibleTo:
    """Each record answers the same question its kind's ``visible_to`` does."""

    def test_a_public_dataset_in_a_private_project_is_visible_to_a_visitor(self):
        dataset = DatasetFactory(
            visibility=Visibility.PUBLIC,
            project=ProjectFactory(visibility=Visibility.PRIVATE),
        )

        assert dataset.is_visible_to(AnonymousUser())
        assert not dataset.project.is_visible_to(AnonymousUser())

    @pytest.mark.parametrize("make", [_sample, _measurement])
    def test_a_record_is_visible_once_its_dataset_is_public_and_published(self, make):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        record = make(dataset)
        assert not record.is_visible_to(AnonymousUser())

        Dataset.all_objects.filter(pk=dataset.pk).update(published=True)
        record = type(record).type_of.all_objects.get(pk=record.pk)

        assert record.is_visible_to(AnonymousUser())

    def test_a_level_on_the_record_makes_it_visible(self):
        sample = _sample(DatasetFactory(visibility=Visibility.PRIVATE))
        person = PersonFactory(is_active=True)
        ContributionFactory(content_object=sample, contributor=person, level=VIEW)

        assert sample.is_visible_to(person)
        assert not sample.dataset.is_visible_to(person)
