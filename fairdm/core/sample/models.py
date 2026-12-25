"""Models for samples and their related descriptions, dates, identifiers and relations."""

import re

from controlled_vocabularies.fields import ConceptField
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.gis.db.models import PointField
from django.core.exceptions import ValidationError
from django.db import models as django_models
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils.functional import classproperty
from django.utils.translation import gettext_lazy as _
from polymorphic.managers import PolymorphicManager
from shortuuid.django_fields import ShortUUIDField

from fairdm.db import models
from fairdm.db.indexes import trigram_index
from fairdm.utils.location.db import geography_index, location_constraints

from ..abstract import (
    AbstractDate,
    AbstractDescription,
    AbstractIdentifier,
    BasePolymorphicModel,
)
from ..utils import CORE_PERMISSIONS
from ..vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
    IGSN,
    SAMPLE_STATUS,
    SAMPLE_STATUS_UNKNOWN,
)
from .managers import SampleQuerySet

BASE_SAMPLE_ERROR = _(
    "Cannot create base Sample instances directly. Please use a specific sample type subclass."
)

# An IGSN is now an ordinary DataCite DOI with no shared prefix and no suffix grammar, so a
# prefix-anchored regex is wrong. Normalise the common display forms, then accept any DataCite
# DOI or the legacy pre-2023 handle. Case and the suffix are never constrained.
IGSN_DISPLAY_PREFIXES = (
    "https://doi.org/",
    "http://doi.org/",
    "https://igsn.org/",
    "hdl.handle.net/",
    "doi:",
    "igsn:",
)
IGSN_DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)
IGSN_LEGACY_HANDLE_PATTERN = re.compile(r"^10273/\S+$", re.IGNORECASE)


