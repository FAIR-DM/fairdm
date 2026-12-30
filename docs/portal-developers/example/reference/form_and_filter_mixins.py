"""The examples the form and filter mixins reference page includes.

Each example starts after its `# Example:` comment and holds its own imports, so the
page can show it whole.
"""

# Each example's imports sit directly above it, so an example may import a name again.
# ruff: noqa: E402, F811

# Example: a sample form built for a request
from sediments.forms import SedimentSampleForm


def sample_form(request, sample=None):
    return SedimentSampleForm(request.POST or None, instance=sample, request=request)


# Example: a measurement form built for a request
from sediments.forms import GrainSizeMeasurementForm


def measurement_form(request, measurement=None):
    return GrainSizeMeasurementForm(
        request.POST or None, instance=measurement, request=request
    )


# Example: the fields only a manager sees
from sediments.forms import SedimentSampleForm


def offers_dataset(request, sample):
    form = SedimentSampleForm(instance=sample, request=request)
    return "dataset" in form.fields  # False for someone who can't manage the sample


# Example: the location input on its own
from django import forms
from sediments.models import SedimentSample

from fairdm.location.forms import LocationFormMixin


class SedimentSampleLocationForm(LocationFormMixin, forms.ModelForm):
    class Meta:
        model = SedimentSample
        fields = ["name", "location"]


# Example: a sample filter set
import django_filters
from sediments.models import SedimentSample

from fairdm.core.sample.filters import SampleFilterMixin


class SedimentSampleFilter(SampleFilterMixin, django_filters.FilterSet):
    core_number = django_filters.CharFilter(lookup_expr="iexact", label="Core number")

    class Meta(SampleFilterMixin.Meta):
        model = SedimentSample


# Example: the filter set of every sample
from fairdm.core.sample.filters import SampleFilter
from fairdm.core.sample.models import Sample


def filtered_samples(request):
    return SampleFilter(
        request.GET, queryset=Sample.all_objects.all(), request=request
    ).qs


# Example: a measurement filter set in use
from sediments.filters import GrainSizeMeasurementFilter
from sediments.models import GrainSizeMeasurement


def grain_sizes_from_2025(request):
    queryset = GrainSizeMeasurement.all_objects.all()
    data = {"q": "Run", "date_after": "2025"}
    return GrainSizeMeasurementFilter(data, queryset=queryset, request=request).qs


# Example: the filter set of every measurement
from fairdm.core.measurement.filters import MeasurementFilter
from fairdm.core.measurement.models import Measurement


def filtered_measurements(request):
    queryset = Measurement.all_objects.all()
    return MeasurementFilter(request.GET, queryset=queryset, request=request).qs


# Example: a filter by the type of a row
from fairdm.core.filters import ConceptTypeFilter
from fairdm.core.measurement.models import MeasurementDate

date_type = ConceptTypeFilter(row_model=MeasurementDate, field_name="dates__type")

# Example: a filter by record type
from django.contrib.contenttypes.models import ContentType

from fairdm.core.filters import RecordTypeFilter

kind = RecordTypeFilter(
    field_name="polymorphic_ctype",
    queryset=ContentType.objects.filter(app_label="sediments"),
)

# Example: a filter by partial date
from fairdm.core.filters import PartialDateFilter

collected_after = PartialDateFilter(field_name="collected_on", lookup_expr="gte")
