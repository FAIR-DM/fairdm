"""Development data for managing an organization (specification 047).

DJANGO_ENV=development python manage.py seed_organization_management
"""

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError

from demo.seed.organization_management import OrganizationManagementSeed


class Command(BaseCommand):
    help = "Seed every state of managing an organization (development only)."

    def handle(self, *args, **options):
        from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS

        environment = apps.get_app_config("fairdm").resolved_environment()
        if environment not in NON_PRODUCTION_ENVIRONMENTS:
            raise CommandError(
                f"Refusing to seed development data: the resolved environment {environment!r} "
                "is not a development one."
            )
        OrganizationManagementSeed(stdout=self.stdout).run()
