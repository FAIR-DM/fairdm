"""QuerySet and default manager for projects, with helpers that load related records."""

from django.db.models import Count, Q

from fairdm.db import models
from fairdm.utils.choices import Visibility

from ..managers import RecordQuerySet, ReleasedRecordsManager


class ProjectQuerySet(RecordQuerySet):
    """QuerySet for projects, with helpers that load related records in a bounded number of queries."""

    every_record_permissions = ("project.view_project",)

    def released(self) -> "ProjectQuerySet":
        """Return the public projects, which anyone may open.

        Returns:
            The public projects.
        """
        return self.filter(visibility=Visibility.PUBLIC)

    def with_contributors(self) -> "ProjectQuerySet":
        """Prefetch the contributions and the contributors behind them.

        Callers go on to name the person or organisation behind each credit, and
        ``Contributor`` is polymorphic, so resolving them lazily costs two queries per credit.

        Returns:
            The queryset with the prefetch applied.
        """
        return self.prefetch_related("contributors__contributor")

    def with_metadata(self) -> "ProjectQuerySet":
        """Load the owner, descriptions, dates, identifiers, contributions and keywords.

        Returns:
            The queryset with the related records loaded.
        """
        return (
            super()
            .with_metadata()
            .select_related("owner")
            .prefetch_related("contributors", "keywords")
        )

    def with_list_data(self) -> "ProjectQuerySet":
        """Load everything a project card draws, and annotate ``dataset_count``.

        The count covers public datasets only. An annotation aggregates over a join and never
        consults a manager, so the exclusion of private datasets is written into the aggregate.

        Returns:
            The queryset with the related records and count loaded.
        """
        return (
            self.select_related("owner")
            .prefetch_related("keywords", "descriptions")
            .annotate(
                dataset_count=Count(
                    "datasets",
                    filter=~Q(datasets__visibility=Visibility.PRIVATE),
                    distinct=True,
                )
            )
        )


class ProjectManager(
    ReleasedRecordsManager,
    models.Manager.from_queryset(ProjectQuerySet),  # type: ignore[misc]
):
    """The default manager for ``Project``, which excludes private projects."""
