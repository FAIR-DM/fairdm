"""Django admin configuration for measurements."""

from django.contrib import admin
from polymorphic.admin import (
    PolymorphicChildModelAdmin,
    PolymorphicChildModelFilter,
    PolymorphicParentModelAdmin,
)

from ..inlines import (
    ContributionInline,
    DatasetListFilter,
    OneRowPerTypeInline,
    RecordAdminMixin,
    RecordListFilter,
    RecordParentAdminMixin,
)
from .models import (
    Measurement,
    MeasurementDate,
    MeasurementDescription,
    MeasurementIdentifier,
)


class MeasurementDescriptionInline(OneRowPerTypeInline):
    """Inline admin for measurement descriptions: one row at most per type."""

    model = MeasurementDescription


class MeasurementDateInline(OneRowPerTypeInline):
    """Inline admin for measurement dates, capped at one row per vocabulary type."""

    model = MeasurementDate


class MeasurementIdentifierInline(OneRowPerTypeInline):
    """Inline admin for measurement identifiers, capped at one row per vocabulary type."""

    model = MeasurementIdentifier


class MeasurementChildAdmin(RecordAdminMixin, PolymorphicChildModelAdmin):
    """Base admin for measurement child models, with inlines for their related records.

    Subclass it for each measurement type and set ``base_model``. Declare ``base_fieldsets``
    rather than ``fieldsets`` so the polymorphic admin can add the subclass's own fields. See
    docs/portal-developers/guides/measurement-types.md.
    """

    list_display = [
        "name",
        "sample",
        "dataset",
        "measurement_type",
        "added",
        "modified",
    ]
    list_filter = [
        ("dataset", DatasetListFilter),
        ("sample", RecordListFilter),
        "added",
    ]
    search_fields = ["name", "uuid"]
    readonly_fields = ["uuid", "added", "modified"]
    autocomplete_fields = ["dataset", "sample"]

    inlines = [
        MeasurementDescriptionInline,
        MeasurementDateInline,
        MeasurementIdentifierInline,
        ContributionInline,
    ]

    base_fieldsets = (
        (
            None,
            {
                "fields": [
                    "name",
                    "sample",
                    "dataset",
                    "image",
                    "location",
                    "location_elevation",
                    "location_uncertainty",
                ]
            },
        ),
        (
            "Metadata",
            {
                "fields": [
                    "uuid",
                    "added",
                    "modified",
                ],
                "classes": ["collapse"],
            },
        ),
    )

    def measurement_type(self, obj):
        """Return the verbose name of the measurement's concrete class."""
        return obj.get_real_instance_class()._meta.verbose_name

    measurement_type.short_description = "Measurement Type"  # type: ignore[attr-defined]


@admin.register(Measurement)
class MeasurementParentAdmin(RecordParentAdminMixin, PolymorphicParentModelAdmin):
    """Polymorphic parent admin registered for ``Measurement``.

    It offers the type selection when adding a measurement and routes to the child admin of each
    registered subclass for editing. See docs/portal-administration/managing-measurements.md.
    """

    base_model = Measurement
    list_display = [
        "name",
        "sample",
        "dataset",
        "measurement_type",
        "added",
        "modified",
    ]
    list_filter = [
        PolymorphicChildModelFilter,
        ("dataset", DatasetListFilter),
        ("sample", RecordListFilter),
        "added",
    ]
    search_fields = ["name", "uuid"]

    def measurement_type(self, obj):
        """Return the verbose name of the measurement's concrete class."""
        return obj.get_real_instance_class()._meta.verbose_name

    measurement_type.short_description = "Measurement Type"  # type: ignore[attr-defined]

    def get_child_models(self):
        """Return every registered Measurement subclass."""
        from fairdm.registry import registry

        return registry.measurements
