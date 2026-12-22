"""The example app the portal developer guides include must keep working.

The guides show the code of ``docs/portal-developers/example/sediments`` instead of copies of it,
so a change to FairDM that breaks the example fails here, not on a reader's machine.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

CHECKS = """
import django
django.setup()

from decimal import Decimal

from django.core.management import call_command
from django.template.loader import get_template

from fairdm.registry import registry
from fairdm.templatetags.fairdm import ureg
from sediments.models import GrainSizeMeasurement

assert registry.is_registered("sediments.sedimentsample")
assert registry.is_registered("sediments.grainsizemeasurement")
call_command("check", "sediments")
get_template("sediments/sedimentsample_overview.html")

measurement = GrainSizeMeasurement(
    name="Run 1",
    value=ureg.Quantity(Decimal("48.25"), "micrometer"),
    uncertainty=ureg.Quantity(Decimal("0.5"), "micrometer"),
)
print(str(measurement))
print(str(GrainSizeMeasurement(name="Run 2")))
"""


@pytest.mark.slow
def test_the_example_app_loads_registers_and_reports_its_value():
    result = subprocess.run(  # noqa: S603 - runs this module's own constant script
        [sys.executable, "-c", CHECKS],
        cwd=REPO_ROOT,
        env={
            **os.environ,
            "DJANGO_SETTINGS_MODULE": "tests.test_docs.example_settings",
        },
        capture_output=True,
        text=True,
        timeout=180,
    )

    assert result.returncode == 0, result.stderr
    # The value the guide quotes, and the name standing in for an empty value.
    assert result.stdout.splitlines()[-2:] == ["48.25 ± 0.50 μm", "Run 2"]
