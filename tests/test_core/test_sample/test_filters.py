"""Tests for Sample filtering and search functionality."""

import time
from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.test import RequestFactory
from django.urls import reverse

from demo.factories import RockSampleFactory
from demo.filters import RockSampleFilter
from demo.models import RockSample, WaterSample, XRFMeasurement
from demo.seed.record_search import RecordSearchSeed
from fairdm.core.models import Dataset, Sample
from fairdm.core.sample.filters import SampleFilter, SampleFilterMixin
from fairdm.core.vocabularies import DATE_TYPES, SAMPLE_STATUS
from fairdm.factories import ProjectFactory, SampleDateFactory, SampleDescriptionFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

User = get_user_model()

pytestmark = pytest.mark.django_db

#: The longest the first page of a search may take, in seconds, as the user guide
#: (``docs/users/guides/finding-records.md``) states it. Change both together.
FIRST_PAGE_SECONDS = 2.0

#: How many samples the portal holds when the time is measured, as the user guide
#: states it.
SAMPLE_COUNT = 25_000

#: How many times each search is asked. The fastest answer counts, so a moment when
#: the machine is busy with other tests does not fail a search that is fast.
ATTEMPTS = 3

#: Searches of the kinds a person types: a name cut short, a name with a letter
#: wrong, a local ID, and a word that no name holds.
TIMED_TERMS = ["Core sample 0501", "Core sampel 050123", "LC-050123", "granite"]


def request_for(user):
    """A minimal request carrying a user."""
    request = RequestFactory().get("/")
    request.user = user
    return request


class TestSampleFilterDatasetFiltering:
    def test_filter_by_dataset(self, user):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        dataset1 = Dataset.objects.create(
            name="Dataset 1", project=project, visibility=Visibility.PUBLIC
        )
        dataset2 = Dataset.objects.create(
            name="Dataset 2", project=project, visibility=Visibility.PUBLIC
        )

        sample1 = RockSample.all_objects.create(
            name="Rock in Dataset 1",
            dataset=dataset1,
            rock_type="igneous",
            collection_date="2024-01-01",
        )
        sample2 = RockSample.all_objects.create(
            name="Rock in Dataset 2",
            dataset=dataset2,
            rock_type="sedimentary",
            collection_date="2024-01-01",
        )

        filterset = SampleFilter(
            data={"dataset": [dataset1.id]},
            queryset=RockSample.all_objects.all(),
            request=request_for(user),
        )
        assert filterset.is_valid()
        assert sample1 in filterset.qs
        assert sample2 not in filterset.qs


class TestSampleFilterStatusFiltering:
    def test_filter_by_status(self, dataset):
        available = RockSample.all_objects.create(
            name="Available Rock",
            dataset=dataset,
            status_id=f"{SAMPLE_STATUS}/available",
            rock_type="igneous",
            collection_date="2024-01-01",
        )
        stored = RockSample.all_objects.create(
            name="Stored Rock",
            dataset=dataset,
            status_id=f"{SAMPLE_STATUS}/stored",
            rock_type="igneous",
            collection_date="2024-01-01",
        )

        filterset = SampleFilter(
            data={"status": "available"},
            queryset=RockSample.all_objects.all(),
        )

        assert filterset.is_valid()
        assert available in filterset.qs
        assert stored not in filterset.qs


class TestSampleFilterPolymorphicTypeFiltering:
    def test_each_type_is_labelled_with_its_verbose_name(self):
        field = SampleFilter().form.fields["polymorphic_ctype"]

        labels = [label for value, label in field.choices if value]

        assert str(RockSample._meta.verbose_name) in labels
        assert all(" | " not in label for label in labels)

    def test_choices_are_exactly_the_registered_sample_types(self):
        offered = set(SampleFilter().filters["polymorphic_ctype"].queryset)

        assert offered == {
            ContentType.objects.get_for_model(model) for model in registry.samples
        }
        assert ContentType.objects.get_for_model(RockSample) in offered
        assert ContentType.objects.get_for_model(Sample) not in offered
        assert ContentType.objects.get_for_model(XRFMeasurement) not in offered

    def test_filter_by_polymorphic_type(self, user, project, dataset):
        from django.contrib.contenttypes.models import ContentType

        rock_sample = RockSample.all_objects.create(
            name="Rock Sample",
            dataset=dataset,
            rock_type="igneous",
            collection_date="2024-01-01",
        )
        water_sample = WaterSample.all_objects.create(
            name="Water Sample",
            dataset=dataset,
            water_source="river",
            temperature_celsius=15.5,
            ph_level=7.2,
        )

        rock_ct = ContentType.objects.get_for_model(RockSample)
        water_ct = ContentType.objects.get_for_model(WaterSample)

        from fairdm.core.sample.models import Sample

        filterset = SampleFilter(
            data={"polymorphic_ctype": rock_ct.id}, queryset=Sample.all_objects.all()
        )
        assert filterset.is_valid()
        assert rock_sample in filterset.qs
        assert water_sample not in filterset.qs

        filterset = SampleFilter(
            data={"polymorphic_ctype": water_ct.id}, queryset=Sample.all_objects.all()
        )
        assert filterset.is_valid()
        assert water_sample in filterset.qs
        assert rock_sample not in filterset.qs


