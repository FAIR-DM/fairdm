"""FairDM API permission classes."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rest_framework.exceptions import NotAuthenticated, NotFound
from rest_framework.permissions import DjangoObjectPermissions

from fairdm.contributors.access import RecordAccess

if TYPE_CHECKING:
    from rest_framework.request import Request
    from rest_framework.views import APIView


class FairDMObjectPermissions(DjangoObjectPermissions):
    """Object-level permission class for FairDM API endpoints.

    Extends ``DjangoObjectPermissions`` to:

    1. Add ``view`` permissions to ``perms_map`` (required for guardian integration).
    2. Return HTTP 404 (not 403) for objects the user cannot view — non-disclosure.
    3. Allow unauthenticated read access for public data.
    4. Require authentication for all write operations.

    Integration:
    - :class:`fairdm.api.filters.FairDMVisibilityFilter` handles queryset-level list
      filtering so private objects never appear in list results.
    - The serializers of projects, datasets, samples and measurements list the creator at the
      manage level on create.
    - Calls ``user.has_perm()`` which routes through ModelBackend, guardian
      ``ObjectPermissionBackend``, and any custom permission backends. For a project, dataset,
      sample or measurement the answer is the user's contribution level
      (``RecordLevelBackend``).
    """

    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }

    authenticated_users_only = False

    def get_required_object_permissions(self, method, model_cls) -> list[str]:
        """Ask for the concrete model's permissions when the model is a proxy.

        ``RecordLevelBackend`` knows no level for a proxy's own codename.

        Args:
            method: The HTTP method of the request.
            model_cls: The model the view serves, or the class of the object.

        Returns:
            The permissions a user needs on the object.
        """
        return super().get_required_object_permissions(
            method, model_cls._meta.concrete_model
        )

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Allow reads to anyone and writes to any signed-in user."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        # Raised, not returned False, so DRF answers 401 whatever the authenticator.
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated()
        # Model-level permissions are skipped on purpose: access is decided per object,
        # in has_object_permission, by the contribution level for a project, dataset,
        # sample or measurement and by guardian for any other model.
        return True

    def has_object_permission(self, request: Request, view: APIView, obj) -> bool:
        """Return 404 (not 403) when the user may not see an existing object.

        A project, dataset, sample or measurement is seen by its own
        ``is_visible_to(user)``, the answer its page gives. Any other model is seen by a
        stored guardian ``view`` permission.
        """
        if request.method in ("GET", "HEAD", "OPTIONS"):
            if not self.can_see(request, view, obj):
                raise NotFound()
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        # super().has_object_permission() raises Http404 when the user lacks both
        # write and read permission, which would hide the 403 a visible object needs.
        # `method` is only None before the handler runs, so the cast is safe.
        write_perms = self.get_required_object_permissions(
            cast(str, request.method), obj.__class__
        )
        has_perm = all(request.user.has_perm(perm, obj) for perm in write_perms)
        if not has_perm and not self.can_see(request, view, obj):
            # An object the user may not see must not be disclosed.
            raise NotFound()
        return has_perm

    def can_see(self, request: Request, view: APIView, obj) -> bool:
        """Say whether the user may see an object.

        Args:
            request: The request.
            view: The view answering it.
            obj: The object.

        Returns:
            True when a project, dataset, sample or measurement is visible to the user
            (``is_visible_to``), or the user holds the stored ``view`` permission on any
            other object.
        """
        if RecordAccess.is_core_record(obj):
            return bool(obj.is_visible_to(request.user))
        if not request.user or not request.user.is_authenticated:
            return False
        view_perms = self.get_required_object_permissions("GET", obj.__class__)
        return all(request.user.has_perm(perm, obj) for perm in view_perms)
