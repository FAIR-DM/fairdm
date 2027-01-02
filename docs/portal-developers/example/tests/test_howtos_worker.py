"""Checks ``how-to/run-a-background-worker-in-a-container.md``.

The page includes ``sediments/tasks.py`` and ``how_to/count_later.py``, and quotes the
task's name, how the worker finds the Celery app, the production worker's command and
what a development portal without ``REDIS_URL`` does.
"""

import ast
import re
import subprocess
from pathlib import Path

import pytest
import yaml
from how_to.count_later import count_undated_samples_later
from sediments.factories import SedimentSampleFactory
from sediments.tasks import count_undated_samples

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "how-to" / "run-a-background-worker-in-a-container.md"
SETTINGS_PAGE = EXAMPLE.parent / "reference" / "settings.md"


def page():
    return PAGE.read_text()


def compose(name):
    return yaml.safe_load((REPO / "template" / name).read_text())["services"]


def start(tmp_path, *args, **environment):
    """Run the base image's start sequence with a stand-in for Celery."""
    celery = tmp_path / "celery"
    celery.write_text('#!/bin/sh\necho "celery $*"\n')
    celery.chmod(0o755)
    return subprocess.run(  # noqa: S603 - runs the repository's own start script
        ["/bin/sh", str(REPO / "docker" / "entrypoint.sh"), *args],
        env={"PATH": f"{tmp_path}:/usr/bin:/bin", **environment},
        capture_output=True,
        text=True,
        timeout=30,
    )


class TestTheIncludedFiles:
    def test_the_task_has_the_name_the_log_shows(self):
        assert count_undated_samples.name == "sediments.tasks.count_undated_samples"
        assert "`sediments.tasks.count_undated_samples`" in page()
        assert "../example/sediments/tasks.py" in page()

    def test_count_later_hands_the_task_to_a_worker(self):
        source = (EXAMPLE / "how_to" / "count_later.py").read_text()

        assert "count_undated_samples.delay()" in source
        assert count_undated_samples_later.__module__ == "how_to.count_later"
        assert "../example/how_to/count_later.py" in page()


@pytest.mark.django_db
class TestTheTask:
    def test_it_returns_the_number_of_samples_with_no_collection_date(self):
        SedimentSampleFactory.create_batch(2, undated=True)
        SedimentSampleFactory()

        # The test settings run every task in the calling process, as a development
        # portal without REDIS_URL does.
        assert count_undated_samples_later().get() == 2


class TestFindingTheCeleryApp:
    def test_the_celery_app_finds_tasks_in_every_installed_app(self):
        source = (REPO / "fairdm" / "conf" / "celery.py").read_text()

        assert "app.autodiscover_tasks()" in source

    def test_the_portals_config_package_holds_the_celery_app(self):
        for path in (
            EXAMPLE / "config" / "__init__.py",
            REPO / "template" / "config" / "__init__.py",
        ):
            tree = ast.parse(path.read_text())
            imports = [node for node in tree.body if isinstance(node, ast.ImportFrom)]
            assert imports[0].module == "fairdm.conf.celery"
            assert imports[0].names[0].asname == "celery_app"

    def test_the_worker_starts_celery_with_fairdms_app_and_your_arguments(
        self, tmp_path
    ):
        result = start(tmp_path, "worker", "--loglevel", "INFO", "--concurrency", "2")

        assert result.stdout.splitlines() == [
            "celery --app fairdm.conf.celery worker --loglevel INFO --concurrency 2"
        ]
        assert "`worker --loglevel INFO --concurrency 2`" in page()

    def test_celery_app_names_another_module(self, tmp_path):
        result = start(tmp_path, "worker", CELERY_APP="portal.celery")

        assert result.stdout.splitlines() == ["celery --app portal.celery worker"]


class TestTheStacks:
    def test_the_production_worker_shares_the_environment_and_waits_for_django(self):
        services = compose("compose.production.yaml")
        worker = services["worker"]

        assert worker["command"] == "worker --loglevel INFO"
        assert worker["env_file"] == services["django"]["env_file"] == ".env"
        assert worker["depends_on"] == {"django": {"condition": "service_healthy"}}

    def test_the_development_stack_has_a_worker(self):
        worker = compose("compose.yaml")["worker"]

        assert "celery --app config worker" in worker["command"]

    def test_without_redis_url_development_runs_tasks_in_the_calling_process(self):
        source = (REPO / "fairdm" / "conf" / "development.py").read_text()

        branch = re.search(r'if not env\("REDIS_URL"\):\n(.*?)\n\n\S', source, re.S)
        assert "CELERY_TASK_ALWAYS_EAGER = True" in branch.group(1)

    def test_the_background_tasks_settings_section_exists(self):
        assert "\n## Background tasks\n" in SETTINGS_PAGE.read_text()
        assert "settings.md#background-tasks" in page()
