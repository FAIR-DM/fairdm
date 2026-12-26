"""Models for people, organisations, their identifiers and their credits on research objects."""

import json
import logging
from collections import Counter, defaultdict

from controlled_vocabularies.fields import ConceptField, MultiConceptField
from django.apps import apps
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.contrib.gis.db.models import PointField
from django.db.models import BigIntegerField, Count, Q
from django.db.models.functions import Cast, Lower
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.utils.encoding import force_str
from django.utils.functional import classproperty
from django.utils.translation import gettext_lazy as _
from django_countries.fields import CountryField
from django_lifecycle import AFTER_CREATE, AFTER_UPDATE, hook
from django_lifecycle.mixins import LifecycleModelMixin
from easy_icons import icon
from easy_thumbnails.fields import ThumbnailerImageField
from model_utils import FieldTracker
from mvp.models import PreferencesMixin
from ordered_model.models import OrderedModel
from shortuuid.django_fields import ShortUUIDField

from fairdm.core.abstract import AbstractIdentifier
from fairdm.core.overview import format_partial_date
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, IDENTIFIER_TYPES, ORCID, ROR
from fairdm.db import models
from fairdm.db.fields import PartialDateField
from fairdm.db.indexes import trigram_index
from fairdm.db.models import PolymorphicModel, PrefetchPolymorphicManager
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility
from fairdm.utils.location.db import geography_index
from fairdm.utils.models import PolymorphicMixin
from fairdm.utils.utils import default_image_path

from .choices import AccountState, ContributionLevel, OrganizationType, SyncStatus
from .managers import (
    AffiliationManager,
    ContributionManager,
    OrganizationQuerySet,
    OrganizationRequestManager,
    UserManager,
)
from .profiles import language_names, link_host
from .validators import validate_iso_639_1_language_codes

logger = logging.getLogger(__name__)

ORCID_PATTERN = r"^\d{4}-\d{4}-\d{4}-\d{3}[0-9X]$"
"""The form of an ORCID iD, without its address."""

ROR_PATTERN = r"^0[a-z0-9]{6}[0-9]{2}$"
"""The form of a ROR ID, without its address."""


def contributor_permissions_default() -> dict:
    """Return the empty default permissions dict, which migration 0001 references.

    Returns:
        An empty dict.
    """
    return {}


