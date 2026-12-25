from django.contrib.auth.models import Group, Permission
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from fairdm.portal_roles import PortalRole

CORE_LIBRARIAN = PortalRole(
    name="Core Librarian",
    label=_("Core Librarian"),
    permissions=("loans.view_loan", "loans.change_loan"),
)


def install_core_librarian_role(**kwargs):
    """Make the group of the role and set its permissions to exactly its declaration."""
    group, _created = Group.objects.get_or_create(name=CORE_LIBRARIAN.name)
    query = Q()
    for permission in CORE_LIBRARIAN.permissions:
        app_label, codename = permission.split(".", 1)
        query |= Q(content_type__app_label=app_label, codename=codename)
    # An empty Q() matches every permission, so a role with none is set to none.
    group.permissions.set(
        Permission.objects.filter(query) if CORE_LIBRARIAN.permissions else []
    )
