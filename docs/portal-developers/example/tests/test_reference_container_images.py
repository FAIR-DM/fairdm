"""The container images reference holds: `reference/container-images.md`.

The tags, packages, variables and commands the page quotes come from
`docker/Dockerfile`, `docker/entrypoint.sh`, the portal template's `Dockerfile` and
`[tool.fairdm.platform]`, and every file the page includes loads.
"""

import re
import tomllib
from pathlib import Path

import pytest
import yaml

from fairdm.conf.checks import MINIMUM_SECRET_KEY_LENGTH
from fairdm.conf.environment import env

ROOT = Path(__file__).resolve().parents[4]
REFERENCE = ROOT / "docs" / "portal-developers" / "reference"
PAGE = (REFERENCE / "container-images.md").read_text(encoding="utf-8")
DOCKERFILE = (ROOT / "docker" / "Dockerfile").read_text(encoding="utf-8")
ENTRYPOINT = (ROOT / "docker" / "entrypoint.sh").read_text(encoding="utf-8")
TEMPLATE_DOCKERFILE = (ROOT / "template" / "Dockerfile").read_text(encoding="utf-8")
PLATFORM = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"][
    "fairdm"
]["platform"]
RUNTIME, DEVELOPMENT = DOCKERFILE.split("FROM runtime AS development")


def includes(text):
    """The files a page includes, with the options of each `literalinclude`."""
    found = re.findall(r"```\{literalinclude\} (\S+)\n((?::.*\n)*)", text)
    return [
        ((REFERENCE / path).resolve(), dict(re.findall(r":([\w-]+): ?(.*)", opts)))
        for path, opts in found
    ]


def table(header):
    """The rows of the page's table whose header starts with `header`."""
    block = re.search(
        rf"^\| ?{re.escape(header)} ?\|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", PAGE, re.M
    )
    return [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in block.group(1).splitlines()
    ]


def row(header, name):
    return next(r for r in table(header) if r[0].startswith(name))


def codes(cell):
    return re.findall(r"`([^`]+)`", cell)


def env_block(text):
    """The variables an `ENV` instruction sets, by name."""
    block = re.search(r"^ENV (.*?)\n\n", text, re.M | re.S).group(1)
    return dict(re.findall(r"(\w+)=(\S+)", block))


def installed(text):
    return re.search(r"--no-install-recommends ([^\n]+?) \\\n", text).group(1).split()


class TestTheIncludedFiles:
    """Every file the page includes loads, and its range markers are in it."""

    @pytest.mark.parametrize(
        "path, options", includes(PAGE), ids=lambda v: str(v)[-30:]
    )
    def test_the_file_loads_and_holds_its_markers(self, path, options):
        text = path.read_text(encoding="utf-8")
        for option in ("start-at", "end-before", "end-at"):
            if option in options:
                assert options[option].strip('"') in text, option
        if path.suffix == ".yaml":
            assert yaml.safe_load(text)
        else:
            assert tomllib.loads(text)

    def test_the_production_stack_runs_the_worker_and_the_scheduler(self):
        stack = yaml.safe_load(
            (ROOT / "template" / "compose.production.yaml").read_text()
        )

        assert {"worker", "beat"} <= set(stack["services"])
        assert stack["services"]["beat"]["command"].startswith("beat")


class TestTheImages:
    """The table of the two images quotes `docker/Dockerfile`."""

    def test_both_images_are_built_from_the_targets_the_page_names(self):
        base = re.search(r"^FROM (\S+) AS runtime$", DOCKERFILE, re.M).group(1)

        assert codes(row("", "Built from")[1]) == [base]
        targets = " ".join(row("", "Dockerfile target")[1:])

        assert codes(targets) == ["runtime", "development"]
        assert "AS runtime" in RUNTIME

    def test_each_image_adds_the_packages_the_page_lists(self):
        packages = row("", "Added system packages")

        assert codes(packages[1]) == installed(RUNTIME)
        assert codes(packages[2]) == installed(DEVELOPMENT)

    def test_each_image_sets_the_environment_the_page_gives(self):
        environments = row("", "`DJANGO_ENV`")

        assert codes(environments[1]) == [env_block(RUNTIME)["DJANGO_ENV"]]
        assert codes(environments[2]) == ["development"]
        assert "ENV DJANGO_ENV=development" in DEVELOPMENT

    def test_the_images_are_published_for_one_platform(self):
        workflow = ROOT / ".github" / "workflows" / "image-release.yml"

        assert set(re.findall(r"platforms: (\S+)", workflow.read_text())) == {
            "linux/amd64"
        }
        assert "`image-v<image version>`" in PAGE


