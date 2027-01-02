"""Abstract base models shared by the core records and their related rows."""

import re
from html import unescape
from typing import Any

from controlled_vocabularies.fields import MultiConceptField
from controlled_vocabularies.models import Record
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.gis.db.models import PointField
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import transaction
from django.db.models import Manager, Model, QuerySet
from django.urls import NoReverseMatch, reverse
from django.utils.functional import Promise, cached_property
from django.utils.html import strip_tags
from django.utils.text import Truncator, capfirst
from django.utils.translation import gettext_lazy as _
from easy_thumbnails.fields import ThumbnailerImageField
from partial_dates import Relation
from taggit.managers import TaggableManager

from fairdm.contributors.choices import IdentifierLookup
from fairdm.core.identifiers import normalise_identifier, validate_identifier
from fairdm.db import models
from fairdm.db.fields import PartialDateField
from fairdm.db.models import PolymorphicModel
from fairdm.models import TaggedItem
from fairdm.utils import default_image_path
from fairdm.utils.choices import Visibility
from fairdm.utils.markdown import markdownify
from fairdm.utils.models import PolymorphicMixin

from .vocabularies import ABSTRACT, ISNI, collection_members


class BaseModel(models.Model):
    """Abstract base for the core records: image, name, keywords, tags and options.

    Attributes:
        PARENT_RECORDS: The records above this kind that a credit also holds it on, as
            ``(model label, lookup)`` pairs: the model's label and the lookup from this
            kind to the parent's primary key. None for a kind with nothing above it.
    """

    PARENT_RECORDS: tuple[tuple[str, str], ...] = ()

    image = ThumbnailerImageField(
        verbose_name=_("image"),
        help_text=_("A picture that represents the record on its page and in lists."),
        blank=True,
        null=True,
        upload_to=default_image_path,
        resize_source={"size": (2400, 1600), "crop": False},
    )
    name = models.CharField(
        _("name"),
        max_length=300,
        db_index=True,
        help_text=_("The name the record is listed and linked under."),
    )

    keywords = MultiConceptField(
        verbose_name=_("keywords"),
        help_text=_("Controlled keywords for discoverability"),
        blank=True,
    )
    tags = TaggableManager(through=TaggedItem, blank=True)

    options = models.JSONField(
        verbose_name=_("options"),
        help_text=_("Settings a portal stores on the record for its own use."),
        null=True,
        blank=True,
    )
    contributors = GenericRelation(
        "contributors.Contribution", related_query_name="%(class)s"
    )

    class Meta:
        abstract = True

    def __str__(self):
        """Use the record's name."""
        return f"{self.name}"

    def is_visible_to(self, user) -> bool:
        """Say whether a user may see this record, on its page and wherever listed.

        The one answer every surface gives: the record is released to everyone
        (``open_to_everyone``), or the record's kind's ``all_objects.visible_to(user)``
        holds it.

        Args:
            user: The user, or ``None`` or an anonymous user for a visitor.

        Returns:
            True when the user may see the record.
        """
        if getattr(self, "open_to_everyone", False):
            return True
        model: Any = getattr(self, "type_of", None) or type(self)
        return bool(model.all_objects.visible_to(user).filter(pk=self.pk).exists())

    @property
    def icon(self):
        """Return the icon name for the model."""
        if hasattr(self, "polymorphic_model_marker"):
            return self.type_of._meta.model_name
        return self._meta.model_name

    @property
    def title(self):
        """Return the record's name as its title."""
        return self.name

    def get_non_polymorphic_instance(self):
        """Return the non-polymorphic version of this instance, or the instance itself if it is not polymorphic.

        Returns:
            The non-polymorphic instance.
        """
        from .utils import get_non_polymorphic_instance

        return get_non_polymorphic_instance(self)

    def get_api_route_name(self):
        """Return the name of the route that serves this record in the API.

        Returns:
            The route name in the ``api`` namespace.
        """
        return f"api:{self._meta.model_name}-detail"

    def get_api_url(self):
        """Return the address of the record in the API.

        Returns:
            The address, or ``None`` when the record's class has no API route.
        """
        try:
            return reverse(self.get_api_route_name(), kwargs={"uuid": self.uuid})
        except NoReverseMatch:
            return None

    def add_contributor(self, contributor, with_roles=None):
        """Credit a contributor on this object under the given roles.

        The credit is made through ``Crediting.credit``. A contributor holds one credit
        per object, so crediting the same contributor again adds the new roles to the
        credit already recorded. A person credited for the first time starts at the view
        level, and an organization holds no level.

        Args:
            contributor: The contributor to credit.
            with_roles: Addresses of the contributor role concepts to add to the credit.

        Returns:
            The contributor's credit on this object.

        Raises:
            ValidationError: When ``Crediting.credit`` refuses: a superuser, the account
                that stands for visitors, or a role this kind of record does not offer.
        """
        from fairdm.contributors.services.crediting import Crediting

        return Crediting(self).credit(contributor, roles=with_roles or ())

    def is_contributor(self, user):
        """Return whether the user is credited as a contributor.

        Args:
            user: The user to look for.

        Returns:
            True when the user has a credit on this object.
        """
        return self.contributors.filter(contributor=user).exists()

    def get_abstract(self):
        """Return the Abstract description, or ``None``.

        Returns:
            The description of the abstract type, if the record has one.
        """
        # Filtering a related manager always queries, even when prefetched. `all()` reads the
        # prefetch cache, so a list page does not cost one query per record.
        for description in self.descriptions.all():
            if description.type_id == ABSTRACT:
                return description
        return None

    def get_abstract_summary(self):
        """Return the abstract as a bounded run of plain text, or ``""``.

        ``AbstractDescription.value`` is markdown, so a template that prints it
        directly shows the reader ``##`` and ``**``. This renders it through the
        portal's sanitising renderer, drops the tags, collapses whitespace and
        caps the result at 400 characters so one long abstract cannot set the
        height of a card.

        Returns:
            Plain text, not markup. The template layer escapes it like any
            other string, so never mark it safe.
        """
        abstract = self.get_abstract()
        if not abstract or not abstract.value:
            return ""
        html = markdownify(abstract.value)
        # A heading has no terminal punctuation, so stripping tags would run it into the next paragraph.
        html = re.sub(r"</h[1-6]>", " — ", html, flags=re.IGNORECASE)
        # `strip_tags` leaves entities behind, and the summary is escaped again on output.
        text = unescape(strip_tags(html))
        return Truncator(" ".join(text.split())).chars(400, truncate="…")

    def get_meta_description(self):
        """Return the Abstract's full text for the page meta description, or ``None``.

        Unlike ``get_abstract_summary()``, the text is not truncated (#331).

        Returns:
            The abstract's value, if the record has an abstract.
        """
        abstract = self.get_abstract()
        if abstract:
            return abstract.value
        else:
            return None

    @cached_property
    def get_descriptions(self):
        """Return the record's descriptions as a list, cached on first access.

        Returns:
            The list of descriptions.
        """
        descriptions = list(self.descriptions.all())
        return descriptions

    def verbose_name(self):
        """Return the model's singular verbose name.

        Returns:
            The verbose name from the model options.
        """
        return self._meta.verbose_name

    def verbose_name_plural(self):
        """Return the model's plural verbose name.

        Returns:
            The plural verbose name from the model options.
        """
        return self._meta.verbose_name_plural


