"""Admin inlines and list filters the record admins share."""

from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline

from fairdm.contrib.contributors.models import Contribution


class OneRowPerTypeInline(admin.StackedInline):
    """Inline admin for typed rows such as descriptions and dates, capped at one row per type.

    A subclass names its ``model``, and ``fk_name`` where the model has more than one foreign key.
    """

    extra = 0

    def get_max_num(self, request, obj=None, **kwargs):
        """Allow one row for each type the model's collection offers."""
        return len(self.model.get_type_concepts())


class ContributionInline(GenericTabularInline):
    """Inline admin for a record's contributions, uncapped because each row credits a contributor."""

    model = Contribution
    extra = 0
    ct_field = "content_type"
    ct_fk_field = "object_id"


class DatasetListFilter(admin.RelatedFieldListFilter):
    """A ``dataset`` list filter offering every dataset, private ones included.

    ``Dataset``'s default manager excludes private datasets and the built-in filter draws its
    choices from it, so filtering by a private dataset would otherwise be unavailable.
    """

    def field_choices(self, field, request, model_admin):
        """List every dataset as a choice, using ``all_objects`` to include private ones."""
        from fairdm.core.dataset.models import Dataset

        # `order_by()` with no arguments clears the model's default ordering, so an empty
        # `ordering` must be left unapplied.
        ordering = self.field_admin_ordering(field, request, model_admin)
        queryset = (
            Dataset.all_objects.order_by(*ordering)
            if ordering
            else Dataset.all_objects.all()
        )
        return [(dataset.pk, str(dataset)) for dataset in queryset]
