"""Django admin configuration for samples."""

from django.contrib import admin
from polymorphic.admin import (
    PolymorphicChildModelAdmin,
    PolymorphicChildModelFilter,
    PolymorphicParentModelAdmin,
)

from ..inlines import ContributionInline, DatasetListFilter, OneRowPerTypeInline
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


class SampleRelationInline(admin.TabularInline):
    """Inline admin for sample-to-sample relationships."""

    model = SampleRelation
    fk_name = "source"
    extra = 0
    fields = ["type", "target"]


class SampleChildAdmin(PolymorphicChildModelAdmin):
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

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Offer every dataset, not only the public ones."""
        # The default choices are privacy-first, so a sample in a private dataset could be opened
        # but not saved: its own dataset was not among the choices.
        if db_field.name == "dataset":
            from fairdm.core.dataset.models import Dataset

            kwargs["queryset"] = Dataset.all_objects.all()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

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
class SampleParentAdmin(PolymorphicParentModelAdmin):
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