class LocatedModel(Model):
    """Abstract base for records that can be placed on a map: samples and measurements.

    It declares the three location fields only. The two check constraints and the
    geography index go in each concrete model's own ``Meta``
    (``location_constraints()`` and ``geography_index()`` in
    ``fairdm.location.db``). A sample type that declares no ``Meta`` of its own
    inherits the nearest abstract base's ``Meta``, and constraints there would land on
    a table without the columns.

    Attributes:
        location: The point where the record is, in WGS 84.
        location_elevation: Metres above mean sea level.
        location_uncertainty: Metres within which the true place lies.
    """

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
            "Metres above mean sea level, and a negative number below it. "
            "Needs a location."
        ),
        null=True,
        blank=True,
    )
    location_uncertainty = models.FloatField(
        verbose_name=_("uncertainty"),
        help_text=_(
            "The distance in metres from the location within which the true place "
            "lies. Needs a location."
        ),
        null=True,
        blank=True,
    )

    class Meta:
        abstract = True


class VisibleModel(BaseModel):
    """Abstract base for the records with their own visibility: projects and datasets.

    Attributes:
        VISIBILITY_CHOICES: The values ``visibility`` takes.
        visibility: Who may see the record's metadata. A record is private until it
            is set otherwise.
        created_by: The person who created the record, set by the server and never
            editable.
    """

    VISIBILITY_CHOICES = Visibility

    visibility = models.IntegerField(
        _("visibility"),
        choices=VISIBILITY_CHOICES,
        default=VISIBILITY_CHOICES.PRIVATE,
        db_index=True,
        help_text=_("Whether the record is private to its team or public."),
    )
    # Not editable: the creator is written server-side only, never through a form, the
    # admin or a serializer field.
    created_by = models.ForeignKey(
        "contributors.Person",
        on_delete=models.SET_NULL,
        related_name="created_%(class)ss",
        verbose_name=_("created by"),
        help_text=_(
            "The user who created this record. Left unset if that user's account has "
            "since been removed."
        ),
        null=True,
        blank=True,
        editable=False,
    )

    class Meta:
        abstract = True

    def delete(self, *args, **kwargs):
        """Delete the record in its own savepoint.

        Deleting a published dataset, or a project with public datasets, is refused
        from a ``pre_delete`` receiver. The savepoint keeps a transaction that catches
        the refusal usable.
        """
        with transaction.atomic():
            return super().delete(*args, **kwargs)


