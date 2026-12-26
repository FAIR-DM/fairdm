from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import Authority, ModelMetadata, register

from .models import DensityMeasurement, SnowSample


@register
class SnowSampleConfig(BaseSampleConfiguration):
    model = SnowSample
    fields = [*BaseSampleConfiguration.fields, "pit", "layer_depth"]
    search_fields = ["pit"]
    table_fields = ["name", "pit", "layer_depth", "dataset"]
    metadata = ModelMetadata(
        description="A sample of snow from one layer of a snow pit.",
        authority=Authority(name="Snow Pit Working Group"),
        keywords=["snow", "snow pit", "cryosphere"],
    )
    serializer_fields = ["pit", "layer_depth"]


@register
class DensityMeasurementConfig(BaseMeasurementConfiguration):
    model = DensityMeasurement
    fields = [*BaseMeasurementConfiguration.fields, "method", "value", "uncertainty"]
