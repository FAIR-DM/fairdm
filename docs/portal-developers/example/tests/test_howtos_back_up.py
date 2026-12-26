"""Checks ``how-to/back-up-a-portal.md``.

The page includes ``how_to/back_up_now.py`` and ``how_to/backup_storage.py``, names the
two periodic backup tasks and their schedule, the number of backups kept, where each
environment writes them and the checks that guard them.
"""

import copy
import re
import shutil
import subprocess
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

import dbbackup.settings
import pytest
from celery import current_app
from django.core.management import call_command
from django_celery_beat.models import PeriodicTask
from how_to.back_up_now import back_up_the_database

from fairdm.backups.run import run_backup
from fairdm.backups.signals import DEFAULT_TASKS, seed_default_tasks
from fairdm.conf import checks

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "how-to" / "back-up-a-portal.md"
TASKS = [
    "fairdm.backups.tasks.backup_database",
    "fairdm.backups.tasks.backup_media",
]
KEY_EMAIL = "backups@cores.example.org"
KEY_OWNER = f"Sediment portal backups <{KEY_EMAIL}>"


def page():
    return PAGE.read_text()


def ids(results):
    return {result.id for result in results}


def run_snippet(path, settings):
    """Run a settings snippet on a copy of the settings it assigns into."""
    namespace = {"STORAGES": copy.deepcopy(settings.STORAGES)}
    exec(path.read_text(), namespace)  # noqa: S102 - the example's own snippet
    return namespace


def backups_in(folder):
    """The backups in a folder, without the metadata written beside them."""
    return sorted(path.name for path in folder.iterdir() if path.suffix != ".metadata")


def storages(folder):
    """Media and backups in folders of their own, as a development portal keeps them."""
    return {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
            "OPTIONS": {"location": str(folder / "media")},
        },
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
        "dbbackup": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
            "OPTIONS": {"location": str(folder / "backups")},
        },
    }


def production_storages(values):
    """Run FairDM's production storage settings with the given environment."""
    namespace = {
        "env": lambda name: values.get(name, ""),
        "BASE_DIR": Path("/app"),
        "SITE_DOMAIN": "cores.example.org",
    }
    source = REPO / "fairdm" / "conf" / "settings" / "static_media.py"
    exec(source.read_text(), namespace)  # noqa: S102 - FairDM's own settings module
    return namespace["STORAGES"]


@pytest.fixture(scope="module")
def backup_keys():
    """An armoured public and private key, made the way the page makes them."""
    home = tempfile.mkdtemp(prefix="gpg", dir="/tmp")
    gpg = ["gpg", "--batch", "--homedir", home, "--pinentry-mode", "loopback"]
    gpg += ["--passphrase", ""]

    def run(*args):
        return subprocess.run(  # noqa: S603 - gpg with fixed arguments
            [*gpg, *args], check=True, capture_output=True, text=True
        ).stdout

    run("--quick-generate-key", KEY_OWNER, "rsa2048", "encr", "never")
    keys = {
        "public": run("--armor", "--export", KEY_EMAIL),
        "private": run("--armor", "--export-secret-keys", KEY_EMAIL),
    }
    stop_agent = ["gpgconf", "--homedir", home, "--kill", "gpg-agent"]
    subprocess.run(stop_agent, check=False)  # noqa: S603 - fixed arguments
    yield keys
    shutil.rmtree(home, ignore_errors=True)


@pytest.fixture
def backup_folder(settings, tmp_path, monkeypatch):
    settings.STORAGES = storages(tmp_path)
    settings.BACKUP_PUBLIC_KEY = ""
    # django-dbbackup reads its storage once, when it is imported.
    backups = settings.STORAGES["dbbackup"]
    monkeypatch.setattr(dbbackup.settings, "STORAGE", backups["BACKEND"])
    monkeypatch.setattr(dbbackup.settings, "STORAGE_OPTIONS", backups["OPTIONS"])
    (tmp_path / "media").mkdir()
    (tmp_path / "media" / "survey.txt").write_text("core log")
    return tmp_path / "backups"


class TestTheIncludedFiles:
    def test_back_up_now_imports_the_function_it_calls(self):
        assert back_up_the_database.__module__ == "how_to.back_up_now"
        assert "../example/how_to/back_up_now.py" in page()

    def test_the_storage_snippet_keeps_backups_in_the_quoted_folder(self, settings):
        namespace = run_snippet(EXAMPLE / "how_to" / "backup_storage.py", settings)

        assert namespace["STORAGES"]["dbbackup"] == {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
            "OPTIONS": {"location": "/mnt/backups"},
        }
        assert "../example/how_to/backup_storage.py" in page()