class Contributor(PolymorphicMixin, PolymorphicModel):
    """A person or organisation credited on projects, datasets, samples or measurements.

    Holds the public information needed for attribution and publication, aligned with the
    DataCite contributor schema. The model is polymorphic, with :class:`Person` and
    :class:`Organization` as its concrete types, and :class:`Contribution` links a
    contributor to a research object.

    Attributes:
        uuid: Public identifier.
        image: Profile image.
        name: Preferred name.
        alternative_names: Other names by which the contributor is known.
        profile: Free-text description.
        links: URLs of related online resources.
        lang: ISO 639-1 language codes.
        last_synced: When a record was last fetched from an external provider.
        synced_data: Raw data from the external provider.
        sync_status: Whether the last fetch from the external provider succeeded.
        sync_error: Why the last fetch failed, or blank.
        config: General-purpose configuration data.
        added: When the record was created.
        modified: When the record was last modified.
        is_organization: Whether the concrete type is :class:`Organization`.
    """

    is_organization = False

    uuid = ShortUUIDField(
        editable=False,
        unique=True,
        prefix="c",
        verbose_name=_("UUID"),
        help_text=_("The contributor's public identifier."),
    )

    image = ThumbnailerImageField(
        verbose_name=_("profile image"),
        blank=True,
        null=True,
        upload_to=default_image_path,
        help_text=_(
            "A profile image for the contributor. This is displayed in the contributor's profile."
        ),
        resize_source={
            "size": (1200, 1200),
            "format": "WEBP",
        },
    )

    name = models.CharField(
        max_length=512,
        verbose_name=_("preferred name"),
        help_text=_("The name by which the contributor is publicly known."),
    )

    alternative_names = models.JSONField(
        verbose_name=_("alternative names"),
        help_text=_("Any other names by which the contributor is known."),
        null=True,
        blank=True,
        default=list,
    )

    profile = models.TextField(
        verbose_name=_("profile"),
        help_text=_("A free-text description of the contributor."),
        null=True,
        blank=True,
    )

    links = models.JSONField(
        verbose_name=_("links"),
        help_text=_("A list of online resources related to this contributor."),
        null=True,
        blank=True,
        default=list,
    )

    lang = models.JSONField(
        verbose_name=_("language"),
        help_text=_("ISO 639-1 language codes (e.g., 'en', 'es', 'fr')."),
        blank=True,
        null=True,
        default=list,
        validators=[validate_iso_639_1_language_codes],
    )

    last_synced = models.DateField(
        verbose_name=_("last synced"),
        help_text=_(
            "The last time a record was fetched from the external provider (e.g. ORCID, "
            "ROR)."
        ),
        editable=False,
        null=True,
        blank=True,
        default=None,
    )

    synced_data = models.JSONField(
        verbose_name=_("synced data"),
        help_text=_(
            "A JSON representation of the contributor's data from the external provider."
        ),
        editable=False,
        null=True,
        blank=True,
        default=dict,
    )

    sync_status = models.CharField(
        max_length=16,
        choices=SyncStatus,
        verbose_name=_("sync status"),
        help_text=_(
            "Whether the last fetch from the external provider succeeded. Blank until "
            "one is tried."
        ),
        editable=False,
        blank=True,
        default="",
    )

    sync_error = models.TextField(
        verbose_name=_("sync error"),
        help_text=_("Why the last fetch from the external provider failed."),
        editable=False,
        blank=True,
        default="",
    )

    config = models.JSONField(
        verbose_name=_("configuration"),
        help_text=_(
            "Extra settings for this contributor, stored as JSON. Leave it empty "
            "unless a site extension tells you what to put here."
        ),
        default=dict,
        blank=True,
    )

    added = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("date added"),
        help_text=_("The date and time this record was added to the database."),
    )
    modified = models.DateTimeField(
        auto_now=True,
        db_index=True,
        verbose_name=_("last modified"),
        help_text=_("The date and time this record was last modified."),
    )

    class Meta:  # type: ignore[no-redef]
        ordering = ["name"]
        verbose_name = _("contributor")
        verbose_name_plural = _("contributors")
        default_related_name = "contributors"
        indexes = [
            trigram_index("name", "contributor_name_trgm_idx"),
            trigram_index("alternative_names", "contributor_altname_trgm_idx"),
        ]

    def record_fetch(self, data):
        """Hold a record fetched from the external provider, dated today, without saving.

        Args:
            data: The record the provider answered with.
        """
        self.synced_data = data
        self.last_synced = timezone.now().date()
        self.sync_status = SyncStatus.SUCCEEDED
        self.sync_error = ""

    def record_failed_fetch(self, reason):
        """Store that a fetch from the external provider failed, and why.

        The two fields are written alone, so nothing else held on the instance is saved.

        Args:
            reason: Why the fetch failed, as a sentence.
        """
        self.sync_status = SyncStatus.FAILED
        self.sync_error = reason
        Contributor.objects.filter(pk=self.pk).update(
            sync_status=self.sync_status, sync_error=self.sync_error
        )

    @staticmethod
    def base_class():
        """Return ``Contributor``, which ``PolymorphicMixin`` needs as the base class."""
        return Contributor

    def __str__(self):
        """Return the contributor's name."""
        return self.name

    def get_absolute_url(self):
        """Return the URL of the contributor's overview page."""
        return reverse("contributor:overview", kwargs={"uuid": self.uuid})

    def get_api_url(self):
        """Return the address of the contributor in the API.

        Returns:
            The address of the person or organization, or ``None`` for a contributor
            of a class that has no API route.
        """
        model = self.get_real_instance_class() or type(self)
        try:
            return reverse(
                f"api:{model._meta.model_name}-detail", kwargs={"uuid": self.uuid}
            )
        except NoReverseMatch:
            return None

    def get_update_url(self):
        """Return the URL of the page where the contributor's profile is edited."""
        return reverse("contributor:overview-update", kwargs={"uuid": self.uuid})

    def is_editable_by(self, user) -> bool:
        """Say whether a user may edit this contributor's profile in the portal.

        The editing page asks on every request and the overview pages ask before they offer an
        edit action. A contributor nobody may edit is the default; each subclass names who may.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            True when the user may open and save the editing page.
        """
        return False

    def get_identifier_icon(self):
        """Return the icon for the contributor's default identifier scheme.

        Returns:
            The rendered icon.
        """
        return icon(self.DEFAULT_IDENTIFIER_ICON)

    def get_default_identifier(self):
        """Return the contributor's identifier of the default scheme.

        Reads ``identifiers.all()``, so a listing that prefetches ``identifiers`` costs no
        query per contributor.

        Returns:
            The identifier, or None when there is none.
        """
        return next(
            (i for i in self.identifiers.all() if i.type_id == self.DEFAULT_IDENTIFIER),
            None,
        )

    @property
    def default_identifier(self):
        """The contributor's identifier of the default scheme, or None."""
        return self.get_default_identifier()

    @property
    def primary_organization(self):
        """The organisation the contributor is shown with: None here, a person overrides it."""
        return None

    def profile_image(self):
        """Return the URL of the profile image, or of the brand icon when there is none.

        Returns:
            The image URL.
        """
        if self.image:
            return self.image.url
        return static("brand/icon.svg")

    def get_initials(self):
        """Return initials from the first letter of the first two words in the name.

        Returns:
            Up to two capital letters, or an empty string when there is no name.
        """
        if not self.name:
            return ""
        words = self.name.split()
        if len(words) >= 2:
            return (words[0][0] + words[1][0]).upper()
        if len(words) == 1 and words[0]:
            return words[0][0].upper()
        return "?"

    @classproperty
    def type_of(cls):
        """``Contributor``, which ``PolymorphicMixin`` needs as the base type."""
        return Contributor

    def type(self):
        """Return the name of the concrete model, such as ``person``.

        Returns:
            The model name of the polymorphic content type.
        """
        return self.polymorphic_ctype.model

    def credited_object_ids(self, base_model):
        """Return the object ids of this contributor's credits on ``base_model`` or a subclass.

        Subclass rows share their base row's primary key, so the ids are also ``base_model``
        primary keys. Credits on samples and measurements are stored under the concrete
        subclass's content type, which a reverse ``GenericRelation`` from the base cannot match.

        Args:
            base_model: The polymorphic base model, such as ``Sample``.

        Returns:
            The credited objects' ids.
        """
        content_type_ids = self.contributions.values_list(
            "content_type_id", flat=True
        ).distinct()
        matching_type_ids = [
            content_type_id
            for content_type_id in content_type_ids
            if issubclass(
                ContentType.objects.get_for_id(content_type_id).model_class() or object,
                base_model,
            )
        ]
        # object_id is text, so it is cast to compare with an integer primary key.
        return self.contributions.filter(
            content_type_id__in=matching_type_ids
        ).values_list(Cast("object_id", BigIntegerField()), flat=True)

    @property
    def projects(self):
        """The projects this contributor is credited on."""
        Project = apps.get_model("project.Project")
        return Project.objects.filter(contributors__contributor=self)

    @property
    def datasets(self):
        """The datasets this contributor is credited on."""
        Dataset = apps.get_model("dataset.Dataset")
        return Dataset.objects.filter(contributors__contributor=self)

    def get_public_projects(self):
        """List the public projects this contributor is credited on.

        The one source behind a contributor's page: its figure, its card and its Projects tab.
        A subclass that has more projects to show overrides it.

        Returns:
            The projects, as a queryset.
        """
        return self.projects.get_visible()

    def get_public_datasets(self):
        """List the public datasets this contributor is credited on, outside private projects.

        The one source behind a contributor's page: its figure, its card and its Datasets tab.
        A subclass that has more datasets to show overrides it.

        Returns:
            The datasets, as a queryset.
        """
        return self.datasets.get_visible()

    def get_associated_records(self, base_model):
        """List the samples or measurements that belong on this contributor's page.

        The records credited to the contributor directly, those in a dataset credited to
        them, and those in a dataset of a project credited to them. Nothing is filtered by who
        is looking, and private datasets are included: the caller narrows the list to what its
        viewer may see. A record that is associated in several ways is listed once. A subclass
        that has more records to show overrides it.

        Args:
            base_model: ``Sample`` or ``Measurement``.

        Returns:
            The records, as a queryset.
        """
        Dataset = apps.get_model("dataset.Dataset")
        Project = apps.get_model("project.Project")
        datasets = Dataset.all_objects.filter(contributors__contributor=self)
        projects = Project.objects.filter(contributors__contributor=self)
        return base_model.objects.filter(
            Q(pk__in=self.credited_object_ids(base_model))
            | Q(dataset__in=datasets.values("pk"))
            | Q(dataset__project__in=projects.values("pk"))
        )

    @property
    def samples(self):
        """The samples this contributor is credited on, whatever their concrete type."""
        Sample = apps.get_model("sample.Sample")
        return Sample.objects.filter(pk__in=self.credited_object_ids(Sample))

    @property
    def measurements(self):
        """The measurements this contributor is credited on, whatever their concrete type."""
        Measurement = apps.get_model("measurement.Measurement")
        return Measurement.objects.filter(pk__in=self.credited_object_ids(Measurement))

    def get_credit_totals(self):
        """Count this contributor's credits on records anyone may see, by kind.

        A private record, and a record a private project hides, is left out, so a public
        page never reveals that private work exists. The rule is
        :meth:`get_visible_contributions` for a visitor.

        Returns:
            One dict per kind of record with at least one credit, in the order project,
            dataset, sample, measurement, with its ``singular`` and ``plural`` verbose
            names and its ``count``.
        """
        from django.contrib.auth.models import AnonymousUser

        counts = Counter(
            contribution.kind
            for contribution in self.get_visible_contributions(AnonymousUser())
        )
        labels = {
            "project": "project.Project",
            "dataset": "dataset.Dataset",
            "sample": "sample.Sample",
            "measurement": "measurement.Measurement",
        }
        totals = []
        for kind, label in labels.items():
            if counts[kind]:
                meta = apps.get_model(label)._meta
                totals.append(
                    {
                        "singular": meta.verbose_name,
                        "plural": meta.verbose_name_plural,
                        "count": counts[kind],
                    }
                )
        return totals

    def get_credit_counts(self):
        """Count this contributor's credits for each kind of research output.

        Returns:
            A map of each credited model's plural verbose name to its count.
        """
        return {total["plural"]: total["count"] for total in self.get_credit_totals()}

    def to_datacite(self):
        """Export the contributor as a DataCite 4.4 creator or contributor object.

        Returns:
            The DataCite metadata.
        """
        from .utils.transforms import contributor_to_datacite

        return contributor_to_datacite(self)

    def to_schema_org(self):
        """Export the contributor as a Schema.org ``Person`` or ``Organization``.

        Returns:
            The JSON-LD metadata.
        """
        from .utils.transforms import contributor_to_schema_org

        return contributor_to_schema_org(self)

    def to_public_schema_org(self):
        """Export the contributor as Schema.org metadata that is safe to publish on a page.

        Returns:
            The JSON-LD metadata without the email address, which a public page never shows.
        """
        data = self.to_schema_org()
        data.pop("email", None)
        return data

    def get_links_display(self):
        """List the contributor's links, each with the site it points at.

        Returns:
            One ``{"url", "host"}`` entry per web link, in the order recorded. A link that is
            not ``http`` or ``https`` is left out, so a page never draws a link that runs a
            script.
        """
        return [
            {"url": url, "host": link_host(url)}
            for url in self.links or []
            if url.lower().startswith(("http://", "https://"))
        ]

    def get_language_names(self):
        """Name the contributor's languages in the active language.

        Returns:
            One name per recorded language code.
        """
        return language_names(self.lang)

    def get_visible_contributions(self, user):
        """List the contributor's credits on records a profile may name, newest first.

        A project or dataset counts only when it is one of :meth:`get_public_projects` or
        :meth:`get_public_datasets`, whoever is asking. A sample or measurement counts when its
        own dataset lets the user see it and that dataset's project, where it has one, is
        public. Each contribution returned carries ``kind`` (``project``, ``dataset``,
        ``sample`` or ``measurement``). Projects and datasets also carry ``record``; samples and
        measurements are resolved to ids and not loaded, as no card lists them.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            The contributions, with their roles prefetched.
        """
        kinds = {
            "project": apps.get_model("project.Project"),
            "dataset": apps.get_model("dataset.Dataset"),
            "sample": apps.get_model("sample.Sample"),
            "measurement": apps.get_model("measurement.Measurement"),
        }
        in_public_project = Q(dataset__project__isnull=True) | Q(
            dataset__project__visibility=Visibility.PUBLIC
        )
        visible = {
            "project": self.get_public_projects(),
            "dataset": self.get_public_datasets(),
            "sample": kinds["sample"]
            .objects.visible_to(user)
            .filter(in_public_project),
            "measurement": kinds["measurement"]
            .objects.visible_to(user)
            .filter(in_public_project),
        }
        contributions = list(
            self.contributions.select_related("content_type")
            .prefetch_related("roles")
            .order_by("-id")
        )
        ids_by_kind = defaultdict(set)
        for contribution in contributions:
            model_class = contribution.content_type.model_class()
            contribution.kind = next(
                (
                    kind
                    for kind, base in kinds.items()
                    if model_class is not None and issubclass(model_class, base)
                ),
                None,
            )
            if contribution.kind:
                ids_by_kind[contribution.kind].add(contribution.object_id)
        records = {}
        visible_ids = {}
        for kind, ids in ids_by_kind.items():
            if kind in ("project", "dataset"):
                records[kind] = {
                    str(pk): obj for pk, obj in visible[kind].in_bulk(list(ids)).items()
                }
                visible_ids[kind] = set(records[kind])
            else:
                visible_ids[kind] = {
                    str(pk)
                    for pk in visible[kind]
                    .filter(pk__in=list(ids))
                    .values_list("pk", flat=True)
                }
        result = []
        for contribution in contributions:
            if str(contribution.object_id) not in visible_ids.get(
                contribution.kind, ()
            ):
                continue
            if contribution.kind in records:
                contribution.record = records[contribution.kind][
                    str(contribution.object_id)
                ]
            result.append(contribution)
        return result

    def get_role_counts(self, contributions=None):
        """Count how many credits each contribution role is held on.

        Args:
            contributions: The credits to count over, such as those from
                :meth:`get_visible_contributions`. Defaults to every credit.

        Returns:
            A ``Counter`` of role labels.
        """
        if contributions is None:
            contributions = self.contributions.prefetch_related("roles")
        return Counter(
            role.display_label()
            for contribution in contributions
            for role in contribution.roles.all()
        )

    def get_recent_contributions(self, limit: int = 5):
        """Return the contributor's most recent contributions.

        Args:
            limit: Maximum number of contributions to return.

        Returns:
            Contributions, newest first.
        """
        return self.contributions.select_related("content_type").order_by("-id")[:limit]

    def get_contributions_by_type(self, model_name: str):
        """Return the contributor's contributions to one type of object.

        Args:
            model_name: The model name, such as ``project``, ``dataset``, ``sample`` or ``measurement``.

        Returns:
            Contributions to that type.

        Example:
            >>> person.get_contributions_by_type("project")
            <QuerySet [<Contribution: John Doe: ['ContactPerson']>]>
        """
        content_type = ContentType.objects.get(
            app_label=(
                model_name.split(".")[0] if "." in model_name else model_name.lower()
            ),
            model=model_name.split(".")[-1].lower(),
        )
        return self.contributions.filter(content_type=content_type).select_related(
            "content_type"
        )

    def has_contribution_to(self, obj) -> bool:
        """Check whether this contributor is credited on an object.

        Args:
            obj: A Project, Dataset, Sample or Measurement instance, loaded as any class.

        Returns:
            True when the contributor is credited on the object.

        Example:
            >>> person.has_contribution_to(my_project)
            True
        """
        from .access import RecordAccess

        content_type_id, object_id = RecordAccess.key(obj)
        return self.contributions.filter(
            content_type_id=content_type_id, object_id=object_id
        ).exists()

    def get_collaborators(self, limit: int | None = None, contributions=None):
        """Return other contributors credited on the same objects, most frequent first.

        Args:
            limit: Maximum number of collaborators to return. Defaults to all.
            contributions: The credits to look for collaborators on, such as those from
                :meth:`get_visible_contributions`. Defaults to every credit.

        Returns:
            Contributors annotated with ``collaboration_count``.

        Example:
            >>> person.get_collaborators(limit=5)
            <QuerySet [<Person: Jane Smith>, <Person: Bob Wilson>, ...]>
        """
        if contributions is None:
            my_contributions = list(
                self.contributions.values_list("content_type_id", "object_id")
            )
        else:
            my_contributions = [(c.content_type_id, c.object_id) for c in contributions]
        if not my_contributions:
            return Contributor.objects.none()

        ids_by_type = defaultdict(set)
        for content_type_id, object_id in my_contributions:
            ids_by_type[content_type_id].add(object_id)
        # One condition per kind of record, each matching the type and the id together, so a
        # credit on one record is never paired with the type of another.
        shared_credit = Q()
        for content_type_id, object_ids in ids_by_type.items():
            shared_credit |= Q(
                contributions__content_type_id=content_type_id,
                contributions__object_id__in=object_ids,
            )

        collaborators = (
            Contributor.objects.exclude(pk=self.pk)
            .annotate(
                collaboration_count=Count(
                    "contributions", filter=shared_credit, distinct=True
                )
            )
            .filter(collaboration_count__gt=0)
            .order_by("-collaboration_count", "name")
        )

        if limit:
            return collaborators[:limit]
        return collaborators

    def add_to(self, obj, roles=None):
        """Credit the contributor on an object, adding roles to any already recorded.

        The credit is made through ``Crediting.credit``, so it refuses what that
        refuses.

        Args:
            obj: A project, dataset, sample or measurement.
            roles: Addresses of contributor role concepts.

        Returns:
            The contribution, created if it did not exist.

        Raises:
            ValidationError: When ``Crediting.credit`` refuses: a superuser, the account
                that stands for visitors, or a role the record's type does not offer.
        """
        return Contribution.add_to(self, obj, roles)


