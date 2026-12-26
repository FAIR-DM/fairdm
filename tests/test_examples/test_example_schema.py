"""The reference schema package installs, is found at start-up and keeps working."""

import factory
import pytest
from django.conf import settings
from django.test import Client
from fairdm_example_schema.models import DensityMeasurement, SnowSample
from fairdm_example_schema.plugins import SnowProfile

from fairdm.conf import addons
from fairdm.conf.checks import check_addons_stay_within_contract
from fairdm.factories import (
    DatasetFactory,
    MeasurementFactory,
    ProjectFactory,
    SampleFactory,
)
from fairdm.plugins import reverse
from fairdm.registry import registry
from fairdm.utils.choices import Visibility


class SnowSampleFactory(SampleFactory):
    class Meta:
        model = SnowSample

    pit = "Pit A"
    layer_depth = 25


class DensityMeasurementFactory(MeasurementFactory):
    class Meta:
        model = DensityMeasurement

    sample = factory.SubFactory(
        SnowSampleFactory, dataset=factory.SelfAttribute("..dataset")
    )
    method = "density cutter"


def test_the_package_is_applied_without_being_named_in_addons():
    assert "fairdm_example_schema" in settings.INSTALLED_APPS
    assert "fairdm_example_schema" in addons.loaded_addons


def test_its_sample_and_measurement_types_are_registered():
    assert registry.get_for_model(SnowSample) is not None
    assert registry.get_for_model(DensityMeasurement) is not None


def test_it_stays_within_what_an_addon_may_rely_on():
    assert check_addons_stay_within_contract(None) == []


@pytest.fixture
def sample():
    dataset = DatasetFactory(
        project=ProjectFactory(visibility=Visibility.PUBLIC),
        visibility=Visibility.PUBLIC,
        published=True,
    )
    return SnowSampleFactory(dataset=dataset)


@pytest.mark.django_db
def test_the_page_shows_the_samples_pit_and_its_densities(sample):
    DensityMeasurementFactory(sample=sample, dataset=sample.dataset)

    response = Client().get(reverse(sample, "snow-profile"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Pit A" in content
    assert "density cutter" in content


@pytest.mark.django_db
def test_the_page_is_not_offered_for_a_sample_of_another_type():
    from demo.factories import RockSampleFactory

    dataset = DatasetFactory(
        project=ProjectFactory(visibility=Visibility.PUBLIC),
        visibility=Visibility.PUBLIC,
        published=True,
    )
    other = RockSampleFactory(dataset=dataset)

    assert SnowProfile.check(None, other) is False
