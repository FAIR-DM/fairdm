"""Admin inlines, list filters and the mixin the record admins share."""

from typing import Any

from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline
from django.http import Http404

from fairdm.contributors.models import Contribution


class OneRowPerTypeInline(admin.StackedInline):
    """Inline admin for typed rows such as descriptions and dates, one row per type.

    A subclass names its ``model``, and ``fk_name`` where the model has more than one
    foreign key.
    """

    extra = 0

    def get_max_num(self, request, obj=None, **kwargs):
        """Allow one row for each type the model's collection offers."""
        return len(self.model.get_type_concepts())


class ContributionInline(GenericTabularInline):
    """Inline admin for a record's contributions, one row for each contributor."""

    model = Contribution
    extra = 0
    ct_field = "content_type"
    ct_fk_field = "object_id"


class RecordListFilter(admin.RelatedFieldListFilter):
    """A list filter on a project, dataset or sample offering every one, private too.

    The default managers leave out what is not released to everyone, and the built-in
    filter draws its choices from them, so filtering by a private record would otherwise
    be unavailable.
    """

    def field_choices(self, field, request, model_admin):
        """List every record of the related kind as a choice, private ones included."""
        manager = field.related_model.all_objects
        # `order_by()` with no arguments clears the model's default ordering, so an
        # empty `ordering` must be left unapplied.
        ordering = self.field_admin_ordering(field, request, model_admin)
        queryset = manager.order_by(*ordering) if ordering else manager.all()
        return [(record.pk, str(record)) for record in queryset]


class DatasetListFilter(RecordListFilter):
    """A ``dataset`` list filter offering every dataset, private ones included."""


class RecordChoicesMixin:
    """For an admin or inline: offer every project, dataset or sample as a choice.

    The default managers leave out what is not released, so a record could be opened but
    not saved while a private record it points at was missing from the choices.
    """

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Offer every project, dataset or sample, not only the public ones."""
        manager = getattr(db_field.related_model, "all_objects", None)
        if manager is not None and "queryset" not in kwargs:
            kwargs["queryset"] = manager.all()
        parent: Any = super()
        return parent.formfield_for_foreignkey(db_field, request, **kwargs)


class RecordAdminMixin(RecordChoicesMixin):
    """For the admin of projects, datasets, samples and measurements.

    Lists and opens every record, private ones included, offers every project, dataset
    and sample as a choice, and refuses to delete what a published dataset protects: the
    dataset, its samples and measurements, and a project holding one.
    """

    def get_queryset(self, request):
        """Return every record, private ones included."""
        queryset = self.model.all_objects.get_queryset()
        ordering = self.get_ordering(request)
        if ordering:
            queryset = queryset.order_by(*ordering)
        return queryset

    def has_delete_permission(self, request, obj=None):
        """Refuse deleting what a published dataset protects, as the portal does."""
        if obj is not None and is_protected_by_publication(obj):
            return False
        return super().has_delete_permission(request, obj)


class RecordParentAdminMixin(RecordAdminMixin):
    """For the polymorphic parent admin of samples or measurements.

    The parent admin finds a record's own type through its model's ``objects``, which
    leaves out what is not released, so a private record's page would not be found. This
    one finds it through ``all_objects`` and hands the page to the type's own admin.
    """

    def real_admin_for(self, object_id):
        """Return the admin of the record's own type.

        Args:
            object_id: The record's primary key, from the address.

        Returns:
            The registered type's admin.

        Raises:
            Http404: No record has that key.
        """
        row = (
            self.model.all_objects.non_polymorphic()
            .filter(pk=object_id)
            .values("polymorphic_ctype")
            .first()
        )
        if row is None:
            raise Http404
        parent: Any = self
        return parent._get_real_admin_by_ct(row["polymorphic_ctype"])

    def change_view(self, request, object_id, *args, **kwargs):
        """Hand the change page to the record's own type's admin."""
        return self.real_admin_for(object_id).change_view(
            request, object_id, *args, **kwargs
        )

    def history_view(self, request, object_id, extra_context=None):
        """Hand the history page to the record's own type's admin."""
        return self.real_admin_for(object_id).history_view(
            request, object_id, extra_context=extra_context
        )

    def delete_view(self, request, object_id, extra_context=None):
        """Hand the delete page to the record's own type's admin."""
        return self.real_admin_for(object_id).delete_view(
            request, object_id, extra_context
        )


def is_protected_by_publication(record) -> bool:
    """Say whether a published dataset stops a record being deleted.

    Args:
        record: A project, dataset, sample or measurement.

    Returns:
        True for a published dataset, a sample or measurement in one, and a project
        holding one.
    """
    from fairdm.core.dataset.models import Dataset
    from fairdm.core.project.models import Project

    if isinstance(record, Dataset):
        return bool(record.published)
    if isinstance(record, Project):
        return Dataset.all_objects.filter(project=record, published=True).exists()
    dataset_id = getattr(record, "dataset_id", None)
    if dataset_id is None:
        return False
    return Dataset.all_objects.filter(pk=dataset_id, published=True).exists()
