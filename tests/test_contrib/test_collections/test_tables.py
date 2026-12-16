"""Tests for the collections tables."""

import django_tables2 as tables
import pytest
from django.contrib.gis.geos import Point
from django.urls import reverse
from django.utils import timezone

from demo.factories import ExampleMeasurementFactory, RockSampleFactory
from demo.models import ExampleMeasurement, RockSample
from fairdm.contrib.collections.tables import BaseTable
from fairdm.contrib.collections.views import DataTableView
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.registry import registry
from fairdm.utils.choices import Visibility


@pytest.mark.django_db
class TestSampleListingLeadsWithIconColumns:
    def test_the_first_visible_column_is_the_dataset(self, client, published_dataset):
        RockSampleFactory(dataset=published_dataset)
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        names = [c.name for c in response.context["table"].columns]
        assert names[0] == "dataset"


@pytest.mark.django_db
class TestColumnHeaderTitleFromHelpText:
    def test_a_column_mapped_to_a_field_with_help_text_gets_a_matching_title(
        self, client, published_dataset
    ):
        RockSampleFactory(dataset=published_dataset)
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        bound_column = response.context["table"].columns["dataset"]
        field = Sample._meta.get_field("dataset")
        assert field.help_text
        assert bound_column.attrs["th"]["title"] == str(field.help_text)

    def test_a_column_mapped_to_a_field_with_no_help_text_gets_no_title(
        self, client, published_dataset
    ):
        RockSampleFactory(dataset=published_dataset)
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        table = response.context["table"]
        bound_column = table.columns.columns["id"]
        field = Sample._meta.get_field("id")
        assert not field.help_text
        assert "title" not in bound_column.attrs["th"]


@pytest.mark.django_db
class TestColumnClassesFromAnAccessor:
    @pytest.mark.parametrize("accessor", ["dataset", "dataset__name"])
    @pytest.mark.filterwarnings("ignore:Use '__' to separate path components")
    def test_a_column_takes_its_type_class_from_the_first_part_of_its_accessor(
        self, accessor
    ):
        class Listing(BaseTable):
            related = tables.Column(accessor=accessor)

            class Meta:
                model = Sample
                fields = ("related",)

        column = Listing(Sample.objects.none()).columns["related"]

        assert "rel" in column.attrs["th"]["class"].split()

    def test_a_dotted_accessor_is_read_the_same_way(self):
        class Listing(BaseTable):
            related = tables.Column(accessor="dataset.name")

            class Meta:
                model = Sample
                fields = ("related",)

        with pytest.warns(DeprecationWarning, match="separate path components"):
            column = Listing(Sample.objects.none()).columns["related"]

        assert "rel" in column.attrs["th"]["class"].split()


@pytest.mark.django_db
class TestSampleColumn:
    def test_a_measurement_whose_samples_dataset_is_unpublished_shows_no_name_and_no_link(
        self, client, published_dataset, unpublished_dataset
    ):
        sample = RockSampleFactory(name="Hidden Sample", dataset=unpublished_dataset)
        measurement = ExampleMeasurementFactory(
            sample=sample, dataset=published_dataset
        )

        slug = registry.get_for_model(ExampleMeasurement).get_slug()
        response = client.get(reverse(f"{slug}-list"))
        content = response.content.decode()

        assert measurement.name in content

        # Scoped to the row's own "sample" cell; the page's filter widgets are covered by
        # `TestFilterChoicesOnTheRenderedPage` in test_views.py.
        table = response.context["table"]
        row = next(r for r in table.rows if r.record == measurement)
        sample_cell = row.get_cell("sample")
        assert "Hidden Sample" not in sample_cell
        assert sample.get_absolute_url() not in sample_cell

    def test_a_measurement_whose_sample_is_in_a_private_project_shows_no_name_and_no_link(
        self, client, published_dataset
    ):
        hidden_dataset = DatasetFactory(
            project=ProjectFactory(visibility=Visibility.PRIVATE),
            visibility=Visibility.PUBLIC,
            published=True,
        )
        sample = RockSampleFactory(name="Hidden Sample", dataset=hidden_dataset)
        measurement = ExampleMeasurementFactory(
            sample=sample, dataset=published_dataset
        )

        slug = registry.get_for_model(ExampleMeasurement).get_slug()
        table = client.get(reverse(f"{slug}-list")).context["table"]
        row = next(r for r in table.rows if r.record == measurement)
        sample_cell = row.get_cell("sample")

        assert "Hidden Sample" not in sample_cell
        assert sample.get_absolute_url() not in sample_cell


