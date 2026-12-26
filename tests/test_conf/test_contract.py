"""What an addon may rely on, and the scan that finds an addon relying on more."""

from pathlib import Path

import pytest

from fairdm.conf.contract import ADDON_CONTRACT, addon_contract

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
        assert addon_contract.allows(module, name) is allowed

    def test_an_import_outside_the_contract_names_the_module_and_the_name(self):
        source = (
            "import fairdm.utils.text\n"
            "from fairdm.registry import register, FairDMRegistry\n"
            "from django.db import models\n"
            "from . import siblings\n"
        )

        found = addon_contract.breaches_in_source(source, Path("example.py"))

        assert [(b.module, b.name, b.line) for b in found] == [
            ("fairdm.utils.text", "", 1),
            ("fairdm.registry", "FairDMRegistry", 2),
        ]

    def test_a_file_that_does_not_parse_has_no_breaches(self):
        assert addon_contract.breaches_in_source("def (:", Path("broken.py")) == []

    def test_the_reference_package_stays_inside_the_contract(self):
        assert addon_contract.breaches_in_package(REFERENCE) == []

    def test_a_package_that_is_not_installed_has_no_breaches(self):
        assert addon_contract.breaches_in_package("no_such_package_installed") == []

    def test_a_file_with_its_own_encoding_is_read_by_that_encoding(self, tmp_path):
        path = tmp_path / "latin.py"
        path.write_bytes(
            b"# -*- coding: latin-1 -*-\nname = 'caf\xe9'\n"
            b"from fairdm.registry import FairDMRegistry\n"
        )

        found = addon_contract.breaches_in_source(path.read_bytes(), path)

        assert [(b.module, b.name) for b in found] == [
            ("fairdm.registry", "FairDMRegistry")
        ]

    def test_a_file_that_cannot_be_read_does_not_stop_the_scan(
        self, tmp_path, monkeypatch
    ):
        package = tmp_path / "unreadable_addon"
        package.mkdir()
        (package / "__init__.py").write_text("")
        (package / "broken.py").write_bytes(b"\xff\xfe\x00 not python")
        monkeypatch.syspath_prepend(str(tmp_path))

        assert addon_contract.breaches_in_package("unreadable_addon") == []

    def test_the_loans_addon_the_guides_build_stays_inside_the_contract(self):
        loans = Path(__file__).parents[2] / "docs" / "framework" / "example" / "loans"
        found = [
            breach
            for file in sorted(loans.rglob("*.py"))
            if "migrations" not in file.parts
            for breach in addon_contract.breaches_in_source(file.read_bytes(), file)
        ]

        assert found == []
