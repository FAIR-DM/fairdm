# AGENTS.md

FairDM is a Django framework for building FAIR research data portals. Research teams declare
domain-specific sample and measurement models, register them, and get a working portal without
writing views, URL routing, or frontend code. The package ships the core backbone (projects,
datasets, samples, measurements, contributors) plus a reference portal in `demo`.

This file is for a coding agent working in this repository. It holds the order to read things in,
the rules a change keeps and the checks to run. Each rule it points to lives in one other file, and
that file wins if the two ever disagree.

## Read first

1. [CONTRIBUTING.md](CONTRIBUTING.md): which changes belong in FairDM and which belong in a portal,
   a plugin or an addon, which pull requests are accepted, and what a pull request carries.
2. The [Scope & philosophy](README.md#scope--philosophy) section of the README: what FairDM is and
   deliberately is not.
3. [CONTEXT.md](CONTEXT.md): the glossary. Use its terms in code, tests, issues and documentation.
4. The [decision records](docs/adr/) for the area you are changing.
5. The `specs/NNN-slug/spec.md` that describes the behaviour you are changing, if there is one.
6. [CONSTITUTION.md](CONSTITUTION.md) and the standards it points to in
   `docs/contributing/standards/`.

## Rules

- **Check the change is accepted before writing code.** CONTRIBUTING.md lists what may go straight
  to a pull request and what needs an issue labelled `ready` first. If the change needs that label
  and the issue doesn't have it, stop and say so. Write up the issue instead of the code.
- **Put the change where it belongs.** Domain-specific models, fields and vocabularies never go in
  `fairdm/`. A capability that only some portals need is an addon. If the task is really about a
  portal built on FairDM, the change goes in that portal's repository.
- **Stay inside the task.** No refactors, renames or reformatting of code the change doesn't need.
- **Never weaken a check to pass it.** Tests are not skipped, deleted or loosened. A finding is
  fixed at its cause, never silenced with `# noqa`, `# type: ignore`, a new import-linter
  exception or a changed threshold.
- **Leave these alone:** `.github/`, `CONSTITUTION.md`, `GOALS.md`, `docs/ROADMAP.md` and the
  release configuration. A change to any of them is proposed in an issue.
- **Add no runtime dependency** without an approved issue. `uv.lock` changes only through `uv`.
- **`fairdm.core` never imports `fairdm.contrib`** ([ADR 0059](docs/adr/0059-the-core-never-imports-a-contrib-app.md)).
  import-linter enforces it.
- **Text a person reads is translatable** in the package, and never marked for translation in
  `demo/`. Every model field has a `verbose_name` and a `help_text`. The migrations a branch adds
  are squashed into as few as possible.
- **Document the code as it is.** A page or docstring never describes something the code doesn't
  do. A change to behaviour updates the documentation, the changelog and any spec that describes
  it, in the same pull request.
- **Surface a conflict with a decision record** rather than working round it: name the record and
  say why it should be reopened.
- **Don't triage.** Don't label, close or comment on issues and pull requests you didn't open.
  `docs/agents/` describes the maintainers' own tooling and grants nothing to anyone else.
- **Report only what happened.** The pull request description lists the checks that were run and
  what they showed. Never claim a test, a check or a manual trial that didn't take place.
- **Commit nothing private:** no secrets, `.env` files, local databases, media or coverage output.

## Local checks

Run these before opening a pull request. They are the same checks continuous integration runs.

- **Install:** `uv sync --group docs`. The tests need PostGIS and Redis:
  `docker compose up -d postgres redis` starts both.
  [Run FairDM outside Docker](docs/contributing/run-fairdm-outside-docker.md) has the details, and
  [Set up a development checkout](docs/contributing/set-up-a-development-checkout.md) runs
  everything in Docker instead.
- **Lint and type-check:** `uv run pre-commit run --all-files`. This runs Ruff, mypy, deptry,
  import-linter and the file hygiene hooks, and is the gate CI enforces. A bare
  `uv run ruff check .` covers a wider set of files and is not the gate.
- **Test:** `uv run pytest`. It runs in parallel by default. Add `-n0` to run one test in a single
  process, and name a file or directory to run part of the suite.
- **Documentation:** `uv run sphinx-build -W --keep-going -b html docs docs/_build/html`, when the
  change touches `docs/` or a docstring.
- **Format:** `uv run invoke format`.
- **Changelog:** `uvx scriv create` makes the entry in `changelog.d/`.
- **Build:** `uv build`.

Development tooling comes from the `mvp-shared[dev,test]` bundle pinned in `pyproject.toml`,
so `uv run <tool>` and the pre-commit hooks always agree on versions.

`docker compose up` runs the development stack: PostGIS, Redis, the development server on
<http://localhost:8000> and a Celery worker, built on the development image (`docker/Dockerfile`,
target `development`) with the checkout mounted at `/app`. `docker/smoke-test.sh` checks the images
themselves.

## Stack

Python 3.13, Django 6.0+, uv-managed, PostgreSQL with PostGIS.

## CI checks

Required status checks (exact names, as they report on a pull request):

- `call-build / Code Quality`
- `call-build / Security Scan`
- `call-build / Build Package`
- `call-tests / Test Python 3.13, Django 6.0`

The build and test checks are this repository's own workflows: `.github/workflows/build.yml`
runs `build-checks.yml` and `.github/workflows/tests.yml` runs `test-suite.yml`. The Security Scan
fails on a dependency with a known vulnerability that has a published fix. The release workflows
call the shared workflows in `django-mvp/shared`, pinned to the tag the workflow files name.
Releases run through `prepare-release.yml` → `tag-release.yml` → `publish.yml`: a merged release
pull request creates the `v*` tag and the GitHub release, and the published release uploads the
package to PyPI.

## How features are specified

Maintainers specify features before they are built, with a `specs/NNN-slug/` directory per
feature. Each folder keeps `spec.md`, `research.md`, `decisions.md` and, where there is one,
`planning-notes.md`. Plans, task lists and the other working files are removed when the feature
merges, and git history keeps them. Specs are kept current: when how a feature is meant to work
changes, its `spec.md` is edited in the same pull request so it reads as the new version.

## Maintainers' tooling

- Issue tracker: GitHub Issues through the `gh` CLI. See `docs/agents/issue-tracker.md`.
- Triage labels: see `docs/agents/triage-labels.md`.
- Domain docs: `CONTEXT.md` at the root and `docs/adr/`. See `docs/agents/domain.md`.
