"""Filter sets for measurements, including the reusable ``MeasurementFilterMixin``."""

import django_filters
from django.utils.translation import gettext_lazy as _
from mvp.filters import SearchFilter

from fairdm.contrib.autocomplete.fields import SampleMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter
from fairdm.core.filters import DatasetRecordFilterSet, RecordTypeFilter
from fairdm.core.measurement.models import Measurement

#: The fields every measurement search matches. A registered type's own search fields are added
#: to them.
SEARCH_FIELDS = ["name", "uuid"]


class MeasurementFilterMixin(DatasetRecordFilterSet):
    """Reusable base carrying the filters every measurement type inherits.

    A ``FilterSet`` subclass rather than a plain mixin, because django-filter only collects
    declared filters from bases that carry ``declared_filters``. ``Meta`` deliberately has no
    ``model``, or the metaclass would generate a full, unused Measurement filter set whenever this
    class or a subclass is defined. ``Meta.fields`` names only actual model fields, which a
    subclass's own ``Meta`` can extend. See docs/portal-developers/guides/measurement-types.md.

    The sample filter is a ``RecordMultipleFilter`` at public scope, so a visitor and a
    signed-in researcher are offered the same public samples.

    ``dataset``, ``description``, ``date_after`` and ``date_before`` come from
    ``DatasetRecordFilterSet``.

    Args:
        *args: Positional arguments passed to ``FilterSet``.
        **kwargs: Keyword arguments passed to ``FilterSet``.

    Attributes:
        sample: Filter by associated sample.
        polymorphic_ctype: Filter by measurement type.
        q: Search across name and uuid.

    Example:
        ```python
        class MyMeasurementFilter(MeasurementFilterMixin, django_filters.FilterSet):
            class Meta(MeasurementFilterMixin.Meta):
                model = MyMeasurement
                fields = MeasurementFilterMixin.Meta.fields + ["date_after"]
        ```
    """

    #: The filters a table of measurements draws in its toolbar: the ones every measurement type
    #: has. A type's own filters go in the filter panel.
    toolbar_filters = ("q", "dataset", "sample")

    sample = RecordMultipleFilter(SampleMultipleChoiceField, field_name="sample")

    polymorphic_ctype = RecordTypeFilter(
        field_name="polymorphic_ctype",
        label=_("Measurement Type"),
        queryset=None,
        empty_label=_("Any type"),
    )

    q = SearchFilter(fields=SEARCH_FIELDS, label=_("Search"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        from fairdm.registry import registry

        if "polymorphic_ctype" in self.filters:
            self.filters["polymorphic_ctype"].offer_types(registry.measurements)

    class Meta:
        fields = ["dataset", "sample", "polymorphic_ctype"]


class MeasurementFilter(MeasurementFilterMixin, django_filters.FilterSet):
    """Filter set for ``Measurement``. Every filter comes from ``MeasurementFilterMixin``."""

    class Meta(MeasurementFilterMixin.Meta):
        model = Measurement
        fields = [*MeasurementFilterMixin.Meta.fields, "date_after", "date_before"]
