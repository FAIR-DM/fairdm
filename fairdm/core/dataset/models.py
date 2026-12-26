"""Models for datasets and their related descriptions, dates, identifiers and literature links."""

from controlled_vocabularies.fields import ConceptField
from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from licensing.fields import LicenseField
from model_utils import FieldTracker
from shortuuid.django_fields import ShortUUIDField

from fairdm.db import models
from fairdm.db.models import QuerySet
from fairdm.utils.choices import Visibility

from ..abstract import AbstractDate, AbstractDescription, AbstractIdentifier, BaseModel
from ..managers import RecordLevelMixin, no_private_project
from ..utils import CORE_PERMISSIONS
from ..vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
)


def get_default_license_pk():
    """Return the pk of the portal's configured default licence.

    Reads ``settings.FAIRDM_DEFAULT_LICENSE`` at call time, not at import time, so
    ``override_settings`` and per-portal configuration are both honoured. Falls back to
    "CC BY 4.0" where a portal states none.

    Returns:
        The licence pk, or ``None`` when the portal has not seeded its licences yet.
    """
    from licensing.models import License

    name = getattr(settings, "FAIRDM_DEFAULT_LICENSE", "CC BY 4.0")
    return License.objects.filter(name=name).values_list("pk", flat=True).first()


# DataCite Metadata Schema 4.4 relation types, https://schema.datacite.org/meta/kernel-4.4/
DATACITE_RELATIONSHIP_TYPES = [
    ("IsCitedBy", _("Is Cited By")),
    ("Cites", _("Cites")),
    ("IsSupplementTo", _("Is Supplement To")),
    ("IsSupplementedBy", _("Is Supplemented By")),
    ("IsContinuedBy", _("Is Continued By")),
    ("Continues", _("Continues")),
    ("IsDescribedBy", _("Is Described By")),
    ("Describes", _("Describes")),
    ("HasMetadata", _("Has Metadata")),
    ("IsMetadataFor", _("Is Metadata For")),
    ("HasVersion", _("Has Version")),
    ("IsVersionOf", _("Is Version Of")),
    ("IsNewVersionOf", _("Is New Version Of")),
    ("IsPreviousVersionOf", _("Is Previous Version Of")),
    ("IsPartOf", _("Is Part Of")),
    ("HasPart", _("Has Part")),
    ("IsPublishedIn", _("Is Published In")),
    ("IsReferencedBy", _("Is Referenced By")),
    ("References", _("References")),
    ("IsDocumentedBy", _("Is Documented By")),
    ("Documents", _("Documents")),
    ("IsCompiledBy", _("Is Compiled By")),
    ("Compiles", _("Compiles")),
    ("IsVariantFormOf", _("Is Variant Form Of")),
    ("IsOriginalFormOf", _("Is Original Form Of")),
    ("IsIdenticalTo", _("Is Identical To")),
    ("IsReviewedBy", _("Is Reviewed By")),
    ("Reviews", _("Reviews")),
    ("IsDerivedFrom", _("Is Derived From")),
    ("IsSourceOf", _("Is Source Of")),
    ("IsRequiredBy", _("Is Required By")),
    ("Requires", _("Requires")),
    ("Obsoletes", _("Obsoletes")),
    ("IsObsoletedBy", _("Is Obsoleted By")),
]


class DatasetLiteratureRelation(models.Model):
    """Link between a dataset and a literature item, typed with a DataCite relation type."""

    dataset = models.ForeignKey(
        "Dataset",
        on_delete=models.CASCADE,
        related_name="literature_relations",
        verbose_name=_("dataset"),
        help_text=_("The dataset the literature item relates to."),
    )
    literature_item = models.ForeignKey(
        "literature.Item",
        on_delete=models.CASCADE,
        related_name="dataset_relations",
        verbose_name=_("literature item"),
        help_text=_("The publication that relates to the dataset."),
    )
    relationship_type = models.CharField(
        _("relationship type"),
        max_length=50,
        choices=DATACITE_RELATIONSHIP_TYPES,
        help_text=_(
            "DataCite relationship type (e.g., IsCitedBy, Cites, IsDocumentedBy)"
        ),
    )

    class Meta:
        verbose_name = _("dataset literature relation")
        verbose_name_plural = _("dataset literature relations")
        unique_together = [["dataset", "literature_item", "relationship_type"]]
        indexes = [
            models.Index(fields=["relationship_type"]),
        ]

    def __str__(self):
        """Show the dataset, the relation and the literature item."""
        return f"{self.dataset} {self.get_relationship_type_display()} {self.literature_item}"