class Person(PreferencesMixin, AbstractUser, Contributor):
    """An individual contributor who can also sign in as a user.

    A person may be a ghost (no email), invited (email, unclaimed), claimed, or inactive.
    See :attr:`account_state`.

    Attributes:
        DEFAULT_IDENTIFIER: The address of the identifier type shown by default.
        DEFAULT_IDENTIFIER_ICON: The icon of that identifier type.
        objects: The person manager.
        email: Login address, null for an unclaimed profile created for attribution alone.
        is_claimed: Whether the person has claimed the account.
        USERNAME_FIELD: The field used to sign in, which is the email.
        REQUIRED_FIELDS: Fields required by ``createsuperuser``, which is none.
        preferences: The preferences the person has changed from their defaults, which
            django-mvp's preferences page edits.
        username: Removed, as people sign in by email.
    """

    DEFAULT_IDENTIFIER = ORCID
    DEFAULT_IDENTIFIER_ICON = "ORCID"

    objects = UserManager()  # type: ignore[var-annotated]

    email = models.EmailField(
        _("email address"),
        help_text=_(
            "The person's email address. Null for an unclaimed profile created for "
            "attribution alone."
        ),
        null=True,
        blank=True,
        # auth.W004 reads this flag, not Meta.constraints. The case-insensitive constraint is the real rule.
        unique=True,
    )

    is_claimed = models.BooleanField(
        _("is claimed"),
        default=False,
        db_index=True,
        help_text=_(
            "Whether this person has taken over their profile by signing in. It is "
            "off for a profile that was created for them, or that they were invited "
            "to claim."
        ),
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    username = None

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="unique_person_email_ci",
                condition=models.Q(email__isnull=False),
                violation_error_message=_(
                    "A person with this email address already exists."
                ),
            ),
        ]

    def __str__(self):
        """Return the person's name."""
        return self.name

    def save(self, *args, **kwargs):
        """Fill a blank name from the first and last names, then save."""
        if not self.name:
            self.name = f"{self.first_name} {self.last_name}".strip()
        super().save(*args, **kwargs)

    def is_editable_by(self, user) -> bool:
        """Say whether a user may edit this profile: the person it describes, or a community manager.

        A community manager may edit it only while nobody can sign in to it and keep it
        themselves, as :meth:`can_sign_in` says. A superuser, an administrator and the holder of
        any other portal role get no right from that alone.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            True when the user is this person with an active account, or an active community
            manager and the person has no active account.
        """
        if not (user.is_authenticated and user.is_active):
            return False
        if user.pk == self.pk:
            return True
        return not self.can_sign_in() and PortalRoles.is_held_by(
            user, PortalRoles.COMMUNITY_MANAGER
        )

    def can_sign_in(self) -> bool:
        """Say whether this person's account is in use or can be: active, and claimed or signed in.

        ``account_state`` alone cannot say that, because an account made with ``createsuperuser``
        is active and in use without being marked claimed.

        Returns:
            True when the account is active and the person has claimed it or has signed in.
        """
        return self.is_active and (self.is_claimed or self.last_login is not None)

    def holds_an_account(self) -> bool:
        """Say whether somebody holds this person as an account, active or not.

        True for a superuser or staff member, a claimed person, one who has signed in,
        one with a password and one with a connected sign-in such as ORCID. Deactivation
        does not change the answer, so deactivating an account and reactivating it later
        never opens it to the people-care roles. A profile made for credit alone, or
        invited and not yet claimed, holds no account.

        Returns:
            True when somebody can sign in to this person, or could once reactivated.
        """
        has_password = bool(self.password) and self.has_usable_password()
        return (
            self.is_superuser
            or self.is_staff
            or self.is_claimed
            or self.last_login is not None
            or has_password
            or self.socialaccount_set.exists()
        )

    def can_reset_password(self) -> bool:
        """Say whether a password reset may reach this person.

        A profile nobody has claimed has no password, and a reset would give it one
        without a claim. An account that already has a password is not that case,
        whether or not it is marked claimed, such as one made with ``createsuperuser``.
        ``has_usable_password`` alone cannot say that: it is also true of the blank
        password an imported profile is saved with.

        Returns:
            True when ``can_sign_in`` is true or the person has a usable password set.
        """
        has_password = bool(self.password) and self.has_usable_password()
        return self.can_sign_in() or has_password

    @property
    def account_state(self) -> AccountState:
        """The person's account state, derived from ``is_active``, ``is_claimed`` and ``email``.

        The precedence is inactive, then claimed, then invited when there is an email, then ghost.
        The ``PersonQuerySet`` state filters mirror this order.

        Returns:
            Exactly one of INACTIVE, CLAIMED, INVITED or GHOST.
        """
        if not self.is_active:
            return AccountState.INACTIVE
        if self.is_claimed:
            return AccountState.CLAIMED
        if self.email:
            return AccountState.INVITED
        return AccountState.GHOST

    def clean(self):
        """Normalise the email and validate it, the links and the ORCID iD."""
        import re

        from django.core.exceptions import ValidationError
        from django.core.validators import URLValidator, validate_email

        super().clean()

        if self.email == "":
            self.email = None

        if self.pk and self.is_claimed and self.email is None:
            raise ValidationError(
                {"email": _("Claimed users cannot remove their email address.")}
            )

        if self.email:
            try:
                validate_email(self.email)
            except ValidationError:
                raise ValidationError(
                    {"email": _("Enter a valid email address.")}
                ) from None
            # Django's normalisation lowercases only the domain.
            self.email = self.email.lower()

        if self.links:
            url_validator = URLValidator()
            for url in self.links:
                try:
                    url_validator(url)
                except ValidationError:
                    raise ValidationError(
                        {"links": _("Invalid URL: %(url)s") % {"url": url}}
                    ) from None

        orcid = self.identifiers.filter(type_id=ORCID).first() if self.pk else None
        if orcid and not re.match(ORCID_PATTERN, orcid.value):
            raise ValidationError(
                {
                    "identifiers": _(
                        "Invalid ORCID format: %(value)s. Expected format: "
                        "0000-0000-0000-0000"
                    )
                    % {"value": orcid.value}
                }
            )

    def orcid(self):
        """Return the person's ORCID identifier.

        Returns:
            The identifier, or None when there is none.
        """
        return self.identifiers.filter(type_id=ORCID).first()

    def get_provider(self, provider: str):
        """Return the person's social account for a provider.

        Args:
            provider: The allauth provider id, such as ``orcid``.

        Returns:
            The social account, or None when there is none.
        """
        qs = self.socialaccount_set.filter(provider=provider)  # type: ignore[attr-defined]
        return qs.get() if qs else None

    def primary_affiliation(self):
        """Return the person's primary affiliation when it is verified and has not ended.

        A primary affiliation that is still pending, or has an end date, is not returned, so
        nothing that reads this names an organization the person's page does not. Reads
        ``affiliations.all()``, so a listing that prefetches ``affiliations__organization``
        costs no query per person.

        Returns:
            The primary affiliation, or None when there is none that is verified and current.
        """
        return next(
            (
                a
                for a in self.affiliations.all()
                if a.is_primary
                and a.end_date is None
                and a.type >= Affiliation.MembershipType.MEMBER
            ),
            None,
        )

    @property
    def primary_organization(self):
        """The organisation of the verified, current primary affiliation, or None."""
        affiliation = self.primary_affiliation()
        return affiliation.organization if affiliation else None

    @property
    def portal_roles(self):
        """The labels of the portal roles the person holds, in declaration order.

        An inactive person holds none, as on the portal's team page. Reads
        ``groups.all()``, so a listing that prefetches ``groups`` costs no query per person.
        """
        from fairdm.portal_roles import PortalRoles

        if not self.is_active:
            return []
        held = {group.name for group in self.groups.all()}
        return [role.label for role in PortalRoles.ROLES if role.name in held]

    def get_initials(self):
        """Return the initials of the given and family names, else of the preferred name.

        Returns:
            Up to two capital letters, or an empty string when there is no name.
        """
        first = (self.first_name or "").strip()
        last = (self.last_name or "").strip()
        if first or last:
            return (first[:1] + last[:1]).upper()
        return super().get_initials()

    @property
    def member_since(self):
        """When the person's account was created, or None for a profile nobody has claimed."""
        return self.date_joined if self.is_claimed else None

    def get_affiliation_history(self):
        """Split the person's verified affiliations into current and past.

        Reads ``affiliations.all()``, so a listing that prefetches
        ``affiliations__organization`` costs no query per person.

        Returns:
            ``current``, the primary affiliation first and the rest by organization name, and
            ``past``, most recently ended first. Each affiliation has its organization loaded.
        """
        stored = self.affiliations.all()
        if "affiliations" not in getattr(self, "_prefetched_objects_cache", {}):
            stored = stored.select_related("organization")
        affiliations = [
            a for a in stored if a.type >= Affiliation.MembershipType.MEMBER
        ]
        current = sorted(
            (a for a in affiliations if a.end_date is None),
            key=lambda a: (not a.is_primary, a.organization.name),
        )
        past = sorted(
            (a for a in affiliations if a.end_date is not None),
            key=lambda a: str(a.end_date),
            reverse=True,
        )
        return {"current": current, "past": past}

    def get_profile_completeness(self):
        """Say which parts of a complete profile the person has filled in.

        Returns:
            A flag for each of ``image``, ``orcid`` (connected by signing in with ORCID),
            ``profile``, ``primary_affiliation`` (verified and not ended, as the header shows
            it) and ``links``.
        """
        return {
            "image": bool(self.image),
            "orcid": self.orcid_is_authenticated,
            "profile": bool(self.profile),
            "primary_affiliation": self.current_affiliations()
            .filter(is_primary=True)
            .exists(),
            "links": bool(self.links),
        }

    def current_affiliations(self):
        """Return the person's verified affiliations that have not ended.

        Returns:
            Affiliations with no end date and a type of member or above.
        """
        return self.affiliations.select_related("organization").filter(
            end_date__isnull=True, type__gte=1
        )

    @property
    def given(self):
        """The person's first name."""
        return self.first_name

    @property
    def family(self):
        """The person's last name."""
        return self.last_name

    def get_full_name_display(self, name_format: str = "given_family") -> str:
        """Format the person's name.

        Args:
            name_format: One of ``given_family`` ("John Doe"), ``family_given`` ("Doe, John"),
                ``family_initial`` ("Doe, J.") or ``initials_family`` ("J. Doe").
                Any other value is treated as ``given_family``.

        Returns:
            The formatted name, or ``name`` when the first and last names are both empty.
        """
        if not self.first_name and not self.last_name:
            return self.name

        first = self.first_name or ""
        last = self.last_name or ""

        if name_format == "family_given":
            parts = [p for p in [last, first] if p]
            return (
                ", ".join(parts) if len(parts) > 1 else parts[0] if parts else self.name
            )
        elif name_format == "family_initial":
            initial = f"{first[0]}." if first else ""
            parts = [p for p in [last, initial] if p]
            return (
                ", ".join(parts) if len(parts) > 1 else parts[0] if parts else self.name
            )
        elif name_format == "initials_family":
            initial = f"{first[0]}." if first else ""
            parts = [p for p in [initial, last] if p]
            return " ".join(parts) if parts else self.name
        else:
            parts = [p for p in [first, last] if p]
            return " ".join(parts) if parts else self.name

    @property
    def orcid_is_authenticated(self):
        """Whether the person has signed in with ORCID.

        Reads ``socialaccount_set.all()``, so a listing that prefetches it costs no query per
        person.
        """
        return any(a.provider == "orcid" for a in self.socialaccount_set.all())  # type: ignore[attr-defined]

    def icon(self):
        """Return the icon name, showing whether the ORCID iD is authenticated.

        Returns:
            ``orcid`` or ``orcid_unauthenticated``.
        """
        if self.orcid_is_authenticated:
            return "orcid"
        return "orcid_unauthenticated"

    @classmethod
    def from_orcid(cls, orcid_id):
        """Create or update a person from ORCID data.

        A new ORCID identifier queues its own sync once the transaction commits.

        Args:
            orcid_id: The ORCID iD, such as ``0000-0002-1825-0097``.

        Returns:
            The created or updated person.
        """
        from .utils.transforms import ORCIDTransform

        person, _created = ORCIDTransform.update_or_create(orcid_id)
        return person

    def as_geojson(self):
        """Return the primary affiliation's organisation location as a GeoJSON feature.

        Returns:
            The feature as a JSON string, or None when there is no located affiliation.
        """
        aff = self.primary_affiliation()
        if aff and aff.organization.location is not None:
            org = aff.organization
            return json.dumps(
                {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [org.location.x, org.location.y],
                    },
                    "properties": {
                        "name": self.name,
                        "description": self.profile,
                        "icon": self.icon(),
                        "url": self.get_absolute_url(),
                    },
                },
                default=float,
            )
        return None

    def get_location_display(self):
        """Return the city and country of the organisation the profile names as primary.

        That is the verified primary affiliation that has not ended, the one the page header
        shows. Reads ``affiliations.all()``, so a prefetch costs no query per person.

        Returns:
            The location text, or None when there is no such affiliation.
        """
        aff = self.primary_affiliation()
        if aff and aff.organization:
            org = aff.organization
            parts = []
            if org.city:
                parts.append(org.city)
            if org.country:
                parts.append(org.country.name)
            return ", ".join(parts)
        return None


