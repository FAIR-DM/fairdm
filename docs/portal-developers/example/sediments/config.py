from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import Authority, ModelMetadata, register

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
    search_fields = ["core_number"]
    table_fields = ["name", "core_number", "depth", "texture", "dataset"]
    metadata = ModelMetadata(
        description="A slice of a sediment core, cut at a recorded depth.",
        authority=Authority(name="Sediment Core Working Group"),
        keywords=["sediment", "core", "stratigraphy"],
    )


@register
class GrainSizeMeasurementConfig(BaseMeasurementConfiguration):
    model = GrainSizeMeasurement
    fields = [
        *BaseMeasurementConfiguration.fields,
        "method",
        "value",
        "uncertainty",
    ]
