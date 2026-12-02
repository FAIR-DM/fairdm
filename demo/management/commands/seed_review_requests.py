"""Development data for the page where a community manager reviews requests (specification 048).

DJANGO_ENV=development python manage.py seed_review_requests

See documentation: [Review requests](docs/developers/reference/review-requests.md).
"""

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError

from demo.seed.review_requests import ReviewRequestsSeed


class Command(BaseCommand):
    help = "Seed every state of the community manager's review page (development only)."

    def handle(self, *args, **options):
        from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS

        environment = apps.get_app_config("fairdm").resolved_environment()
        if environment not in NON_PRODUCTION_ENVIRONMENTS:
            raise CommandError(
                "Refusing to seed development data: the resolved environment "
                f"{environment!r} is not a development one."
            )
        ReviewRequestsSeed(stdout=self.stdout).run()
