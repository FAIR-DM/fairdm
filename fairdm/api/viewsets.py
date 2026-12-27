"""API viewsets.

This module provides:

- :class:`BaseViewSet` — the base class for all FairDM API viewsets.
- :class:`ProjectViewSet`, :class:`DatasetViewSet` — full CRUD viewsets for
  core models.
- :class:`PersonViewSet`, :class:`OrganizationViewSet` — read-only viewsets for the people
  and the organizations a portal holds.

A registered sample or measurement type's viewset is built by
:func:`fairdm.api.endpoints.generate_viewset`.
"""

from __future__ import annotations

from django.db import transaction
from django.db.models import (
    Prefetch,
    ProtectedError,
    RestrictedError,
)
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers, status
from rest_framework.exceptions import APIException, PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from fairdm.api.filters import (
    DatasetRecordsFilterSet,
    OrganizationFilterSet,
    PersonFilterSet,
    ProjectRecordsFilterSet,
)
from fairdm.api.schema import CORE_HEADINGS
from fairdm.api.serializers import (
    DatasetSerializer,
    OrganizationListSerializer,
    OrganizationSerializer,
    PersonListSerializer,
    PersonSerializer,
    ProjectSerializer,
)
from fairdm.contrib.contributors.models import Affiliation, Organization, Person
from fairdm.contrib.formats.rendering import FormatsViewSetMixin
from fairdm.core.dataset.models import PublishedDatasetProtect
from fairdm.core.models import Dataset, Project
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
            DeleteRefused: When the record is a published dataset, holds one, has public
                datasets, or other records depend on it.
                The reason is written here and names no other record, which the caller may not
                be allowed to see.
        """
        if not self.request.user or not self.request.user.is_authenticated:
            raise PermissionDenied("Authentication is required to delete objects.")
        try:
            # A refusal raised inside the delete would otherwise leave an enclosing transaction
            # unusable, so the delete runs in its own savepoint.
            with transaction.atomic():
                instance.delete()
        except PublishedDatasetProtect as error:
            if isinstance(instance, Dataset):
                reason = _("A published dataset cannot be deleted.")
            else:
                reason = _(
                    "This project holds a published dataset, which cannot be deleted."
                )
            raise DeleteRefused(reason) from error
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
    filterset_class = ProjectRecordsFilterSet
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
    filterset_class = DatasetRecordsFilterSet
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
