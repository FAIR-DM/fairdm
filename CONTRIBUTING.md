# Contributing to FairDM

Thank you for contributing to FairDM! This guide will help you set up your development environment and ensure your contributions pass CI checks.

## What we accept

**Welcome straight away:**

- A fix for a bug, where FairDM doesn't do what its documentation or a specification says. Include a test that fails without the fix.
- A correction to the documentation.
- A fix to a clear UI bug, such as an overflow, a clipped or hidden element or broken alignment.

**Needs an approved issue first.** A new or changed setting, view attribute, component attribute, slot, template block or registration option, or any change to how something is meant to behave. Open an issue, then wait for a maintainer to add the `ready` label before you write code. Most requests like this are declined, to keep the core small.

FairDM configures declarative model registration and its options, the portal's settings, and the core model (projects, datasets, samples, measurements and contributors), which changes slowly and deliberately. A capability that only some portals need is an addon, and domain schemas belong in a portal built on FairDM. See "What FairDM is deliberately not" in the [README](README.md#scope--philosophy). A portal can [override a FairDM setting](docs/portal-developers/how-to/settings-and-deployment/override-a-fairdm-setting.md) without a change here.

**Improvements.** A change that leaves the public surface and the output identical, and passes the existing tests unedited, is welcome as part of a fix. On its own it needs an issue first. If a project using the package would notice the change, it counts as a behaviour change.

**Not accepted:**

- Refactors with no linked issue.
- Options that serve a single project.

**Why an issue or pull request may be closed:**

- It is already fixed on `main`.
- It duplicates another.
- It can't be reproduced on `main`.
- A portal can handle it by overriding or subclassing.
- It belongs in an addon or a portal.
- A question went unanswered for 30 days.

### Scope decisions

Cases a maintainer has ruled on. Each one refines the boundary above.

## Development Setup

### 1. Install Dependencies

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync --group docs
```

### 2. Install Git Hooks (IMPORTANT!)

**This prevents CI failures by running the same checks locally before you push:**

```bash
uv run invoke install-hooks
```

This configures git to run pre-push validation automatically. It will:
- Run Ruff linting and formatting checks
- Show you exactly what needs to be fixed
- Prevent pushing code that will fail CI

## Development Workflow

### Before You Commit

Git will automatically run basic checks on commit (trailing whitespace, etc.). If you want to run all checks manually:

```bash
# Auto-fix all formatting issues
uv run invoke format

# Or manually run pre-commit
uv run pre-commit run --all-files
```

### Before You Push (CRITICAL!)

**Option 1: Automatic (RECOMMENDED)**
If you installed git hooks, checks run automatically when you push.

**Option 2: Manual**
Run checks manually before pushing:

```bash
uv run invoke pre-push
```

This runs **exactly the same checks as CI**, preventing failures.

### Common Tasks

| Task | Command | Description |
|------|---------|-------------|
| **Format code** | `uv run invoke format` | Auto-fix formatting and linting issues |
| **Run tests** | `uv run invoke test` | Run test suite with coverage |
| **Pre-push checks** | `uv run invoke pre-push` | Run all CI checks locally |
| **Install hooks** | `uv run invoke install-hooks` | Set up automatic pre-push validation |
| **Django checks** | `DJANGO_ENV=development uv run python manage.py check` | Run Django system checks. `manage.py` does not choose an environment, so name it |

## Understanding CI Failures

If CI fails with **Lint & Format** errors:

1. **Pull latest changes** (in case files were reformatted):
   ```bash
   git pull origin your-branch
   ```

2. **Run format to auto-fix**:
   ```bash
   uv run invoke format
   ```

3. **Check for remaining issues**:
   ```bash
   uv run invoke pre-push
   ```

4. **Commit and push fixes**:
   ```bash
   git add .
   git commit -m "style: fix linting issues"
   git push
   ```

## Code Quality Standards

### Linting & Formatting

We use **Ruff** for both linting and formatting:
- Max line length: **120 characters**
- Python version: **3.13+**
- Style guide: Based on Black with custom rules

### Type Checking

MyPy is configured but currently disabled in CI. When enabled:
- Use type hints for function signatures
- Follow `django-stubs` patterns for Django code
- Check `pyproject.toml` for mypy configuration

### Testing and code documentation

- Tests follow the [testing standard](docs/contributing/standards/testing.md): what gets a test,
  the test-first cycle, structure and fixtures, and the coverage floors (project 90%, patch 85%).
- Docstrings, Cotton component annotations and comments follow the
  [code documentation standard](docs/contributing/standards/code-documentation.md).
- Where code lives, and when a new abstraction is worth adding, follows the
  [Django standard](docs/contributing/standards/django.md).
- Pages under `docs/` follow the
  [documentation standard](docs/contributing/standards/documentation.md): each page is a
  tutorial, a how-to guide, reference or explanation, and sits in the section for its reader.

## Pre-commit Hooks

The project uses `.pre-commit-config.yaml` for code quality:

| Hook | Purpose |
|------|---------|
| `trailing-whitespace` | Remove trailing whitespace |
| `end-of-file-fixer` | Ensure files end with newline |
| `pyupgrade` | Upgrade Python syntax to 3.13+ |
| `ruff` | Fast Python linter (replaces flake8, isort, etc.) |
| `ruff-format` | Fast Python formatter (replaces black) |

## Troubleshooting

### "Pre-commit checks failed"

Run to see all issues:
```bash
uv run pre-commit run --all-files
```

Auto-fix most issues:
```bash
uv run invoke format
```

### "Line too long" errors

Ruff enforces 120-character lines. Break long lines:
```python
# Bad (>120 chars)
result = some_very_long_function_name(argument1, argument2, argument3, argument4, argument5, argument6)

# Good
result = some_very_long_function_name(
    argument1, argument2, argument3,
    argument4, argument5, argument6
)
```

### "Import not sorted correctly"

Ruff handles import sorting automatically:
```bash
uv run invoke format
```

### Git hooks not working

Reinstall hooks:
```bash
uv run invoke install-hooks
```

## Questions?

- Check existing issues: https://github.com/FAIR-DM/fairdm/issues
- Read the docs: https://docs.fairdm.org/latest/
- Ask in discussions: https://github.com/FAIR-DM/fairdm/discussions
