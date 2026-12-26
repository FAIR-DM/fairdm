"""Examples for the portal roles reference page."""


def declare_a_role():
    from django.utils.translation import gettext_lazy as _

    from fairdm.portal_roles import PortalRole

    return PortalRole(
        name="Core Librarian",
        label=_("Core Librarian"),
        permissions=("loans.view_loan", "loans.change_loan"),
    )


def read_the_roles(person):
    from fairdm.portal_roles import PortalRoles

    names = PortalRoles.shipped_names()
    # ['Portal Administrator', 'Data Curator', 'Community Manager', 'Developer']
    carrying = PortalRoles.rights_carrying()
    # ['Portal Administrator', 'Data Curator', 'Community Manager']
    holds = PortalRoles.is_held_by(person, PortalRoles.COMMUNITY_MANAGER)
    # False for a person who is in no group
    return names, carrying, holds


def read_the_permissions(person):
    from fairdm.portal_roles import PortalRoles

    curator = PortalRoles.permissions_of(PortalRoles.DATA_CURATOR)
    everywhere = PortalRoles.reaches_every_record(person, "dataset.change_dataset")
    return curator, everywhere


def install_the_roles():
    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()


def ask_about_a_record(person, dataset):
    return person.has_perm("dataset.change_dataset", dataset)


def may_open_the_admin(request):
    from django.contrib import admin

    return admin.site.has_permission(request)


def may_sign_in_to_the_admin(request, person):
    from django.core.exceptions import ValidationError

    from fairdm.contrib.admin.sites import PortalAdminAuthenticationForm

    form = PortalAdminAuthenticationForm(request)
    try:
        form.confirm_login_allowed(person)
    except ValidationError:
        return False
    return True


def a_team_page_with_three_columns():
    from fairdm.contrib.contributors.views.team import TeamView

    class PortalTeamView(TeamView):
        grid_config = {"cols": 1, "md": 3, "lg": 3, "gap": 6}

    return PortalTeamView
