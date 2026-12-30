"""Models for projects and their related descriptions, dates and identifiers."""

from controlled_vocabularies.fields import ConceptField
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from model_utils import FieldTracker
from shortuuid.django_fields import ShortUUIDField

from fairdm.core.portal_ids import portal_id_prefix
from fairdm.db import models
from fairdm.db.indexes import trigram_index
from fairdm.db.models import QuerySet
from fairdm.utils.choices import Visibility

from ..abstract import (
    AbstractDate,
    AbstractDescription,
    AbstractIdentifier,
    VisibleModel,
)
from ..choices import ProjectStatus
from ..managers import RecordLevelMixin, ReleasedRecordsManager
from ..vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
    PROJECT_END,
    PROJECT_START,
)
from .validators import validate_funding


class ProjectQuerySet(RecordLevelMixin, QuerySet):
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
        return self.select_related("owner").prefetch_related(
            "descriptions",
            "dates",
            "identifiers",
            "contributors",
            "keywords",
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


class Project(VisibleModel):
    """A collection of datasets and associated metadata.

    The top-level model in the FairDM schema hierarchy: datasets, samples and measurements
    should relate back to a project.
    """

    CONTRIBUTOR_ROLES = f"{CONTRIBUTOR_ROLES}/project"
    DATE_TYPES = f"{DATE_TYPES}/project"
    DESCRIPTION_TYPES = f"{DESCRIPTION_TYPES}/project"
    IDENTIFIER_TYPES = f"{IDENTIFIER_TYPES}/project"
    STATUS_CHOICES = ProjectStatus

    # `objects` is declared first, so Django takes it as `_default_manager`.
    objects = ProjectManager()  # type: ignore[misc]
    all_objects = ProjectQuerySet.as_manager()
    tracker = FieldTracker()

    uuid = ShortUUIDField(
        editable=False,
        unique=True,
        prefix=portal_id_prefix("project.Project"),
        verbose_name=_("UUID"),
        help_text=_(
            "A short, unique identifier generated automatically when the "
            "project is created. Cannot be edited afterwards."
        ),
    )

    funding = models.JSONField(
        verbose_name=_("funding"),
        help_text=_(
            "Funding awards, in DataCite's funding reference shape: a list "
            "of objects, each naming a funder and optionally an award."
        ),
        null=True,
        blank=True,
        validators=[validate_funding],
    )
    status = models.IntegerField(
        _("status"),
        choices=STATUS_CHOICES,
        default=STATUS_CHOICES.CONCEPT,
        help_text=_("The current lifecycle stage of the project."),
    )
    owner = models.ForeignKey(
        "contributors.Organization",
        help_text=_("The organization that owns the project."),
        on_delete=models.PROTECT,
        related_name="owned_projects",
        verbose_name=_("owner"),
        null=True,
        blank=True,
    )

    #: The theme colour each lifecycle stage carries on a project card.
    STATUS_BADGE_VARIANTS = {
        STATUS_CHOICES.CONCEPT: "neutral",
        STATUS_CHOICES.PLANNING: "info",
        STATUS_CHOICES.IN_PROGRESS: "success",
        STATUS_CHOICES.COMPLETE: "neutral",
    }

    @property
    def open_to_everyone(self):
        """Whether anyone may open this project: it is public."""
        return self.visibility == Visibility.PUBLIC

    @property
    def is_active(self):
        """Whether work on the project is under way: its status is in progress."""
        return self.status == self.STATUS_CHOICES.IN_PROGRESS

    @property
    def status_badge_variant(self):
        """Return the theme colour name for this project's status badge.

        Falls back to ``neutral`` so a status without an entry above still renders a legible badge.
        """
        return self.STATUS_BADGE_VARIANTS.get(self.status, "neutral")

    def spatial_coverage(self, user=None):
        """Return the smallest box holding the locations of the project's datasets the viewer may open.

        The datasets are the public ones and those the viewer holds a level on. Within them, the
        records counted are the ones the viewer may see, as :meth:`Dataset.spatial_coverage`
        counts them.

        Args:
            user: The viewer, or ``None`` for a visitor who is not signed in.

        Returns:
            A ``Coverage`` in WGS 84 degrees, with ``west`` greater than ``east`` when it crosses
            the 180th meridian, or ``None`` when nothing the viewer may see is located.
        """
        from fairdm.core.dataset.models import Dataset
        from fairdm.core.measurement.models import Measurement
        from fairdm.core.sample.models import Sample
        from fairdm.location.coverage import spatial_coverage

        datasets = Dataset.all_objects.filter(project=self).visible_to(user)

        samples = Sample.all_objects.filter(
            dataset__in=datasets.values("pk")
        ).visible_to(user)
        measurements = (
            Measurement.all_objects.filter(dataset__in=datasets.values("pk"))
            .visible_to(user)
            .with_effective_location(user)
        )
        return spatial_coverage(
            (samples, "location"), (measurements, "effective_location")
        )

    def get_absolute_url(self):
        """Return the URL of the project's registered overview page."""
        return reverse("project:overview", kwargs={"uuid": self.uuid})

    class Meta:
        verbose_name = _("project")
        verbose_name_plural = _("projects")
        default_related_name = "projects"
        ordering = ["-modified"]
        indexes = [
            models.Index(fields=["modified"], name="project_modified_idx"),
            models.Index(fields=["status"], name="project_status_idx"),
            trigram_index("name", "project_name_trgm_idx"),
            trigram_index("uuid", "project_uuid_trgm_idx"),
        ]


class ProjectDescription(AbstractDescription):
    """Typed prose about a project, at most one description per type."""

    type = ConceptField(
        vocabulary=DESCRIPTION_TYPES,
        collection=f"{DESCRIPTION_TYPES}/project",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the description covers, from the project description types."),
    )
    related = models.ForeignKey(
        "Project",
        verbose_name=_("project"),
        help_text=_("The project this description belongs to."),
        on_delete=models.CASCADE,
    )

    class Meta(AbstractDescription.Meta):
        verbose_name = _("project description")
        verbose_name_plural = _("project descriptions")

    def clean(self):
        """Refuse a second description of a type the project already carries."""
        super().clean()
        if self.related_id and self.type_id:
            existing = (
                ProjectDescription.objects.filter(
                    related=self.related, type=self.type_id
                )
                .exclude(pk=self.pk)
                .exists()
            )
            if existing:
                raise ValidationError(
                    {
                        "type": _(
                            "A description of type '%(type)s' already exists "
                            "for this project."
                        )
                        % {"type": self.type}
                    }
                )


class ProjectDate(AbstractDate):
    """Typed date on a project, at most one per type, with the end no earlier than the start."""

    type = ConceptField(
        vocabulary=DATE_TYPES,
        collection=f"{DATE_TYPES}/project",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the date marks, from the project date types."),
    )
    related = models.ForeignKey(
        "Project",
        verbose_name=_("project"),
        help_text=_("The project this date belongs to."),
        on_delete=models.CASCADE,
    )

    START_TYPE = PROJECT_START
    END_TYPE = PROJECT_END
    END_BEFORE_START_MESSAGE = _(
        "The project's end date (%(end)s) cannot be before its start date (%(start)s)."
    )

    class Meta(AbstractDate.Meta):
        verbose_name = _("project date")
        verbose_name_plural = _("project dates")


class ProjectIdentifier(AbstractIdentifier):
    """Typed external identifier naming a project outside the portal."""

    type = ConceptField(
        vocabulary=IDENTIFIER_TYPES,
        collection=f"{IDENTIFIER_TYPES}/project",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("The kind of identifier, from the project identifier types."),
    )
    related = models.ForeignKey(
        "Project",
        verbose_name=_("project"),
        help_text=_("The project this identifier belongs to."),
        on_delete=models.CASCADE,
    )

    class Meta(AbstractIdentifier.Meta):
        verbose_name = _("project identifier")
        verbose_name_plural = _("project identifiers")
        indexes = [trigram_index("value", "project_ident_trgm_idx")]