# PolymorphicModel must be listed first, or polymorphic behaviour breaks across
# relations and queries.
class BasePolymorphicModel(  # type: ignore[misc]
    PolymorphicMixin, PolymorphicModel, BaseModel
):
    """Abstract base for the polymorphic core records (samples and measurements).

    Attributes:
        dataset: The dataset the record belongs to.
        local_id: The creators' own identifier for the record within its dataset.
        PARENT_RECORDS: The dataset, and the project above it.
    """

    PARENT_RECORDS = (
        ("dataset.Dataset", "dataset_id"),
        ("project.Project", "dataset__project_id"),
    )

    @classmethod
    def base_row_error(cls):
        """Return the error for saving a bare ``Sample`` or ``Measurement`` row.

        Returns:
            A ``ValidationError`` naming the model.
        """
        name = cls.__name__
        return ValidationError(BASE_RECORD_ERROR % {"name": name, "kind": name.lower()})

    @classmethod
    def typed_row_error(cls):
        """Return the error for bulk-creating a typed base row with no child row.

        Returns:
            A ``ValidationError`` naming the model.
        """
        name = cls.__name__
        return ValidationError(TYPED_ROW_ERROR % {"name": name, "kind": name.lower()})

    dataset = models.ForeignKey(
        "dataset.Dataset",
        verbose_name=_("dataset"),
        help_text=_("The dataset this record belongs to."),
        related_name="%(class)ss",
        on_delete=models.CASCADE,
    )
    local_id = models.CharField(
        _("Local ID"),
        max_length=255,
        help_text=_(
            "An alphanumeric identifier the creators use for this record within its "
            "dataset."
        ),
        null=True,
        blank=True,
        db_index=True,
    )

    @property
    def open_to_everyone(self) -> bool:
        """Whether anyone may see this record: its dataset is public and published."""
        return bool(self.dataset.data_is_public)

    def get_api_route_name(self):
        """Return the route of the record's own type: ``samples-<plural name>``.

        A measurement type is served under ``measurements-<plural name>``.

        Returns:
            The route name in the ``api`` namespace.
        """
        from fairdm.api.endpoints import model_to_slug

        model = self.get_real_instance_class() or type(self)
        return f"api:{self.type_of._meta.model_name}s-{model_to_slug(model)}-detail"

    def get_absolute_url(self):
        """Return the URL of the record's overview page."""
        type_of = self.type_of.__name__.lower()
        return reverse(f"{type_of}:overview", kwargs={"uuid": self.uuid})

    class Meta:
        abstract = True


BASE_RECORD_ERROR = _(
    "Cannot create base %(name)s instances directly. Please use a specific %(kind)s "
    "type subclass."
)

TYPED_ROW_ERROR = _(
    "Cannot bulk-create %(name)s rows that name a %(kind)s type: each would have no "
    "row for that type's own fields. Pass child_rows_follow=True when the type's rows "
    "are inserted straight after."
)


class GenericModelQuerySet(QuerySet):
    """QuerySet for GenericModel subclasses that provides vocabulary-based ordering."""

    def in_order(self):
        """Order the rows by the order of the collection their ``type`` field offers.

        Rows whose type is not in the collection sort to the end.

        Returns:
            A list of instances in the collection's order.

        Example:
            # Get dataset descriptions in vocabulary order
            dataset.descriptions.in_order()

            # Chain with other queryset methods
            dataset.descriptions.filter(type__in=[ABSTRACT, METHODS]).in_order()
        """
        order = [concept.uri for concept in self.model.get_type_concepts()]

        def sort_key(item):
            try:
                return order.index(item.type_id)
            except ValueError:
                return len(order)

        return sorted(self, key=sort_key)