class Affiliation(models.Model):
    """A person's membership of an organisation, with time bounds and a verification state.

    The type runs from pending (declared, unverified) through member and admin to owner,
    which maps to ``manage_organization``. Setting ``end_date`` ends the rights the type
    confers, as ``AffiliationQuerySet.owners()`` reads only current affiliations.

    Attributes:
        objects: The affiliation manager.
        tracker: Tracks field changes.
        person: The affiliated person.
        organization: The organisation.
        type: The verification state and role, from 0 to 3.
        is_primary: Whether this is the person's primary affiliation for citation.
        start_date: When the affiliation began, with variable precision.
        end_date: When it ended. Null means it is still active.
        department: The department or group within the organization, free text.
    """

    objects = AffiliationManager()  # type: ignore[var-annotated]
    tracker = FieldTracker()

    class MembershipType(models.IntegerChoices):
        """Verification state and role within an organisation."""

        PENDING = 0, _("Pending")
        MEMBER = 1, _("Member")
        ADMIN = 2, _("Admin")
        OWNER = 3, _("Owner")

    person = models.ForeignKey(
        to="contributors.Person",
        on_delete=models.CASCADE,
        related_name="affiliations",
        verbose_name=_("person"),
        help_text=_("The person that is a member of the organization."),
    )

    organization = models.ForeignKey(
        to="contributors.Organization",
        on_delete=models.CASCADE,
        related_name="affiliations",
        verbose_name=_("organization"),
        help_text=_("The organization that the person is a member of."),
    )

    type = models.IntegerField(
        _("type"),
        choices=MembershipType,
        default=MembershipType.MEMBER,
        db_index=True,
        help_text=_(
            "The verification state / role of the person within the organization."
        ),
    )

    is_primary = models.BooleanField(
        _("primary organization"),
        default=False,
        help_text=_(
            "Denotes whether this is the primary affiliation of the contributor."
        ),
    )

    start_date = PartialDateField(
        verbose_name=_("start date"),
        help_text=_(
            "When the affiliation began. Supports year, year-month, or full date precision."
        ),
        null=True,
        blank=True,
    )

    end_date = PartialDateField(
        verbose_name=_("end date"),
        help_text=_(
            "When the affiliation ended. Leave blank for active affiliations. "
            "Setting an end date ends any rights the affiliation's type would "
            "otherwise confer, such as manage_organization for an owner."
        ),
        null=True,
        blank=True,
    )

    department = models.CharField(
        _("department"),
        max_length=255,
        blank=True,
        help_text=_("The department or group, for this organization only."),
    )

    class Meta:
        verbose_name = _("affiliation")
        verbose_name_plural = _("affiliations")
        default_related_name = "affiliations"
        constraints = [
            models.UniqueConstraint(
                fields=["person", "organization"],
                name="unique_affiliation_person_organization",
            ),
            models.UniqueConstraint(
                fields=["person"],
                condition=models.Q(is_primary=True),
                name="unique_primary_affiliation_per_person",
            ),
        ]

    @property
    def start_display(self):
        """The start of the affiliation, as precisely as it was recorded, or an empty string."""
        return format_partial_date(self.start_date)

    @property
    def end_display(self):
        """The end of the affiliation, as precisely as it was recorded, or an empty string."""
        return format_partial_date(self.end_date)

    def clean(self):
        """Refuse a second membership of the same organisation with a readable message."""
        from django.core.exceptions import ValidationError

        super().clean()
        if self.person_id and self.organization_id:
            duplicates = Affiliation.objects.filter(
                person=self.person, organization=self.organization
            )
            if self.pk:
                duplicates = duplicates.exclude(pk=self.pk)
            if duplicates.exists():
                raise ValidationError(
                    {
                        "organization": _(
                            "%(person)s is already a member of %(organization)s."
                        )
                        % {"person": self.person, "organization": self.organization}
                    }
                )

    def save(self, *args, **kwargs):
        """Demote the person's other primary affiliation in the same transaction, then save."""
        if self.is_primary:
            from django.db import transaction

            with transaction.atomic():
                Affiliation.objects.filter(person=self.person, is_primary=True).exclude(
                    pk=self.pk
                ).update(is_primary=False)
                super().save(*args, **kwargs)
        else:
            super().save(*args, **kwargs)

    def __str__(self):
        """Return the person and organisation."""
        return f"{self.person} - {self.organization}"


