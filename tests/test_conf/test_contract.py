"""What an addon may rely on, and the scan that finds an addon relying on more."""

from pathlib import Path

import pytest

from fairdm.conf.contract import (
    ADDON_CONTRACT,
    breaches_in_package,
    breaches_in_source,
    is_in_contract,
)

REFERENCE = "fairdm_example_schema"


class TestAddonContract:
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