class GenericModelManager(Manager):
    """Manager for GenericModel subclasses."""

    def get_queryset(self):
        """Return a ``GenericModelQuerySet``."""
        return GenericModelQuerySet(self.model, using=self._db)

    def in_order(self):
        """Return every object in the order of the collection its ``type`` field offers.

        Returns:
            A list of instances in the collection's order.
        """
        return self.get_queryset().in_order()


class GenericModel(Model):
    """Abstract base for the typed rows attached to a record, such as descriptions and dates.

    Each concrete subclass declares ``type`` as a ``ConceptField`` restricted to the
    collection of the vocabulary that its kind of record uses.
    """

    objects = GenericModelManager()

    class Meta:
        abstract = True

    @classmethod
    def get_type_concepts(cls):
        """Return the concepts the ``type`` field offers, in its collection's order.

        Returns:
            A list of ``controlled_vocabularies.Record`` concepts.
        """
        return collection_members(cls._meta.get_field("type").collection)

    def __str__(self):
        """Show the type and value."""
        return f"{self.type}: {self.value}"

    def __repr__(self):
        """Wrap the string form in angle brackets."""
        return f"<{self}>"

    def verbose_name(self):
        """Return the model's singular verbose name.

        Returns:
            The verbose name from the model options.
        """
        return self._meta.verbose_name

    def verbose_name_plural(self):
        """Return the model's plural verbose name.

        Returns:
            The plural verbose name from the model options.
        """
        return self._meta.verbose_name_plural


# Roughly 3,000 words: several times any real abstract, but stops a pasted thesis chapter (#329).
DESCRIPTION_MAX_LENGTH = 20000


class VocabularyGuardedSave:
    """Refuse a ``type`` outside the record's own collection, even on a direct save.

    A concept field checks its collection only in ``full_clean()``, which a manager's
    ``create()``, an import and a bare ``save()`` never call. Every typed row of a
    project, dataset, sample and measurement carries this mixin, before its abstract
    base.
    """

    def save(self, *args, **kwargs):
        """Refuse a ``type`` that is not in the collection, then save."""
        restriction = self._meta.get_field("type").get_limit_choices_to()
        if not Record.objects.filter(restriction, uri=self.type_id).exists():
            record = self._meta.get_field("related").related_model._meta.verbose_name
            raise ValidationError(
                {
                    "type": _("'%(type)s' is not a valid %(record)s %(noun)s type.")
                    % {
                        "type": self.type_id,
                        "record": capfirst(record),
                        "noun": self.VOCABULARY_NOUN,
                    }
                }
            )
        super().save(*args, **kwargs)


class CheckedIdentifierSave:
    """Normalise a record's identifier and refuse one in use, however it is saved.

    An import, the API and a script save without calling ``clean()``. The identifiers of
    projects, datasets, samples and measurements carry this mixin, before their abstract
    base.
    """

    def save(self, *args, **kwargs):
        """Normalise the value, refuse it when another identifier has it, then save.

        Raises:
            ValidationError: Another identifier, of any kind of record, has this value.
        """
        if self.type_id and self.value:
            self.value = normalise_identifier(self.type_id, self.value)
        self.refuse_value_in_use()
        super().save(*args, **kwargs)


class AbstractDescription(GenericModel):
    """Abstract base for a typed free-text description of a record.

    Attributes:
        VOCABULARY_NOUN: The noun in "'x' is not a valid Sample <noun> type."
    """

    VOCABULARY_NOUN = _("description")

    value = models.TextField(
        _("description"),
        help_text=_("The description, written as plain text or Markdown."),
        validators=[MaxLengthValidator(DESCRIPTION_MAX_LENGTH)],
    )

    class Meta:
        abstract = True
        verbose_name = _("description")
        verbose_name_plural = _("descriptions")
        default_related_name = "descriptions"
        constraints = [
            models.UniqueConstraint(
                fields=["related", "type"],
                name="%(class)s_unique_type",
            ),
        ]


