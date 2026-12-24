from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import Authority, ModelMetadata, register

from .admin import GrainSizeMeasurementAdmin
from .filters import GrainSizeMeasurementFilter
from .forms import GrainSizeMeasurementForm, SedimentSampleForm
from .models import GrainSizeMeasurement, SedimentSample
from .serializers import GrainSizeMeasurementSerializer
from .tables import GrainSizeMeasurementTable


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
    form_class = SedimentSampleForm
    serializer_fields = ["core_number", "depth", "collected_on", "texture"]


@register
class GrainSizeMeasurementConfig(BaseMeasurementConfiguration):
    model = GrainSizeMeasurement
    fields = [
        *BaseMeasurementConfiguration.fields,
        "method",
        "value",
        "uncertainty",
    ]
    form_fields = None
    form_class = GrainSizeMeasurementForm
    table_fields = None
    table_class = GrainSizeMeasurementTable
    filterset_fields = None
    filterset_class = GrainSizeMeasurementFilter
    admin_class = GrainSizeMeasurementAdmin
    serializer_class = GrainSizeMeasurementSerializer
