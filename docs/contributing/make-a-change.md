# Make a change and open a pull request

A change to FairDM reaches the main branch through a pull request whose checks pass. Every change starts from an issue, carries its tests and documentation, and records itself in the changelog.

## Before you start

You have a [development checkout](set-up-a-development-checkout.md), and the change has an issue on [GitHub](https://github.com/FAIR-DM/fairdm/issues). Open one first if it does not, so the change can be discussed before it is built.

## Steps

1. Start a branch from the latest main branch.

   ```bash
   git fetch upstream
   git switch -c fix-measurement-filter upstream/main
   ```

2. Write the test first. A defect gets a test that fails before the fix, and a new behaviour gets a test that describes it. The [testing standard](standards/testing.md) sets what gets a test and where it goes, and [Running the tests](testing/index.md) shows how to run part of the suite.

3. Make the change until the test passes.

4. Update the documentation the change affects, as [Documenting features](documentation/document-a-change.md) sets out.

5. Add a line to the `Unreleased` section of `CHANGELOG.md`, under `Added`, `Changed`, `Fixed` or `Removed`.

6. Run the checks the pull request is held to:

   ```bash
   docker compose run --rm --no-deps django sh -c "uv sync --locked && pre-commit run --all-files && pytest"
   ```

   `pre-commit` runs the linters and formatters as continuous integration does, and `pytest` runs the suite. Type checking is a separate, manual stage, run the same way with `pre-commit run --hook-stage manual mypy`.

7. Commit with a message that says what changed and why, and push the branch to your fork.

   ```bash
   git push origin fix-measurement-filter
   ```

8. Open a pull request against `main` on [FAIR-DM/fairdm](https://github.com/FAIR-DM/fairdm). Its description names the issue it closes, such as `Closes #123`.

## Record a change in the changelog

Record every change that a user or a developer would notice as a file in `changelog.d/`, not as a line in `CHANGELOG.md`. Run `uvx scriv create` to make the file, then write one entry under the category it asks for (Added, Changed, Deprecated, Removed, Fixed or Security). The release collects the files into `CHANGELOG.md`.

## The result

The pull request runs four required checks: `call-build / Code Quality`, `call-build / Security Scan`, `call-build / Build Package` and `call-tests / Test Python 3.13, Django 6.0`. `call-build / Security Scan` fails when a locked dependency has a known vulnerability with a published fix; upgrade the dependency in `pyproject.toml` and `uv.lock` to pass it. The job summary lists every known vulnerability, those with no fix yet included, and every bandit finding, neither of which fails the check. A maintainer reviews the pull request once the checks pass, and merges it.
