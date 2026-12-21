"""App configuration for the portal admin."""

from django.apps import AppConfig
from django.apps import apps as django_apps
from django.contrib.admin import apps


class FairDMAdminConfig(AppConfig):
    """Configuration for the portal admin app."""

    name = "fairdm.contrib.admin"
    label = "fairdm_admin"


class FairDMAdminSite(apps.AdminConfig):
    """Admin config that swaps in the portal's custom admin site."""

    default_site = "fairdm.contrib.admin.sites.CustomAdminSite"

    def ready(self):
        """Discover the admin modules, then hide the operations dashboard from non-superusers.

        Django Control Room registers its dashboard's admin entry without the settings its
        panels carry, so the entry falls back to ``is_staff`` and every staff account is
        offered a link it is refused at. Giving the entry the hub's own settings makes it
        honour ``REQUIRE_SUPERUSER`` like the panels do.
        """
        super().ready()
        if django_apps.is_installed("dj_control_room"):
            from dj_control_room import conf
            from dj_control_room.admin import DjControlRoomDashboardAdmin

            DjControlRoomDashboardAdmin.panel_config = conf.panel_config
