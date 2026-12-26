"""The examples the model configuration reference page includes.

Each example starts after its `# Example:` comment and holds its own imports, so the
page can show it whole.
"""

# Each example's imports sit directly above it, so an example may import a name again.
# ruff: noqa: E402

# Example: an instance built by hand
from sediments.config import SedimentSampleConfig

config = SedimentSampleConfig(table_fields=["name", "depth"])
table = config.resolve_fields("table")  # ["name", "depth"]

# Example: the options
from sediments.models import SedimentSample

from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import Authority, ModelMetadata


class SedimentSampleConfig(BaseSampleConfiguration):
    model = SedimentSample
    metadata = ModelMetadata(
        description="A slice of a sediment core, cut at a recorded depth.",
        authority=Authority(name="Sediment Core Working Group"),
        keywords=["sediment", "core", "stratigraphy"],
    )
    fields = [
        *BaseSampleConfiguration.fields,
        "core_number",
        ("depth", "collected_on"),
        "texture",
    ]
    exclude = ["image"]  # no part of the type offers the image
    search_fields = ["core_number"]
    display_name = "Sediment sample"
    description = "A slice of a sediment core, cut at a recorded depth."


# Example: the component field lists
from sediments.models import SedimentSample

from fairdm.core.sample.config import BaseSampleConfiguration


class SedimentSampleListsConfig(BaseSampleConfiguration):
    model = SedimentSample
    table_fields = ["name", "core_number", "depth", "texture", "dataset"]
    serializer_fields = ["core_number", "depth", "collected_on", "texture"]
    resource_fields = ["name", "core_number", "depth"]


# Example: the component classes
from sediments.forms import GrainSizeMeasurementForm
from sediments.models import GrainSizeMeasurement

from fairdm.core.measurement.config import BaseMeasurementConfiguration


class GrainSizeMeasurementConfig(BaseMeasurementConfiguration):
    model = GrainSizeMeasurement
    form_fields = None
    form_class = GrainSizeMeasurementForm
    table_fields = None
    table_class = "sediments.tables.GrainSizeMeasurementTable"


# Example: the methods
from sediments.models import SedimentSample

from fairdm.registry import registry

config = registry.get_for_model(SedimentSample)
form_class = config.get_form_class()  # SedimentSampleForm
table_class = config.get_table_class()
filterset_class = config.get_filterset_class()
serializer_class = config.get_serializer_class()
admin_class = config.get_admin_class()
table_fields = config.resolve_fields("table")
search_fields = (
    config.get_search_fields()
)  # ["name", "local_id", "uuid", "core_number"]
default_fields = config.get_default_fields(SedimentSample)
display_name = config.get_display_name()  # "sediment sample"
description = config.get_description()
slug = config.get_slug()  # "sedimentsample"
verbose_name = config.get_verbose_name()
verbose_name_plural = config.get_verbose_name_plural()

# Example: the metadata
from fairdm.registry import Authority, Citation, ModelMetadata

metadata = ModelMetadata(
    description="A slice of a sediment core, cut at a recorded depth.",
    authority=Authority(
        name="Sediment Core Working Group",
        short_name="SCWG",
        website="https://sediment-cores.example.org",
    ),
    keywords=["sediment", "core", "stratigraphy"],
    repository_url="https://code.example.org/sediment-cores/portal",
    citation=Citation(
        text="Sediment Core Working Group (2025). Slicing a sediment core.",
        doi="10.5555/sediment-cores.2025",
    ),
    maintainer="Ana Lima",
    maintainer_email="ana.lima@sediment-cores.example.org",
)

# Example: a configuration of the sample kind
from sediments.models import SedimentSample

from fairdm.registry import SampleConfig

default_config = SampleConfig(model=SedimentSample)
