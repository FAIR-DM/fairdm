from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import register

from .models import GrainSizeMeasurement, SedimentSample


@register
class SedimentSampleConfig(BaseSampleConfiguration):
    model = SedimentSample
    fields = [
        *BaseSampleConfiguration.fields,
        "core_number",
        "depth",
        "collected_on",
        "texture",
    ]


@register
class GrainSizeMeasurementConfig(BaseMeasurementConfiguration):
    model = GrainSizeMeasurement
    fields = [
        *BaseMeasurementConfiguration.fields,
        "method",
        "value",
        "uncertainty",
    ]
