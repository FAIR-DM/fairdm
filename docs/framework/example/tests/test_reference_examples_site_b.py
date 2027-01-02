"""The example functions behind the Dataset, Project, Location and Permalinks
reference pages run, and give the values the pages quote."""

from pathlib import Path

import pytest
from django.contrib.gis.geos import Point
from django.template import Context, Template
from reference import dataset as dataset_examples
from reference import location as location_examples
from reference import permalinks as permalink_examples
from reference import project as project_examples
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory

from fairdm.contrib.import_export.reader import FileReader
from fairdm.core.dataset.models import Dataset
from fairdm.factories import (
    DatasetFactory,
    LiteratureItemFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility

REFERENCE = Path(dataset_examples.__file__).parent


@pytest.fixture
def project():
    return ProjectFactory(visibility=Visibility.PUBLIC)


@pytest.fixture
def dataset(project):
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def located(dataset):
    """Two sediment samples, one at Karlsruhe and one near Lake Brienz."""
    SedimentSampleFactory(
        dataset=dataset,
        core_number="C-14",
        location=Point(8.4115, 49.0094, srid=4326),
    )
    SedimentSampleFactory(
        dataset=dataset,
        core_number="C-15",
        location=Point(8.5417, 47.3769, srid=4326),
    )
    return dataset


@pytest.mark.django_db
class TestDatasetExamples:
    def test_create_dataset_gives_a_public_unpublished_dataset(self):
        dataset, prefixed, published = dataset_examples.create_dataset()

        assert dataset.name == "Grain size of Lake Brienz"
        assert (prefixed, published) == (True, False)

    def test_flags_of_a_public_unpublished_dataset(self):
        dataset = dataset_examples.create_dataset()[0]

        assert dataset_examples.flags(dataset) == (True, False)

    def test_has_data_follows_the_samples_beneath_the_dataset(self, dataset):
        assert dataset_examples.has_data(dataset) is False

        SedimentSampleFactory(dataset=dataset)
        fresh = Dataset.all_objects.get(pk=dataset.pk)

        assert dataset_examples.has_data(fresh) is True

    def test_spatial_coverage_is_the_box_around_the_samples(self, located):
        assert dataset_examples.spatial_coverage(located) == (
            8.4115,
            47.3769,
            8.5417,
            49.0094,
        )

    def test_managers_hide_a_private_dataset_from_objects_only(self):
        private = DatasetFactory(visibility=Visibility.PRIVATE)

        assert dataset_examples.managers(private) == (False, True)

    def test_visible_to_a_visitor_counts_the_public_dataset(self, dataset):
        DatasetFactory(visibility=Visibility.PRIVATE)

        assert dataset_examples.visible_datasets() == 1

    def test_a_literature_relation_displays_its_type(self, dataset):
        item = LiteratureItemFactory()

        label = dataset_examples.literature_relation(dataset, item)

        assert label == "Is Documented By"

    def test_delete_is_refused_for_a_published_dataset(self):
        dataset = DatasetFactory(published=True)

        assert dataset_examples.delete(dataset) == (
            "A published dataset cannot be deleted: other people may cite it."
        )
        assert Dataset.all_objects.filter(pk=dataset.pk).exists()

    def test_a_published_dataset_cannot_be_made_private(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC)

        assert dataset_examples.publish(dataset) == (True, True)

    def test_an_unpublished_dataset_is_deleted(self):
        dataset = DatasetFactory(published=False)

        assert dataset_examples.delete(dataset) is None
        assert not Dataset.all_objects.filter(pk=dataset.pk).exists()


@pytest.mark.django_db
class TestProjectExamples:
    def test_create_project_is_private_and_prefixed(self):
        project, private, prefix = project_examples.create_project()

        assert project.name == "Alpine lake sediments"
        assert (private, prefix) == (True, "p")

    def test_check_funding_returns_the_error_code(self):
        valid = [{"funderName": "Swiss National Science Foundation"}]
        unknown = [{"funderName": "SNSF", "grant": "1"}]

        assert project_examples.check_funding(valid) is None
        assert project_examples.check_funding(unknown) == "funding_unknown_key"

    def test_status_and_visibility_of_a_new_project(self):
        project = project_examples.create_project()[0]

        assert project_examples.status_and_visibility(project) == (
            False,
            False,
            "neutral",
        )

    def test_spatial_coverage_covers_the_public_datasets(self, project, located):
        assert project_examples.spatial_coverage(project) == (
            8.4115,
            47.3769,
            8.5417,
            49.0094,
        )

    def test_dataset_count_ignores_private_datasets(self, project):
        DatasetFactory(project=project, visibility=Visibility.PUBLIC)
        DatasetFactory(project=project, visibility=Visibility.PRIVATE)

        assert project_examples.dataset_count(project) == 1

    def test_date_types_are_start_then_end(self):
        assert project_examples.date_types() == ["start", "end"]

    def test_delete_is_refused_while_a_published_dataset_remains(self, project):
        DatasetFactory(project=project, published=True)

        assert project_examples.delete(project) == (
            "A published dataset cannot be deleted: other people may cite it."
        )

    def test_delete_goes_through_for_a_public_unpublished_dataset(self, project):
        DatasetFactory(project=project, visibility=Visibility.PUBLIC)

        assert project_examples.delete(project) is None


@pytest.mark.django_db
class TestLocationExamples:
    def test_create_core_stores_the_place(self, dataset):
        core = location_examples.create_core(dataset)

        assert (core.location.x, core.location.y) == (8.4115, 49.0094)
        assert (core.location_elevation, core.location_uncertainty) == (112.5, 25)

    def test_station_options_name_the_index_and_two_constraints(self):
        indexes, constraints = location_examples.station_options()

        assert [index.name for index in indexes] == ["station_location_geog_idx"]
        assert [constraint.name for constraint in constraints] == [
            "%(app_label)s_%(class)s_uncertainty_not_negative",
            "%(app_label)s_%(class)s_extras_need_location",
        ]

    def test_find_cores_within_five_kilometres_and_the_nearest(self, dataset):
        location_examples.create_core(dataset)
        SedimentSampleFactory(dataset=dataset, core_number="C-16")

        assert location_examples.find_cores() == (["C-14"], 635)

    def test_effective_location_comes_from_the_sample(self, dataset):
        sample = location_examples.create_core(dataset)
        measurement = GrainSizeMeasurementFactory(dataset=dataset, sample=sample)

        assert location_examples.effective_location(measurement) == ("sample", 49.0094)

    def test_coverage_is_the_box_around_the_samples(self, located):
        assert location_examples.coverage(located) == (
            8.4115,
            47.3769,
            8.5417,
            49.0094,
        )

    def test_spatial_helpers_split_a_box_across_the_meridian(self):
        assert location_examples.spatial_helpers() == ("MultiPolygon", 4326, 500.0)

    def test_location_columns_are_the_four_the_file_carries(self):
        columns, fields = location_examples.location_columns()

        assert columns == (
            "latitude",
            "longitude",
            "location_elevation",
            "location_uncertainty",
        )
        assert fields == list(columns)

    def test_the_example_file_carries_the_four_columns(self):
        raw = (REFERENCE / "data/cores.csv").read_bytes()

        headings, rows, _ = FileReader.parse(raw, "csv")

        assert headings == [
            "name",
            "core_number",
            *location_examples.location_columns()[0],
        ]
        assert rows[0][2:] == ["49.0094", "8.4115", "112.5", "25"]
        assert rows[1][2:] == [None, None, None, None]

    def test_clean_location_reads_all_four_inputs(self):
        assert location_examples.clean_location() == (4326, 112.0, 5.0)


@pytest.mark.django_db
class TestPermalinkExamples:
    @pytest.fixture
    def sample(self, dataset):
        return SedimentSampleFactory(dataset=dataset, core_number="C-14")

    def test_a_portal_id_matches_the_pattern(self, sample):
        assert permalink_examples.matches_pattern(sample) is True

    def test_a_datasets_portal_ids_start_with_d(self):
        assert permalink_examples.prefix_of_a_dataset() == "d"

    def test_following_a_permalink_redirects_to_the_overview(self, client, sample):
        status, location = permalink_examples.follow_permalink(client, sample)

        assert status == 302
        assert location == f"/samples/{sample.uuid}/"

    def test_build_links_gives_a_path_and_an_absolute_link(self, rf, sample):
        request = rf.get("/", HTTP_HOST="portal.example.org")

        path, link = permalink_examples.build_links(sample, request)

        assert path == f"/{sample.uuid}/"
        assert link == f"http://portal.example.org/{sample.uuid}/"

    def test_the_template_example_renders_the_permalink(self, rf, sample):
        text = (REFERENCE / "templates/reference/permalinks.html").read_text()
        tag_lines = [
            line
            for line in text.splitlines()
            if line.startswith(("{% load", "{% perm"))
        ]
        request = rf.get("/", HTTP_HOST="portal.example.org")

        rendered = Template("\n".join([*tag_lines, "{{ permalink }}"])).render(
            Context({"record": sample, "request": request})
        )

        assert rendered.strip() == f"http://portal.example.org/{sample.uuid}/"
        assert 'permalink="{{ permalink }}"' in text
