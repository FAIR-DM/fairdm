"""Granting a permission on a record of a model FairDM's levels don't cover."""


def grant_and_read(archivist, repository):
    """Give a person a permission on one organization and read it back."""
    from fairdm.contrib.contributors.models import Organization
    from fairdm.core.utils import (
        assign_perm,
        get_objects_for_user,
        get_perms,
        remove_perm,
    )

    assign_perm("change_contributor", archivist, repository)
    allowed = archivist.has_perm("contributors.change_contributor", repository)  # True
    held = get_perms(archivist, repository)  # ["change_contributor"]
    reachable = get_objects_for_user(
        archivist, "contributors.change_organization", Organization
    )
    remove_perm("change_contributor", archivist, repository)
    return allowed, held, reachable
