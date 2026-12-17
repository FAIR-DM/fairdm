"""Behaviour of ``.github/scripts/security_report.py``.

The script judges the reports of the Security Scan job.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

SECURITY_REPORT = (
    Path(__file__).resolve().parents[2] / ".github" / "scripts" / "security_report.py"
)


def dependency(name, version, *vulns):
    return {"name": name, "version": version, "vulns": list(vulns)}


def vuln(advisory, *fixes):
    return {"id": advisory, "fix_versions": list(fixes), "aliases": []}


FIXED_IN_3_18_2 = vuln("CVE-2026-114138", "3.18.2")
UNFIXED = vuln("PYSEC-2026-4403")


@pytest.fixture
def run(tmp_path):
    """Run the script on a report; return its exit code, summary and errors."""

    def run(scanner, report):
        path = tmp_path / "report.json"
        path.write_text(json.dumps(report))
        result = subprocess.run(  # noqa: S603
            [sys.executable, "-I", str(SECURITY_REPORT), scanner, str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.returncode, result.stdout, result.stderr

    return run


class TestPipAudit:
    def test_a_vulnerability_with_a_published_fix_fails_the_check(self, run):
        code, summary, errors = run(
            "pip-audit",
            {
                "dependencies": [
                    dependency("djangorestframework", "3.18.1", FIXED_IN_3_18_2),
                    dependency("django", "6.0.11"),
                ]
            },
        )

        assert code == 1
        assert "| djangorestframework | 3.18.1 | CVE-2026-114138 | 3.18.2 |" in summary
        assert "| django |" not in summary
        assert "djangorestframework" in errors

    def test_a_vulnerability_with_no_fix_yet_is_listed_and_passes(self, run):
        code, summary, errors = run(
            "pip-audit",
            {"dependencies": [dependency("orjson", "3.12.0", UNFIXED)]},
        )

        assert code == 0
        assert "| orjson | 3.12.0 | PYSEC-2026-4403 | no fix yet |" in summary
        assert "published fix" not in summary
        assert errors == ""

    def test_a_fixable_vulnerability_fails_beside_unfixed_ones(self, run):
        code, summary, _ = run(
            "pip-audit",
            {
                "dependencies": [
                    dependency("orjson", "3.12.0", UNFIXED),
                    dependency("djangorestframework", "3.18.1", FIXED_IN_3_18_2),
                ]
            },
        )

        assert code == 1
        assert "1 with a published fix" in summary
        assert "1 with no fix published yet" in summary

    def test_a_clean_audit_passes(self, run):
        clean = {"dependencies": [dependency("django", "6.0.11")]}
        code, summary, _ = run("pip-audit", clean)

        assert code == 0
        assert "None found in 1 packages." in summary


class TestBandit:
    def test_findings_are_listed_and_never_fail_the_check(self, run):
        code, summary, _ = run(
            "bandit",
            {
                "results": [
                    {
                        "issue_severity": "HIGH",
                        "issue_confidence": "MEDIUM",
                        "test_id": "B602",
                        "filename": "fairdm/utils/shell.py",
                        "line_number": 12,
                        "issue_text": "subprocess call with shell=True | identified",
                    }
                ]
            },
        )

        assert code == 0
        assert (
            "| HIGH | MEDIUM | B602 | fairdm/utils/shell.py:12"
            " | subprocess call with shell=True \\| identified |"
        ) in summary

    def test_no_findings_says_so(self, run):
        code, summary, _ = run("bandit", {"results": []})

        assert code == 0
        assert "None." in summary


class TestUsage:
    def test_an_unknown_scanner_is_refused(self, run):
        code, _, errors = run("safety", {})

        assert code == 2
        assert "usage" in errors
