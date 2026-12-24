"""Base filter set shared by the core list pages."""

import django_filters
from controlled_vocabularies.models import Record
from django import forms
from django.contrib.contenttypes.models import ContentType
from django.utils.translation import gettext_lazy as _
from django_filters import rest_framework as df
from django_filters.fields import ModelChoiceField
from partial_dates import PartialDateField

from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter

from .forms import ConceptSelectField


class BaseListFilter(df.FilterSet):
    """Base filter set for the core list pages, adding a "has image" filter."""

    image = django_filters.BooleanFilter(
        field_name="image",
        lookup_expr="isnull",
        exclude=True,
        label=_("Has image"),
    )


class RecordTypeChoiceField(ModelChoiceField):
    """A choice of content type, each shown by its model's verbose name."""

    def label_from_instance(self, obj):
        """Return the model's verbose name, which a content type calls its ``name``."""
        return obj.name


class RecordTypeFilter(django_filters.ModelChoiceFilter):
    """Filter a polymorphic record by its concrete type, offered by verbose name."""

    field_class = RecordTypeChoiceField

    def offer_types(self, models):
        """Offer exactly the given models, in place of any choices set before.

        Args:
            models: The model classes to offer, such as ``registry.samples``.
        """
        kinds = ContentType.objects.get_for_models(*models).values()
        self.queryset = ContentType.objects.filter(pk__in=[kind.pk for kind in kinds])


class ConceptTypeFilter(django_filters.ModelChoiceFilter):
    """Filter by a typed row, offering the concepts its ``type`` field offers.

    The concepts are shown by name in the reading language, in their collection's
    order, and the address of a filtered list carries the concept's address.

    Args:
        *args: Passed to ``ModelChoiceFilter``.
        row_model: The row model, such as ``DatasetDate``, whose ``type`` field is
            offered.
        **kwargs: Passed to ``ModelChoiceFilter``.
    """

    field_class = ConceptSelectField

    def __init__(self, *args, row_model, **kwargs):
        def offered_concepts(request):
            uris = [concept.uri for concept in row_model.get_type_concepts()]
            return Record.objects.filter(uri__in=uris)

        kwargs.setdefault("empty_label", _("Any type"))
        super().__init__(
            *args,
            queryset=offered_concepts,
            to_field_name="uri",
            model_field=row_model._meta.get_field("type"),
            **kwargs,
        )


class PartialDateFilterField(forms.CharField):
    """A ``CharField`` that validates its value as a year, a year and month,

    or a full date.

    It uses the model field's own parser rather than a second regex that could drift
    from it. A plain ``CharFilter`` let any string through, and the request failed later
    with an unhandled ``ValidationError`` when the queryset was evaluated.
    """

    def to_python(self, value):
        """Raise a ``ValidationError`` unless the value is ``YYYY``, ``YYYY-MM``,

        or ``YYYY-MM-DD``.
        """
        value = super().to_python(value)
        if value:
            PartialDateField().to_python(value)
        return value


class PartialDateFilter(django_filters.CharFilter):
    """A ``CharFilter`` whose form field validates a partial date string,

    before it reaches the ORM.
    """

    field_class = PartialDateFilterField


class DatasetRecordFilterSet(django_filters.FilterSet):
    """The filters a sample and a measurement have in common.

    A ``FilterSet`` subclass rather than a plain mixin, because django-filter only
    collects declared filters from bases that carry ``declared_filters``. ``Meta`` has
    no ``model``, so no filter set is generated from it.

    Args:
        *args: Positional arguments passed to ``FilterSet``.
        **kwargs: Keyword arguments passed to ``FilterSet``.

    Attributes:
        dataset: Filter by parent dataset. A ``RecordMultipleFilter`` at public scope,
            so a visitor and a signed-in researcher are offered the same public
            datasets.
        description: Search in the description text.
        date_after: Filter to dates on or after a partial date.
        date_before: Filter to dates on or before a partial date.
    """

    dataset = RecordMultipleFilter(DatasetMultipleChoiceField, field_name="dataset")

    description = django_filters.CharFilter(
        field_name="descriptions__value",
        lookup_expr="icontains",
        label=_("Description contains"),
    )

    # The dates' `value` is a PartialDateField, which refuses the `datetime.date` a
    # `DateFilter` cleans to. `PartialDateFilter` validates against the model field's
    # own parser.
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