class Sample(BasePolymorphicModel):
    """A physical or digital object that is part of a dataset.

    A polymorphic model: domain-specific sample types inherit from this base. The base ``Sample``
    itself cannot be saved.

    Attributes:
        CONTRIBUTOR_ROLES: The roles a contributor can hold on a sample.
        DATE_TYPES: The date types a sample can carry.
        DESCRIPTION_TYPES: The description types a sample can carry.
        dataset: The dataset this sample belongs to.
        uuid: Unique short identifier with an ``s`` prefix.
        local_id: The creator's own identifier for the sample within its dataset.
        status: The sample's custody status, such as available or destroyed.
        location: The point where the sample was taken, in WGS 84.
        location_elevation: Metres above mean sea level.
        location_uncertainty: Metres within which the true place lies.
        contributors: Generic relation to contributor records.
        related: Samples related through ``SampleRelation``.
        objects: The manager, with the ``SampleQuerySet`` helpers.
    """

    CONTRIBUTOR_ROLES = f"{CONTRIBUTOR_ROLES}/sample"
    DATE_TYPES = f"{DATE_TYPES}/sample"
    DESCRIPTION_TYPES = f"{DESCRIPTION_TYPES}/sample"

    dataset = models.ForeignKey(
        "dataset.Dataset",
        verbose_name=_("dataset"),
        help_text=_("The original dataset this sample first appeared in."),
        related_name="samples",
        on_delete=models.CASCADE,
    )

    uuid = ShortUUIDField(
        editable=False,
        unique=True,
        prefix="s",
        verbose_name=_("UUID"),
        help_text=_(
            "A unique identifier generated automatically when the sample is created. It cannot "
            "be edited."
        ),
    )
    local_id = models.CharField(
        _("Local ID"),
        max_length=255,
        help_text=_(
            "An alphanumeric identifier used by the creator/s to identify the sample within the context of a specific dataset"
        ),
        null=True,
        blank=True,
    )
    status = ConceptField(
        verbose_name=_("status"),
        help_text=_("The current custody status of the physical specimen."),
        vocabulary=SAMPLE_STATUS,
        default=SAMPLE_STATUS_UNKNOWN,
        related_name="+",
    )

    location = PointField(
        srid=4326,
        verbose_name=_("location"),
        help_text=_("Where the record is, as a point in WGS 84."),
        null=True,
        blank=True,
    )
    location_elevation = models.FloatField(
        verbose_name=_("elevation"),
        help_text=_(
            "Metres above mean sea level, and a negative number below it. Needs a location."
        ),
        null=True,
        blank=True,
    )
    location_uncertainty = models.FloatField(
        verbose_name=_("uncertainty"),
        help_text=_(
            "The distance in metres from the location within which the true place lies. "
            "Needs a location."
        ),
        null=True,
        blank=True,
    )

    contributors = GenericRelation("contributors.Contribution")

    related = models.ManyToManyField(
        "self",
        verbose_name=_("related samples"),
        help_text=_("The samples this sample is related to, such as its parent."),
        through="SampleRelation",
        symmetrical=False,
        related_name="related_from",
        blank=True,
    )

    objects = PolymorphicManager.from_queryset(SampleQuerySet)()  # type: ignore[assignment,misc]

    class Meta:
        verbose_name = _("sample")
        verbose_name_plural = _("samples")
        ordering = ["added"]
        default_related_name = "samples"
        indexes = [
            models.Index(fields=["modified"], name="sample_modified_idx"),
            trigram_index("name", "sample_name_trgm_idx"),
            trigram_index("local_id", "sample_lid_trgm_idx"),
            trigram_index("uuid", "sample_uuid_trgm_idx"),
            geography_index("sample_location_geog_idx"),
        ]
        constraints = location_constraints()
        permissions = [
            *CORE_PERMISSIONS,
            ("import_data", _("Can import sample data")),
        ]

    def __str__(self):
        """Use the sample's name."""
        return f"{self.name}"

    def clean(self):
        """Refuse a bare ``Sample``, and a change of dataset that leaves nobody to manage it."""
        super().clean()
        from fairdm.contrib.contributors.access import RecordAccess

        RecordAccess(self).refuse_move_without_manager("dataset")

        # Forms and the admin call full_clean() before save(), so a bare Sample becomes a
        # validation error there rather than the server error the pre_save guard raises.
        if self.__class__ == Sample:
            raise ValidationError(BASE_SAMPLE_ERROR)

    def get_absolute_url(self):
        """Return the URL of the sample's overview page."""
        from django.urls import reverse

        return reverse("sample:overview", kwargs={"uuid": self.uuid})

    def get_all_relationships(self):
        """Return every relation in which this sample is the source or the target.

        Returns:
            A queryset of ``SampleRelation`` objects involving this sample.
        """
        return SampleRelation.objects.filter(
            django_models.Q(source=self) | django_models.Q(target=self)
        )

    def get_related_samples(self, relationship_type=None):
        """Return every sample related to this sample, as source or target.

        Args:
            relationship_type: Only follow relations of this type, such as ``"child_of"``.

        Returns:
            A queryset of the related samples, excluding this one.
        """
        relationships = self.get_all_relationships()

        if relationship_type:
            relationships = relationships.filter(type=relationship_type)

        related_ids = set()
        for rel in relationships:
            if rel.source_id != self.id:
                related_ids.add(rel.source_id)
            if rel.target_id != self.id:
                related_ids.add(rel.target_id)

        return Sample.objects.filter(id__in=related_ids)

    def get_children(self):
        """Return the samples that are children of this one.

        Returns:
            A queryset of samples with a ``child_of`` relation whose target is this sample.
        """
        child_ids = SampleRelation.objects.filter(
            target=self, type="child_of"
        ).values_list("source_id", flat=True)
        return Sample.objects.filter(id__in=child_ids)

    def get_parents(self):
        """Return the samples that are parents of this one.

        Returns:
            A queryset of samples that are the target of a ``child_of`` relation whose source is
            this sample.
        """
        parent_ids = SampleRelation.objects.filter(
            source=self, type="child_of"
        ).values_list("target_id", flat=True)
        return Sample.objects.filter(id__in=parent_ids)

    def get_descendants(self, depth=None):
        """Return the descendants of this sample, optionally to a depth limit.

        Delegates to ``SampleQuerySet.get_descendants``, the single traversal implementation.

        Args:
            depth: The maximum depth to traverse. ``None`` is unlimited, 1 is direct children only,
                2 includes grandchildren, and so on.

        Returns:
            A queryset of the descendant samples within the depth limit.
        """
        return Sample.objects.get_descendants(self, max_depth=depth)

    def get_ancestors(self, depth=None):
        """Return the ancestors of this sample, optionally to a depth limit.

        Delegates to ``SampleQuerySet.get_ancestors``, the single traversal implementation.

        Args:
            depth: The maximum depth to traverse. ``None`` is unlimited, 1 is direct parents only,
                2 includes grandparents, and so on.

        Returns:
            A queryset of the ancestor samples within the depth limit.
        """
        return Sample.objects.get_ancestors(self, max_depth=depth)

    @classproperty
    def type_of(self):
        """Return the base Sample class for polymorphic queries."""
        return Sample


@receiver(pre_save, sender=Sample)
def block_base_sample_creation(sender, instance, **kwargs):
    """Refuse to save a bare ``Sample`` row, by any route.

    Scoped to ``sender=Sample`` because a subclass instance sends its own class, so this never
    fires for a registered sample type. ``pre_save`` also covers fixture loading, and it cannot
    fire on the framework's own read path, where django-polymorphic never saves base instances.
    ``Sample.clean()`` stays alongside so forms and the admin raise a validation error instead.

    Args:
        sender: The model class being saved.
        instance: The instance being saved.
        **kwargs: Additional signal arguments.

    Raises:
        ValidationError: Always, since a bare ``Sample`` cannot be saved.
    """
    raise ValidationError(BASE_SAMPLE_ERROR)


class SampleDescription(AbstractDescription):
    """Typed free-text description of a sample."""

    type = ConceptField(
        vocabulary=DESCRIPTION_TYPES,
        collection=f"{DESCRIPTION_TYPES}/sample",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the description covers, from the sample description types."),
    )
    related = models.ForeignKey(
        "Sample",
        verbose_name=_("sample"),
        help_text=_("The sample this description belongs to."),
        on_delete=models.CASCADE,
    )


