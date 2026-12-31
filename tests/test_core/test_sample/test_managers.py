"""Tests for the sample queryset rules that tests/test_core/test_managers.py misses."""

import pytest
from django.core.exceptions import ValidationError

from demo.factories import RockSampleFactory
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory
from fairdm.utils.choices import Visibility


@pytest.mark.django_db
class TestVisibleTo:
    def test_no_user_at_all_is_treated_as_a_visitor(self):
        released = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        )
        RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        )

        assert set(Sample.all_objects.visible_to(None)) == {released}


@pytest.mark.django_db
class TestGetTypeCounts:
    def test_counts_each_type_in_one_query_the_most_numerous_first(
        self, django_assert_num_queries
    ):
        from demo.factories import CustomSampleFactory

        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        RockSampleFactory.create_batch(2, dataset=dataset)
        CustomSampleFactory(dataset=dataset)

        with django_assert_num_queries(1):
            counts = Sample.all_objects.get_content_type_counts()

        assert {
            content_type.model_class().__name__: count
            for content_type, count in counts.items()
        } == {"RockSample": 2, "CustomSample": 1}
        assert list(counts.values()) == [2, 1]

    def test_the_model_keyed_counts_name_the_model_classes(self):
        from demo.factories import CustomSampleFactory
        from demo.models import CustomSample, RockSample

        dataset = DatasetFactory()
        RockSampleFactory.create_batch(2, dataset=dataset)
        CustomSampleFactory(dataset=dataset)

        assert Sample.all_objects.get_type_counts() == {RockSample: 2, CustomSample: 1}

    def test_an_empty_queryset_has_no_counts(self):
        assert Sample.all_objects.none().get_content_type_counts() == {}


@pytest.mark.django_db
class TestBulkCreateRefusesABareBaseRow:
    def test_a_bare_sample_is_refused_and_nothing_is_created(self):
        dataset = DatasetFactory()

        with pytest.raises(ValidationError):
            Sample.all_objects.bulk_create(
                [RockSampleFactory.build(dataset=dataset), Sample(dataset=dataset)]
            )

        assert Sample.all_objects.count() == 0

    def test_registered_types_are_created(self):
        dataset = DatasetFactory()

        Sample.all_objects.bulk_create(
            [RockSampleFactory.build(dataset=dataset, name="One")]
        )

        assert list(Sample.all_objects.values_list("name", flat=True)) == ["One"]
