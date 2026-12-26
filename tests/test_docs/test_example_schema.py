"""The reference schema package must keep working in a portal that installs it.

Its own tests run in a process of their own, under settings that discover installed schema
packages, because the suite's other tests expect the demo app's types alone.
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "examples" / "fairdm-example-schema"


@pytest.mark.slow
class TestExampleSchemaPackage:
    def test_its_own_tests_pass_in_a_portal_that_discovers_it(self):
        result = subprocess.run(  # noqa: S603 - runs pytest on the package's own tests
            [
                sys.executable,
                "-m",
                "pytest",
                str(PACKAGE / "tests"),
                "--ds=tests.test_docs.example_schema_settings",
                "--create-db",
                "-n",
                "0",
                "-p",
                "no:cacheprovider",
                "-q",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=600,
        )

        assert result.returncode == 0, result.stdout[-3000:]