@pytest.mark.django_db
class TestDatasetColumn:
    def test_a_published_but_private_datasets_records_show_no_link_to_the_dataset(
        self, client
    ):
        dataset = DatasetFactory(published=True, visibility=Visibility.PRIVATE)
        sample = RockSampleFactory(name="Visible Sample", dataset=dataset)

        slug = registry.get_for_model(RockSample).get_slug()
        response = client.get(reverse(f"{slug}-list"))
        content = response.content.decode()

        assert "Visible Sample" in content
        assert dataset.get_absolute_url() not in content


@pytest.mark.django_db
class TestOrdering:
    def test_unsorted_order_is_stable_and_repeatable_across_pages(
        self, client, published_dataset, monkeypatch
    ):
        # Force every row to the same `added` timestamp - `Sample.Meta.ordering`
        # is `["added"]` alone, so without a unique tie-break, ties like these
        # are exactly what lets a page repeat or skip a row.
        # A small page size, so a handful of rows fill three pages.
        monkeypatch.setattr(DataTableView, "paginate_by", 2)
        row_count = 5
        samples = RockSampleFactory.create_batch(row_count, dataset=published_dataset)
        same_instant = timezone.now()
        Sample.objects.filter(pk__in=[s.pk for s in samples]).update(added=same_instant)

        slug = registry.get_for_model(RockSample).get_slug()
        url = reverse(f"{slug}-list")

        def page_ids(response):
            return [row.record.pk for row in response.context["table"].paginated_rows]

        first_page = client.get(url)
        second_page = client.get(url, {"page": 2})
        third_page = client.get(url, {"page": 3})
        first_page_again = client.get(url)

        first_ids = page_ids(first_page)
        all_ids = first_ids + page_ids(second_page) + page_ids(third_page)

        assert first_ids == page_ids(first_page_again)
        assert len(all_ids) == len(set(all_ids)) == row_count

        # The behavioural check above can hold by coincidence of how Postgres
        # happens to break ties today - this pins the actual mechanism: the
        # table's effective order includes a unique column, so the guarantee
        # does not depend on physical row layout.
        order_by = first_page.context["table"].order_by
        assert order_by
        assert any(str(alias).lstrip("-") == "id" for alias in order_by)


