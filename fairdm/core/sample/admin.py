"""Django admin configuration for samples."""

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
    RecordChoicesMixin,
    RecordParentAdminMixin,
)
from .models import (
    Sample,
    SampleDate,
    SampleDescription,
    SampleIdentifier,
    SampleRelation,
)


class SampleDescriptionInline(OneRowPerTypeInline):
    """Inline admin for sample descriptions, capped at one row per vocabulary type."""

    model = SampleDescription


class SampleDateInline(OneRowPerTypeInline):
    """Inline admin for sample dates, capped at one row per vocabulary type."""

    model = SampleDate


class SampleIdentifierInline(OneRowPerTypeInline):
    """Inline admin for sample identifiers, capped at one row per vocabulary type."""

    model = SampleIdentifier


class SampleRelationInline(RecordChoicesMixin, admin.TabularInline):
    """Inline admin for sample-to-sample relationships."""

    model = SampleRelation
    fk_name = "source"
    extra = 0
    fields = ["type", "target"]


class SampleChildAdmin(RecordAdminMixin, PolymorphicChildModelAdmin):
    """Base admin for sample child models, with inlines for their related records.

    Subclass it for each sample type and set ``base_model``. Declare ``base_fieldsets`` rather
    than ``fieldsets`` so the polymorphic admin can add the subclass's own fields.
    """

    list_display = [
        "name",
        "dataset",
        "status",
        "sample_type",
        "location",
        "added",
        "modified",
    ]
    list_filter = [("dataset", DatasetListFilter), "status", "added"]
    search_fields = ["name", "local_id", "uuid"]
    readonly_fields = ["uuid", "added", "modified"]
    autocomplete_fields = ["dataset"]

    inlines = [
        SampleDescriptionInline,
        SampleDateInline,
        SampleIdentifierInline,
        ContributionInline,
        SampleRelationInline,
    ]

    base_fieldsets = (
        (
            None,
            {
                "fields": [
                    "name",
                    "dataset",
                    "local_id",
                    "status",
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

    def sample_type(self, obj):
        """Return the verbose name of the sample's concrete class."""
        return obj.get_real_instance_class()._meta.verbose_name

    sample_type.short_description = "Sample Type"  # type: ignore[attr-defined]


@admin.register(Sample)
class SampleParentAdmin(RecordParentAdminMixin, PolymorphicParentModelAdmin):
    """Polymorphic parent admin registered for ``Sample``.

    It offers the type selection when adding a sample and routes to the child admin of each
    registered subclass for editing.
    """

    base_model = Sample
    list_display = [
        "name",
        "dataset",
        "status",
        "sample_type",
        "location",
        "added",
        "modified",
    ]
    list_filter = [
        PolymorphicChildModelFilter,
        ("dataset", DatasetListFilter),
        "status",
        "added",
    ]
    search_fields = ["name", "local_id", "uuid"]

    def sample_type(self, obj):
        """Return the verbose name of the sample's concrete class."""
        return obj.get_real_instance_class()._meta.verbose_name

    sample_type.short_description = "Sample Type"  # type: ignore[attr-defined]

    def get_child_models(self):
        """Return every registered Sample subclass."""
        from fairdm.registry import registry

        return registry.samples
