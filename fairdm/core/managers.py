"""Polymorphic manager and the record-visibility queryset mixin shared by the core record types."""

from django.contrib.contenttypes.models import ContentType
from django.db.models import CharField, Count, Exists, OuterRef, Q
from django.db.models.functions import Cast
from polymorphic import managers

from fairdm.utils.choices import Visibility


def released_to_everyone(prefix: str = "") -> Q:
    """Return the condition for a sample or measurement anyone may see.

    Its own dataset is public and published. The project above that dataset has no
    bearing.

    Args:
        prefix: The path from the queried model to the record that holds the ``dataset``
            foreign key, such as ``"sample__"``. Empty for a sample or measurement
            itself.

    Returns:
        A ``Q`` object over a model with a ``dataset`` foreign key.
    """
    return Q(
        **{
            f"{prefix}dataset__visibility": Visibility.PUBLIC,
            f"{prefix}dataset__published": True,
        }
    )


class PolymorphicManager(managers.PolymorphicManager):
    """Polymorphic manager that can count records per child type."""

    def get_type_counts(self):
        """Count the records of each polymorphic child type.

        Returns:
            A dictionary mapping each child model class to the number of
            records of that type.
        """
        type_counts = (
            self.get_queryset()
            .values("polymorphic_ctype")
            .annotate(count=Count("id"))
            .order_by()
        )

        content_type_ids = [entry["polymorphic_ctype"] for entry in type_counts]
        content_types = ContentType.objects.filter(id__in=content_type_ids).in_bulk()
        content_type_map = {
            ct_id: content_types[ct_id].model_class() for ct_id in content_type_ids
        }

        return {
            content_type_map[entry["polymorphic_ctype"]]: entry["count"]
            for entry in type_counts
        }


class RecordLevelMixin:
    """The level and visibility queryset methods every record kind shares.

    A record is held on its own contributions and on those of the records above it: a dataset on
    its project, a sample or measurement on its dataset and that dataset's project. A measurement
    follows its own dataset, not its sample's.

    Attributes:
        every_record_permissions: The permissions any one of which, when it reaches
            every record (``PortalRoles.reaches_every_record``), shows a user every
            record of the kind.
    """

    every_record_permissions: tuple[str, ...] = ()

    def released(self):
        """Return the records anyone may see, signed in or not.

        Returns:
            The records released to everyone.
        """
        raise NotImplementedError

    def visible_to(self, user):
        """Return the records the user may see.

        Those released to everyone (``released()``), and those the user holds a level
        on, on the record itself or on a record above it. Someone listed only on one
        record sees that record and not its siblings. A user one of
        ``every_record_permissions`` reaches on every record, as it does a superuser or
        a Data Curator, sees every record.

        Call it on ``all_objects``: the default manager has already left out what is not
        released, and no method widens a narrowed query.

        Args:
            user: The user, or ``None`` or an anonymous user for a visitor.

        Returns:
            The records the user may see.
        """
        from fairdm.contributors.choices import ContributionLevel
        from fairdm.portal_roles import PortalRoles

        released = self.released()
        if user is None or not user.is_authenticated:
            return released
        if any(
            PortalRoles.reaches_every_record(user, permission)
            for permission in self.every_record_permissions
        ):
            return self
        held = self.with_level(user, ContributionLevel.VIEW).values("pk")
        return released | self.filter(pk__in=held)

    def with_level(self, user, level):
        """Return the records the user holds at least a level on.

        Args:
            user: The user, or ``None`` or an anonymous user for a visitor.
            level: The least level wanted, a ``ContributionLevel``.

        Returns:
            The records the user holds the level on, on the record itself or from a record above.
            None for a visitor or an inactive user.
        """
        from fairdm.contributors.models import Contribution
        from fairdm.core.dataset.models import Dataset
        from fairdm.core.project.models import Project

        if user is None or not (user.is_authenticated and user.is_active):
            return self.none()
        held = Contribution.objects.filter(contributor_id=user.pk, level__gte=level)

        def holds(content_type, key):
            return Exists(
                held.filter(
                    content_type=content_type,
                    object_id=Cast(OuterRef(key), CharField()),
                )
            )

        project_type = ContentType.objects.get_for_model(Project)
        dataset_type = ContentType.objects.get_for_model(Dataset)
        if hasattr(self.model, "polymorphic_ctype"):
            own = holds(OuterRef("polymorphic_ctype_id"), "pk")
        elif self.model._meta.model_name == "dataset":
            own = holds(dataset_type, "pk")
        else:
            own = holds(project_type, "pk")
        if self.model._meta.model_name == "project":
            return self.filter(own)
        if self.model._meta.model_name == "dataset":
            return self.filter(own | holds(project_type, "project_id"))
        return self.filter(
            own
            | holds(dataset_type, "dataset_id")
            | holds(project_type, "dataset__project_id")
        )

    def accessible_to(self, user, level):
        """Return the records the user holds a level on, and every record for a portal-wide right.

        Choice lists and filters offer the same records the permission backends would let the
        user act on: those the user holds the level on, and all of them for someone ``view`` (for
        the view level) or ``change`` (for edit and manage) reaches on every record, as it does
        for a superuser or a Data Curator.

        Args:
            user: The user, or ``None`` or an anonymous user for a visitor.
            level: The least level wanted, a ``ContributionLevel``.

        Returns:
            The records the user may act on at that level.
        """
        from fairdm.contributors.choices import ContributionLevel
        from fairdm.portal_roles import PortalRoles

        if user is None or not (user.is_authenticated and user.is_active):
            return self.none()
        meta = self.model._meta
        action = "view" if level == ContributionLevel.VIEW else "change"
        permission = f"{meta.app_label}.{action}_{meta.model_name}"
        if PortalRoles.reaches_every_record(user, permission):
            return self.all()
        return self.with_level(user, level)


