"""The loans addon the framework guides include must keep working.

The guides show the code of ``docs/framework/example/loans`` instead of copies of it, so a change
to FairDM that breaks the addon, or makes a guide's claim about it untrue, fails here.
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = REPO_ROOT / "docs" / "framework" / "example"


@pytest.mark.slow
def test_the_framework_examples_own_tests_pass():
    result = subprocess.run(  # noqa: S603 - runs pytest on the example's own tests
        [
            sys.executable,
            "-m",
            "pytest",
            str(EXAMPLE / "tests"),
            "--ds=tests.test_docs.framework_example_settings",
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
        timeout=1800,
    )

    assert result.returncode == 0, result.stdout[-3000:]


@pytest.mark.slow
class TestExampleSchemaPackage:
    """The reference schema package keeps working in a portal that installs it.

    Its own tests run in a process of their own, under settings that discover installed
    schema packages, because the suite's other tests expect the demo app's types alone.
    """

    def test_its_own_tests_pass_in_a_portal_that_discovers_it(self):
        result = subprocess.run(  # noqa: S603 - runs pytest on the package's own tests
            [
                sys.executable,
                "-m",
                "pytest",
                str(REPO_ROOT / "examples" / "fairdm-example-schema" / "tests"),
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
            timeout=1800,
        )

        assert result.returncode == 0, result.stdout[-3000:]
