"""Schema packages are found when installed, and every addon is held to what it may rely on."""

import os
from importlib.metadata import EntryPoint
from pathlib import Path

import pytest

import fairdm.conf.addons as addons
from fairdm.conf.addons import SCHEMA_ENTRY_POINT_GROUP, discover_schema_packages
from fairdm.conf.checks import check_addons_stay_within_contract
from fairdm.conf.contract import (
    ADDON_CONTRACT,
    breaches_in_package,
    breaches_in_source,
    is_in_contract,
)

REFERENCE = "fairdm_example_schema"


@pytest.fixture(autouse=True)
def isolate_from_schema_packages():
    """Let this module see the schema packages installed in the test environment."""


@pytest.fixture
def development(production_env):
    os.environ["DJANGO_ENV"] = "development"


def point(name, value):
    return EntryPoint(name=name, value=value, group=SCHEMA_ENTRY_POINT_GROUP)


class TestDiscovery:
    def test_the_installed_reference_package_is_found(self):
        assert REFERENCE in discover_schema_packages()

    def test_a_package_is_found_once_however_many_entry_points_name_it(
        self, monkeypatch
    ):
        monkeypatch.setattr(
            addons,
            "entry_points",
            lambda group: [point("b", "pkg_one"), point("a", "pkg_one:thing")],
        )

        assert discover_schema_packages() == ["pkg_one"]

    def test_an_installed_schema_package_is_applied_without_being_named(
        self, development, settings_module
    ):
        module = settings_module(setup_call="fairdm.setup()")

        assert REFERENCE in module.INSTALLED_APPS
        assert "django.contrib.auth" in module.INSTALLED_APPS

    def test_a_portal_can_switch_discovery_off(
        self, development, settings_module, monkeypatch
    ):
        monkeypatch.setenv("FAIRDM_DISCOVER_SCHEMAS", "false")

        module = settings_module(setup_call="fairdm.setup()")

        assert REFERENCE not in module.INSTALLED_APPS

    def test_a_package_named_in_addons_is_loaded_once(
        self, development, settings_module
    ):
        module = settings_module(setup_call=f"fairdm.setup(addons=['{REFERENCE}'])")

        assert module.INSTALLED_APPS.count(REFERENCE) == 1

    def test_named_addons_load_before_discovered_packages(
        self, development, settings_module, monkeypatch
    ):
        monkeypatch.setattr(addons, "discover_schema_packages", lambda: [REFERENCE])

        module = settings_module(
            setup_call="fairdm.setup(addons=['tests.test_conf.dummy_addon'])"
        )

        apps = module.INSTALLED_APPS
        assert apps.index("tests.test_conf.dummy_addon") < apps.index(REFERENCE)

    def test_a_discovered_package_that_cannot_be_imported_is_skipped(
        self, development, settings_module, monkeypatch
    ):
        monkeypatch.setattr(addons, "discover_schema_packages", lambda: ["no_such_pkg"])

        module = settings_module(setup_call="fairdm.setup()")

        assert "no_such_pkg" not in module.INSTALLED_APPS


class TestContract:
    def test_every_listed_name_exists(self):
        import importlib

        missing = []
        for module_name, names in ADDON_CONTRACT.items():
            module = importlib.import_module(module_name)
            missing += [
                f"{module_name}.{name}"
                for name in names
                if name != "*" and not hasattr(module, name)
            ]

        assert missing == []

    @pytest.mark.parametrize(
        ("module", "name", "allowed"),
        [
            ("fairdm.registry", "register", True),
            ("fairdm.registry", "FairDMRegistry", False),
            ("fairdm.db.models", "CharField", True),
            ("fairdm.api", "router", True),
            ("fairdm.conf.environment", "NON_PRODUCTION_ENVIRONMENTS", False),
            ("fairdm.contrib.plugins", "Plugin", False),
            ("fairdm.plugins", "", True),
            ("fairdm.contrib.plugins", "", False),
        ],
    )
    def test_what_the_contract_lists_is_allowed(self, module, name, allowed):
        assert is_in_contract(module, name) is allowed

    def test_an_import_outside_the_contract_names_the_module_and_the_name(self):
        source = (
            "import fairdm.utils.text\n"
            "from fairdm.registry import register, FairDMRegistry\n"
            "from django.db import models\n"
            "from . import siblings\n"
        )

        found = breaches_in_source(source, Path("example.py"))

        assert [(b.module, b.name, b.line) for b in found] == [
            ("fairdm.utils.text", "", 1),
            ("fairdm.registry", "FairDMRegistry", 2),
        ]

    def test_a_file_that_does_not_parse_has_no_breaches(self):
        assert breaches_in_source("def (:", Path("broken.py")) == []

    def test_the_reference_package_stays_inside_the_contract(self):
        assert breaches_in_package(REFERENCE) == []

    def test_a_package_that_is_not_installed_has_no_breaches(self):
        assert breaches_in_package("no_such_package_installed") == []


class TestCheck:
    def test_the_reference_package_passes_the_check(self, monkeypatch):
        monkeypatch.setattr(addons, "loaded_addons", [REFERENCE])

        assert check_addons_stay_within_contract(None) == []

    def test_an_addon_outside_the_contract_is_reported_with_the_module_and_name(
        self, monkeypatch
    ):
        name = "tests.test_conf.breaching_addon"
        monkeypatch.setattr(addons, "loaded_addons", [name])

        found = check_addons_stay_within_contract(None)

        assert [(w.id, w.obj) for w in found] == [("fairdm.W900", name)]
        assert "NON_PRODUCTION_ENVIRONMENTS" in found[0].msg
        assert "fairdm.conf.environment" in found[0].msg
        assert "Sample" not in found[0].msg

    def test_setup_records_the_packages_it_loaded(self, development, settings_module):
        settings_module(
            setup_call="fairdm.setup(addons=['tests.test_conf.dummy_addon'])"
        )

        assert addons.loaded_addons[0] == "tests.test_conf.dummy_addon"
        assert REFERENCE in addons.loaded_addons

    def test_the_warning_reads_as_the_schema_packages_guide_quotes_it(
        self, monkeypatch, tmp_path
    ):
        package = tmp_path / "snow_extras"
        package.mkdir()
        (package / "__init__.py").write_text("")
        (package / "plugins.py").write_text(
            "from django.db import models\n\n\n"
            "from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS\n"
        )
        monkeypatch.syspath_prepend(str(tmp_path))
        monkeypatch.setattr(addons, "loaded_addons", ["snow_extras"])

        [warning] = check_addons_stay_within_contract(None)

        assert str(warning) == (
            "snow_extras: (fairdm.W900) Addon 'snow_extras' imports "
            "'NON_PRODUCTION_ENVIRONMENTS' from 'fairdm.conf.environment', which is "
            "outside what an addon may rely on (plugins.py, line 4).\n"
            "\tHINT: Import a name the addon contract lists, or ask for the name to be "
            "added to it."
        )
