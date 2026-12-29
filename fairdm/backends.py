"""The permission backends a portal registers in ``AUTHENTICATION_BACKENDS``.

Each one answers a different object-level question, and Django grants a permission as
soon as one backend says yes:

- ``PolymorphicObjectPermissionBackend`` answers from stored django-guardian rows, for
  every model except the four core records, and derives ``manage_organization`` on an
  organisation.
- ``RecordLevelBackend`` answers every question about a project, dataset, sample or
  measurement from the level the user holds on it (ADR 0025).
- ``PortalRolePermissionBackend`` answers for a permission held through a shipped portal
  role.

Because a yes from any backend wins, ``manage_organization`` is refused by name
everywhere but the one place that derives it.
"""

from django.contrib.auth.backends import BaseBackend
from guardian.backends import ObjectPermissionBackend

from fairdm.contributors.access import RecordAccess
from fairdm.core.utils import get_non_polymorphic_instance, get_permission_target
from fairdm.portal_roles import PortalRoles

#: Derived from a current owner affiliation, never from a stored row or a portal role.
MANAGE_ORGANIZATION = ("contributors.manage_organization", "manage_organization")


class PolymorphicObjectPermissionBackend(ObjectPermissionBackend):
    """Answer from stored guardian rows, and derive ``manage_organization``.

    ``Sample``, ``Measurement`` and ``Contributor`` are django-polymorphic models. A
    permission declared on the polymorphic base, such as ``change_contributor``, is
    filed under the base's content type, but a subclass instance (``Organization``)
    carries its own. Guardian compares the two and raises ``WrongAppError``, so the
    instance is normalised to its base first when the base owns the permission.

    A project, dataset, sample or measurement is refused outright: only a contribution
    level gives rights over those, so a stored row on one grants nothing.

    ``manage_organization`` on an organisation is true for an active account with a
    current OWNER affiliation to it (``AffiliationQuerySet.owners()``) and for an active
    superuser. A stored guardian grant of it is never honoured.

    Example:
        Registered in ``AUTHENTICATION_BACKENDS`` in place of guardian's own backend::

            AUTHENTICATION_BACKENDS = [
                "django.contrib.auth.backends.ModelBackend",
                "fairdm.backends.PolymorphicObjectPermissionBackend",
            ]
    """

    def has_perm(self, user_obj, perm, obj=None):
        """Answer from stored rows, or from ownership of an organisation.

        Args:
            user_obj: The user, or an anonymous user for a visitor.
            perm: The permission, with or without its app label.
            obj: The object the permission is asked on.

        Returns:
            False for a core record. For ``manage_organization`` on an organisation,
            whether the user is an active superuser or a current owner. Otherwise
            whether a stored row grants the permission.
        """
        if RecordAccess.is_core_record(obj):
            return False

        from fairdm.contributors.models import Affiliation, Organization

        if perm in MANAGE_ORGANIZATION and isinstance(obj, Organization):
            if not user_obj.is_authenticated or not user_obj.is_active:
                return False
            if user_obj.is_superuser:
                return True
            owners = Affiliation.objects.owners()
            return owners.filter(person=user_obj, organization=obj).exists()

        return super().has_perm(user_obj, perm, get_permission_target(obj, perm))

    def get_all_permissions(self, user_obj, obj=None):
        """Merge the permissions filed under the subclass and its polymorphic base.

        Args:
            user_obj: The user.
            obj: The object asked about.

        Returns:
            An empty set for a core record. Otherwise the codenames stored rows grant.
        """
        if RecordAccess.is_core_record(obj):
            return set()
        base_class = getattr(obj, "type_of", None) if obj is not None else None
        if base_class is None or type(obj) is base_class:
            return super().get_all_permissions(user_obj, obj)

        return super().get_all_permissions(user_obj, obj) | super().get_all_permissions(
            user_obj, get_non_polymorphic_instance(obj)
        )


class RecordLevelBackend(BaseBackend):
    """Answer every object-level question about a core record.

    A core record is a project, dataset, sample or measurement. The answer is the level
    the user holds on the record, or on a record above it, set against the level the
    permission needs (``REQUIRED_LEVEL``). It answers only for core records of any
    registered type, and only for object-level questions. For anything else it returns
    False and the other backends answer. Rows that django-guardian stores for a core
    record grant nothing.

    Extends ``BaseBackend`` for its no-op ``authenticate`` and ``get_user``, because
    ``django.contrib.auth.authenticate()`` introspects every configured backend.

    Attributes:
        supports_object_permissions: Object-level permissions are handled.
        supports_anonymous_user: Anonymous users are passed in, and refused.
    """

    supports_object_permissions = True
    supports_anonymous_user = True

    def has_perm(self, user_obj, perm, obj=None):
        """Grant a permission on a core record when the user's level is high enough.

        Args:
            user_obj: The user, or an anonymous user for a visitor.
            perm: The permission, with or without its app label.
            obj: The record asked about.

        Returns:
            True when the user is active and holds the level the permission needs.
            False for an inactive user, a permission the table does not know, and any
            object that is not a core record.
        """
        if obj is None or not RecordAccess.is_core_record(obj):
            return False
        access = RecordAccess(obj)
        needed = access.required_level(perm)
        if needed is None:
            return False
        level = access.level_of(user_obj)
        return level is not None and level >= needed


class PortalRolePermissionBackend(BaseBackend):
    """Derive an object-level answer from membership in a shipped portal role.

    A role's permissions are declared at the model level (``fairdm/portal_roles.py``),
    but ``ModelBackend`` answers False to every object-level question, so a Data Curator
    holding ``change_dataset`` could not change any dataset without this backend. Only a
    permission held through one of the four shipped portal roles counts. One granted
    straight to a person, or held through a group the portal made up, answers as before.
    Writes no per-record row.

    Registered last in ``AUTHENTICATION_BACKENDS``.
    """

    def has_perm(self, user_obj, perm, obj=None):
        """Answer for a permission held through a shipped portal role.

        Args:
            user_obj: The user.
            perm: The permission, with or without its app label.
            obj: The object asked about.

        Returns:
            Whether a shipped portal role reaches every record with this permission.
            False for a model-level question and for ``manage_organization``. On a person,
            also False for a superuser, another role holder and the user themselves, and on a credit
            False for the user's own.
        """
        if obj is None or perm in MANAGE_ORGANIZATION:
            return False

        from fairdm.contributors.models import Contribution, Person

        if isinstance(obj, Person) and not obj.may_be_cared_for_by(user_obj):
            return False
        if (
            isinstance(obj, Contribution)
            and obj.contributor_id == user_obj.pk
            and not user_obj.is_superuser
        ):
            return False
        return PortalRoles.reaches_every_record(user_obj, perm)
