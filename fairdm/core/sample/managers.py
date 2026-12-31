"""QuerySet for samples, with helpers that load related records and traverse sample hierarchies."""

from fairdm.core.managers import DatasetRecordQuerySet, ReleasedRecordsManager
from fairdm.db.models import PrefetchPolymorphicManager
from fairdm.location.managers import LocatedQuerySet


class SampleQuerySet(LocatedQuerySet, DatasetRecordQuerySet):
    """QuerySet for samples, whose methods chain with the standard queryset operations.

    ``inside()``, ``within_distance()`` and ``nearest()`` find samples by their location.
    """

    def with_related(self):
        """Load each sample's dataset and project, and prefetch its contributors and roles.

        Returns:
            The queryset with the related records loaded.

        Example:
            ```python
            samples = Sample.objects.with_related().filter(dataset=my_dataset)
            ```
        """
        return self.select_related(
            "dataset",
            "dataset__project",
        ).prefetch_related(
            "contributors",
            "contributors__contributor",
            "contributors__roles",
        )

    def with_keywords(self):
        """Prefetch the controlled keywords (the ``keywords`` many-to-many).

        Split from :meth:`with_metadata` because the keywords are vocabulary concepts a sample is
        tagged with, not a per-sample record of its own.

        Returns:
            The queryset with the keywords prefetched.
        """
        return self.prefetch_related("keywords")

    def by_relationship(self, related_to=None, relationship_type=None):
        """Filter samples by their relationship to another sample.

        With ``related_to``, returns the sources of relations targeting that sample, which are its
        children. Without it, returns every sample involved in a matching relation.

        Args:
            related_to: The sample whose children are wanted.
            relationship_type: Only consider relations of this type, such as ``"child_of"``.

        Returns:
            The samples matching the relationship criteria.
        """
        from .models import SampleRelation

        queryset = SampleRelation.objects.all()

        if relationship_type:
            queryset = queryset.filter(type=relationship_type)

        if related_to:
            queryset = queryset.filter(target=related_to)
            sample_ids = queryset.values_list("source_id", flat=True)
        else:
            relationship_ids = queryset.values_list("source_id", "target_id")
            sample_ids = set()
            for source_id, target_id in relationship_ids:
                sample_ids.add(source_id)
                sample_ids.add(target_id)

        return self.filter(id__in=sample_ids)

    def walk(self, sample, start, end, max_depth=None):
        """Return the samples reached from a sample along ``child_of`` relations.

        The one breadth-first traversal behind :meth:`get_descendants` and
        :meth:`get_ancestors`, which suits moderate depths. A ``SampleRelation`` has
        ``source`` as the child and ``target`` as the parent.

        Args:
            sample: The sample to start from.
            start: The relation end each level is matched on, ``"target"`` or
                ``"source"``.
            end: The relation end read from each matched relation.
            max_depth: The maximum depth to traverse. ``None`` is unlimited.

        Returns:
            A queryset of the samples reached.
        """
        from .models import SampleRelation

        if max_depth is not None and max_depth <= 0:
            return self.none()

        reached = set()
        visited = {sample.id}
        current_level = {sample.id}
        depth = 0

        while current_level and (max_depth is None or depth < max_depth):
            next_level = set(
                SampleRelation.objects.filter(
                    **{f"{start}_id__in": current_level, "type": "child_of"}
                ).values_list(f"{end}_id", flat=True)
            )
            next_level -= visited
            if not next_level:
                break
            reached |= next_level
            visited |= next_level
            current_level = next_level
            depth += 1

        if not reached:
            return self.none()

        return self.filter(id__in=reached)

    def get_descendants(self, sample, max_depth=None):
        """Return the descendants of a sample in the hierarchy.

        ``Sample.get_descendants()`` delegates to it. The walk goes from each level's
        ``target`` to its ``source``.

        Args:
            sample: The sample to find descendants of.
            max_depth: The maximum depth to traverse. ``None`` is unlimited.

        Returns:
            A queryset of the descendant samples.
        """
        return self.walk(sample, "target", "source", max_depth)

    def get_ancestors(self, sample, max_depth=None):
        """Return the ancestors of a sample in the hierarchy.

        ``Sample.get_ancestors()`` delegates to it. The walk goes the other way from
        :meth:`get_descendants`, from each level's ``source`` to its ``target``.

        Args:
            sample: The sample to find ancestors of.
            max_depth: The maximum depth to traverse. ``None`` is unlimited.

        Returns:
            A queryset of the ancestor samples.
        """
        return self.walk(sample, "source", "target", max_depth)


class SampleManager(
    ReleasedRecordsManager,
    PrefetchPolymorphicManager.from_queryset(SampleQuerySet),  # type: ignore[misc]
):
    """The default manager for ``Sample``: samples released to everyone."""
