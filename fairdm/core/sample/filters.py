"""Filter sets for samples, including the reusable ``SampleFilterMixin``."""

import django_filters
from controlled_vocabularies.models import Record
from django.utils.translation import gettext_lazy as _
from mvp.filters import SearchFilter

from fairdm.core.filters import DatasetRecordFilterSet, RecordTypeFilter
from fairdm.core.sample.models import Sample
from fairdm.core.vocabularies import SAMPLE_STATUS

#: The fields every sample search matches. A registered type's own search fields are added to them.
SEARCH_FIELDS = ["name", "local_id", "uuid"]


class SampleFilterMixin(DatasetRecordFilterSet):
    """Reusable base carrying the filters every sample type inherits.

    A ``FilterSet`` subclass rather than a plain mixin, because django-filter only collects
    declared filters from bases that carry ``declared_filters``. ``Meta`` deliberately has no
    ``model``, or the metaclass would generate a full, unused Sample filter set whenever this
    class or a subclass is defined. ``Meta.fields`` is a list a subclass's own ``Meta`` can extend.

    ``dataset``, ``description``, ``date_after`` and ``date_before`` come from
    ``DatasetRecordFilterSet``.

    Args:
        *args: Positional arguments passed to ``FilterSet``.
        **kwargs: Keyword arguments passed to ``FilterSet``.

    Attributes:
        q: Search across name, local_id and uuid.
        status: Filter by custody status.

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

    q = SearchFilter(fields=SEARCH_FIELDS, label=_("Search"))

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

        from fairdm.registry import registry

        self.filters["polymorphic_ctype"].offer_types(registry.samples)

    class Meta(SampleFilterMixin.Meta):
        model = Sample
        fields = [*SampleFilterMixin.Meta.fields, "date_after", "date_before"]