OrganizationMember = Affiliation


class OrganizationRequest(models.Model):
    """A person's request to manage an organization, waiting for somebody to decide it.

    Attributes:
        person: The person asking.
        organization: The organization they ask to manage.
        evidence: What the person gives as proof, an address at the organization's
            domain or a word.
        evidence_detail: The address or the word.
        goes_to: Who decides the request: the organization's managers, the community
            or the owner of the domain.
        position: The person's role at the organization, free text.
        note: What the person adds for whoever decides.
        status: Whether the request waits, is approved or is declined.
        decided_by: The person who decided it, empty while it waits or when they have
            been deleted.
        decided: When it was decided.
        decision_note: What the decider adds for the person.
    """

    class Evidence(models.TextChoices):
        """What a person gives as proof that they should manage an organization."""

        EMAIL_DOMAIN = "email-domain", _("An email address at the organization")
        WORD = "word", _("My word")

    class GoesTo(models.TextChoices):
        """Who decides a request."""

        MANAGERS = "managers", _("The organization's managers")
        COMMUNITY = "community", _("The community")
        DOMAIN = "domain", _("The owner of the email domain")

    class Status(models.TextChoices):
        """Where a request stands."""

        PENDING = "pending", _("Pending")
        APPROVED = "approved", _("Approved")
        DECLINED = "declined", _("Declined")

    person = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organization_requests",
        verbose_name=_("person"),
        help_text=_("The person who asks to manage the organization."),
    )

    organization = models.ForeignKey(
        to="contributors.Organization",
        on_delete=models.CASCADE,
        related_name="manage_requests",
        verbose_name=_("organization"),
        help_text=_("The organization the person asks to manage."),
    )

    evidence = models.CharField(
        _("evidence"),
        max_length=16,
        choices=Evidence,
        help_text=_("What the person gives as proof that they should manage it."),
    )

    evidence_detail = models.CharField(
        _("evidence detail"),
        max_length=255,
        blank=True,
        help_text=_("The email address the person gives as proof, empty for a word."),
    )

    goes_to = models.CharField(
        _("goes to"),
        max_length=16,
        choices=GoesTo,
        help_text=_("Who decides the request."),
    )

    position = models.CharField(
        _("position"),
        max_length=255,
        blank=True,
        help_text=_("The person's role at the organization."),
    )

    note = models.TextField(
        _("note"),
        blank=True,
        help_text=_("What the person adds for whoever decides the request."),
    )

    status = models.CharField(
        _("status"),
        max_length=16,
        choices=Status,
        default=Status.PENDING,
        help_text=_("Whether the request waits, is approved or is declined."),
    )

    decided_by = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name=_("decided by"),
        help_text=_("The person who decided the request."),
    )

    decided = models.DateTimeField(
        _("decided"),
        null=True,
        blank=True,
        help_text=_("When the request was decided."),
    )

    decision_note = models.TextField(
        _("decision note"),
        blank=True,
        help_text=_("What the person who decided adds for the person who asked."),
    )

    objects = OrganizationRequestManager()

    class Meta:
        verbose_name = _("organization request")
        verbose_name_plural = _("organization requests")
        ordering = ["-added"]
        constraints = [
            models.UniqueConstraint(
                fields=["person", "organization"],
                condition=models.Q(status="pending"),
                name="unique_pending_request_per_person_and_organization",
            ),
        ]
        indexes = [
            models.Index(
                fields=["organization", "status", "goes_to"],
                name="orgrequest_org_status_goes_idx",
            ),
        ]

    def __str__(self):
        """Return the person and the organization."""
        return f"{self.person} - {self.organization}"