class TestSampleFilterSearchFunctionality:
    def test_search_by_name_local_id_uuid(self, user, project, dataset):
        sample1 = RockSample.all_objects.create(
            name="Granite Sample XYZ",
            local_id="ROCK-001",
            dataset=dataset,
            rock_type="igneous",
            collection_date="2024-01-01",
        )
        sample2 = RockSample.all_objects.create(
            name="Basalt Sample",
            local_id="ROCK-002",
            dataset=dataset,
            rock_type="igneous",
            collection_date="2024-01-01",
        )

        filterset = SampleFilter(
            data={"q": "Granite"}, queryset=RockSample.all_objects.all()
        )
        assert filterset.is_valid()
        assert sample1 in filterset.qs
        assert sample2 not in filterset.qs

        filterset = SampleFilter(
            data={"q": "ROCK-002"}, queryset=RockSample.all_objects.all()
        )
        assert filterset.is_valid()
        assert sample2 in filterset.qs
        assert sample1 not in filterset.qs

        uuid_fragment = str(sample1.uuid)[:8]
        filterset = SampleFilter(
            data={"q": uuid_fragment}, queryset=RockSample.all_objects.all()
        )
        assert filterset.is_valid()
        assert sample1 in filterset.qs


class TestSampleFilterDescriptionFiltering:
    def test_filter_by_description_content(self, dataset):
        silica = RockSampleFactory(dataset=dataset)
        iron = RockSampleFactory(dataset=dataset)
        SampleDescriptionFactory(related=silica, value="Contains high silica content")
        SampleDescriptionFactory(related=iron, value="Rich in iron oxide minerals")

        filterset = SampleFilter(
            data={"description": "silica"}, queryset=Sample.all_objects.all()
        )

        assert filterset.is_valid()
        assert set(filterset.qs) == {silica}


class TestSampleFilterDateRangeFiltering:
    def test_filter_by_date_range(self, dataset):
        inside = RockSampleFactory(dataset=dataset)
        before = RockSampleFactory(dataset=dataset)
        after = RockSampleFactory(dataset=dataset)
        SampleDateFactory(
            related=inside, type=f"{DATE_TYPES}/collected", value="2024-01-15"
        )
        SampleDateFactory(
            related=before, type=f"{DATE_TYPES}/collected", value="2023-12-31"
        )
        SampleDateFactory(
            related=after, type=f"{DATE_TYPES}/collected", value="2024-02-20"
        )

        filterset = SampleFilter(
            data={"date_after": "2024-01-10", "date_before": "2024-02-01"},
            queryset=Sample.all_objects.all(),
        )

        assert filterset.is_valid()
        assert set(filterset.qs) == {inside}


class TestSampleFilterMixin:
    def test_a_type_s_filter_set_inherits_the_common_filters_and_has_no_image_filter(
        self,
    ):
        assert {
            "q",
            "status",
            "dataset",
            "description",
            "date_after",
            "date_before",
        } <= set(RockSampleFilter.base_filters)
        assert "image" not in RockSampleFilter.base_filters

    def test_the_toolbar_names_only_filters_the_mixin_declares(self):
        assert set(SampleFilterMixin.toolbar_filters) <= set(
            SampleFilterMixin.declared_filters
        )


@pytest.mark.slow
class TestSampleSearchFirstPageTime:
    """The first page of a search comes back within the time the user guide states.

    The check reads the clock, not a query plan, so it holds however a test run is
    split across workers.
    """

    @staticmethod
    def fastest_first_page(client, term):
        """Return the shortest time, in seconds, the first page of a search took."""
        url = reverse("rocksample-list")
        times = []
        for _ in range(ATTEMPTS):
            started = time.perf_counter()
            response = client.get(url, {"q": term})
            times.append(time.perf_counter() - started)
            assert response.status_code == 200
        return min(times)

    def test_it_comes_back_within_the_stated_time(self, client):
        RecordSearchSeed(stdout=StringIO()).large_dataset(count=SAMPLE_COUNT)
        with connection.cursor() as cursor:
            # What autovacuum does on a portal that has held the records a while.
            cursor.execute("ANALYZE")

        answers = {
            term: self.fastest_first_page(client, term) for term in TIMED_TERMS
        }

        too_slow = {
            term: f"{seconds:.2f} s"
            for term, seconds in answers.items()
            if seconds > FIRST_PAGE_SECONDS
        }
        assert not too_slow, (
            f"Over the stated {FIRST_PAGE_SECONDS:g} s on {SAMPLE_COUNT:,} samples: "
            f"{too_slow}"
        )
