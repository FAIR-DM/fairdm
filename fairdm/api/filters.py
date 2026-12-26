"""FairDM API filter backends."""

from __future__ import annotations

import contextlib
import copy
from typing import TYPE_CHECKING, Any, cast

import django_filters
from django.core.exceptions import FieldDoesNotExist
from django.db.models import Model, Q
from django.db.models.constants import LOOKUP_SEP
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _
from django_filters.constants import EMPTY_VALUES
from django_filters.filters import QuerySetRequestMixin
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from guardian.conf import settings as guardian_settings
from rest_framework.filters import BaseFilterBackend

from fairdm.contrib.autocomplete.filters import RecordMultipleFilter
from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.contributors.choices import (
    ContributionLevel,
    IdentifierLookup,
    OrganizationType,
)
from fairdm.contrib.contributors.models import Affiliation, Organization, Person
from fairdm.core.managers import no_private_project, released_to_everyone
from fairdm.core.models import Dataset, Project, Sample
from fairdm.core.searching import RankedSearchFilter, SearchFields
from fairdm.core.utils import get_objects_for_user

if TYPE_CHECKING:
    from rest_framework.request import Request
    from rest_framework.views import APIView


def get_public_filter(model) -> Q:
    """Return a queryset condition that selects publicly-visible records.

    Project and Dataset carry an integer ``visibility`` field, and a private project also hides
    the datasets in it. Sample and Measurement have none: they are public when their dataset is
    public and published and no private project hides it, as the portal has it.

    Args:
        model: The model class to build the filter for.

    Returns:
        A ``Q`` to pass to ``queryset.filter()``, or an empty ``Q`` when the model has no
        known visibility field and filtering should be skipped.
    """
    from django.db.models import IntegerField

    with contextlib.suppress(Exception):
        field = model._meta.get_field("visibility")
        if isinstance(field, IntegerField):
            from fairdm.utils.choices import Visibility

            public = Q(visibility=Visibility.PUBLIC)
            if issubclass(model, Dataset):
                return public & no_private_project()
            return public

    with contextlib.suppress(Exception):
        model._meta.get_field("dataset")
        return released_to_everyone()

    return Q()


class FairDMVisibilityFilter(BaseFilterBackend):
    """Queryset-level visibility filter for FairDM API list endpoints.

    Restricts list querysets to objects the requesting user can see:

    - Projects with ``visibility=PUBLIC`` are always included, and so are datasets unless a
      private project hides them. Samples and
      measurements are included when their dataset is public and published and no private
      project hides it: a public dataset that is not published shows its own record and keeps
      its data back.
    - Records the user holds at least the view level on, directly or from the dataset or
      project above, are also included. Rows that django-guardian stores for a project, dataset,
      sample or measurement grant nothing.
    - For any other model, records where the user holds a stored guardian 'view' permission.

    Both sets are combined in one query to avoid N+1 queries.

    For models with no known visibility mechanism (such as Organization), the
    filter returns the full queryset, making all records publicly accessible. The people
    list leaves accounts out in its own queryset.
    Override ``filter_queryset()`` in a viewset subclass for stricter filtering.

    This replaces ``ObjectPermissionsFilter`` from ``djangorestframework-guardian``,
    which requires explicit guardian entries for *all* objects and so hides
    publicly-visible records that have no guardian permission rows.
    """

    @staticmethod
    def hidden_contributors():
        """Select the contributors the contributor list leaves out.

        Returns:
            The primary keys of superusers and of the anonymous account, as
            ``Person.objects.real()`` leaves them out of the portal's own lists.
        """
        return Person.objects.filter(
            Q(is_superuser=True) | Q(email=guardian_settings.ANONYMOUS_USER_NAME)
        ).values("pk")

    def filter_queryset(self, request: Request, queryset, view: APIView):
        """Limit the queryset to public records plus those the user may view."""
        public_filter = get_public_filter(queryset.model)

        if not public_filter:
            return queryset

        if request.user and request.user.is_authenticated:
            public_qs = queryset.filter(public_filter)
            model = queryset.model
            core = getattr(model, "type_of", None) or model
            if RecordAccess.is_core_model(core):
                manager = getattr(core, "all_objects", core.objects)
                held = manager.accessible_to(request.user, ContributionLevel.VIEW)
                permitted_qs = queryset.filter(pk__in=held.values("pk"))
            else:
                view_perm = f"{model._meta.app_label}.view_{model._meta.model_name}"
                permitted_qs = get_objects_for_user(request.user, view_perm, queryset)
            return (public_qs | permitted_qs).distinct()

        return queryset.filter(public_filter)


