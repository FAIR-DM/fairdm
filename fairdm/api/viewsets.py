"""API viewsets.

This module provides:

- :class:`BaseViewSet` — the base class for all FairDM API viewsets.
- :class:`ProjectViewSet`, :class:`DatasetViewSet` — full CRUD viewsets for
  core models.
- :class:`PersonViewSet`, :class:`OrganizationViewSet` — read-only viewsets for the people
  and the organizations a portal holds.
- :func:`generate_viewset` — factory that creates a ``ModelViewSet`` subclass
  from a registry :class:`~fairdm.registry.ModelConfiguration`.
"""

from __future__ import annotations

from typing import Any

from django.core.exceptions import FieldDoesNotExist
from django.db.models import (
    ForeignKey,
    ManyToManyField,
    Prefetch,
    ProtectedError,
    RestrictedError,
)
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers, status
from rest_framework.exceptions import APIException, PermissionDenied
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from fairdm.api.filters import (
    ContributorRecordsFilterSet,
    DatasetFilterSet,
    FairDMFilterBackend,
    FairDMVisibilityFilter,
    OrganizationFilterSet,
    PersonFilterSet,
    SampleFilterSet,
)
from fairdm.api.schema import CORE_HEADINGS, TypeDescription
from fairdm.api.serializers import (
    DatasetSerializer,
    OrganizationListSerializer,
    OrganizationSerializer,
    PersonListSerializer,
    PersonSerializer,
    ProjectSerializer,
    _validate_measurement_serializer,
    _validate_sample_serializer,
)
from fairdm.contrib.contributors.models import Affiliation, Organization, Person
from fairdm.contrib.formats.rendering import FormatsViewSetMixin
from fairdm.core.models import Dataset, Measurement, Project, Sample
from fairdm.core.project.models import PublicDatasetsProtect

#: The actions of a generated viewset, each of which is titled with its type's name.
ACTIONS = ("list", "retrieve", "create", "update", "partial_update", "destroy")


def under_heading(heading: str, actions: tuple[str, ...] = ACTIONS):
    """Group a viewset's operations under one heading of the generated documentation.

    Args:
        heading: The tag every operation carries.
        actions: The actions the viewset serves.

    Returns:
        A class decorator.
    """
    return extend_schema_view(
        **{action: extend_schema(tags=[heading]) for action in actions}
    )


