# AGENTS.md — Agent Configuration for FairDM

<!-- Thin index only. Details live in the pointed-to files. -->

FairDM is a Django framework for building FAIR research data portals. Research teams declare
domain-specific sample and measurement models, register them, and get a working portal without
writing views, URL routing, or frontend code. The package ships the core backbone (projects,
datasets, samples, measurements, contributors) plus a demo application in `demo`.

## Stack & commands

- **Stack:** Python 3.13, Django 6.0+, uv-managed, PostgreSQL in production
- **Install:** `uv sync --group docs`
- **Test:** `uv run pytest` (or `uv run invoke test` for coverage)
- **Lint:** `uv run pre-commit run --all-files` — this is the gate CI enforces.
  Raw `uv run ruff check .` covers a wider file set and is not the gate.
- **Format:** `uv run invoke format`
- **Type-check:** `uv run pre-commit run --hook-stage manual mypy`. Staged manually
  rather than on every commit: the package currently reports 214 errors across 44 files,
  so making it blocking would hold every pull request red until a dedicated typing pass.
- **Build:** `uv build`

Development tooling comes from the `mvp-shared[dev,test]` bundle pinned in `pyproject.toml`,
so `uv run <tool>` and the pre-commit hooks always agree on versions.

`docker compose up` runs the development stack: PostGIS, Redis, the development server on
<http://localhost:8000> and a Celery worker, built on the development image (`docker/Dockerfile`,
target `development`) with the checkout mounted at `/app`. It is not part of any verification path.
`docker/smoke-test.sh` checks the images themselves.

## Agent skills

### Issue tracker

GitHub Issues via the `gh` CLI. External PRs are not a triage surface. See `docs/agents/issue-tracker.md`.

### Triage labels

Six canonical triage labels plus the feature-lifecycle set. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout — `CONTEXT.md` at the root, `docs/adr/` for architectural decisions. See `docs/agents/domain.md`.

### CI checks

Required status checks (exact names, as they report on a pull request):

- `call-build / Code Quality`
- `call-build / Security Scan`
- `call-build / Build Package`
- `call-tests / Test Python 3.13, Django 6.0`

The build and test checks are this repository's own workflows: `.github/workflows/build.yml`
runs `build-checks.yml` and `.github/workflows/tests.yml` runs `test-suite.yml`. The Security Scan
fails on a dependency with a known vulnerability that has a published fix. The release workflows
call the shared workflows in `django-mvp/shared`, pinned to `v0.6.0`. Releases run through
`prepare-release.yml` → `tag-release.yml` → `publish.yml`: a merged release pull request creates
the `v*` tag and the GitHub release, and the published release uploads the package to PyPI.

## Development workflow

Feature work follows a spec-driven process: spec → plan → tasks → implement → review → PR, with a
`specs/NNN-slug/` directory per feature. Each folder keeps `spec.md`, `research.md`,
`decisions.md` and, where there is one, `planning-notes.md`. Plans, task lists and the other working
files are removed when the feature merges; git history keeps them. Specs are kept current: when how
a feature is meant to work changes, its `spec.md` is edited in the same pull request so it reads as
the new version.

Project standards and the quality bar live in `CONSTITUTION.md`.