def search_filter(fields, searched):
    """Return the list's ``q`` parameter: the search the portal's own list runs.

    Args:
        fields: The paths the list is searched by, from ``SearchFields``.
        searched: The fields in words, for the parameter's description in the API
            documentation.

    Returns:
        The filter, which ranks the closest matches first.
    """
    return RankedSearchFilter(
        fields=fields,
        help_text=format_lazy(
            _(
                "Only records with a word that starts like, or is close to, each word "
                "sent, closest first. The same search as the portal's list. It matches {fields}."
            ),
            fields=searched,
        ),
    )


class DatasetFilterSet(django_filters.FilterSet):
    """Narrows a list to the records of one dataset, named by its short identifier.

    A database number names no dataset and is refused, as is an identifier of a dataset the
    caller may not see.
    """

    dataset = django_filters.ModelChoiceFilter(
        field_name="dataset",
        to_field_name="uuid",
        queryset=Dataset.all_objects.all(),
    )

    def __init__(self, *args, **kwargs):
        """Offer only the datasets the requesting user may see, and no content-type filter."""
        super().__init__(*args, **kwargs)
        self.filters["dataset"].queryset = self.visible(Dataset.all_objects.all())
        # A relation filter without an identifier takes a database number, which the API
        # does not accept. A type's own filter set may need it while it is built, so it
        # goes only now.
        for name, filter_ in list(self.filters.items()):
            if self.drops(filter_):
                del self.filters[name]

    @staticmethod
    def drops(filter_) -> bool:
        """Say whether the API removes a filter when it builds the filter set for a request.

        Args:
            filter_: A filter of the filter set.

        Returns:
            True for a relation filter that does not match on the short identifier.
        """
        return (
            isinstance(filter_, QuerySetRequestMixin)
            and filter_.extra.get("to_field_name") != "uuid"
        )

    def visible(self, queryset):
        """Limit a queryset of filter choices to what the requesting user may see.

        Args:
            queryset: The records the filter would otherwise offer.

        Returns:
            The records the list filter would let the requesting user see.
        """
        if hasattr(queryset, "non_polymorphic"):
            queryset = queryset.non_polymorphic()
        return FairDMVisibilityFilter().filter_queryset(self.request, queryset, None)

    @classmethod
    def match_relations_on_uuid(cls) -> None:
        """Make every relation filter of this class that can match on ``uuid`` do so.

        The filters are replaced by copies, so a filter set the portal's own pages share is
        left as it was. Call it on a class built for the API. A relation whose model has no
        ``uuid`` keeps its filter here and loses it when the filter set is built.
        """
        for name, filter_ in list(cls.base_filters.items()):
            if not isinstance(filter_, QuerySetRequestMixin):
                continue
            if isinstance(filter_, RecordMultipleFilter):
                filter_ = filter_.for_api()
            related = cls.related_model(filter_)
            if related is None or not any(
                field.name == "uuid" for field in related._meta.concrete_fields
            ):
                continue
            matching = copy.deepcopy(filter_)
            matching.extra["to_field_name"] = "uuid"
            if isinstance(matching, django_filters.ModelMultipleChoiceFilter):
                # It reads the chosen records' `uuid` but filters on `field_name` as given.
                matching.field_name += f"{LOOKUP_SEP}uuid"
            cls.base_filters[name] = matching

    @classmethod
    def related_model(cls, filter_) -> type[Model] | None:
        """Return the model a relation filter chooses among.

        Args:
            filter_: A relation filter of this class.

        Returns:
            The model at the end of the filter's field path, or ``None`` when the path does
            not end on a relation.
        """
        model: Any = cls._meta.model
        for segment in filter_.field_name.split(LOOKUP_SEP):
            try:
                field = model._meta.get_field(segment)
            except FieldDoesNotExist:
                return None
            model = field.related_model
            if model is None:
                return None
        return cast("type[Model]", model)


class SampleFilterSet(DatasetFilterSet):
    """Narrows a list to the records made on one sample, named by its short identifier."""

    sample = django_filters.ModelChoiceFilter(
        field_name="sample",
        to_field_name="uuid",
        queryset=Sample.objects.none(),
    )

    def __init__(self, *args, **kwargs):
        """Offer only the samples the requesting user may see."""
        super().__init__(*args, **kwargs)
        self.filters["sample"].queryset = self.visible(Sample.objects.all())