class Organization(Contributor):
    """A contributor that represents a group of people, such as a university, institute, company or agency.

    An organisation can have members and sub-organisations, such as departments or research groups.

    Attributes:
        DEFAULT_IDENTIFIER: The address of the identifier type shown by default.
        DEFAULT_IDENTIFIER_ICON: The icon of that identifier type.
        type: The kind of institution, from ROR's organisation types.
        members: The people affiliated with the organisation.
        parent: The organisation this one is part of.
        city: The city where the organisation is based.
        country: The country where the organisation is based.
        location: The point where the organisation is, in WGS 84.
    """

    DEFAULT_IDENTIFIER = ROR
    DEFAULT_IDENTIFIER_ICON = "ROR"
    is_organization = True

    objects = PrefetchPolymorphicManager.from_queryset(OrganizationQuerySet)()  # type: ignore[assignment,misc]

    type = models.CharField(
        max_length=32,
        choices=OrganizationType.choices,
        null=True,
        blank=True,
        db_index=True,
        verbose_name=_("organization type"),
        help_text=_(
            "The kind of institution this organization is, drawn from ROR's set of "
            "organization types."
        ),
    )

    members = models.ManyToManyField(
        to="contributors.Person",
        through="contributors.Affiliation",
        verbose_name=_("members"),
        related_name="+",
        help_text=_(
            "A list of personal contributors that are members of the organization."
        ),
    )

    parent = models.ForeignKey(
        to="self",
        on_delete=models.SET_NULL,
        related_name="sub_organizations",
        verbose_name=_("parent organization"),
        help_text=_("The organization that this organization is a part of."),
        blank=True,
        null=True,
    )

    city = models.CharField(
        max_length=255,
        verbose_name=_("city"),
        help_text=_("The city where the organization is based."),
        null=True,
        blank=True,
        db_index=True,
    )

    country = CountryField(
        blank_label=_("(Select a country)"),
        verbose_name=_("country"),
        help_text=_("The country where the organization is based."),
        null=True,
        blank=True,
        db_index=True,
    )

    location = PointField(
        srid=4326,
        verbose_name=_("location"),
        help_text=_("Where the organization is, as a point in WGS 84."),
        null=True,
        blank=True,
    )

    ror_sync = models.BooleanField(
        _("follows ROR"),
        default=True,
        help_text=_(
            "Whether the weekly refresh keeps the city, country and map point in step with ROR. "
            "Saving a changed place on the editing page turns it off (FS-005 US-13)."
        ),
    )

    @property
    def follows_ror(self) -> bool:
        """Whether the place follows ROR: it has a ROR ID and synchronisation is on."""
        return self.default_identifier is not None and self.ror_sync

    def domains(self):
        """Return the internet domains whose email addresses belong to the organization.

        The domains are ROR's, read from the stored record. An organization that holds
        a ROR ID and has no stored record asks ROR once and keeps the record. When ROR
        cannot be asked, no domains are returned and nothing is stored. Only an
        organization that holds no ROR ID takes its parent's domains: a part of a
        larger body shares its addresses, while a ROR ID whose record lists none has
        none.

        Returns:
            The domains in lower case, an empty list when there are none.
        """
        from .services.registries import RegistryUnavailable, Ror

        if self.synced_data is None or "domains" not in self.synced_data:
            held = self.identifiers.filter(type_id=ROR).first()
            if held is None:
                return self.parent.domains() if self.parent_id else []
            try:
                record = Ror().data(held.value)
            except RegistryUnavailable:
                return []
            if record is None:
                return []
            self.record_fetch(record)
            self.save(
                update_fields=[
                    "synced_data",
                    "last_synced",
                    "sync_status",
                    "sync_error",
                ]
            )
        return [domain.lower() for domain in self.synced_data.get("domains") or []]

    def has_email_at(self, address, domains=None):
        """Say whether an email address is at the organization.

        The address is at the organization when its whole host, in lower case, is
        one of the organization's domains or ends with a dot and one of them, so
        ``user@mail.example.org`` is at ``example.org`` while ``user@evil-example.org``
        and ``user@example.org.evil.net`` are not.

        Args:
            address: The email address.
            domains: The organization's domains when the caller has read them
                already, so that a loop over addresses reads them once. Read from
                ``domains()`` when None.

        Returns:
            True when the address is at one of the organization's domains.
        """
        if domains is None:
            domains = self.domains()
        host = address.rpartition("@")[2].lower()
        return any(
            host == domain.lower() or host.endswith("." + domain.lower())
            for domain in domains
        )

    @property
    def lat(self):
        """The location's latitude, or None without a location."""
        return self.location.y if self.location is not None else None

    @property
    def lon(self):
        """The location's longitude, or None without a location."""
        return self.location.x if self.location is not None else None

    class Meta:
        verbose_name = _("organization")
        verbose_name_plural = _("organizations")
        default_related_name = "organizations"
        indexes = [geography_index("organization_location_geog_idx")]

    def __str__(self):
        """Return the organisation's name."""
        return self.name

    def clean(self):
        """Refuse a parent that would make the organization part of itself, then validate the links and the ROR identifier."""
        from django.core.exceptions import ValidationError
        from django.core.validators import URLValidator

        super().clean()

        if (
            self.pk
            and self.parent_id
            and (
                self.parent_id == self.pk or self.parent_id in self.get_descendant_ids()
            )
        ):
            raise ValidationError(
                {
                    "parent": ValidationError(
                        _(
                            "An organization cannot be part of itself or of one of "
                            "its own sub-organizations."
                        ),
                        code="parent_loop",
                    )
                }
            )

        if self.links:
            url_validator = URLValidator()
            for url in self.links:
                try:
                    url_validator(url)
                except ValidationError:
                    raise ValidationError(
                        {"links": _("Invalid URL: %(url)s") % {"url": url}}
                    ) from None

        # Identifiers exist only after the first save.
        if self.pk and (ror := self.identifiers.filter(type_id=ROR).first()):
            import re

            if not re.match(ROR_PATTERN, ror.value.removeprefix("https://ror.org/")):
                raise ValidationError(
                    {
                        "identifiers": _(
                            "Invalid ROR format: %(value)s. Expected format: 0xxxxxx00"
                        )
                        % {"value": ror.value}
                    }
                ) from None

    @hook(AFTER_CREATE)
    def update_identifier(self):
        """Create the ROR identifier from ``synced_data`` after the organisation is created."""
        if self.synced_data:
            ror = self.synced_data.get("id")
            if ror:
                self.identifiers.get_or_create(type_id=ROR, defaults={"value": ror})

    @classmethod
    def from_ror(cls, ror):
        """Create or update an organisation from a ROR record.

        A new ROR identifier queues its own sync once the transaction commits.

        Args:
            ror: The ROR identifier, such as ``https://ror.org/04aj4c181``.

        Returns:
            The created or updated organisation.
        """
        from .utils.transforms import RORTransform

        org, _created = RORTransform.update_or_create(ror)
        return org

    def icon(self):
        """Return the icon name.

        Returns:
            ``organization``.
        """
        return "organization"

    def get_memberships(self):
        """Return the organisation's affiliations with their people loaded.

        Returns:
            Affiliations with ``person`` selected.
        """
        return self.affiliations.select_related("person").all()

    def get_public_projects(self):
        """List the public projects the organisation owns or is credited on, none twice.

        Returns:
            The projects, as a queryset.
        """
        Project = apps.get_model("project.Project")
        return Project.objects.filter(
            Q(pk__in=self.projects.values("pk")) | Q(owner=self)
        ).get_visible()

    def get_public_datasets(self):
        """List the public datasets the organisation is credited on or that sit in its projects.

        A dataset in a private project is left out, whoever owns the project, and none is
        listed twice.

        Returns:
            The datasets, as a queryset.
        """
        Dataset = apps.get_model("dataset.Dataset")
        return Dataset.objects.filter(
            Q(pk__in=self.datasets.values("pk")) | Q(project__owner=self)
        ).get_visible()

    def get_associated_records(self, base_model):
        """List the records that belong on the organisation's page, those in its projects too.

        Adds the records of every dataset in a project the organisation owns to what any
        contributor lists. Its members' records are not included.

        Args:
            base_model: ``Sample`` or ``Measurement``.

        Returns:
            The records, as a queryset.
        """
        owned = base_model.objects.filter(dataset__project__owner=self)
        return super().get_associated_records(base_model) | owned

    def get_current_memberships(self):
        """List the organisation's verified current members, the people who run it first.

        Returns:
            Affiliations with ``person`` loaded: the owner, then administrators, then members,
            each group by name.
        """
        memberships = (
            self.get_memberships()
            .current()
            .filter(type__gte=Affiliation.MembershipType.MEMBER)
            .prefetch_related("person__identifiers", "person__socialaccount_set")
        )
        return sorted(memberships, key=lambda m: (-m.type, m.person.name or ""))

    def has_member(self, user) -> bool:
        """Check whether a user is a verified current member.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            True when the user holds a current affiliation of type member or above.
        """
        if not getattr(user, "is_authenticated", False):
            return False
        return (
            self.affiliations.current()
            .filter(person_id=user.pk, type__gte=Affiliation.MembershipType.MEMBER)
            .exists()
        )

    def is_managed_by(self, user) -> bool:
        """Check whether a user keeps this organisation's record: its owner or an administrator.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            True when the user holds a current affiliation of type administrator or owner.
        """
        if not getattr(user, "is_authenticated", False):
            return False
        return (
            self.affiliations.current()
            .filter(person_id=user.pk, type__gte=Affiliation.MembershipType.ADMIN)
            .exists()
        )

    def is_editable_by(self, user) -> bool:
        """Say whether a user may edit this organization's profile.

        The owner and the administrators with a current affiliation may, and so may a community
        manager, while their account is active. A superuser, the holder of any other portal
        role and an ordinary member get no right from that alone.

        Args:
            user: The user, or an anonymous user for a visitor.

        Returns:
            True when the user is active and keeps this organization's record or is a community
            manager.
        """
        if not getattr(user, "is_active", False):
            return False
        return self.is_managed_by(user) or PortalRoles.is_held_by(
            user, PortalRoles.COMMUNITY_MANAGER
        )

    def get_descendant_ids(self):
        """Find every organization beneath this one, at any depth.

        Walks the chain downward a level at a time, so a loop already stored ends when it
        comes back to an organization it has seen.

        Returns:
            The primary keys of the sub-organizations, their own sub-organizations and so on.
            Empty for an organization that is not saved yet.
        """
        found = set()
        level = {self.pk} if self.pk else set()
        while level:
            level = (
                set(
                    Organization.objects.filter(parent_id__in=level).values_list(
                        "pk", flat=True
                    )
                )
                - found
            )
            found |= level
        return found

    def get_hierarchy(self):
        """Place the organisation among the organisations around it.

        Returns:
            ``parent`` (or None), ``siblings`` (the parent's sub-organisations, this one
            included, by name; empty without a parent) and ``children`` (this organisation's
            direct sub-organisations, by name).
        """
        parent = self.parent
        return {
            "parent": parent,
            "siblings": list(parent.sub_organizations.order_by("name"))
            if parent
            else [],
            "children": list(self.sub_organizations.order_by("name")),
        }

    def get_record_completeness(self):
        """Say which parts of a complete organisation record are filled in.

        Returns:
            A flag for each of ``ror``, ``image``, ``type``, ``location`` (city and country),
            ``profile`` and ``links``.
        """
        return {
            "ror": any(i.type_id == ROR for i in self.identifiers.all()),
            "image": bool(self.image),
            "type": bool(self.type),
            "location": bool(self.city and self.country),
            "profile": bool(self.profile),
            "links": bool(self.links),
        }

    def owner(self):
        """Return the organisation's current owner, derived through ``AffiliationQuerySet.owners()``.

        Returns:
            The owner, or None when there is none.
        """
        if membership := self.get_memberships().owners().first():
            return membership.person
        return None

    def transfer_ownership(self, new_owner):
        """Make an existing member the owner, demoting each current owner to admin, atomically.

        Only affiliation records change, as management rights are derived from them.
        Ended affiliations are left as they are.

        Args:
            new_owner: The person to become owner. Must be an active, claimed account with a
                current affiliation of member type or above.

        Raises:
            ValidationError: The person is not a member, holds a pending or ended affiliation,
                or is an unclaimed or deactivated account.
        """
        from django.core.exceptions import ValidationError
        from django.db import transaction

        new_owner_affiliation = self.affiliations.filter(person=new_owner).first()
        if new_owner_affiliation is None:
            raise ValidationError(
                _("%(person)s is not a member of %(organization)s.")
                % {"person": new_owner, "organization": self}
            )
        if new_owner_affiliation.end_date is not None:
            raise ValidationError(
                _("%(person)s's affiliation with %(organization)s has ended.")
                % {"person": new_owner, "organization": self}
            )
        if new_owner_affiliation.type < Affiliation.MembershipType.MEMBER:
            raise ValidationError(
                _(
                    "%(person)s's affiliation with %(organization)s is still "
                    "pending verification."
                )
                % {"person": new_owner, "organization": self}
            )
        if not new_owner.is_claimed:
            raise ValidationError(
                _("%(person)s has not claimed their account.") % {"person": new_owner}
            )
        if not new_owner.is_active:
            raise ValidationError(
                _("%(person)s's account is deactivated.") % {"person": new_owner}
            )

        with transaction.atomic():
            self.affiliations.owners().update(type=Affiliation.MembershipType.ADMIN)
            new_owner_affiliation.type = Affiliation.MembershipType.OWNER
            new_owner_affiliation.save()

    def as_geojson(self):
        """Return the organisation's location as a GeoJSON feature.

        Returns:
            The feature as a JSON string, or None when there is no location.
        """
        if self.location is None:
            return None
        return json.dumps(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [self.location.x, self.location.y],
                },
                "properties": {
                    "name": self.name,
                    "description": self.profile,
                    "icon": self.icon(),
                    "url": self.get_absolute_url(),
                },
            },
            default=float,
        )

    def get_location_display(self):
        """Return the organisation's city and country.

        Returns:
            The location text, or None when both are empty.
        """
        parts = []
        if self.city:
            parts.append(self.city)
        if self.country:
            parts.append(self.country.name)
        return ", ".join(parts) if parts else None

    @property
    def summary(self):
        """The organisation's type and place, joined by a middle dot, or an empty string."""
        parts = [
            self.get_type_display() if self.type else "",
            self.get_location_display() or "",
        ]
        return " · ".join(str(p) for p in parts if p)

    def get_initials(self):
        """Return the organisation's acronym when its name starts with one, else its initials.

        "GFZ Helmholtz Centre" gives "GFZ" and "University of Potsdam" gives "UP".

        Returns:
            The acronym or up to two capital letters, or an empty string when there is no name.
        """
        words = (self.name or "").split()
        if not words:
            return ""
        if words[0].isupper() and len(words[0]) <= 5:
            return words[0]
        capitals = "".join(w[:1] for w in words if w[:1].isupper())[:2]
        return capitals or words[0][:1].upper()


