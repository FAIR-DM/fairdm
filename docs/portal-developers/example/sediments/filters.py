import django_filters

from fairdm.core.measurement.filters import MeasurementFilterMixin

from .models import GrainSizeMeasurement


class GrainSizeMeasurementFilter(MeasurementFilterMixin, django_filters.FilterSet):
    method = django_filters.CharFilter(lookup_expr="iexact", label="Method")
    finer_than = django_filters.NumberFilter(
        field_name="value", lookup_expr="lt", label="Finer than (μm)"
    )
    coarser_than = django_filters.NumberFilter(
        field_name="value", lookup_expr="gt", label="Coarser than (μm)"
    )

    class Meta(MeasurementFilterMixin.Meta):
        model = GrainSizeMeasurement
