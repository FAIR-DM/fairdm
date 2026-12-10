"""Filter sets for samples, including the reusable ``SampleFilterMixin``."""

import django_filters
from controlled_vocabularies.models import Record
from django.utils.translation import gettext_lazy as _
from mvp.filters import SearchFilter

from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter
from fairdm.core.filters import RecordTypeFilter
from fairdm.core.measurement.filters import PartialDateFilter
from fairdm.core.sample.models import Sample
from fairdm.core.vocabularies import SAMPLE_STATUS

#: The fields every sample search matches. A registered type's own search fields are added to them.
SEARCH_FIELDS = ["name", "local_id", "uuid"]


class SampleFilterMixin(django_filters.FilterSet):
    """Reusable base carrying the filters every sample type inherits.

    A ``FilterSet`` subclass rather than a plain mixin, because django-filter only collects
    declared filters from bases that carry ``declared_filters``. ``Meta`` deliberately has no
    ``model``, or the metaclass would generate a full, unused Sample filter set whenever this
    class or a subclass is defined. ``Meta.fields`` is a list a subclass's own ``Meta`` can extend.

    The dataset filter is a ``RecordMultipleFilter`` at public scope, so a visitor and a
    signed-in researcher are offered the same public datasets. Ticking several narrows the list
    to the samples of any of them.

    Args:
        *args: Positional arguments passed to ``FilterSet``.
        **kwargs: Keyword arguments passed to ``FilterSet``.

    Attributes:
        q: Search across name, local_id and uuid.
        status: Filter by custody status.
        dataset: Filter by parent dataset.
        description: Search in the description text.
        date_after: Filter to dates on or after a date.
        date_before: Filter to dates on or before a date.

    Example:
        ```python
        class MySampleFilter(SampleFilterMixin, django_filters.FilterSet):
            class Meta(SampleFilterMixin.Meta):
                model = MySample
                fields = SampleFilterMixin.Meta.fields + ["custom_field"]
        ```
    """

    #: The filters a table of samples draws in its toolbar: the ones every sample type has. A
    #: type's own filters go in the filter panel.
    toolbar_filters = ("q", "status", "dataset")

    # Chosen by the concept's slug, so the address of a filtered list stays readable.
    status = django_filters.ModelChoiceFilter(
        field_name="status",
        label=_("Status"),
        queryset=Record.objects.filter(
            scheme__uri=SAMPLE_STATUS, type=Record.Type.CONCEPT
        ).order_by("pref_label"),
        to_field_name="slug",
        empty_label=_("Any status"),
    )

    dataset = RecordMultipleFilter(DatasetMultipleChoiceField, field_name="dataset")

    q = SearchFilter(fields=SEARCH_FIELDS, label=_("Search"))

    description = django_filters.CharFilter(
        field_name="descriptions__value",
        lookup_expr="icontains",
        label=_("Description contains"),
    )

    date_after = PartialDateFilter(
        field_name="dates__value",
        lookup_expr="gte",
        label=_("Date after"),
    )

    date_before = PartialDateFilter(
        field_name="dates__value",
        lookup_expr="lte",
        label=_("Date before"),
    )

    class Meta:
        fields = ["status", "dataset", "polymorphic_ctype"]


class SampleFilter(SampleFilterMixin, django_filters.FilterSet):
    """Filter set for ``Sample``, with the filters inherited from ``SampleFilterMixin``.

    Args:
        *args: Positional arguments passed to ``FilterSet``.
        **kwargs: Keyword arguments passed to ``FilterSet``.

    Attributes:
        polymorphic_ctype: Filter by sample type.
    """

    polymorphic_ctype = RecordTypeFilter(
        field_name="polymorphic_ctype",
        label=_("Sample Type"),
        queryset=None,
        empty_label=_("Any type"),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from django.contrib.contenttypes.models import ContentType

        self.filters["polymorphic_ctype"].queryset = ContentType.objects.filter(
            app_label__in=["fairdm_core", "demo"]
        )

    class Meta(SampleFilterMixin.Meta):
        model = Sample
        fields = [*SampleFilterMixin.Meta.fields, "date_after", "date_before"]
