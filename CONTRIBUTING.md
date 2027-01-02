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

## Setting up and making a change

The steps live in the contributor documentation, so there is one copy of them:

- [Set up a development checkout](docs/contributing/set-up-a-development-checkout.md) runs the portal and the tests in Docker.
- [Run FairDM outside Docker](docs/contributing/run-fairdm-outside-docker.md) does the same with `uv` on your own machine.
- [Make a change and open a pull request](docs/contributing/make-a-change.md) covers the checks a pull request must pass and the changelog entry it carries.

The checks continuous integration runs are the ones `.pre-commit-config.yaml` lists: Ruff's linter and formatter, mypy, deptry, import-linter and a few file hygiene hooks. `uv run pre-commit run --all-files` runs them all, and `uv run invoke install-hooks` runs them before each push.

## Code Quality Standards

- Code is formatted by Ruff at its default line length of 88 characters, for Python 3.13.
- Tests follow the [testing standard](docs/contributing/standards/testing.md): what gets a test,
  the test-first cycle, structure and fixtures, and the coverage floors (project 90%, patch 85%).
- Docstrings, Cotton component annotations and comments follow the
  [code documentation standard](docs/contributing/standards/code-documentation.md).
- Where code lives, and when a new abstraction is worth adding, follows the
  [Django standard](docs/contributing/standards/django.md).
- Pages under `docs/` follow the
  [documentation standard](docs/contributing/standards/documentation.md): each page is a
  tutorial, a how-to guide, reference or explanation, and sits in the section for its reader.