class TestWhatIsInAnImage:
    """The table of what an image holds quotes `docker/Dockerfile`."""

    def test_the_working_directory_user_port_and_start(self):
        assert f"WORKDIR {codes(row('Item', 'Working directory')[1])[0]}" in RUNTIME
        assert "USER fairdm" in RUNTIME
        assert "--uid 1000 --gid fairdm" in RUNTIME
        assert "groupadd --gid 1000 fairdm" in RUNTIME
        assert f"EXPOSE {codes(row('Item', 'Exposed port')[1])[0]}" in RUNTIME
        assert 'ENTRYPOINT ["tini", "--", "fairdm-entrypoint"]' in RUNTIME
        assert 'CMD ["web"]' in RUNTIME
        assert codes(row("Item", "Entrypoint")[1])[0] == "tini -- fairdm-entrypoint"
        assert codes(row("Item", "Default command")[1]) == ["web"]

    def test_the_directories_it_creates(self):
        made = re.search(r"mkdir -p ([^\n]+?) \\", RUNTIME).group(1).split()

        listed = codes(row("Item", "Directories created")[1])

        assert sorted(c for c in listed if c.startswith("/")) == sorted(made)

    def test_the_package_manager(self):
        assert "COPY --from=ghcr.io/astral-sh/uv:0.11 /uv" in RUNTIME
        assert "`ghcr.io/astral-sh/uv:0.11`" in row("Item", "Package manager")[1]

    def test_the_labels_and_the_version_argument(self):
        labels = set(re.findall(r"org\.opencontainers\.image\.(\w+)=", RUNTIME))

        assert labels == {"title", "description", "source", "licenses", "version"}
        assert 'org.opencontainers.image.licenses="MIT"' in RUNTIME
        assert "ARG VERSION=dev" in RUNTIME


class TestTheEnvironment:
    """The variables the image sets and the entrypoint reads."""

    def test_each_variable_the_image_sets(self):
        values = env_block(RUNTIME)
        rows = table("Variable")[: len(values)]

        assert {codes(r[0])[0] for r in rows} == set(values)
        for cells in rows:
            name = codes(cells[0])[0]
            if name != "DJANGO_ENV":
                assert codes(cells[1])[0] == values[name], name

    def test_each_default_the_entrypoint_reads(self):
        block = re.search(
            r"## Environment variables the entrypoint reads\n\n"
            r".*?\n\|[-| ]+\|\n((?:\|[^\n]*\n)+)",
            PAGE,
            re.S,
        ).group(1)
        for line in block.splitlines():
            name, default = codes(line)[:2]
            if name != "PORT":
                assert f"${{{name}:-{default}}}" in ENTRYPOINT, name

    def test_the_production_variables_keep_the_defaults_the_page_gives(self):
        assert env.scheme["POSTGRES_PORT"] == (int, 5432)
        assert env.scheme["EMAIL_PORT"] == (int, 587)
        assert env.scheme["EMAIL_USE_TLS"] == (bool, True)
        assert MINIMUM_SECRET_KEY_LENGTH == 50
        assert "At least 50 characters" in PAGE


class TestTheStart:
    """The commands, the start sequence and the start steps."""

    def test_the_start_sequence_runs_in_the_order_the_page_gives(self):
        order = [
            ENTRYPOINT.index("python manage.py migrate_locked"),
            ENTRYPOINT.index("python manage.py fairdm_start_checks"),
            ENTRYPOINT.index("python manage.py collectstatic --noinput"),
            ENTRYPOINT.index('for step in "$start_dir"/*'),
            ENTRYPOINT.index("exec gunicorn"),
        ]

        assert order == sorted(order)

    def test_the_worker_and_beat_commands(self):
        default = "${CELERY_APP:-fairdm.conf.celery}"
        assert f'exec celery --app "{default}" worker "$@"' in ENTRYPOINT
        assert f'exec celery --app "{default}" beat "$@"' in ENTRYPOINT
        assert 'exec "$@"' in ENTRYPOINT

    def test_a_step_that_is_not_executable_is_skipped_with_a_line(self):
        assert 'echo "skipping $step: not executable" >&2' in ENTRYPOINT
        assert "`skipping <path>: not executable`" in PAGE


class TestThePortalBuild:
    """The template's build arguments and the platform table."""

    def test_the_build_arguments_default_to_the_platform(self):
        rows = {codes(r[0])[0]: r[1] for r in table("Build argument")}

        assert (
            f"ARG FAIRDM_IMAGE={codes(rows['FAIRDM_IMAGE'])[0]}" in TEMPLATE_DOCKERFILE
        )
        assert f"ARG FAIRDM_IMAGE_VERSION={PLATFORM['image']}" in TEMPLATE_DOCKERFILE

    def test_the_build_installs_the_locked_dependencies(self):
        assert "uv sync --locked --no-dev" in TEMPLATE_DOCKERFILE
        assert "COPY --chown=fairdm:fairdm pyproject.toml uv.lock README.md" in (
            TEMPLATE_DOCKERFILE
        )

    def test_the_platform_table_holds_the_keys_the_page_gives(self):
        rows = {codes(r[0])[0]: codes(r[1])[0] for r in table("Key")}

        assert rows == {"image": "str", "postgis": "str"}
        assert set(PLATFORM) == set(rows)
        assert all(isinstance(value, str) for value in PLATFORM.values())
