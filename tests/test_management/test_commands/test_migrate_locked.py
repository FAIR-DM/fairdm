"""Tests for the ``migrate_locked`` management command (FS-023)."""

from unittest import mock

import pytest
from django.core.management import call_command
from django.db import connection

from fairdm.management.commands.migrate_locked import MIGRATION_LOCK_ID

HELD_BY_THIS_SESSION = """
    SELECT count(*) FROM pg_locks
    WHERE locktype = 'advisory'
      AND pid = pg_backend_pid()
      AND ((classid::bigint << 32) | objid::bigint) = %s
"""


def lock_is_held() -> bool:
    with connection.cursor() as cursor:
        cursor.execute(HELD_BY_THIS_SESSION, [MIGRATION_LOCK_ID])
        return cursor.fetchone()[0] > 0


@pytest.mark.django_db
class TestMigrateLocked:
    def test_migrate_runs_while_the_lock_is_held_and_the_lock_is_released_after(self):
        held_during_migrate = []

        def migrate(name, **options):
            held_during_migrate.append((name, options, lock_is_held()))

        with mock.patch(
            "fairdm.management.commands.migrate_locked.call_command",
            side_effect=migrate,
        ):
            call_command("migrate_locked")

        [(name, options, held)] = held_during_migrate
        assert (name, options["interactive"], held) == ("migrate", False, True)
        assert not lock_is_held()

    def test_the_lock_is_released_when_migrate_fails(self):
        with (
            mock.patch(
                "fairdm.management.commands.migrate_locked.call_command",
                side_effect=RuntimeError("migration failed"),
            ),
            pytest.raises(RuntimeError, match="migration failed"),
        ):
            call_command("migrate_locked")

        assert not lock_is_held()