CONTRIBUTION_UNIQUE_PAIRING_MESSAGE = _(
    "This contributor is already credited on this object."
)


class Contribution(LifecycleModelMixin, OrderedModel):
    """A contributor's credit on a project, dataset, sample or measurement, based on the DataCite contributor schema.

    Attributes:
        objects: The contribution manager.
        content_type: The type of the credited object.
        object_id: The id of the credited object.
        content_object: The credited object.
        contributor: The person or organisation credited.
        roles: The roles held on this credit.
        affiliation: The organisation a person is credited from on this record, or None.
            It is kept with the record and does not follow the person's profile.
        level: What a person may do on the credited object. Empty for an organisation.
        in_citation: Whether a person is named in the record's formal citation and in
            the creator lists of its metadata. Off, they are credited and listed but
            left out.
    """

    objects = ContributionManager()
    content_type = models.ForeignKey(
        ContentType,
        verbose_name=_("content type"),
        help_text=_("The type of object this contribution is attributed to."),
        on_delete=models.CASCADE,
    )
    object_id = models.CharField(
        verbose_name=_("object id"),
        help_text=_("The id of the object this contribution is attributed to."),
        max_length=23,
    )
    content_object = GenericForeignKey("content_type", "object_id")
    contributor = models.ForeignKey(
        "contributors.Contributor",
        verbose_name=_("contributor"),
        help_text=_(
            "The person or organisation that contributed to the project or dataset."
        ),
        related_name="contributions",
        on_delete=models.PROTECT,
    )

    roles = MultiConceptField(
        vocabulary=CONTRIBUTOR_ROLES,
        blank=True,
        verbose_name=_("roles"),
        help_text=_("The roles assigned to the contributor for this contribution."),
    )

    affiliation = models.ForeignKey(
        "contributors.Organization",
        verbose_name=_("affiliation"),
        help_text=_(
            "The organization that the contributor is affiliated with for this contribution."
        ),
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    level = models.PositiveSmallIntegerField(
        verbose_name=_("level"),
        help_text=_(
            "What the person may do on this record: view, edit or manage. Empty for an "
            "organization, which holds no access."
        ),
        choices=ContributionLevel.choices,
        null=True,
        blank=True,
    )

    in_citation = models.BooleanField(
        verbose_name=_("in the citation"),
        help_text=_(
            "Whether the person is named in the record's citation and in the creator "
            "lists of its metadata. When off, they are still credited and listed on "
            "the record. An organization is always named."
        ),
        default=True,
        db_default=True,
    )

    class Meta:
        verbose_name = _("contribution")
        verbose_name_plural = _("contributions")
        constraints = [
            models.UniqueConstraint(
                fields=["content_type", "object_id", "contributor"],
                name="unique_contribution_per_contributor_object",
                violation_error_message=CONTRIBUTION_UNIQUE_PAIRING_MESSAGE,
            ),
        ]
        indexes = [
            models.Index(
                fields=["content_type", "object_id"],
                name="contribution_object_idx",
            ),
        ]
        ordering = ["object_id", "order"]

    def clean(self):
        """Refuse a duplicate credit and any stored role outside the roles vocabulary."""
        from django.core.exceptions import ValidationError

        super().clean()

        # Inline formsets validate before the parent supplies the content type, so wait for all three parts.
        if self.content_type_id and self.object_id and self.contributor_id:
            duplicate = (
                Contribution.objects.exclude(pk=self.pk)
                .filter(
                    content_type_id=self.content_type_id,
                    object_id=self.object_id,
                    contributor_id=self.contributor_id,
                )
                .exists()
            )
            if duplicate:
                raise ValidationError(CONTRIBUTION_UNIQUE_PAIRING_MESSAGE)

    @classmethod
    def add_to(cls, contributor, obj, roles=None, affiliation=None):
        """Credit a contributor on an object, adding roles to any already recorded.

        The credit is made through ``Crediting.credit``, so it refuses what that
        refuses. A person credited for the first time starts at the view level. A sample
        or measurement held as its base class is credited under its real type.

        Args:
            contributor: The person or organisation to credit.
            obj: The project, dataset, sample or measurement.
            roles: Addresses of contributor role concepts.
            affiliation: The organisation to set on a newly created credit. It is listed
                on the record too if it is not already.

        Returns:
            The contribution, created if it did not exist.

        Raises:
            ValidationError: When ``Crediting.credit`` refuses: a superuser, the account
                that stands for visitors, or a role the record's type does not offer.
        """
        from .services.crediting import Crediting

        return Crediting(obj).credit(
            contributor, roles=roles or (), organization=affiliation
        )

    def save(self, *args, **kwargs):
        """Refuse to credit a superuser outside debug mode, then save.

        Only a new credit, or one moved to another contributor, is checked. A person
        made a superuser after being credited keeps the credit, and it can still be
        edited.
        """
        if (
            settings.DEBUG is False
            and self.gives_credit_to_new_contributor()
            and Person.objects.filter(
                pk=self.contributor_id, is_superuser=True
            ).exists()
        ):
            raise ValueError(
                _(
                    "Superusers cannot be contributors. Please remove the superuser status or use a different account."
                )
            )

        return super().save(*args, **kwargs)

    def gives_credit_to_new_contributor(self):
        """Say whether saving creates the credit or moves it to another contributor.

        Returns:
            True for a new credit, or one whose stored contributor differs from its own.
        """
        if self._state.adding or self.pk is None:
            return True
        stored = (
            Contribution.objects.filter(pk=self.pk)
            .values_list("contributor_id", flat=True)
            .first()
        )
        return stored != self.contributor_id

    def __str__(self):
        """Return the credited contributor."""
        return force_str(self.contributor)

    def __repr__(self):
        """Return the contributor and roles."""
        return f"<{self.contributor}: {self.roles}>"

    def is_person(self):
        """Check whether the contributor is a person.

        Returns:
            True when the contributor is a ``Person``.
        """
        return isinstance(self.contributor, Person)

    def get_absolute_url(self):
        """Return the URL of the contributor's profile."""
        return self.contributor.get_absolute_url()


class ContributorIdentifier(LifecycleModelMixin, AbstractIdentifier):
    """An external identifier of a contributor, such as an ORCID iD or a ROR id.

    Types are drawn from the contributor identifier collection, so a person cannot hold a
    specimen identifier such as an IGSN.

    Attributes:
        type: The kind of identifier, from the contributor identifier types.
        related: The contributor the identifier belongs to.
    """

    type = ConceptField(
        vocabulary=IDENTIFIER_TYPES,
        collection=f"{IDENTIFIER_TYPES}/contributor",
        related_name="+",
        verbose_name=_("type"),
        help_text=_("The kind of identifier, from the contributor identifier types."),
    )
    related = models.ForeignKey(
        "Contributor",
        verbose_name=_("contributor"),
        help_text=_("The contributor this identifier belongs to."),
        on_delete=models.CASCADE,
    )

    @property
    def resolver_url(self):
        """The address the identifier resolves to, or None for a type with no resolver."""
        return self.get_absolute_url()

    def clean(self):
        """Refuse a second identifier of the same type, with a message naming the type."""
        from django.core.exceptions import ValidationError

        super().clean()
        if self.related_id and self.type_id:
            duplicates = ContributorIdentifier.objects.filter(
                related_id=self.related_id, type=self.type_id
            )
            if self.pk:
                duplicates = duplicates.exclude(pk=self.pk)
            if duplicates.exists():
                raise ValidationError(
                    {
                        "type": _(
                            "This contributor already has an identifier of type "
                            "'%(type)s'."
                        )
                        % {"type": self.type}
                    }
                )

    @hook(AFTER_CREATE)
    @hook(AFTER_UPDATE, when_any=["value", "type"], has_changed=True)
    def dispatch_sync_task(self):
        """Queue a sync once the transaction commits, for a new or changed identifier."""
        from django.db import transaction

        def dispatch():
            try:
                from .tasks import sync_contributor_identifier

                sync_contributor_identifier.delay(self.pk)
            except Exception as e:
                logger.warning(
                    f"Failed to dispatch sync task for identifier {self.pk}: {e}"
                )

        transaction.on_commit(dispatch)


class WithheldProfile(models.Model):
    """The details of a person who asked not to be named, kept apart from the profile.

    The profile itself holds only the placeholder name, so every reader of a person
    gives the placeholder. Nothing here is shown to a visitor.

    Attributes:
        person: The person whose details are withheld.
        details: The name, first and last names, other names, biography, links, image
            name, synced registry data and personal identifiers the profile held.
        added: When the details were withheld.
        withheld_by: The person who decided, empty when they have been deleted.
    """

    person = models.OneToOneField(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="withheld",
        verbose_name=_("person"),
        help_text=_("The person whose name and details are withheld."),
    )
    details = models.JSONField(
        _("details"),
        default=dict,
        help_text=_(
            "The values the profile held before they were withheld. They name the "
            "person, so they are never shown."
        ),
    )
    withheld_by = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name=_("withheld by"),
        help_text=_("The person who decided to withhold the name."),
    )

    class Meta:
        verbose_name = _("withheld profile")
        verbose_name_plural = _("withheld profiles")

    def __str__(self):
        """Return the placeholder name, never the withheld details."""
        return str(self.person)