@pytest.mark.django_db
# The suite ignores warnings it does not name, so a dotted accessor would go unseen.
@pytest.mark.filterwarnings("error:Use '__' to separate path components")
class TestLocationColumns:
    """FS-017 US-6 scenario 10 and US-7 scenario 5: latitude and longitude read the record's location."""

    @pytest.fixture
    def released(self):
        return DatasetFactory(published=True, visibility=Visibility.PUBLIC)

    @pytest.fixture
    def hidden(self):
        return DatasetFactory(published=False, visibility=Visibility.PRIVATE)

    @staticmethod
    def cells(response, record):
        table = response.context["table"]
        row = next(r for r in table.rows if r.record == record)
        return row.get_cell_value("latitude"), row.get_cell_value("longitude")

    def test_a_sample_row_reads_latitude_and_longitude_from_its_location(
        self, client, released
    ):
        sample = RockSampleFactory(
            dataset=released, location=Point(12.5, 41.9, srid=4326)
        )
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, sample) == ("41.90000", "12.50000")

    def test_coordinates_are_drawn_to_five_decimal_places(self, client, released):
        sample = RockSampleFactory(
            dataset=released, location=Point(12.3456789, 41.1234567, srid=4326)
        )
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, sample) == ("41.12346", "12.34568")

    def test_a_sample_with_no_location_still_lists(self, client, released):
        sample = RockSampleFactory(dataset=released)
        slug = registry.get_for_model(RockSample).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert response.status_code == 200
        assert self.cells(response, sample) == (None, None)

    def test_a_measurements_own_location_is_shown_before_its_samples(
        self, client, released
    ):
        sample = RockSampleFactory(
            dataset=released, location=Point(12.5, 41.9, srid=4326)
        )
        measurement = ExampleMeasurementFactory(
            sample=sample, dataset=released, location=Point(13.4, 52.5, srid=4326)
        )
        slug = registry.get_for_model(ExampleMeasurement).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, measurement) == ("52.50000", "13.40000")

    def test_a_measurement_with_none_shows_its_samples_location(self, client, released):
        sample = RockSampleFactory(
            dataset=released, location=Point(12.5, 41.9, srid=4326)
        )
        measurement = ExampleMeasurementFactory(sample=sample, dataset=released)
        slug = registry.get_for_model(ExampleMeasurement).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, measurement) == ("41.90000", "12.50000")

    def test_a_samples_location_is_not_shown_to_a_viewer_who_may_not_open_it(
        self, client, released, hidden
    ):
        sample = RockSampleFactory(
            dataset=hidden, location=Point(12.5, 41.9, srid=4326)
        )
        measurement = ExampleMeasurementFactory(sample=sample, dataset=released)
        slug = registry.get_for_model(ExampleMeasurement).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, measurement) == (None, None)

    def test_a_samples_location_is_shown_to_a_viewer_who_may_open_it(
        self, client, released, hidden
    ):
        sample = RockSampleFactory(
            dataset=hidden, location=Point(12.5, 41.9, srid=4326)
        )
        measurement = ExampleMeasurementFactory(sample=sample, dataset=released)
        member = PersonFactory(is_active=True)
        ContributionFactory(
            content_object=hidden, contributor=member, level=ContributionLevel.VIEW
        )
        client.force_login(member)
        slug = registry.get_for_model(ExampleMeasurement).get_slug()

        response = client.get(reverse(f"{slug}-list"))

        assert self.cells(response, measurement) == ("41.90000", "12.50000")

    @pytest.mark.parametrize("model", [RockSample, ExampleMeasurement])
    def test_sorting_by_another_column_still_answers(self, client, released, model):
        # Plain names, so the database's collation and Python's sort agree on the order.
        sample = RockSampleFactory(
            name="Beta", dataset=released, location=Point(12.5, 41.9, srid=4326)
        )
        if model is RockSample:
            RockSampleFactory(name="Alpha", dataset=released)
        else:
            ExampleMeasurementFactory(name="Alpha", sample=sample, dataset=released)
            ExampleMeasurementFactory(name="Beta", sample=sample, dataset=released)
        slug = registry.get_for_model(model).get_slug()

        response = client.get(reverse(f"{slug}-list"), {"sort": "name"})

        names = [row.record.name for row in response.context["table"].rows]
        assert response.status_code == 200
        assert names == sorted(names)

    @pytest.mark.parametrize(
        ("model", "column"),
        [(RockSample, "latitude"), (ExampleMeasurement, "longitude")],
    )
    def test_a_coordinate_column_is_not_orderable(
        self, client, released, model, column
    ):
        sample = RockSampleFactory(dataset=released)
        if model is ExampleMeasurement:
            ExampleMeasurementFactory(sample=sample, dataset=released)
        slug = registry.get_for_model(model).get_slug()

        response = client.get(reverse(f"{slug}-list"), {"sort": column})

        table = response.context["table"]
        assert response.status_code == 200
        assert table.columns[column].orderable is False