class DatasetQuerySet(RecordLevelMixin, QuerySet):
    """QuerySet for datasets, with helpers that load related records in a bounded number of queries.

    None of the methods widens an already-narrowed query. ``Dataset.objects`` excludes private
    datasets before a caller holds a queryset, so ``Dataset.all_objects`` is the route to every
    dataset.
    """

    def get_visible(self) -> "DatasetQuerySet":
        """Return the public datasets that are not inside a private project.

        A private project hides everything beneath it, so a public dataset in one is left out.
        A dataset with no project counts on its own visibility.

        Returns:
            The datasets a profile or a public listing may name.
        """
        return self.filter(visibility=Visibility.PUBLIC).outside_private_projects()

    def outside_private_projects(self) -> "DatasetQuerySet":
        """Return the datasets no private project hides.

        Returns:
            The datasets with no project or a public one.
        """
        return self.filter(no_private_project())

    def visible_to(self, user=None) -> "DatasetQuerySet":
        """Return the datasets the user may see.

        Those ``get_visible()`` returns, and those the user holds a level on, on the
        dataset or on its project. A user whom ``view_dataset`` reaches on every record,
        as it does a superuser or a Data Curator, sees every dataset. Call it on
        ``all_objects``: the default manager excludes private datasets.

        Args:
            user: The user, or ``None``, the default, for a visitor.

        Returns:
            The datasets the user may see.
        """
        from fairdm.contrib.contributors.choices import ContributionLevel

        held: DatasetQuerySet = self.accessible_to(user, ContributionLevel.VIEW)
        return self.get_visible() | held

    def published(self) -> "DatasetQuerySet":
        """Return the datasets whose ``published`` flag is set.

        Call it on ``all_objects``, not ``objects``: the default manager excludes private
        datasets, and a published private dataset is an ordinary state a related-record
        filter must still offer.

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
        return self.prefetch_related(
            "descriptions",
            "dates",
            "identifiers",
            "contributors",
            "keywords",
        )


class DatasetManager(models.Manager.from_queryset(DatasetQuerySet)):  # type: ignore[misc]
    """The default manager for ``Dataset``, which excludes private datasets.

    Built from ``DatasetQuerySet`` so the queryset helpers work on the default manager too.
    Forward relations and the deletion collector use the unfiltered base manager, so following a
    relation to a private dataset, or cascading a deletion to one, is unaffected.
    """

    def get_queryset(self) -> DatasetQuerySet:
        """Exclude private datasets."""
        queryset: DatasetQuerySet = super().get_queryset()
        return queryset.exclude(visibility=Visibility.PRIVATE)


class Dataset(BaseModel):
    """The unit a portal cites and distributes, optionally within a project.

    Samples and measurements hang beneath a dataset, and ``has_data`` reports whether any do.
    A dataset is private until its visibility is set otherwise: ``objects`` excludes private
    datasets and ``all_objects`` returns every dataset. Deleting its project deletes it too.
    A dataset created with no licence gets the portal's default (``get_default_license_pk``).

    Related records are ``DatasetDescription``, ``DatasetDate``, ``DatasetIdentifier`` and
    ``DatasetLiteratureRelation``, plus ``contributors``, whose roles come from
    ``CONTRIBUTOR_ROLES``.
    """

    CONTRIBUTOR_ROLES = f"{CONTRIBUTOR_ROLES}/dataset"
    DATE_TYPES = f"{DATE_TYPES}/dataset"
    DESCRIPTION_TYPES = f"{DESCRIPTION_TYPES}/dataset"
    IDENTIFIER_TYPES = f"{IDENTIFIER_TYPES}/dataset"
    VISIBILITY_CHOICES = Visibility

    # `objects` is declared first, so Django takes it as `_default_manager`.
    objects = DatasetManager()  # type: ignore[misc]
    all_objects = DatasetQuerySet.as_manager()
    tracker = FieldTracker()

    uuid = ShortUUIDField(
        editable=False,
        unique=True,
        prefix="d",
        verbose_name=_("UUID"),
        help_text=_(
            "A short, unique identifier generated automatically when the "
            "dataset is created. Cannot be edited afterwards."
        ),
    )

    visibility = models.IntegerField(
        _("visibility"),
        choices=VISIBILITY_CHOICES,
        default=VISIBILITY_CHOICES.PRIVATE,
        db_index=True,
        help_text=_("Visibility within the application."),
    )

    published = models.BooleanField(
        _("published"),
        default=False,
        db_index=True,
        help_text=_(
            "Whether the data beneath this dataset may be shown publicly. "
            "Independent of visibility, which governs metadata only. Set in "
            "the Django admin."
        ),
    )

    class ReviewState(models.TextChoices):
        """Where a dataset stands in the checked process that publishes it (FS-016 US-4)."""

        WORKING = "working", _("Working")
        IN_REVIEW = "in_review", _("In review")
        PUBLISHED = "published", _("Published")

    review_state = models.CharField(
        _("review state"),
        max_length=16,
        choices=ReviewState.choices,
        default=ReviewState.WORKING,
        db_index=True,
        help_text=_("Where the dataset stands in the process that publishes it."),
    )

    contributors = GenericRelation(
        "contributors.Contribution", related_query_name="dataset"
    )

    # Not editable: the creator is written server-side only, never through a form, the admin
    # or a serializer field.
    created_by = models.ForeignKey(
        "contributors.Person",
        on_delete=models.SET_NULL,
        related_name="created_datasets",
        verbose_name=_("created by"),
        help_text=_(
            "The user who created this dataset. Left unset if that user's "
            "account has since been removed."
        ),
        null=True,
        blank=True,
        editable=False,
    )
    project = models.ForeignKey(
        "project.Project",
        verbose_name=_("project"),
        help_text=_("The project associated with the dataset."),
        related_name="datasets",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    reference = models.OneToOneField(
        "literature.Item",
        verbose_name=_("Data reference"),
        help_text=_("The data publication associated with this dataset."),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    related_literature: models.ManyToManyField = models.ManyToManyField(
        "literature.Item",
        verbose_name=_("related literature"),
        help_text=_("Any literature that is related to this dataset."),
        through="DatasetLiteratureRelation",
        related_name="related_datasets",
        related_query_name="related_dataset",
        blank=True,
    )
    license = LicenseField(
        null=True,
        blank=True,
        default=get_default_license_pk,
        verbose_name=_("license"),
        help_text=_(
            "The license under which the dataset's data is published. "
            "Defaults to the portal's configured license when none is chosen."
        ),
    )

    _metadata = {
        "title": "name",
        "description": "get_meta_description",
        "type": "research.dataset",
    }

    class Meta:
        verbose_name = _("dataset")
        verbose_name_plural = _("datasets")
        default_related_name = "datasets"
        ordering = ["-modified"]
        indexes = [
            models.Index(fields=["modified"], name="dataset_modified_idx"),
        ]
        permissions = [
            *CORE_PERMISSIONS,
            ("import_data", _("Can import data into dataset")),
            ("can_publish", _("Can publish dataset")),
            ("review_dataset", _("Can review a dataset submitted for publication")),
            ("change_dataset_metadata", _("Can edit dataset metadata")),
            ("change_dataset_settings", _("Can change dataset settings")),
        ]

    @property
    def open_to_everyone(self) -> bool:
        """Whether anyone may open this dataset: it is public and no private project hides it."""
        return self.visibility == Visibility.PUBLIC and (
            self.project is None or self.project.visibility == Visibility.PUBLIC
        )

    @property
    def data_is_public(self) -> bool:
        """Whether this dataset's own flags release its samples and measurements.

        Publishing is meant to make a dataset public, so a published dataset should never be
        private. The two fields are still set separately, so both are checked. A private project
        above still hides the records from anyone without a level, which ``visible_to`` applies.
        """
        return self.visibility == Visibility.PUBLIC and self.published

    def clean(self):
        """Refuse a change of project that would leave the dataset with nobody to manage it."""
        super().clean()
        from fairdm.contrib.contributors.access import RecordAccess

        RecordAccess(self).refuse_move_without_manager("project")

    def get_absolute_url(self):
        """Return the URL of the dataset's registered overview page."""
        return reverse("dataset:overview", kwargs={"uuid": self.uuid})

    @cached_property
    def has_data(self):
        """Return whether the dataset holds any samples or measurements, in a single query.

        Returns:
            True when at least one sample or measurement hangs beneath the dataset.
        """
        sample_pks = self.samples.values("pk")
        measurement_pks = self.measurements.values("pk")
        return sample_pks.union(measurement_pks).exists()

    def spatial_coverage(self, user=None):
        """Return the smallest box holding the locations of the dataset's records the viewer may see.

        Samples count by their own location and measurements by their effective location for the
        viewer, so a measurement placed only by a sample the viewer may not open adds nothing.

        Args:
            user: The viewer, or ``None`` for a visitor who is not signed in.

        Returns:
            A ``Coverage`` in WGS 84 degrees, with ``west`` greater than ``east`` when it crosses
            the 180th meridian, or ``None`` when nothing the viewer may see is located.
        """
        from fairdm.core.measurement.models import Measurement
        from fairdm.core.sample.models import Sample
        from fairdm.utils.location.coverage import spatial_coverage

        samples = Sample.objects.filter(dataset=self).visible_to(user)
        measurements = (
            Measurement.objects.filter(dataset=self)
            .visible_to(user)
            .with_effective_location(user)
        )
        return spatial_coverage(
            (samples, "location"), (measurements, "effective_location")
        )