class ClaimMethod(models.TextChoices):
    """The ways a profile can be claimed."""

    ORCID = "orcid", _("ORCID Social Login")
    EMAIL = "email", _("Email Verification")
    TOKEN = "token", _("Claim Token Link")
    ADMIN_MERGE = "admin_merge", _("Admin-Initiated Merge")
    ADMIN_MANUAL = "admin_manual", _("Admin Manual Activation")


class ClaimingAuditLogManager(models.Manager):
    """Manager with filters for the claiming audit log."""

    def for_person(self, pk):
        """Filter to events where the person was the source or the target.

        Args:
            pk: The person's primary key.

        Returns:
            Matching log entries.
        """
        return self.filter(
            models.Q(source_person_id=pk) | models.Q(target_person_id=pk)
        )

    def failures(self):
        """Filter to failed claim attempts.

        Returns:
            Log entries where ``success`` is false.
        """
        return self.filter(success=False)

    def by_method(self, method: str):
        """Filter to one claiming method.

        Args:
            method: A :class:`ClaimMethod` value.

        Returns:
            Matching log entries.
        """
        return self.filter(method=method)

    def recent(self, days: int = 30):
        """Filter to events within the last few days.

        Args:
            days: How many days back to include.

        Returns:
            Matching log entries.
        """
        from datetime import timedelta

        from django.utils import timezone as tz

        cutoff = tz.now() - timedelta(days=days)
        return self.filter(timestamp__gte=cutoff)


class ClaimingAuditLog(models.Model):
    """Immutable audit trail of profile claiming events, created once and never updated.

    Attributes:
        objects: The audit log manager.
        timestamp: When the event happened.
        method: How the claim was made.
        source_person: The unclaimed person being claimed.
        target_person: The resulting claimed person.
        initiated_by: The admin who started the claim, when admin-driven.
        ip_address: The requester's IP address.
        success: Whether the claim succeeded.
        failure_reason: Why the claim failed.
        details: Extra structured details.
    """

    objects = ClaimingAuditLogManager()

    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("timestamp"),
        help_text=_("When the claim was attempted."),
    )

    method = models.CharField(
        max_length=20,
        choices=ClaimMethod.choices,
        verbose_name=_("method"),
        help_text=_("How the claim was made."),
    )

    source_person = models.ForeignKey(
        "contributors.Person",
        on_delete=models.SET_NULL,
        null=True,
        related_name="claim_log_as_source",
        verbose_name=_("source person"),
        help_text=_("The unclaimed Person being claimed."),
    )

    target_person = models.ForeignKey(
        "contributors.Person",
        on_delete=models.SET_NULL,
        null=True,
        related_name="claim_log_as_target",
        verbose_name=_("target person"),
        help_text=_("The resulting claimed Person."),
    )

    initiated_by = models.ForeignKey(
        "contributors.Person",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="claim_log_initiated",
        verbose_name=_("initiated by"),
        help_text=_("Admin who initiated the claim, if admin-driven."),
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name=_("IP address"),
        help_text=_("The address the claim request came from."),
    )

    success = models.BooleanField(
        verbose_name=_("success"),
        help_text=_("Whether the claim went through."),
    )

    failure_reason = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name=_("failure reason"),
        help_text=_("Why the claim was refused, when it failed."),
    )

    details = models.JSONField(
        default=dict,
        verbose_name=_("details"),
        help_text=_("Further details of the attempt, kept for the record."),
    )

    class Meta:
        verbose_name = _("claiming audit log")
        verbose_name_plural = _("claiming audit logs")
        ordering = ["-timestamp"]

    def save(self, *args, **kwargs):
        """Refuse to update an existing entry, then save."""
        if self.pk:
            raise ValueError(
                "ClaimingAuditLog records are immutable and cannot be updated."
            )
        super().save(*args, **kwargs)

    def __str__(self):
        """Return the method, both people and the outcome."""
        return f"{self.method} | {self.source_person} → {self.target_person} | {'✓' if self.success else '✗'}"


def forwards():
    """Keep one primary email address for each user with several, preferring the one matching the user's email."""
    EmailAddress = apps.get_model("account.EmailAddress")
    User = apps.get_model(settings.AUTH_USER_MODEL)
    user_email_field = getattr(settings, "ACCOUNT_USER_MODEL_EMAIL_FIELD", "email")

    def get_users_with_multiple_primary_email():
        user_uuids = []
        for email_address_dict in (
            EmailAddress.objects.filter(primary=True)
            .values("user")
            .annotate(Count("user"))
            .filter(user__count__gt=1)
        ):
            user_uuids.append(email_address_dict["user"])
        return User.objects.filter(uuid__in=user_uuids)

    def unset_extra_primary_emails(user):
        qs = EmailAddress.objects.filter(user=user, primary=True)
        primary_email_addresses = list(qs)
        if not primary_email_addresses:
            return
        primary_email_address = primary_email_addresses[0]
        if user_email_field:
            for address in primary_email_addresses:
                if address.email.lower() == getattr(user, user_email_field, "").lower():
                    primary_email_address = address
                    break
        qs.exclude(uuid=primary_email_address.uuid).update(primary=False)

    for user in get_users_with_multiple_primary_email().iterator():
        unset_extra_primary_emails(user)
