"""Development data for the four overview pages.

One command reaches every state the project, dataset, sample and measurement overview pages have
to answer for, and signs them in through ``regular.user``, ``regular.user2``, ``staff.user`` and
``super.user`` at ``example.com`` (password ``password``). ``regular.user`` is on the showcase
project's team and ``regular.user2`` on an empty project's. It refuses outside development, and
running it again replaces only the records it created.

    DJANGO_ENV=development python manage.py seed_overviews

See documentation: [Overview pages](docs/developers/reference/plugins-and-addons/overview-plugins.md).
"""

from django.apps import apps
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from demo.seed.measurements import MeasurementSeed
from demo.seed.projects import ProjectSeed
from demo.seed.samples import SampleSeed


class Command(BaseCommand):
    help = "Seed every state of the project, dataset, sample and measurement overview pages (development only)."

    def handle(self, *args, **options):
        from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS

        environment = apps.get_app_config("fairdm").resolved_environment()
        if environment not in NON_PRODUCTION_ENVIRONMENTS:
            raise CommandError(
                f"Refusing to seed development data: the resolved environment {environment!r} "
                "is not a development one. The data signs in through accounts whose password is "
                "written down."
            )
        # Contributor roles are vocabulary concepts that exist in the database only once something
        # creates them. On a fresh database crediting a role would silently credit nothing.
        call_command("sync_vocabularies", verbosity=0)
        for seed in (ProjectSeed, SampleSeed, MeasurementSeed):
            seed(stdout=self.stdout, stderr=self.stderr).handle(*args, **options)