class DeleteRefused(APIException):
    """A delete the portal refuses for the state the record is in, answered 409 with a reason."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = _("This record cannot be deleted in its present state.")
    default_code = "delete_refused"


class BaseViewSet(FormatsViewSetMixin, ModelViewSet):
    """Internal base class — see generated subclasses for API documentation.

    Portal developers: use :func:`generate_viewset` or subclass the per-model
    viewsets that appear in the browsable API at ``/api/v1/``.
    """

    lookup_field = "uuid"

    def perform_create(self, serializer: serializers.BaseSerializer) -> None:
        """Require an authenticated user before saving."""
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to create objects.")
        serializer.save()

    def perform_update(self, serializer: serializers.BaseSerializer) -> None:
        """Require an authenticated user before saving."""
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to update objects.")
        serializer.save()

    def perform_destroy(self, instance) -> None:
        """Require an authenticated user before deleting, and refuse what the portal refuses.

        Raises:
            PermissionDenied: When the caller is not signed in.
            DeleteRefused: When the record has public datasets or other records depend on it.
                The reason is written here and names no other record, which the caller may not
                be allowed to see.
        """
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to delete objects.")
        try:
            instance.delete()
        except PublicDatasetsProtect as error:
            raise DeleteRefused(
                _(
                    "This project has public datasets. Make them private or delete them first."
                )
            ) from error
        except (ProtectedError, RestrictedError) as error:
            raise DeleteRefused(
                _("Other records depend on this one. Delete or move them first.")
            ) from error


@under_heading(CORE_HEADINGS["projects"])
class ProjectViewSet(BaseViewSet):
    """Research projects registered in the portal.

    Projects are the top-level organizational unit containing datasets, samples,
    and measurements. Use this endpoint to browse, create, and manage projects
    you have permission to access.
    """

    serializer_class = ProjectSerializer
    filterset_class = ContributorRecordsFilterSet
    ordering_fields = ("name", "added", "modified", "status", "uuid")

    def get_queryset(self):
        """Return all projects, with what the serializer reads loaded."""
        return ProjectSerializer.load_related(Project.objects.all())

    def perform_create(self, serializer: serializers.BaseSerializer) -> None:
        """Save a new project, recording the request user as its creator."""
        # `created_by` is set in the same save, not a second
        # write that re-fires signals.
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to create objects.")
        serializer.save(created_by=self.request.user)


@under_heading(CORE_HEADINGS["datasets"])
class DatasetViewSet(BaseViewSet):
    """Datasets within research projects.

    Each dataset contains samples and associated measurements. Use this endpoint
    to query, add, and manage datasets you have permission to access.
    """

    serializer_class = DatasetSerializer
    filterset_class = ContributorRecordsFilterSet
    ordering_fields = ("name", "added", "modified", "uuid")

    def get_queryset(self):
        """Return all datasets, including private ones the visibility filter admits."""
        # `all_objects`, not `objects`: the default manager would hide a private
        # dataset from a user who holds `view_dataset` before the filter can admit it.
        return DatasetSerializer.load_related(Dataset.all_objects.all())

    def perform_create(self, serializer: serializers.BaseSerializer) -> None:
        """Save a new dataset, recording the request user as its creator."""
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to create objects.")
        serializer.save(created_by=self.request.user)


@under_heading(CORE_HEADINGS["people"], ("list", "retrieve"))
class PersonViewSet(FormatsViewSetMixin, ReadOnlyModelViewSet):
    """People credited on the portal's projects, datasets, samples and measurements.

    A person's profile is publicly accessible (read-only). Use this endpoint to look up the
    individuals associated with portal data.
    """

    lookup_field = "uuid"
    permission_classes = (AllowAny,)
    serializer_class = PersonSerializer
    filterset_class = PersonFilterSet
    ordering_fields = ("name", "last_name", "added", "modified", "uuid")

    def get_serializer_class(self):
        """Serve a list entry for the list, and the whole person for one record."""
        if self.action == "list":
            return PersonListSerializer
        return PersonSerializer

    def get_queryset(self):
        """Return the people the portal's own lists show, with what the serializer reads.

        Leaves out superusers and the anonymous account, as ``Person.objects.real()`` does.
        """
        return (
            Person.objects.real()
            .prefetch_related("identifiers", "affiliations__organization")
            .order_by("name", "pk")
        )


@under_heading(CORE_HEADINGS["organizations"], ("list", "retrieve"))
class OrganizationViewSet(FormatsViewSetMixin, ReadOnlyModelViewSet):
    """Organizations credited on the portal's records, or that people are affiliated with.

    An organization's profile is publicly accessible (read-only). Use this endpoint to look up
    the institutions associated with portal data.
    """

    lookup_field = "uuid"
    permission_classes = (AllowAny,)
    serializer_class = OrganizationSerializer
    filterset_class = OrganizationFilterSet
    ordering_fields = ("name", "added", "modified", "uuid")

    def get_serializer_class(self):
        """Serve a list entry for the list, and the whole organization for one record."""
        if self.action == "list":
            return OrganizationListSerializer
        return OrganizationSerializer

    def get_queryset(self):
        """Return all organizations, with what the serializer reads.

        A single record also loads its parent, its sub-organizations and its current verified
        affiliations with their people, which the list does not show.
        """
        queryset = Organization.objects.prefetch_related("identifiers").order_by(
            "name", "pk"
        )
        if self.action == "list":
            return queryset
        members = Affiliation.objects.current().filter(
            type__gte=Affiliation.MembershipType.MEMBER
        )
        return queryset.select_related("parent").prefetch_related(
            "sub_organizations",
            Prefetch("affiliations", queryset=members.select_related("person")),
        )


def sortable_fields(model, serializer_cls) -> list[str]:
    """List the fields a list may be sorted on: the model's own columns the serializer returns.

    Args:
        model: The model the list serves.
        serializer_cls: The serializer the list uses.

    Returns:
        The names of the stored, non-relational fields among the serializer's fields.
    """
    declared = serializer_cls.Meta.fields
    if declared == "__all__":
        declared = [field.name for field in model._meta.concrete_fields]
    names = []
    for name in declared:
        try:
            field = model._meta.get_field(name)
        except FieldDoesNotExist:
            continue
        if field.concrete and not field.is_relation:
            names.append(name)
    return names


def load_relations(queryset, serializer_cls):
    """Load the relations a serializer returns, so a list reads no query per record.

    Args:
        queryset: The records about to be serialized, with the serializer's parents loaded.
        serializer_cls: The serializer the list uses.

    Returns:
        The queryset with each foreign key and one-to-one among the serializer's fields
        selected and each many-to-many prefetched, apart from the parents it already loads.
    """
    model = queryset.model
    declared = serializer_cls.Meta.fields
    if declared == "__all__":
        declared = [
            field.name
            for field in (*model._meta.concrete_fields, *model._meta.many_to_many)
        ]
    selected, prefetched = [], []
    for name in declared:
        if name in getattr(serializer_cls, "parents", ()):
            continue
        try:
            field = model._meta.get_field(name)
        except FieldDoesNotExist:
            continue
        if isinstance(field, ManyToManyField):
            prefetched.append(name)
        elif isinstance(field, ForeignKey):
            selected.append(name)
    return queryset.select_related(*selected).prefetch_related(*prefetched)


def generate_viewset(config: Any, base_class: type = BaseViewSet) -> type:
    """Generate a :class:`ModelViewSet` subclass from a registry config.

    The serializer is whatever ``config.get_serializer_class()`` returns: the class named in the
    registration, or one the registry builds from the configured fields. A sample or measurement
    serializer must build on the base serializer of its kind.

    Args:
        config: A :class:`~fairdm.registry.ModelConfiguration` instance from the
            FairDM registry.
        base_class: Base viewset class (default: :class:`BaseViewSet`).

    Returns:
        A ``ModelViewSet`` subclass configured for ``config.model``.

    Raises:
        ImproperlyConfigured: When the serializer of a sample or measurement type does not
            build on the base serializer of its kind.
    """
    model = config.model
    model_name = model.__name__

    serializer_cls = config.get_serializer_class()
    if issubclass(model, Sample):
        _validate_sample_serializer(serializer_cls)
    elif issubclass(model, Measurement):
        _validate_measurement_serializer(serializer_cls)

    # Via the accessor so a configuration overriding get_filterset_class() is honoured.
    filterset_class = config.get_filterset_class()

    queryset = model.objects.all()
    if hasattr(queryset, "non_polymorphic"):
        queryset = queryset.non_polymorphic()
    if hasattr(serializer_cls, "load_related"):
        queryset = load_relations(serializer_cls.load_related(queryset), serializer_cls)

    class _GeneratedViewSet(base_class):
        pass

    _GeneratedViewSet.__name__ = f"{model_name}ViewSet"
    _GeneratedViewSet.__qualname__ = f"{model_name}ViewSet"
    _GeneratedViewSet.serializer_class = serializer_cls
    _GeneratedViewSet.queryset = queryset
    _GeneratedViewSet.ordering_fields = sortable_fields(model, serializer_cls)

    if issubclass(model, Sample):
        _GeneratedViewSet.parent_filterset = DatasetFilterSet
    elif issubclass(model, Measurement):
        _GeneratedViewSet.parent_filterset = SampleFilterSet
    _GeneratedViewSet.filter_backends = [
        FairDMVisibilityFilter,
        FairDMFilterBackend,
        OrderingFilter,
    ]

    if filterset_class is not None:
        _GeneratedViewSet.filterset_class = filterset_class

    description = TypeDescription(config)
    _GeneratedViewSet.registration = config
    # drf-spectacular reads this as the operation description, so it is not
    # BaseViewSet's docstring.
    _GeneratedViewSet.__doc__ = description.summary()
    operations = {}
    for action in ACTIONS:
        if action == "list":
            operations[action] = extend_schema(
                tags=[description.heading],
                summary=description.action_title(action),
                description=description.list_description(),
                external_docs=description.repository(),
            )
        else:
            operations[action] = extend_schema(
                tags=[description.heading],
                summary=description.action_title(action),
            )
    extend_schema_view(**operations)(_GeneratedViewSet)

    return _GeneratedViewSet


def _model_to_slug(model) -> str:
    """Derive a URL-safe kebab-case slug from ``verbose_name_plural``.

    Portal developers control the slug through the model's ``verbose_name_plural``.
    Renaming it changes the URL prefix and basename of that model's API endpoints,
    which is a breaking change for API consumers.

    Args:
        model: The model class to derive the slug from.

    Returns:
        The lowercased plural name with spaces replaced by hyphens, for example
        ``"rock-samples"`` for ``verbose_name_plural="rock samples"``.
    """
    return str(model._meta.verbose_name_plural).lower().replace(" ", "-")