class RecordVisibilityMixin(RecordLevelMixin):
    """QuerySet methods for records that follow their own dataset: samples and measurements.

    Both rules are applied per record, against the record's own dataset. Being on one dataset's
    team never opens another dataset's records. The queryset it is mixed into must have a
    ``dataset`` foreign key.
    """

    every_record_permissions = ("dataset.view_dataset", "dataset.change_dataset")

    def published(self):
        """Return the records whose own dataset is published.

        It is a bare filter with no ``select_related``, as it also builds filter choice lists.
        Deliberately ``dataset__published``: a record's presence is decided by the dataset that
        owns it, not by the dataset that owns a record it hangs from.

        Returns:
            The records in published datasets.
        """
        return self.filter(dataset__published=True)

    def with_open_parents(self, user):
        """Mark each record with whether the user may open its dataset and its sample.

        Every listing that names a record's dataset or sample reads these marks, so a
        parent is linked and named exactly when the viewer may see it, by
        ``visible_to``.

        Args:
            user: The user, or ``None`` or an anonymous user for a visitor.

        Returns:
            The records, each carrying ``dataset_open`` and, where the model has a
            ``sample`` foreign key, ``sample_open``.
        """
        from fairdm.core.dataset.models import Dataset

        datasets = Dataset.all_objects.visible_to(user).filter(
            pk=OuterRef("dataset_id")
        )
        queryset = self.annotate(dataset_open=Exists(datasets))
        if any(field.name == "sample" for field in self.model._meta.get_fields()):
            from fairdm.core.sample.models import Sample

            samples = Sample.all_objects.visible_to(user).filter(
                pk=OuterRef("sample_id")
            )
            queryset = queryset.annotate(sample_open=Exists(samples))
        return queryset

    def released(self):
        """Return the records whose own dataset is public and published.

        Returns:
            The records anyone may see.
        """
        return self.filter(released_to_everyone())


class ReleasedRecordsManager:
    """The default manager of every record kind: what everyone may see.

    A private project or dataset, and a sample or measurement whose dataset is not
    public and published, is not in ``objects``. ``all_objects`` returns every row, and
    ``all_objects.visible_to(user)`` the rows a given user may see. Forward relations
    and the deletion collector use the unfiltered base manager, so following a relation
    to a private record, or cascading a deletion to one, is unaffected.

    Mix it in before a manager built from a queryset that has ``released()``.
    """

    def get_queryset(self):
        """Leave out the records not released to everyone."""
        return super().get_queryset().released()