class DatasetDescription(AbstractDescription):
    """Typed prose about a dataset, at most one description per type.

    Enforced by ``clean()`` and by a database constraint.
    """

    type = ConceptField(
        vocabulary=DESCRIPTION_TYPES,
        collection=f"{DESCRIPTION_TYPES}/dataset",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the description covers, from the dataset description types."),
    )
    related = models.ForeignKey(
        "Dataset",
        verbose_name=_("dataset"),
        help_text=_("The dataset this description belongs to."),
        on_delete=models.CASCADE,
    )

    class Meta(AbstractDescription.Meta):
        indexes = [
            models.Index(fields=["type"], name="dataset_desc_type_idx"),
        ]

    def clean(self):
        """Refuse a second description of a type the dataset already carries."""
        super().clean()
        if self.related_id and self.type_id:
            existing = (
                DatasetDescription.objects.filter(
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
                            "for this dataset."
                        )
                        % {"type": self.type}
                    }
                )


class DatasetDate(AbstractDate):
    """Typed dates marking points in a dataset's life, at most one date per type.

    Enforced by ``clean()`` and by a database constraint. The collection end cannot precede
    the collection start.
    """

    type = ConceptField(
        vocabulary=DATE_TYPES,
        collection=f"{DATE_TYPES}/dataset",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the date marks, from the dataset date types."),
    )
    related = models.ForeignKey(
        "Dataset",
        verbose_name=_("dataset"),
        help_text=_("The dataset this date belongs to."),
        on_delete=models.CASCADE,
    )

    START_TYPE = f"{DATE_TYPES}/collection-start"
    END_TYPE = f"{DATE_TYPES}/collection-end"
    END_BEFORE_START_MESSAGE = _(
        "The dataset's collection end date (%(end)s) cannot be before its collection "
        "start date (%(start)s)."
    )

    class Meta(AbstractDate.Meta):
        indexes = [
            models.Index(fields=["type"], name="dataset_date_type_idx"),
        ]


