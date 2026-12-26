"""Run the checks that read the database or run ``gpg``, once per web start.

The container image runs this before it serves. A portal that starts its web server
another way runs it first. Unlike ``check --deploy --tag web_start`` it ignores
``SILENCED_SYSTEM_CHECKS``, and a development environment skips it.

Usage::

    python manage.py fairdm_start_checks
"""

from django.core.management.base import BaseCommand

from fairdm.apps import run_serious_checks
from fairdm.conf.checks import DeployTags


class Command(BaseCommand):
    """Stop with an error when a check that guards the web service fails."""

    help = (
        "Run the checks that read the database or run gpg, which a portal in "
        "production must pass before its web service starts."
    )

    def handle(self, *args, **options) -> None:
        """Run the web-start checks, raising ``SystemCheckError`` on a serious issue."""
        run_serious_checks(DeployTags.web_start)
        self.stdout.write("The web-start checks passed.")
