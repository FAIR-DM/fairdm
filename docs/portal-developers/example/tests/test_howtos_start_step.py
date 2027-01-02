"""Checks ``how-to/add-a-start-step-to-a-container.md``.

The page includes the example's start step and the example portal's Dockerfile, and
quotes how the base image's start sequence runs the steps.
"""

import re
import stat
import subprocess
from pathlib import Path

import pytest
from django.apps import apps
from django.core.management import call_command

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "how-to" / "add-a-start-step-to-a-container.md"
STEP = EXAMPLE / "docker-entrypoint.d" / "10-sync-vocabularies"
ENTRYPOINT = REPO / "docker" / "entrypoint.sh"
COPY_STEPS = "COPY --chmod=755 docker-entrypoint.d/ /docker-entrypoint.d/"


def page():
    return PAGE.read_text()


def stub(folder, name):
    """Write a command that prints its own name and arguments."""
    path = folder / name
    path.write_text(f'#!/bin/sh\necho "{name} $*"\n')
    path.chmod(0o755)


def start(tmp_path, *args, **environment):
    """Run the base image's start sequence with stand-ins for the real commands."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for name in ("python", "gunicorn", "celery"):
        stub(bin_dir, name)
    return subprocess.run(  # noqa: S603 - runs the repository's own start script
        ["/bin/sh", str(ENTRYPOINT), *args],
        env={"PATH": f"{bin_dir}:/usr/bin:/bin", **environment},
        capture_output=True,
        text=True,
        timeout=30,
    )


def step(folder, name, body, *, executable=True):
    path = folder / name
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(0o755 if executable else 0o644)
    return path


class TestTheIncludedFiles:
    def test_the_step_is_an_executable_shell_script_that_syncs_the_vocabularies(self):
        text = STEP.read_text()

        assert STEP.stat().st_mode & stat.S_IXUSR
        assert text.startswith("#!/bin/sh\n")
        assert "python manage.py sync_vocabularies" in text
        assert "docker-entrypoint.d/10-sync-vocabularies" in page()

    def test_the_dockerfile_is_the_templates_with_the_line_that_copies_the_steps(self):
        template = (REPO / "template" / "Dockerfile").read_text()
        example = (EXAMPLE / "Dockerfile").read_text()

        assert example == f"{template}{COPY_STEPS}\n"

    def test_the_included_range_starts_at_the_copy_into_app_and_marks_the_new_line(
        self,
    ):
        lines = (EXAMPLE / "Dockerfile").read_text().splitlines()
        start_at = re.search(r":start-at: (.+)", page()).group(1)
        first = next(i for i, line in enumerate(lines) if start_at in line)
        shown = lines[first:]

        assert shown == ["COPY . /app", COPY_STEPS]
        assert ":emphasize-lines: 2" in page()


class TestTheStartSequence:
    def test_steps_run_in_name_order_after_migrate_and_collectstatic(self, tmp_path):
        steps = tmp_path / "steps"
        steps.mkdir()
        step(steps, "20-second", "echo second")
        step(steps, "10-first", "echo first")

        result = start(tmp_path, FAIRDM_START_DIR=str(steps))

        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines() == [
            "python manage.py migrate_locked",
            "python manage.py fairdm_start_checks",
            "python manage.py collectstatic --noinput",
            "first",
            "second",
            "gunicorn config.wsgi:application",
        ]

    def test_a_file_that_is_not_executable_is_skipped_with_the_quoted_line(
        self, tmp_path
    ):
        steps = tmp_path / "steps"
        steps.mkdir()
        skipped = step(steps, "10-sync-vocabularies", "echo ran", executable=False)

        result = start(tmp_path, FAIRDM_START_DIR=str(steps))

        assert "ran" not in result.stdout
        assert f"skipping {skipped}: not executable" in result.stderr
        quoted = "skipping /docker-entrypoint.d/10-sync-vocabularies: not executable"
        assert quoted in page()

    def test_a_failing_step_stops_the_start_with_its_status(self, tmp_path):
        steps = tmp_path / "steps"
        steps.mkdir()
        step(steps, "10-fails", "exit 3")

        result = start(tmp_path, FAIRDM_START_DIR=str(steps))

        assert result.returncode == 3
        assert "gunicorn" not in result.stdout

    @pytest.mark.parametrize("command", ["worker", "beat"])
    def test_the_worker_and_beat_run_no_start_steps(self, tmp_path, command):
        steps = tmp_path / "steps"
        steps.mkdir()
        step(steps, "10-step", "echo step")

        result = start(tmp_path, command, FAIRDM_START_DIR=str(steps))

        assert result.stdout.splitlines() == [
            f"celery --app fairdm.conf.celery {command}"
        ]

    def test_the_default_folder_is_the_one_the_page_names(self):
        text = ENTRYPOINT.read_text()

        assert 'start_dir="${FAIRDM_START_DIR:-/docker-entrypoint.d}"' in text
        assert "`FAIRDM_START_DIR`" in page()


class TestTheBaseImage:
    def test_the_image_runs_as_fairdm_with_user_id_1000_in_app(self):
        dockerfile = (REPO / "docker" / "Dockerfile").read_text()

        assert "useradd --uid 1000 --gid fairdm" in dockerfile
        assert "USER fairdm" in dockerfile
        assert "WORKDIR /app" in dockerfile
        assert "/docker-entrypoint.d" in dockerfile
        assert "user id 1000" in page()


@pytest.mark.django_db
class TestTheStepIsSafeToRunAgain:
    def test_syncing_the_vocabularies_again_changes_no_term(self):
        record = apps.get_model("controlled_vocabularies", "Record")
        call_command("sync_vocabularies", verbosity=0)
        before = sorted(record.objects.values_list("pk", "uri", "pref_label"))

        call_command("sync_vocabularies", verbosity=0)

        assert before
        terms = record.objects.values_list("pk", "uri", "pref_label")
        assert sorted(terms) == before