@pytest.mark.django_db
class TestTheDefaultTasks:
    def test_the_table_names_the_two_tasks_a_portal_gets(self):
        table = re.findall(r"^\| `(fairdm\.backups\.tasks\.\w+)` \|", page(), re.M)

        assert table == TASKS
        assert [entry[1] for entry in DEFAULT_TASKS] == TASKS

    def test_migrating_creates_each_task_on_sunday_at_three(self, settings):
        for task in TASKS:
            crontab = PeriodicTask.objects.get(task=task).crontab
            assert (crontab.minute, crontab.hour, crontab.day_of_week) == (
                "0",
                "3",
                "0",
            )
            assert str(crontab.timezone) == settings.TIME_ZONE
        assert "Sunday at 03:00" in page()

    def test_both_tasks_are_celery_tasks_a_worker_runs(self):
        from fairdm.backups import tasks

        assert [tasks.backup_database.name, tasks.backup_media.name] == TASKS
        assert set(TASKS) <= set(current_app.tasks)

    def test_a_changed_or_disabled_task_stays_as_you_left_it(self):
        task = PeriodicTask.objects.get(task=TASKS[0])
        task.crontab.hour = "5"
        task.crontab.save()
        task.enabled = False
        task.save()

        seed_default_tasks()

        task.refresh_from_db()
        assert (task.crontab.hour, task.enabled) == ("5", False)

    def test_a_deleted_task_comes_back_with_the_default_schedule(self):
        PeriodicTask.objects.filter(task=TASKS[1]).delete()

        seed_default_tasks()

        crontab = PeriodicTask.objects.get(task=TASKS[1]).crontab
        assert (crontab.hour, crontab.day_of_week) == ("3", "0")


class TestWhereBackupsGo:
    def test_four_of_each_kind_are_kept_unless_you_set_backup_keep(self, settings):
        assert settings.DBBACKUP_CLEANUP_KEEP == 4
        assert settings.DBBACKUP_CLEANUP_KEEP_MEDIA == 4
        assert "four of each kind" in page()

    def test_production_writes_under_backups_in_the_portals_bucket(self):
        backups = production_storages({"S3_BUCKET_NAME": "sediment-portal"})

        assert backups["dbbackup"]["OPTIONS"] == {
            "bucket_name": "sediment-portal",
            "location": "backups",
        }

    def test_backup_s3_bucket_name_takes_over_when_it_is_set(self):
        backups = production_storages(
            {"S3_BUCKET_NAME": "sediment-portal", "BACKUP_S3_BUCKET_NAME": "vault"}
        )

        assert backups["dbbackup"]["OPTIONS"]["bucket_name"] == "vault"

    def test_development_writes_to_the_backup_dir_folder_on_disk(self):
        source = (REPO / "fairdm" / "conf" / "development.py").read_text()

        assert '{"location": env("BACKUP_DIR") or str(BASE_DIR / "backups")}' in source

    def test_a_shared_bucket_leaves_backups_out_of_the_archive(self):
        from storages.backends.s3boto3 import S3Boto3Storage

        from fairdm.backups.media import SkippingMediaBackup

        command = SkippingMediaBackup()
        command.media_storage = S3Boto3Storage(bucket_name="sediment-portal")
        command.storage = type("Storage", (), {})()
        command.storage.storage = S3Boto3Storage(
            bucket_name="sediment-portal", location="backups"
        )

        assert command.skipped_prefix() == "backups"

    def test_only_django_dbbackup_5_is_installed(self):
        assert version("django-dbbackup").split(".")[0] == "5"
        assert "django-dbbackup 5" in page()


@pytest.mark.django_db(transaction=True)
class TestRunningABackup:
    def test_back_up_now_writes_a_database_dump(self, backup_folder):
        back_up_the_database()

        names = backups_in(backup_folder)
        assert len(names) == 1
        assert names[0].endswith(".psql.bin")

    def test_the_backup_command_writes_one_kind_with_its_options(self, backup_folder):
        call_command("backup", "--media-only", verbosity=0)

        names = backups_in(backup_folder)
        assert len(names) == 1
        assert names[0].endswith(".tar.gz")

    def test_the_oldest_beyond_the_count_to_keep_are_removed(
        self, backup_folder, monkeypatch
    ):
        monkeypatch.setattr(dbbackup.settings, "CLEANUP_KEEP_MEDIA", 1)

        run_backup("media")
        first = set(backups_in(backup_folder))
        time.sleep(1.1)
        run_backup("media")

        remaining = set(backups_in(backup_folder))
        assert len(remaining) == 1
        assert remaining != first

    def test_a_backup_encrypted_to_the_public_key_ends_in_gpg(
        self, backup_folder, backup_keys, settings
    ):
        settings.BACKUP_PUBLIC_KEY = backup_keys["public"]

        run_backup("database")

        names = backups_in(backup_folder)
        assert len(names) == 1
        assert names[0].endswith(".psql.bin.gpg")


class TestTheChecks:
    def test_no_key_reports_e700(self, settings):
        settings.BACKUP_PUBLIC_KEY = ""

        assert ids(checks.check_backup_key_present(None)) == {"fairdm.E700"}

    def test_a_public_key_reports_neither_e700_nor_e701(self, settings, backup_keys):
        settings.BACKUP_PUBLIC_KEY = backup_keys["public"]

        assert checks.check_backup_key_present(None) == []
        assert checks.check_backup_key_usable(None) == []

    def test_a_private_key_is_refused_with_e701(self, settings, backup_keys):
        settings.BACKUP_PUBLIC_KEY = backup_keys["private"]

        assert ids(checks.check_backup_key_usable(None)) == {"fairdm.E701"}

    def test_backups_on_the_portals_own_disk_report_w700_in_production(self, settings):
        settings.DJANGO_ENV = "production"
        snippet = EXAMPLE / "how_to" / "backup_storage.py"
        settings.STORAGES = run_snippet(snippet, settings)["STORAGES"]

        assert ids(checks.check_backup_storage_is_remote(None)) == {"fairdm.W700"}

    def test_the_images_carry_gpg(self):
        assert "gnupg" in (REPO / "docker" / "Dockerfile").read_text()
