"""Checks ``how-to/restore-a-portal-from-a-backup.md``.

The page quotes the names backups are written under, the options of django-dbbackup's
``listbackups``, ``dbrestore`` and ``mediarestore``, what ``--replace`` does to the
files, and the two messages a failed restore prints.
"""

import io
import shutil
import subprocess
import tempfile
from pathlib import Path

import dbbackup.settings
import pytest
from django.core.management import call_command, load_command_class

from fairdm.backups.run import run_backup

PAGE = (
    Path(__file__).resolve().parents[2] / "how-to" / "restore-a-portal-from-a-backup.md"
)
PASSPHRASE = "lake-sediment-cores"
KEY_EMAIL = "backups@cores.example.org"


def page():
    return PAGE.read_text()


def options_of(command):
    parser = load_command_class("dbbackup", command).create_parser("manage.py", command)
    return {option for action in parser._actions for option in action.option_strings}


def gpg(home, *args):
    command = ["gpg", "--batch", "--homedir", home, "--pinentry-mode", "loopback"]
    return subprocess.run(  # noqa: S603 - gpg with fixed arguments
        [*command, "--passphrase", PASSPHRASE, *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def keyring():
    """An empty keyring, on a path short enough for gpg's agent socket."""
    return tempfile.mkdtemp(prefix="gpg", dir="/tmp")


def stop_agent(home):
    command = ["gpgconf", "--homedir", home, "--kill", "gpg-agent"]
    subprocess.run(command, check=False)  # noqa: S603 - fixed arguments
    shutil.rmtree(home, ignore_errors=True)


def backups_in(folder):
    return sorted(path.name for path in folder.iterdir() if path.suffix != ".metadata")


@pytest.fixture(scope="module")
def backup_keys():
    """The portal's public key and the private key you keep, with its passphrase."""
    home = keyring()
    gpg(home, "--quick-generate-key", f"Backups <{KEY_EMAIL}>", "rsa2048", "encr")
    keys = {
        "public": gpg(home, "--armor", "--export", KEY_EMAIL),
        "private": gpg(home, "--armor", "--export-secret-keys", KEY_EMAIL),
    }
    stop_agent(home)
    return keys


@pytest.fixture
def portal(settings, tmp_path, monkeypatch):
    """A portal with its media and backups in folders of their own."""
    media, backups = tmp_path / "media", tmp_path / "backups"
    media.mkdir()
    backups.mkdir()
    settings.STORAGES = {
        **settings.STORAGES,
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
            "OPTIONS": {"location": str(media)},
        },
    }
    settings.BACKUP_PUBLIC_KEY = ""
    # django-dbbackup reads its storage once, when it is imported.
    backend = "django.core.files.storage.FileSystemStorage"
    monkeypatch.setattr(dbbackup.settings, "STORAGE", backend)
    monkeypatch.setattr(
        dbbackup.settings, "STORAGE_OPTIONS", {"location": str(backups)}
    )
    return media, backups


@pytest.fixture
def private_keyring(backup_keys, monkeypatch):
    """The private key imported into the keyring, as the page's step 2 does."""
    home = keyring()
    path = Path(home) / "backups-private.asc"
    path.write_text(backup_keys["private"])
    gpg(home, "--import", str(path))
    monkeypatch.setenv("GNUPGHOME", home)
    yield home
    stop_agent(home)


class TestTheCommandOptions:
    def test_listbackups_lists_one_kind_with_content_type(self):
        assert "--content-type" in options_of("listbackups")
        assert "`--content-type db` or `--content-type media`" in page()

    def test_dbrestore_takes_the_options_the_page_uses(self):
        assert {"--decrypt", "--input-filename", "--noinput"} <= options_of("dbrestore")

    def test_mediarestore_takes_the_options_the_page_uses(self):
        assert {"--decrypt", "--uncompress", "--replace", "--noinput"} <= options_of(
            "mediarestore"
        )


@pytest.mark.django_db(transaction=True)
class TestTheBackups:
    def test_encrypted_backups_end_in_the_quoted_extensions(
        self, portal, backup_keys, settings
    ):
        media, backups = portal
        (media / "survey.txt").write_text("core log")
        settings.BACKUP_PUBLIC_KEY = backup_keys["public"]

        run_backup("database")
        run_backup("media")

        names = backups_in(backups)
        assert [name for name in names if name.endswith(".psql.bin.gpg")]
        assert [name for name in names if name.endswith(".tar.gz.gpg")]
        assert len(names) == 2
        assert "`.psql.bin.gpg`" in page()
        assert "`.tar.gz.gpg`" in page()

    def test_listbackups_with_content_type_db_lists_only_database_backups(self, portal):
        (portal[0] / "survey.txt").write_text("core log")
        run_backup("database")
        run_backup("media")
        output = io.StringIO()

        call_command("listbackups", content_type="db", stdout=output)

        assert ".psql.bin" in output.getvalue()
        assert ".tar.gz" not in output.getvalue()


@pytest.mark.django_db(transaction=True)
class TestRestoringTheFiles:
    def test_replace_overwrites_a_file_and_keeps_one_not_in_the_backup(self, portal):
        media = portal[0]
        (media / "survey.txt").write_text("core log")
        run_backup("media")
        (media / "survey.txt").write_text("changed since")
        (media / "added.txt").write_text("added since")

        call_command(
            "mediarestore",
            uncompress=True,
            replace=True,
            interactive=False,
            verbosity=0,
        )

        assert (media / "survey.txt").read_text() == "core log"
        assert (media / "added.txt").read_text() == "added since"

    def test_the_private_key_decrypts_a_backup(
        self, portal, backup_keys, private_keyring, settings
    ):
        media = portal[0]
        (media / "survey.txt").write_text("core log")
        settings.BACKUP_PUBLIC_KEY = backup_keys["public"]
        run_backup("media")
        (media / "survey.txt").write_text("changed since")

        call_command(
            "mediarestore",
            decrypt=True,
            passphrase=PASSPHRASE,
            uncompress=True,
            replace=True,
            interactive=False,
            verbosity=0,
        )

        assert (media / "survey.txt").read_text() == "core log"


@pytest.mark.django_db(transaction=True)
class TestAFailedRestore:
    def test_a_key_that_does_not_match_stops_with_decryption_failed(
        self, portal, backup_keys, settings, monkeypatch
    ):
        settings.BACKUP_PUBLIC_KEY = backup_keys["public"]
        run_backup("database")
        empty = keyring()
        monkeypatch.setenv("GNUPGHOME", empty)

        try:
            with pytest.raises(Exception, match="Decryption failed"):
                call_command(
                    "dbrestore",
                    decrypt=True,
                    passphrase=PASSPHRASE,
                    interactive=False,
                    verbosity=0,
                )
        finally:
            stop_agent(empty)
        assert "`Decryption failed`" in page()

    def test_an_empty_location_has_no_backup_file_available(self, portal):
        with pytest.raises(Exception, match="There's no backup file available"):
            call_command("dbrestore", interactive=False, verbosity=0)
        assert "`There's no backup file available`" in page()