class DatasetIdentifier(AbstractIdentifier):
    """Typed external identifier naming a dataset outside the portal, at most one per type.

    Enforced by a database constraint. The same value cannot name two records: the
    cross-record check lives in ``AbstractIdentifier.clean()``.
    """

    type = ConceptField(
        vocabulary=IDENTIFIER_TYPES,
        collection=f"{IDENTIFIER_TYPES}/dataset",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("The kind of identifier, from the dataset identifier types."),
    )
    related = models.ForeignKey(
        "Dataset",
        verbose_name=_("dataset"),
        help_text=_("The dataset this identifier belongs to."),
        on_delete=models.CASCADE,
    )


class DatasetTransition(models.Model):
    """One change of a dataset's review state: who made it, when, and why (FS-016 US-4).

    Prototype model. The rebuild decides its name, its place and whether it shares a log with
    the takedown request (FS-016 US-5).
    """

    class Action(models.TextChoices):
        SUBMITTED = "submitted", _("Submitted for review")
        REFUSED = "refused", _("Publish refused")
        APPROVED = "approved", _("Approved and published")
        RETURNED = "returned", _("Returned to the team")

    dataset = models.ForeignKey(
        "Dataset",
        verbose_name=_("dataset"),
        on_delete=models.CASCADE,
        related_name="transitions",
    )
    action = models.CharField(_("action"), max_length=16, choices=Action.choices)
    from_state = models.CharField(_("from"), max_length=16, choices=Dataset.ReviewState.choices)
    to_state = models.CharField(_("to"), max_length=16, choices=Dataset.ReviewState.choices)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("by"),
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
    )
    at = models.DateTimeField(_("when"))
    note = models.TextField(_("reasons"), blank=True)

    class Meta:
        verbose_name = _("dataset state change")
        verbose_name_plural = _("dataset state changes")
        ordering = ["at", "pk"]
