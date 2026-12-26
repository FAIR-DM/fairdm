"""Tests for the ``migrate_locked`` management command (FS-023)."""

from unittest import mock

import pytest
from django.core.management import call_command
from django.db import DatabaseError, connection, connections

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

    def test_a_failure_to_unlock_never_hides_the_migrate_error(self):
        real_cursor = connection.cursor

        class FailingUnlock:
            def __init__(self, cursor):
                self.cursor = cursor

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def execute(self, sql, params=None):
                if "pg_advisory_unlock" in sql:
                    raise DatabaseError("connection lost")
                return self.cursor.execute(sql, params)

        with (
            mock.patch.object(
                connection, "cursor", lambda: FailingUnlock(real_cursor())
            ),
            mock.patch(
                "fairdm.management.commands.migrate_locked.call_command",
                side_effect=RuntimeError("migration failed"),
            ),
            pytest.raises(RuntimeError, match="migration failed"),
        ):
            call_command("migrate_locked")


@pytest.mark.django_db(transaction=True)
class TestLockAgainstASecondSession:
    def test_a_second_connection_cannot_take_the_lock_while_migrate_runs(self):
        taken_by_another = []

        def migrate(name, **options):
            other = connections.create_connection("default")
            try:
                with other.cursor() as cursor:
                    cursor.execute(
                        "SELECT pg_try_advisory_lock(%s)", [MIGRATION_LOCK_ID]
                    )
                    got = cursor.fetchone()[0]
                    if got:
                        cursor.execute(
                            "SELECT pg_advisory_unlock(%s)", [MIGRATION_LOCK_ID]
                        )
                    taken_by_another.append(got)
            finally:
                other.close()

        with mock.patch(
            "fairdm.management.commands.migrate_locked.call_command",
            side_effect=migrate,
        ):
            call_command("migrate_locked")

        assert taken_by_another == [False]