class ChangedSinceFilterSet(django_filters.FilterSet):
    """Narrows a list to the records changed after, and before, a moment.

    Each value is an ISO 8601 date or date-time, compared with the record's ``modified`` time
    as given. A date alone means the start of that day, and a time without an offset is read
    in the portal's time zone. A value that cannot be read is refused with a 400 naming the
    parameter.
    """

    modified_after = django_filters.IsoDateTimeFilter(
        field_name="modified",
        lookup_expr="gte",
        help_text=_("Only records changed at or after this ISO 8601 moment."),
    )
    modified_before = django_filters.IsoDateTimeFilter(
        field_name="modified",
        lookup_expr="lte",
        help_text=_("Only records changed at or before this ISO 8601 moment."),
    )


class IdentifierFilter(django_filters.CharFilter):
    """Narrows a list to the contributor that holds an identifier.

    The value is an identifier as stored, such as an ORCID iD, or the address it resolves to:
    the address of a known scheme is taken off the front, with or without a trailing slash
    and with ``http`` or ``https``. A value is also matched with its spaces removed, as an
    ISNI is written in groups of four and stored without them.
    """

    def __init__(self, *args, **kwargs):
        """Match ``identifiers__value``, which the filter set's own models carry.

        Args:
            *args: Passed to ``CharFilter``.
            **kwargs: Passed to ``CharFilter``.
        """
        kwargs.setdefault("field_name", "identifiers__value")
        super().__init__(*args, **kwargs)

    @staticmethod
    def bare(value: str) -> str:
        """Take the scheme address off the front of an identifier.

        Args:
            value: The value sent, which may be an identifier or its address.

        Returns:
            The identifier, trimmed and without a known scheme address or trailing slash.
        """
        value = value.strip().rstrip("/")
        for root in IdentifierLookup.values():
            address = root.rstrip("/")
            for scheme in ("https://", "http://"):
                candidate = scheme + address.split("://", 1)[1]
                if value.lower().startswith(candidate.lower() + "/"):
                    return value[len(candidate) + 1 :].strip()
        return value

    def filter(self, qs, value):
        """Keep the contributors holding the identifier.

        Args:
            qs: The queryset to narrow.
            value: The value sent.

        Returns:
            The contributors that hold it, or all of them when no value was sent.
        """
        if value in EMPTY_VALUES:
            return qs
        bare = self.bare(value)
        if not bare:
            return qs.none()
        matching = Q(**{self.field_name: bare}) | Q(
            **{self.field_name: bare.replace(" ", "")}
        )
        return qs.filter(matching).distinct()


class PersonFilterSet(django_filters.FilterSet):
    """Narrows the people list to an organization's members, or to the holder of an identifier.

    ``organization`` is the short identifier of an organization. It keeps the people with a
    verified affiliation to it that has not ended, and refuses a database number.
    """

    organization = extend_schema_field(OpenApiTypes.STR)(
        django_filters.ModelChoiceFilter(
            method="narrow_to_members",
            to_field_name="uuid",
            queryset=Organization.objects.all(),
            help_text=_(
                "Only people with a verified affiliation to this organization that has "
                "not ended."
            ),
        )
    )
    q = search_filter(SearchFields.person, _("a person's name and alternative names"))
    identifier = IdentifierFilter(
        help_text=_(
            "Only the person holding this identifier, given as the value or as its address."
        ),
    )

    class Meta:
        model = Person
        fields: list[str] = []

    def narrow_to_members(self, queryset, name, organization):
        """Keep the people with a verified, current affiliation to the organization.

        Args:
            queryset: The people to narrow.
            name: The name of the filter.
            organization: The organization chosen.

        Returns:
            The people with an affiliation to it of at least the member level and no end date.
        """
        return queryset.filter(
            affiliations__organization=organization,
            affiliations__type__gte=Affiliation.MembershipType.MEMBER,
            affiliations__end_date__isnull=True,
        )


