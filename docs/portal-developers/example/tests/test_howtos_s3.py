"""Checks ``how-to/move-a-portals-files-and-backups-to-s3.md``.

The page includes ``how_to/s3.env`` and quotes where the base image keeps files and
backups, the path an upload is stored under, where backups go in the bucket and the
checks ``fairdm.E702`` and ``fairdm.W700``.
"""

import uuid
from pathlib import Path

import pytest

from fairdm.conf import checks
from fairdm.core.models import Project
from fairdm.utils.utils import default_image_path

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "how-to" / "move-a-portals-files-and-backups-to-s3.md"
S3 = "storages.backends.s3boto3.S3Boto3Storage"
DISK = "django.core.files.storage.FileSystemStorage"


def page():
    return PAGE.read_text()


def ids(results):
    return {result.id for result in results}


def production_settings(values):
    """Run FairDM's production storage settings with the given environment."""
    namespace = {
        "env": lambda name: values.get(name, ""),
        "BASE_DIR": Path("/app"),
        "SITE_DOMAIN": "cores.example.org",
    }
    source = REPO / "fairdm" / "conf" / "settings" / "static_media.py"
    exec(source.read_text(), namespace)  # noqa: S102 - FairDM's own settings module
    return namespace


def s3_env():
    lines = (EXAMPLE / "how_to" / "s3.env").read_text().splitlines()
    return dict(line.split("=", 1) for line in lines)


class TestTheEnvironmentFile:
    def test_the_included_file_names_the_bucket_and_its_keys(self):
        assert s3_env() == {
            "S3_BUCKET_NAME": "sediment-portal",
            "S3_ACCESS_KEY_ID": "<access key>",
            "S3_SECRET_ACCESS_KEY": "<secret key>",
            "S3_ENDPOINT_URL": "<the provider's S3 address>",
        }
        assert "../example/how_to/s3.env" in page()
        assert "`sediment-portal`" in page()

    def test_each_variable_reaches_the_s3_storage(self):
        namespace = production_settings(s3_env())

        assert namespace["AWS_STORAGE_BUCKET_NAME"] == "sediment-portal"
        assert namespace["AWS_ACCESS_KEY_ID"] == "<access key>"
        assert namespace["AWS_SECRET_ACCESS_KEY"] == "<secret key>"
        assert namespace["AWS_S3_ENDPOINT_URL"] == "<the provider's S3 address>"
        assert namespace["STORAGES"]["default"]["BACKEND"] == S3

    def test_a_region_reaches_the_storage_when_the_provider_asks_for_one(self):
        namespace = production_settings({"S3_REGION_NAME": "eu-central-1"})

        assert namespace["AWS_S3_REGION_NAME"] == "eu-central-1"


class TestWhereThingsAre:
    def test_backups_go_under_backups_in_the_same_bucket(self):
        backups = production_settings(s3_env())["STORAGES"]["dbbackup"]

        assert backups["BACKEND"] == S3
        assert backups["OPTIONS"] == {
            "bucket_name": "sediment-portal",
            "location": "backups",
        }

    def test_the_old_volumes_were_mounted_where_the_page_says(self):
        dockerfile = (REPO / "docker" / "Dockerfile").read_text()

        assert "/app/media" in dockerfile
        assert "/var/lib/fairdm/backups" in dockerfile
        assert production_settings({})["MEDIA_ROOT"] == "/app/media"

    def test_an_upload_is_stored_as_its_path_within_the_storage(self):
        project = Project(uuid=uuid.uuid4())

        path = default_image_path(project, "survey.jpg")

        assert path == f"projects/{project.uuid}/survey.jpg"
        assert "`projects/<the project's UUID>/survey.jpg`" in page()


class TestTheChecks:
    def test_an_s3_storage_with_no_bucket_reports_e702(self, settings):
        settings.AWS_STORAGE_BUCKET_NAME = ""
        settings.STORAGES = {**settings.STORAGES, "default": {"BACKEND": S3}}

        assert ids(checks.check_s3_bucket_named(None)) == {"fairdm.E702"}

    def test_a_named_bucket_clears_e702(self, settings):
        settings.AWS_STORAGE_BUCKET_NAME = "sediment-portal"
        settings.STORAGES = {
            **settings.STORAGES,
            "default": {"BACKEND": S3},
            "dbbackup": production_settings(s3_env())["STORAGES"]["dbbackup"],
        }

        assert checks.check_s3_bucket_named(None) == []

    @pytest.mark.parametrize(("backend", "reported"), [(DISK, True), (S3, False)])
    def test_production_reports_w700_only_for_backups_on_disk(
        self, settings, backend, reported
    ):
        settings.DJANGO_ENV = "production"
        settings.STORAGES = {**settings.STORAGES, "dbbackup": {"BACKEND": backend}}

        found = ids(checks.check_backup_storage_is_remote(None))

        assert (found == {"fairdm.W700"}) is reported
        assert found <= {"fairdm.W700"}
