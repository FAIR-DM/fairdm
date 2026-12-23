"""Registers the portal's sample and measurement types, so FairDM builds their pages."""

from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import register

from .models import DensityMeasurement, RockSample


@register
class RockSampleConfig(BaseSampleConfiguration):
    model = RockSample
    fields = [
        *BaseSampleConfiguration.fields,
        "rock_type",
        "collection_date",
        "weight_grams",
    ]


@register
class DensityMeasurementConfig(BaseMeasurementConfiguration):
    model = DensityMeasurement
    fields = [
        *BaseMeasurementConfiguration.fields,
        "value",
        "uncertainty",
        "method",
    ]
