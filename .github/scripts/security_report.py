"""Turn the Security Scan job's reports into a Markdown job summary.

    python3 security_report.py pip-audit pip-audit-report.json
    python3 security_report.py bandit bandit-report.json

The Markdown goes to standard output, to be appended to ``$GITHUB_STEP_SUMMARY``, and
the reason for a failure to standard error.

``pip-audit`` exits 1 when a locked dependency has a known vulnerability with a
published fixed version: there is an upgrade to make, so the check fails until it is
made. A vulnerability with no fixed version yet is listed in the summary and does not
fail the check, because there is nothing to upgrade to. ``bandit`` lists the findings
and always exits 0.

Standard library only, so the runner's own Python runs it outside the project
environment.
"""

import json
import sys
from pathlib import Path


def cell(text):
    """Text that fits in one Markdown table cell."""
    return " ".join(str(text).split()).replace("|", "\\|")


def row(*cells):
    return "| " + " | ".join(cell(text) for text in cells) + " |"


def advisory_table(advisories):
    lines = [
        row("Package", "Installed", "Advisory", "Fixed in"),
        "| --- | --- | --- | --- |",
    ]
    for name, version, advisory, fixes in advisories:
        lines.append(row(name, version, advisory, ", ".join(fixes) or "no fix yet"))
    return [*lines, ""]


def pip_audit(report):
    dependencies = report.get("dependencies", [])
    advisories = [
        (dependency["name"], dependency["version"], vuln["id"], vuln["fix_versions"])
        for dependency in dependencies
        for vuln in dependency.get("vulns", [])
    ]
    fixable = [advisory for advisory in advisories if advisory[3]]
    unfixed = [advisory for advisory in advisories if not advisory[3]]

    lines = ["## Known vulnerabilities in the locked dependencies", ""]
    if not advisories:
        lines.append(f"None found in {len(dependencies)} packages.")
    if fixable:
        lines += [
            f"**{len(fixable)} with a published fix. "
            "Upgrade these packages to pass this check.**",
            "",
            *advisory_table(fixable),
        ]
    if unfixed:
        lines += [
            f"{len(unfixed)} with no fix published yet. These do not fail the check.",
            "",
            *advisory_table(unfixed),
        ]
    print("\n".join(lines))

    if fixable:
        packages = ", ".join(sorted({name for name, *_ in fixable}))
        count = len(fixable)
        print(
            f"{count} known vulnerabilities have a published fix, in: {packages}.",
            file=sys.stderr,
        )
        return 1
    return 0


def bandit(report):
    findings = report.get("results", [])
    lines = ["## bandit findings", ""]
    if not findings:
        lines.append("None.")
    else:
        lines += [
            f"{len(findings)} findings, listed for review. They do not fail the check.",
            "",
            row("Severity", "Confidence", "Test", "Location", "Issue"),
            "| --- | --- | --- | --- | --- |",
        ]
        lines += [
            row(
                finding["issue_severity"],
                finding["issue_confidence"],
                finding["test_id"],
                f"{finding['filename']}:{finding['line_number']}",
                finding["issue_text"],
            )
            for finding in findings
        ]
    print("\n".join(lines))
    return 0


SCANNERS = {"pip-audit": pip_audit, "bandit": bandit}


def main(argv):
    if len(argv) != 2 or argv[0] not in SCANNERS:
        names = ",".join(SCANNERS)
        print(f"usage: security_report.py {{{names}}} REPORT", file=sys.stderr)
        return 2
    scanner, path = argv
    return SCANNERS[scanner](json.loads(Path(path).read_text()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
