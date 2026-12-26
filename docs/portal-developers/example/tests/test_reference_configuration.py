"""The configuration reference page (`reference/configuration.md`) holds.

`fairdm.setup()` writes into the module that calls it and resets the record
`show_config` reads, so every check that calls it runs in a fresh interpreter.
"""

import inspect
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from unittest import TestCase

import pytest
from django.core.exceptions import ImproperlyConfigured

import fairdm
from fairdm.conf.addons import load_addons
from fairdm.conf.setup import setup

EXAMPLE = Path(__file__).resolve().parents[1]
ROOT = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "reference" / "configuration.md"
CONF = ROOT / "fairdm" / "conf"


def page():
    return PAGE.read_text(encoding="utf-8")


def table_rows(header):
    """The rows of the Markdown table whose header row starts with `header`."""
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", page(), re.M
    )
    return [
        [cell.strip() for cell in line.strip()[1:-1].split(" | ")]
        for line in block.group(1).splitlines()
    ]


def run(script, environment=None, cwd=ROOT):
    """Run `script` in a fresh interpreter and return the JSON it prints last."""
    env = {key: value for key, value in os.environ.items() if key != "DJANGO_ENV"}
    # The example schema package is installed for the framework guides.
    env["FAIRDM_DISCOVER_SCHEMAS"] = "false"
    result = subprocess.run(  # noqa: S603 - runs this module's own constant scripts
        [sys.executable, "-c", script],
        cwd=cwd,
        env={**env, **(environment or {})},
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stderr[-3000:]
    return json.loads(result.stdout.splitlines()[-1])


SETTINGS = """
import json, runpy
settings = runpy.run_path({path!r})
print(json.dumps({{
    "apps": settings["INSTALLED_APPS"],
    "fairdm_apps": settings["FAIRDM_APPS"],
    "base_dir": str(settings["BASE_DIR"]),
    "environment": settings["DJANGO_ENV"],
    "env": callable(settings["env"]),
}}))
"""

SHOW_CONFIG = """
import io, json, runpy, types
settings = runpy.run_path("docs/portal-developers/example/config/settings.py")
from fairdm.management.commands import show_config
# The command reads the example's settings, not those the interpreter started with.
uppercase = {name: value for name, value in settings.items() if name.isupper()}
show_config.settings = types.SimpleNamespace(
    **uppercase, is_overridden=lambda name: name in uppercase
)
lines = []
for setting in (None, "PARLER_DEFAULT_LANGUAGE_CODE"):
    out = io.StringIO()
    show_config.Command(stdout=out).handle(setting=setting)
    lines += out.getvalue().splitlines()
print(json.dumps(lines))
"""

ENV_FILES = """
import json, os
from pathlib import Path
from unittest import TestCase
import fairdm
base = Path({base!r})
os.environ["FROM_PROCESS"] = "process"
fairdm.setup(base_dir=base, env_file=str(base / "explicit.env"))
print(json.dumps({{name: os.environ.get(name) for name in
    ("FROM_PROCESS", "FROM_STACK", "FROM_ENVIRONMENT", "OVERWRITTEN")}}))
"""


class TestTheIncludedFiles:
    """Every file the page includes is loaded."""

    def test_the_page_includes_the_example_settings_and_the_reference_module(self):
        included = re.findall(r"\{literalinclude\} \.\./example/(\S+)", page())

        assert sorted(set(included)) == [
            "config/production.py",
            "config/settings.py",
            "reference/configuration.py",
        ]

    @pytest.mark.slow
    def test_the_reference_module_sets_up_the_portal_from_its_arguments(self):
        result = run(
            SETTINGS.format(path=str(EXAMPLE / "reference" / "configuration.py")),
            {"DJANGO_ENV": "production"},
        )

        assert result["fairdm_apps"] == ["sediments"]
        assert result["base_dir"] == str(EXAMPLE)
        assert result["environment"] == "production"
        assert result["env"] is True

    @pytest.mark.slow
    def test_the_example_settings_place_the_portals_app(self):
        apps = run(SETTINGS.format(path=str(EXAMPLE / "config" / "settings.py")))[
            "apps"
        ]
        position = apps.index("sediments")

        contrib = [i for i, app in enumerate(apps) if app.startswith("django.contrib.")]
        assert max(contrib) < position < apps.index("fairdm")

    def test_the_production_module_sets_the_range_the_page_includes(self):
        text = (EXAMPLE / "config" / "production.py").read_text(encoding="utf-8")

        assert text.index("LANGUAGES") < text.index("PARLER_LANGUAGES")


class TestTheSetupEntry:
    """The signature, defaults and refusals of `fairdm.setup()`."""

    def test_the_signature_the_page_gives(self):
        signature = re.sub(r"[\w.]+\.Path\b", "Path", str(inspect.signature(setup)))

        assert f"`fairdm.setup{signature}`" in page()
        assert fairdm.setup is setup

    def test_every_argument_defaults_to_none(self):
        parameters = inspect.signature(setup).parameters

        assert [row[0] for row in table_rows("Argument | Type")] == [
            f"`{name}`" for name in parameters
        ]
        assert all(p.default is None for p in parameters.values())

    def test_it_takes_no_settings_as_arguments(self):
        with pytest.raises(TypeError):
            setup(DEBUG=True)

    def test_the_environment_is_production_when_unset(self):
        source = (CONF / "setup.py").read_text(encoding="utf-8")

        assert 'os.environ.get("DJANGO_ENV", "production")' in source

    def test_the_names_it_adds_besides_the_settings(self):
        assert [row[0] for row in table_rows("Name | What it holds")] == [
            "`env`",
            "`BASE_DIR`",
            "`FAIRDM_APPS`",
            "`DJANGO_ENV`",
        ]


class TestTheEnvironmentAndLayers:
    """The resolved environment, the five layers and the baseline modules."""

    def test_fairdm_ships_one_override_module_for_development(self):
        from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS

        assert (CONF / "development.py").is_file()
        assert not (CONF / "production.py").exists()
        assert set(NON_PRODUCTION_ENVIRONMENTS) == {"development"}

    def test_the_baseline_modules_table_is_every_module_in_load_order(self):
        source = (CONF / "setup.py").read_text(encoding="utf-8")
        listed = re.search(r"settings_modules = \[(.*?)\]", source, re.S).group(1)
        loaded = re.findall(r'"(\w+\.py)"', listed)
        shipped = {p.name for p in (CONF / "settings").glob("*.py")} - {"__init__.py"}

        assert [row[0] for row in table_rows("Module | What it owns")] == [
            f"`{name}`" for name in loaded
        ]
        assert set(loaded) == shipped

    def test_the_layer_names_are_the_ones_show_config_prints(self):
        source = (CONF / "setup.py").read_text(encoding="utf-8")
        recorded = re.findall(r'add_layer\(\s*"([\w ]+)"', source)

        assert recorded == ["baseline", "fairdm override", "addons", "portal override"]
        names = re.search(r"The layers are named (.*)\. \|", page()).group(1)
        assert re.findall(r"`([\w ]+)`", names) == recorded

    @pytest.mark.slow
    def test_show_config_prints_what_the_page_shows(self):
        block = re.search(r"```console\n(.*?)```", page(), re.S).group(1)
        quoted = [line for line in block.splitlines() if not line.startswith("$")]

        assert run(SHOW_CONFIG, {"DJANGO_ENV": "production"}) == quoted


class TestTheAddons:
    """What happens to an addon that cannot be used, in each environment."""

    @pytest.fixture(autouse=True)
    def addon_logger_enabled(self, monkeypatch):
        # The test settings silence logging, and Django's logging setup disables the
        # loggers that exist before it runs.
        logger = logging.getLogger("fairdm.conf.addons")
        monkeypatch.setattr(logger, "disabled", False)
        silenced = logging.root.manager.disable
        logging.disable(logging.NOTSET)
        yield
        logging.disable(silenced)

    def test_a_package_that_cannot_be_imported_stops_production_and_is_skipped_in_development(
        self,
    ):
        with pytest.raises(ImproperlyConfigured, match="no_such_addon_package"):
            load_addons(["no_such_addon_package"], "production", discover_schemas=False)
        with TestCase().assertLogs("fairdm.conf.addons", logging.WARNING) as logs:
            assert (
                load_addons(
                    ["no_such_addon_package"], "development", discover_schemas=False
                )
                == []
            )
        assert "no_such_addon_package" in logs.output[0]

    def test_a_package_without_a_setup_module_attribute_stops_production(self):
        with pytest.raises(ImproperlyConfigured, match="__fdm_setup_module__"):
            load_addons(["json"], "production", discover_schemas=False)
        with TestCase().assertLogs("fairdm.conf.addons", logging.WARNING) as logs:
            assert load_addons(["json"], "development", discover_schemas=False) == []
        assert "__fdm_setup_module__" in logs.output[0]

    def test_a_missing_setup_module_stops_production_and_skips_in_development(self):
        addon = "tests.test_conf.unloadable_addon"

        with pytest.raises(ImproperlyConfigured, match="unloadable_addon"):
            load_addons([addon], "production", discover_schemas=False)
        assert load_addons([addon], "development", discover_schemas=False) == []

    def test_a_working_addon_gives_its_setup_module(self):
        found = load_addons(
            ["tests.test_conf.dummy_addon"], "production", discover_schemas=False
        )

        assert [name for name, _ in found] == ["tests.test_conf.dummy_addon"]


class TestTheEnvironmentFiles:
    """The order the environment files are read in, and which overwrites."""

    @pytest.mark.slow
    def test_only_the_explicit_file_overwrites_a_variable(self, tmp_path):
        (tmp_path / "stack.env").write_text(
            "FROM_PROCESS=stack\nFROM_STACK=stack\nOVERWRITTEN=stack\n"
        )
        (tmp_path / "stack.production.env").write_text(
            "FROM_STACK=environment\nFROM_ENVIRONMENT=environment\n"
        )
        (tmp_path / "explicit.env").write_text("OVERWRITTEN=explicit\n")

        result = run(ENV_FILES.format(base=str(tmp_path)), {"DJANGO_ENV": "production"})

        assert result == {
            "FROM_PROCESS": "process",
            "FROM_STACK": "stack",
            "FROM_ENVIRONMENT": "environment",
            "OVERWRITTEN": "explicit",
        }

    def test_the_table_gives_the_three_files_in_order(self):
        rows = table_rows("Order | File")

        assert [(row[1], row[2]) for row in rows] == [
            ("`stack.env`, if it exists", "No"),
            ("`stack.<environment>.env`, if it exists", "No"),
            ("The file named by `env_file`, if it exists", "Yes"),
        ]