class AbstractDate(GenericModel):
    """Abstract base for a typed partial date on a record.

    A subclass that names a start type and an end type also refuses an end that precedes
    the start. It sets ``START_TYPE``, ``END_TYPE`` and ``END_BEFORE_START_MESSAGE``, a
    message with ``%(start)s`` and ``%(end)s`` placeholders for the two dates.

    Attributes:
        VOCABULARY_NOUN: The noun in "'x' is not a valid Sample <noun> type."
    """

    VOCABULARY_NOUN = _("date")

    START_TYPE: str | None = None
    END_TYPE: str | None = None
    END_BEFORE_START_MESSAGE: str | Promise | None = None

    value = PartialDateField(
        _("date"),
        help_text=_("The date, as precise as you know it: a year, a month or a day."),
    )

    class Meta:
        abstract = True
        verbose_name = _("date")
        verbose_name_plural = _("dates")
        ordering = ["value"]
        default_related_name = "dates"
        constraints = [
            models.UniqueConstraint(
                fields=["related", "type"],
                name="%(class)s_unique_type",
            ),
        ]

    def clean(self):
        """Refuse an end date that precedes the start date."""
        super().clean()

        # Start and end are separate rows, so the rule compares against the sibling row.
        if None in (self.START_TYPE, self.END_TYPE, self.END_BEFORE_START_MESSAGE):
            return
        if not self.related_id or not self.value:
            return

        if self.type_id == self.START_TYPE:
            start_value, end_value = self.value, self._sibling_value(self.END_TYPE)
        elif self.type_id == self.END_TYPE:
            start_value, end_value = self._sibling_value(self.START_TYPE), self.value
        else:
            return

        if start_value is None or end_value is None:
            return

        if end_value.relation_to(start_value) is Relation.BEFORE:
            raise ValidationError(
                {
                    "value": self.END_BEFORE_START_MESSAGE
                    % {"start": start_value, "end": end_value}
                }
            )

    def _sibling_value(self, type_):
        """Return the value of this record's other date of `type_`, if any."""
        queryset = type(self)._default_manager.filter(
            related_id=self.related_id, type=type_
        )
        if self.pk:
            queryset = queryset.exclude(pk=self.pk)
        sibling = queryset.first()
        return sibling.value if sibling else None


class AbstractIdentifier(GenericModel):
    """An external identifier attached to a record.

    ``value`` carries ``unique=True``, which is a per-table constraint: since this model is
    abstract, each concrete subclass (dataset, project, sample, measurement) gets its own
    index, so the same value could otherwise name two different kinds of record at once.
    ``clean()`` closes that gap by checking the value against every concrete subclass, not
    only the one being validated. The identifiers of records also run the check on
    ``save()`` (``CheckedIdentifierSave``).

    Attributes:
        VOCABULARY_NOUN: The noun in "'x' is not a valid Sample <noun> type."
    """

    VOCABULARY_NOUN = _("identifier")

    value = models.CharField(
        _("identifier"),
        max_length=255,
        db_index=True,
        unique=True,
        help_text=_("The identifier as the issuing service writes it."),
    )

    class Meta:
        abstract = True
        verbose_name = _("identifier")
        verbose_name_plural = _("identifiers")
        default_related_name = "identifiers"
        constraints = [
            models.UniqueConstraint(
                fields=["related", "type"],
                name="%(class)s_unique_type",
            ),
        ]
        verbose_name_plural = _("identifiers")
        default_related_name = "identifiers"

    def clean(self):
        """Refuse a value in the wrong form for its type, or one already in use."""
        # The value is normalised before the uniqueness check, which compares it
        # exactly: two display variants of one identifier would otherwise both pass.
        if self.type_id and self.value:
            self.value = normalise_identifier(self.type_id, self.value)
            try:
                validate_identifier(self.type_id, self.value)
            except ValidationError as error:
                raise ValidationError({"value": error}) from error
        super().clean()
        self.refuse_value_in_use()

    def refuse_value_in_use(self):
        """Raise if any identifier of any kind of record already has this value."""
        if not self.value:
            return
        for model in AbstractIdentifier.__subclasses__():
            queryset = model.objects.filter(value=self.value)
            if model is type(self) and self.pk:
                queryset = queryset.exclude(pk=self.pk)
            if queryset.exists():
                raise ValidationError(
                    {
                        "value": _("The identifier '%(value)s' is already in use.")
                        % {"value": self.value}
                    }
                )

    def get_root_url(self):
        """Return the base URL of the identifier's resolver.

        Returns:
            The resolver URL registered for the identifier's type, or None when it has none.
        """
        return IdentifierLookup.get(self.type_id)

    def get_absolute_url(self):
        """Return the URL of the identifier's resolver page.

        Returns:
            The address the identifier resolves to, or None for a type with no resolver.
        """
        root = self.get_root_url()
        if root is None:
            return None
        # An ISNI is written in groups of four, and its resolver takes it without the spaces.
        value = self.value.replace(" ", "") if self.type_id == ISNI else self.value
        return f"{root}{value}"
