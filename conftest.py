"""Pytest configuration shared by every suite in this repository."""

import importlib.util
import random
import shutil
import subprocess
import sys
import uuid
import zlib
from pathlib import Path

import factory.random
import faker
import pytest
from django.apps import apps
from django.db import connections
from django.db.models.signals import pre_migrate


def create_trigram_extension(using, **kwargs):
    """Install ``pg_trgm`` before the test database's tables are built.

    The suite builds its tables without running migrations, and the trigram indexes need
    the extension that the migrations install.
    """
    with connections[using].cursor() as cursor:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")


pre_migrate.connect(create_trigram_extension, dispatch_uid="create_trigram_extension")


REFERENCE_SCHEMA = Path(__file__).parent / "examples" / "fairdm-example-schema"


def pytest_configure(config):
    """Install the reference schema package in the test environment, once per run.

    The package is not a dependency of FairDM, so the locked environment does not hold
    it, and the tests that check it is found through its entry point need it installed.
    Only the process that started the run installs it, before any worker starts. A
    failed install stops the run, in CI and elsewhere, and never skips the tests.
    """
    if importlib.util.find_spec("fairdm_example_schema") is None:
        if not hasattr(config, "workerinput"):
            install_reference_schema()
        # An editable install's path file is read when an interpreter starts, so a
        # process that started before the install is told where the package is.
        sys.path.append(str(REFERENCE_SCHEMA))
        importlib.invalidate_caches()


def install_reference_schema():
    """Install the reference schema package without its dependencies, or stop the run."""
    uv = shutil.which("uv")
    if uv is None:
        pytest.exit("uv is needed to install the reference schema package", 1)
    result = subprocess.run(  # noqa: S603 - fixed arguments, run from the repository
        [
            uv,
            "pip",
            "install",
            "--quiet",
            "--no-deps",
            "--python",
            sys.executable,
            "--editable",
            str(REFERENCE_SCHEMA),
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if result.returncode:
        pytest.exit(
            f"the reference schema package did not install: {result.stderr[-1500:]}", 1
        )


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    """Seed every random source from the test's id before any fixture builds data.

    Faker, factory_boy and ``random`` draw the same values on every run of a test and
    different values from one test to the next, so a failure reproduces and tests do
    not collide on a unique field. This runs ahead of fixture setup, which includes the
    class- and module-scoped fixtures.
    """
    seed = zlib.crc32(item.nodeid.encode())
    factory.random.reseed_random(seed)
    faker.Faker.seed(seed)
    random.seed(seed)


@pytest.fixture
def unique_app_label():
    return f"test_app_{uuid.uuid4().hex[:12]}"


@pytest.fixture(autouse=True)
def _media_root_under_tmp_path(tmp_path, settings):
    # A test's files land in its own tmp_path, never in a path shared across runs and xdist workers.
    settings.MEDIA_ROOT = str(tmp_path / "media")
    settings.STATIC_ROOT = str(tmp_path / "static")


@pytest.fixture(autouse=True)
def no_models_left_in_installed_apps():
    # A model class defined in a test body stays in the app registry, and later unrelated tests
    # fail on its missing table when its app is installed.
    installed = {config.label for config in apps.get_app_configs()}
    before = {label: set(apps.all_models[label]) for label in installed}

    yield

    leaked = sorted(
        f"{label}.{name}"
        for label in installed
        for name in set(apps.all_models[label]) - before[label]
    )
    assert not leaked, (
        f"This test registered {', '.join(leaked)} in an installed app and left it "
        "there. Use the unique_app_label fixture so the model lands in an app "
        "nothing installs."
    )
