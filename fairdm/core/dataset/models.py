"""Models for datasets and their related descriptions, dates, identifiers and literature links."""

from controlled_vocabularies.fields import ConceptField
from django.conf import settings
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from licensing.fields import LicenseField
from model_utils import FieldTracker
from shortuuid.django_fields import ShortUUIDField

from fairdm.core.portal_ids import portal_id_prefix
from fairdm.db import models
from fairdm.db.indexes import trigram_index
from fairdm.utils.choices import Visibility

from ..abstract import (
    AbstractDate,
    AbstractDescription,
    AbstractIdentifier,
    CheckedIdentifierSave,
    VisibleModel,
    VocabularyGuardedSave,
)
from ..vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
)
from .managers import DatasetManager, DatasetQuerySet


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


class Dataset(VisibleModel):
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
    PARENT_RECORDS = (("project.Project", "project_id"),)

    # `objects` is declared first, so Django takes it as `_default_manager`.
    objects = DatasetManager()  # type: ignore[misc]
    all_objects = DatasetQuerySet.as_manager()
    tracker = FieldTracker()

    uuid = ShortUUIDField(
        editable=False,
        unique=True,
        prefix=portal_id_prefix("dataset.Dataset"),
        verbose_name=_("UUID"),
        help_text=_(
            "A short, unique identifier generated automatically when the "
            "dataset is created. Cannot be edited afterwards."
        ),
    )

    published = models.BooleanField(
        _("published"),
        default=False,
        db_index=True,
        help_text=_(
            "Whether the dataset is published: its samples and measurements are shown "
            "to everyone. Publishing makes the dataset public, and a published dataset "
            "cannot be made private. Set in the Django admin."
        ),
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

    class Meta:
        verbose_name = _("dataset")
        verbose_name_plural = _("datasets")
        default_related_name = "datasets"
        ordering = ["-modified"]
        indexes = [
            models.Index(fields=["modified"], name="dataset_modified_idx"),
            trigram_index("name", "dataset_name_trgm_idx"),
            trigram_index("uuid", "dataset_uuid_trgm_idx"),
        ]
        permissions = [
            ("import_data", _("Can import data into dataset")),
        ]

    @property
    def open_to_everyone(self) -> bool:
        """Whether anyone may open this dataset: it is public, whatever its project."""
        return self.visibility == Visibility.PUBLIC

    @property
    def data_is_public(self) -> bool:
        """Whether this dataset releases its records to everyone: public and published.

        Publishing makes a dataset public, and a published dataset cannot be made
        private. A dataset published before that rule may still be private, so both are
        checked.
        """
        return self.visibility == Visibility.PUBLIC and self.published

    def clean(self):
        """Refuse a published dataset made private, or a move leaving no manager."""
        super().clean()
        from fairdm.contributors.access import RecordAccess

        if self.makes_published_private():
            raise ValidationError({"visibility": self.published_stays_public_message()})
        RecordAccess(self).refuse_move_without_manager("project")

    def makes_published_private(self) -> bool:
        """Say whether this unsaved change makes a published dataset private.

        Returns:
            True when the dataset is published and its visibility has just been set to
            something other than public.
        """
        return (
            self.pk is not None
            and bool(self.tracker.previous("published"))
            and self.tracker.has_changed("visibility")
            and self.visibility != Visibility.PUBLIC
        )

    @staticmethod
    def published_stays_public_message() -> str:
        """The reason given when a published dataset is made private.

        Returns:
            The message, translated.
        """
        return gettext(
            "A published dataset stays public: other people may cite it. "
            "Only a granted "
            "takedown request can withdraw it."
        )

    def save(self, *args, **kwargs):
        """Save the dataset, making it public when it is marked published.

        Args:
            *args: Positional arguments for ``Model.save``.
            **kwargs: Keyword arguments for ``Model.save``.
        """
        if self.published and self.tracker.has_changed("published"):
            self.visibility = Visibility.PUBLIC
            update_fields = kwargs.get("update_fields")
            if update_fields is not None and "visibility" not in update_fields:
                kwargs["update_fields"] = [*update_fields, "visibility"]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        """Return the URL of the dataset's registered overview page."""
        return reverse("dataset:overview", kwargs={"uuid": self.uuid})

    @cached_property
    def has_data(self):
        """Return whether the dataset holds any samples or measurements, in a single query.

        Returns:
            True when at least one sample or measurement hangs beneath the dataset.
        """
        from fairdm.core.measurement.models import Measurement
        from fairdm.core.sample.models import Sample

        sample_pks = Sample.all_objects.filter(dataset=self).values("pk")
        measurement_pks = Measurement.all_objects.filter(dataset=self).values("pk")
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
        from fairdm.location.coverage import spatial_coverage

        samples = Sample.all_objects.filter(dataset=self).visible_to(user)
        measurements = (
            Measurement.all_objects.filter(dataset=self)
            .visible_to(user)
            .with_effective_location(user)
        )
        return spatial_coverage(
            (samples, "location"), (measurements, "effective_location")
        )


class PublishedDatasetProtect(Exception):
    """Raised before a published dataset, or a sample or measurement in one, is deleted.

    Args:
        dataset: The published dataset that blocks the deletion.
        record: The sample or measurement being deleted, or ``None`` when it is the
            dataset.
    """

    def __init__(self, dataset, record=None):
        self.dataset = dataset
        self.record = record
        if record is None:
            message = gettext(
                "A published dataset cannot be deleted: other people may cite it."
            )
        else:
            message = gettext(
                "The samples and measurements of a published dataset cannot be "
                "deleted: "
                "other people may cite them."
            )
        super().__init__(message)


class DatasetDescription(VocabularyGuardedSave, AbstractDescription):
    """Typed prose about a dataset, at most one description per type.

    A database constraint enforces it, and ``clean()`` names the type in the error a
    form shows.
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


class DatasetDate(VocabularyGuardedSave, AbstractDate):
    """Typed dates marking points in a dataset's life, at most one date per type.

    A database constraint enforces it, and a form reports a second one as a
    validation error.
    The collection end cannot precede the collection start.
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


class DatasetIdentifier(
    VocabularyGuardedSave, CheckedIdentifierSave, AbstractIdentifier
):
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

    class Meta(AbstractIdentifier.Meta):
        indexes = [trigram_index("value", "dataset_ident_trgm_idx")]