class SampleDate(AbstractDate):
    """Typed date on a sample."""

    type = ConceptField(
        vocabulary=DATE_TYPES,
        collection=f"{DATE_TYPES}/sample",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("What the date marks, from the sample date types."),
    )
    related = models.ForeignKey(
        "Sample",
        verbose_name=_("sample"),
        help_text=_("The sample this date belongs to."),
        on_delete=models.CASCADE,
    )


class SampleIdentifier(AbstractIdentifier):
    """Typed external identifier of a sample, from the sample identifier collection (IGSN and DOI)."""

    type = ConceptField(
        vocabulary=IDENTIFIER_TYPES,
        collection=f"{IDENTIFIER_TYPES}/sample",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("The kind of identifier, from the sample identifier types."),
    )
    related = models.ForeignKey(
        "Sample",
        verbose_name=_("sample"),
        help_text=_("The sample this identifier belongs to."),
        on_delete=models.CASCADE,
    )

    class Meta(AbstractIdentifier.Meta):
        indexes = [trigram_index("value", "sample_ident_trgm_idx")]

    def clean(self):
        """Refuse an invalid IGSN."""
        # The IGSN check runs first because it normalises `self.value`, and the uniqueness check
        # in `super().clean()` compares it exactly. Two display variants would otherwise both pass.
        if self.type_id == IGSN and self.value:
            self._validate_igsn_format()

        super().clean()

    def _validate_igsn_format(self):
        """Normalise and validate ``self.value`` as an IGSN.

        Strips the display prefixes an IGSN is commonly pasted with, then accepts any DataCite DOI
        or the legacy pre-2023 handle, case-insensitively.

        Returns:
            None once the value is valid.

        Raises:
            ValidationError: The value is neither a DataCite DOI nor a legacy IGSN handle.
        """
        normalised = self.value
        for prefix in IGSN_DISPLAY_PREFIXES:
            if normalised.lower().startswith(prefix.lower()):
                normalised = normalised[len(prefix) :]
                break
        self.value = normalised

        if IGSN_DOI_PATTERN.match(normalised) or IGSN_LEGACY_HANDLE_PATTERN.match(
            normalised
        ):
            return

        raise ValidationError(
            {
                "value": _(
                    "'%(value)s' is not a valid IGSN. Expected a DataCite DOI "
                    "(e.g. 10.60516/AU1101) or a legacy IGSN handle "
                    "(e.g. 10273/BGRB5054RX05201)."
                )
                % {"value": self.value}
            }
        )


class SampleRelation(models.Model):
    """Typed relationship between two samples, such as parent and child.

    A sample cannot relate to itself, and A to B and B to A with the same type is refused. The
    ``unique_together`` constraint on source, target and type prevents duplicate links.

    Attributes:
        RELATION_TYPES: The relationship types offered.
        type: The type of relationship, such as ``child_of``.
        source: The sample initiating the relationship.
        target: The sample being related to.
        added: Unused, as the model records no creation time.
        modified: Unused, as the model records no modification time.
    """

    RELATION_TYPES = [
        ("child_of", _("child of")),
    ]
    type = models.CharField(
        max_length=255,
        verbose_name=_("type"),
        help_text=_("How the source sample relates to the target sample."),
        choices=RELATION_TYPES,
    )
    source = models.ForeignKey(
        "Sample",
        verbose_name=_("source"),
        help_text=_("The sample the relationship starts from."),
        related_name="related_samples",
        on_delete=models.CASCADE,
    )
    target = models.ForeignKey(
        "Sample",
        verbose_name=_("target"),
        help_text=_("The sample the relationship points to."),
        related_name="related_to",
        on_delete=models.CASCADE,
    )
    added = None
    modified = None

    class Meta:
        unique_together = [("source", "target", "type")]
        verbose_name = _("sample relationship")
        verbose_name_plural = _("sample relationships")

    def __str__(self):
        """Show the source, the relationship type and the target."""
        return f"{self.source} {self.type} {self.target}"

    def _refuse_self_reference_and_loop(self):
        """Raise if this relationship is a self-reference or a two-step loop.

        Both ``clean()`` and ``save()`` call this, so the refusal holds when saved directly.

        Raises:
            ValidationError: The sample relates to itself, or the reverse relationship exists.
        """
        if self.source_id and self.target_id and self.source_id == self.target_id:
            raise ValidationError(_("Sample cannot relate to itself"))

        if self.source_id and self.target_id and self.type:  # noqa: SIM102
            if (
                SampleRelation.objects.filter(
                    source_id=self.target_id, target_id=self.source_id, type=self.type
                )
                .exclude(pk=self.pk)
                .exists()
            ):
                raise ValidationError(
                    _(
                        f"Circular relationship detected: {self.target} already "
                        f"has {self.type} relationship to {self.source}"
                    )
                )

    def clean(self):
        """Refuse a self-reference or a two-step loop."""
        self._refuse_self_reference_and_loop()

    def save(self, *args, **kwargs):
        """Refuse a self-reference or a two-step loop even when saved directly."""
        # `objects.create()` and a bare `.save()` skip `clean()`. Duplicate links are left to the
        # `unique_together` constraint.
        self._refuse_self_reference_and_loop()
        super().save(*args, **kwargs)
