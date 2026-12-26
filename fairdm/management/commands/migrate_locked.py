"""Run ``migrate`` while holding a PostgreSQL advisory lock.

Every web container of a portal migrates the database as it starts. Two that start at
once, as an update to a service with several replicas does, would otherwise run the same
migrations at the same time. With the lock, the second waits until the first has
finished and then finds nothing left to apply.

Usage::

    python manage.py migrate_locked
"""

import logging

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import DatabaseError, connection

logger = logging.getLogger(__name__)

#: The key of the advisory lock, the bytes of ``fairdm`` read as one number. Every
#: portal database has its own locks, so the key only has to be the same in every
#: container.
MIGRATION_LOCK_ID = int.from_bytes(b"fairdm", "big")


class Command(BaseCommand):
    """Run ``migrate --noinput`` under an advisory lock on the default database."""

    help = (
        "Run migrate without prompting, holding a PostgreSQL advisory lock so that "
        "containers starting together take turns."
    )

    def handle(self, *args, **options) -> None:
        """Take the lock, migrate, and release the lock even if the migration fails."""
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_lock(%s)", [MIGRATION_LOCK_ID])
            try:
                call_command(
                    "migrate",
                    interactive=False,
                    stdout=self.stdout,
                    stderr=self.stderr,
                )
            finally:
                self._unlock(cursor)

    @staticmethod
    def _unlock(cursor) -> None:
        """Release the lock, logging a failure so it never hides the migrate error."""
        try:
            cursor.execute("SELECT pg_advisory_unlock(%s)", [MIGRATION_LOCK_ID])
        except DatabaseError:
            # A dropped connection has released the lock with the session already.
            logger.warning("Could not release the migration lock.", exc_info=True)