class OrganizationFilterSet(django_filters.FilterSet):
    """Narrows the organizations list by type, country, parent or identifier.

    ``type`` is the stored code and ``country`` the two-letter code. ``parent_organization`` is
    the short identifier of an organization, and a database number is refused. ``top_level``
    true keeps the organizations that are part of no other, and false those that are part of
    one.
    """

    q = search_filter(
        SearchFields.organization, _("an organization's name and alternative names")
    )
    type = django_filters.ChoiceFilter(
        choices=OrganizationType.choices,
        help_text=_("Only organizations of this type, given as the stored code."),
    )
    country = django_filters.CharFilter(
        help_text=_(
            "Only organizations in this country, given as its two-letter code."
        ),
    )
    parent_organization = django_filters.ModelChoiceFilter(
        field_name="parent",
        to_field_name="uuid",
        queryset=Organization.objects.all(),
        help_text=_("Only organizations that are part of this organization."),
    )
    top_level = django_filters.BooleanFilter(
        method="narrow_to_top_level",
        help_text=_(
            "True for organizations that are part of no other, false for those that are."
        ),
    )
    identifier = IdentifierFilter(
        help_text=_(
            "Only the organization holding this identifier, given as the value or as its address."
        ),
    )

    class Meta:
        model = Organization
        fields: list[str] = []

    def narrow_to_top_level(self, queryset, name, value):
        """Keep the organizations with no parent, or those with one.

        Args:
            queryset: The organizations to narrow.
            name: The name of the filter.
            value: True for organizations with no parent, false for those with one.

        Returns:
            The narrowed organizations.
        """
        return queryset.filter(parent__isnull=value)


class ContributorRecordsFilterSet(django_filters.FilterSet):
    """Narrows the project list or the dataset list to the records a contributor is credited on.

    ``contributor`` is the short identifier of a person the people list shows, or of an
    organization. The answer holds public records only, whoever asks, and only records the
    contributor is credited on: a project an organization owns without a credit is left out.
    An identifier that names nobody gives an empty list.
    """

    contributor = django_filters.CharFilter(
        method="narrow_to_credited",
        help_text=_(
            "Only the public records this person or organization is credited on, "
            "given as its short identifier."
        ),
    )

    def narrow_to_credited(self, queryset, name, value):
        """Keep the public records the contributor is credited on.

        Args:
            queryset: The projects or the datasets to narrow.
            name: The name of the filter.
            value: The short identifier sent.

        Returns:
            The projects or datasets credited to the contributor, which may be none.
        """
        contributor = (
            Person.objects.real().filter(uuid=value).first()
            or Organization.objects.filter(uuid=value).first()
        )
        if contributor is None:
            return queryset.none()
        credited = (
            contributor.projects
            if issubclass(queryset.model, Project)
            else contributor.datasets
        )
        return queryset.filter(pk__in=credited.get_visible().values("pk"))


class ProjectRecordsFilterSet(ContributorRecordsFilterSet):
    """The project list's filters: those of every contributor's records, and the search."""

    q = search_filter(
        SearchFields.project,
        _("a project's name, short identifier and external identifiers"),
    )


class DatasetRecordsFilterSet(ContributorRecordsFilterSet):
    """The dataset list's filters: those of every contributor's records, and the search."""

    q = search_filter(
        SearchFields.dataset,
        _(
            "a dataset's name, short identifier, external identifiers, descriptions "
            "and keywords"
        ),
    )


class FairDMFilterBackend(DjangoFilterBackend):
    """Django-filter backend that gives every list its changed-since filters and its parents.

    Every list takes ``modified_after`` and ``modified_before``. A sample list also takes its
    dataset, and a measurement list its dataset and sample.

    The filters a registered type declares match related records by database number, and are
    shared with the portal's own pages. Here every relation filter matches by short identifier,
    a number is refused, and a filter on a relation with no identifier is left out.
    """

    generated_filtersets: dict[tuple, type] = {}

    def get_filterset_class(self, view, queryset=None):
        """Build the list's filter set: the type's own, the parent filters and changed-since.

        Args:
            view: The view being filtered.
            queryset: The queryset being filtered.

        Returns:
            The filter set to use. The portal's own filter set for the type is left as it is;
            the filters are added to a class built here.
        """
        filterset_class = super().get_filterset_class(view, queryset)
        parent_filterset = getattr(view, "parent_filterset", None)
        key = (filterset_class, parent_filterset, queryset.model)
        if key not in self.generated_filtersets:
            bases = tuple(
                base
                for base in (parent_filterset, filterset_class, ChangedSinceFilterSet)
                if base
            )
            attrs = {}
            if filterset_class is None:
                attrs["Meta"] = type(
                    "Meta", (), {"model": queryset.model, "fields": []}
                )
            name = f"{queryset.model.__name__}FilterSet"
            generated = type(name, bases, attrs)
            if parent_filterset is not None:
                generated.match_relations_on_uuid()
            self.generated_filtersets[key] = generated
        return self.generated_filtersets[key]
