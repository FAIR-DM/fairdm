"""The measurement types guide's claims hold for the example's grain size measurement.

Checks ``docs/portal-developers/guides/measurement-types.md`` against
``sediments/models.py`` and ``sediments/config.py``.
"""

from decimal import Decimal
from pathlib import Path

import pytest
from sediments.factories import GrainSizeMeasurementFactory
from sediments.models import GrainSizeMeasurement

from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.measurement.models import Measurement
from fairdm.registry import registry
from fairdm.templatetags.fairdm import ureg

PAGE = (
    Path(__file__).resolve().parents[2] / "guides" / "measurement-types.md"
).read_text(encoding="utf-8")


def grain_size(**values):
    """An unsaved grain size measurement holding the given values."""
    return GrainSizeMeasurement(name="Run 1", **values)


def micrometres(number):
    """A decimal number of micrometres."""
    return ureg.Quantity(Decimal(number), "micrometer")


class TestWhatEveryMeasurementHas:
    """A grain size measurement inherits the fields every measurement shares."""

    @pytest.mark.parametrize(
        "name", ["sample", "dataset", "name", "image", "local_id", "location"]
    )
    def test_the_field_is_inherited(self, name):
        assert GrainSizeMeasurement._meta.get_field(name).model is Measurement

    def test_the_value_and_uncertainty_are_quantities_in_the_same_units(self):
        value = GrainSizeMeasurement._meta.get_field("value")
        uncertainty = GrainSizeMeasurement._meta.get_field("uncertainty")

        assert str(value.units) == str(uncertainty.units) == "micrometer"


class TestHowAResultIsShown:
    """A grain size measurement writes its result the way the page shows."""

    def test_a_value_and_an_uncertainty(self):
        measurement = grain_size(
            value=micrometres("48.25"), uncertainty=micrometres("0.5")
        )

        assert str(measurement) == "48.25 ± 0.50 μm"
        assert "\n48.25 ± 0.50 μm\n" in PAGE

    @pytest.mark.parametrize("uncertainty", [None, "-0.5"])
    def test_only_a_value_or_an_uncertainty_that_cant_apply(self, uncertainty):
        measurement = grain_size(
            value=micrometres("48.25"),
            uncertainty=uncertainty and micrometres(uncertainty),
        )

        assert str(measurement).startswith("48.25")
        assert "±" not in str(measurement)

    def test_an_empty_value_shows_the_name(self):
        assert str(grain_size()) == "Run 1"


class TestRegisteringTheType:
    """The registration keeps the shared fields and is read at start-up."""

    def test_the_measurement_type_is_registered(self):
        assert registry.is_registered("sediments.grainsizemeasurement")
        assert "`registry.is_registered('sediments.grainsizemeasurement')`" in PAGE

    def test_the_base_fields_keep_the_name_sample_and_dataset(self):
        assert {"name", "sample", "dataset"} <= set(BaseMeasurementConfiguration.fields)

    @pytest.mark.django_db
    def test_measurements_are_read_at_either_level(self):
        measurement = GrainSizeMeasurementFactory()

        assert type(Measurement.all_objects.get()) is GrainSizeMeasurement
        assert list(GrainSizeMeasurement.all_objects.all()) == [measurement]
