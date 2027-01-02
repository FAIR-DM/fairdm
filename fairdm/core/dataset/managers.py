"""QuerySet and default manager for datasets, with helpers that load related records."""

from django.db.models import Count

from fairdm.db import models
from fairdm.utils.choices import Visibility

from ..managers import RecordQuerySet, ReleasedRecordsManager


class DatasetQuerySet(RecordQuerySet):
    """QuerySet for datasets, with helpers that load related records in a bounded number of queries.

    None of the methods widens an already-narrowed query. ``Dataset.objects`` excludes private
    datasets before a caller holds a queryset, so ``Dataset.all_objects`` is the route to every
    dataset.
    """

    every_record_permissions = ("dataset.view_dataset",)

    def released(self) -> "DatasetQuerySet":
        """Return the public datasets, which anyone may open.

        A dataset's own visibility decides; its project's has no bearing.

        Returns:
            The public datasets.
        """
        return self.filter(visibility=Visibility.PUBLIC)

    def published(self) -> "DatasetQuerySet":
        """Return the datasets whose ``published`` flag is set.

        Call it on ``all_objects``, not ``objects``: the default manager excludes
        private datasets, and a dataset published before publishing made it public may
        still be private.

        Returns:
            The published datasets.
        """
        return self.filter(published=True)

    def with_related(self) -> "DatasetQuerySet":
        """Prefetch the project and contributors.

        Returns:
            The queryset with the prefetches applied.
        """
        return self.prefetch_related(
            "project",
            "contributors",
        )

    def with_contributors(self) -> "DatasetQuerySet":
        """Prefetch only the contributors, which is lighter than ``with_related()``.

        Returns:
            The queryset with the prefetch applied.
        """
        return self.prefetch_related("contributors")

    def with_list_data(self) -> "DatasetQuerySet":
        """Load everything a dataset card draws, and annotate its sample and measurement counts.

        The counts are not filtered: a sample or measurement is as visible as its dataset, and
        this queryset is already narrowed to the datasets the visitor may see.

        Returns:
            The queryset with the related records and counts loaded.
        """
        # `distinct=True` is load-bearing: two counts in one query become two joins that
        # multiply each other's rows.
        # The contributor prefetch reaches the person, because a card names every contributor.
        return (
            self.select_related("project", "license")
            .prefetch_related("keywords", "descriptions", "contributors__contributor")
            .annotate(
                sample_count=Count("samples", distinct=True),
                measurement_count=Count("measurements", distinct=True),
            )
        )

    def with_metadata(self) -> "DatasetQuerySet":
        """Prefetch descriptions, dates, identifiers, contributions and keywords.

        Returns:
            The queryset with the prefetches applied.
        """
        return super().with_metadata().prefetch_related("contributors", "keywords")


class DatasetManager(
    ReleasedRecordsManager,
    models.Manager.from_queryset(DatasetQuerySet),  # type: ignore[misc]
):
    """The default manager for ``Dataset``, which excludes private datasets."""
