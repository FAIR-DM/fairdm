# Contributing to FairDM

FairDM takes changes from anyone, through a pull request that a maintainer reviews and merges.
This file says which changes belong in FairDM and which belong somewhere else, which pull requests
are accepted, and what each one has to carry. It is the one place those rules are kept. How to set
up a checkout and make the change is in the
[contributor documentation](docs/contributing/index.md).

The rules apply in the same way to people and to the coding agents they work with. An agent
working in this repository reads [AGENTS.md](AGENTS.md) first, which is the short version of this
page.

## Read these first

1. The [Scope & philosophy](README.md#scope--philosophy) section of the README: what FairDM is, what
   it deliberately is not, and the principles that settle a close call.
2. [GOALS.md](GOALS.md): the directions a new feature has to serve.
3. This page.
4. [CONSTITUTION.md](CONSTITUTION.md) and the standards it makes binding, listed under
   [Standards](#standards) below.
5. [CONTEXT.md](CONTEXT.md): the glossary.

## What FairDM is

FairDM is a Django framework that research communities build their data portals on. It owns the
core model (projects, datasets, samples, measurements and contributors), the registry that turns
a registered model into pages, forms, tables, filters and an API, the portal's settings, and the
extension points that addons and plugins attach to. Most declined requests are declined for a
reason written in the README's Scope & philosophy section or in GOALS.md.

## Where a change belongs

Most of what a portal needs is written in the portal, or in a package of its own, with no change to
FairDM. A change belongs in FairDM only when every portal would want it, or when a portal or addon
cannot be built without it.

| You want to | Where it goes |
|---|---|
| Add a sample or measurement type, with its fields, forms, tables, filters and admin | Your portal. See the [portal developers' guides](docs/portal-developers/index.md). |
| Change a setting's value, the home page, or a template for one of your portal's own pages | Your portal. A portal [changes a FairDM setting](docs/portal-developers/guides/settings.md#changing-a-setting) in its own settings. |
| Add a tab to a project, dataset, sample or measurement page | A [plugin](docs/framework/guides/plugins.md), in your portal or in an addon. |
| Share one community's sample and measurement types between portals | A [schema package](docs/framework/guides/schema-packages.md), in its own repository. |
| Add a capability that some portals need and others don't | An [addon](docs/framework/guides/addons.md), in its own repository. |
| Register DOIs or send datasets to a data repository | A [publication addon](docs/portal-developers/guides/publication-addons.md). FairDM supplies the metadata and contacts no repository. |
| Build an addon or plugin that FairDM gives you no way to attach | An issue in FairDM asking for the missing extension point. Ask for the hook, not for the feature behind it. |
| Fix FairDM where it doesn't do what its documentation says | FairDM. |

An extension point earns its place when more than one addon or portal needs it. A hook asked for by
one portal is usually better met by subclassing or overriding in that portal.

## Which pull requests are accepted

**Open a pull request straight away for:**

- A fix for a bug, where FairDM doesn't do what its documentation or a specification in `specs/`
  says. The pull request links the issue that describes the failure, or describes it itself: the
  FairDM version, the steps and what happened. It includes a test that fails without the fix.
- A correction to the documentation.
- A fix to a clear UI bug, such as an overflow, a clipped or hidden element or broken alignment.

**Open an issue first, and wait for a maintainer to add the `ready` label before writing code,
for:**

- A new or changed setting, view attribute, Cotton component, component attribute, slot, template
  block or registration option.
- Any change to how something is meant to behave. A change counts as a change of behaviour if a
  portal built on FairDM would notice it.
- A new extension point for an addon or plugin.
- A problem you found by reading the code rather than by seeing it fail, such as an input that
  isn't validated.
- A new runtime dependency.
- A change to the look of a page: styling, layout, or a new visual pattern.

While it waits for that decision, the issue carries `needs-approval`. Most requests of this kind
are declined, to keep the core small. The issue says what a portal developer or a user is trying
to do, and why a portal, a plugin or an addon can't do it.

**Improvements** that leave the public surface and the output identical, and pass the existing
tests unedited, are welcome as part of a fix. On their own they need an issue first.

**Not accepted:**

- Refactors with no linked issue.
- Options that serve a single portal.
- Features that serve none of the goals in GOALS.md, or that the README lists as out of scope.
  These belong in a package of their own.
- Refactors, renames or reformatting done in passing inside another change.
- Hand edits to `fairdm/static/css/fairdm-tailwind.css`. It is rebuilt, as
  [Rebuilding the stylesheet](docs/contributing/rebuild-the-stylesheet.md) sets out.
- Dependency version bumps. Dependabot makes them. A pull request that needs a newer version of a
  dependency to fix a bug raises the lower bound and says why.
- Domain-specific models, fields or vocabularies. These belong in a portal or a schema package.
- Changes to `.github/`, the release workflows or the portal template's CI, unless a maintainer
  asked for them on an issue.
- Pull requests that only change tests or CI to make a failure already visible on `main` pass.
  Report a new failure as an issue.
- Changes to `CONSTITUTION.md`, `GOALS.md` or `docs/ROADMAP.md`. Propose them in an issue.
- Translation markup or translated text in `demo/`. The demo is never translated.

**Why an issue or pull request may be closed:**

- It is already fixed on `main`.
- It duplicates another.
- It can't be reproduced on `main`.
- A portal can handle it by overriding or subclassing.
- It belongs in an addon or a portal.
- It needed an approved issue and has none.
- A question went unanswered for 30 days.

Keep each pull request to one issue or one topic. Several small fixes to the same thing can share
one pull request. More than about 400 hand-written lines usually means it should be split. Keep
at most three pull requests open until the first has been reviewed: each one costs a review.

### Scope decisions

Cases a maintainer has ruled on. Each one refines the rules above. None have been recorded yet.

## What a pull request carries

- **The issue it closes**, as `Closes` and the issue's full address, or for a bug fix with no
  issue, the failure described in the pull request.
- **A test.** A bug fix adds a test that fails without it. New behaviour adds tests that describe
  it. Existing tests are never weakened, skipped or deleted to make a change pass. The
  [testing standard](docs/contributing/standards/testing.md) sets what gets a test and where.
- **The documentation it changes**, in the section of `docs/` written for the reader the change
  affects, as [Documenting features](docs/contributing/documentation/document-a-change.md) sets out.
- **A changelog entry** for anything a portal developer or a user would notice, as a file made
  with `uvx scriv create` in `changelog.d/`.
- **The specification it changes.** When a change alters behaviour that a `specs/NNN-slug/spec.md`
  describes, that file is edited in the same pull request so it reads as the new version.
- **As few migrations as possible**, where it changes a model: the migrations the branch adds are
  squashed before review, and every new field has a translated `verbose_name` and `help_text`.
- **Translatable text.** Every string a person reads in the package is marked for translation.
- **A description a reviewer can read without the diff**: what was wrong or missing, what changed,
  who it affects, how you checked it and what you didn't check, in your own words.

Pull requests are opened from a branch that maintainers can push to. On a fork, leave **Allow
edits by maintainers** switched on.

## Code written with AI tools

Pull requests written with a coding agent or another AI tool are welcome, need no label, and are
held to the same rules as any other. The person who opens the pull request answers for it:

- Read every line before opening it, and be able to answer questions about it in review yourself.
- Report only results you have seen. Never claim a test, a check or a manual trial that didn't take
  place.
- Everything the change names, whether a setting, a class, a function, a file or a page, exists on
  `main` or is added by the change. A pull request that names something that doesn't exist is
  closed.
- Don't ask for automated AI reviews on the pull request.

## Checks a pull request must pass

These are the checks continuous integration runs. The tests need PostGIS and Redis:
[Set up a development checkout](docs/contributing/set-up-a-development-checkout.md) runs everything
in Docker, and [Run FairDM outside Docker](docs/contributing/run-fairdm-outside-docker.md) runs it
with `uv sync --group docs` on your own machine. Before you push, these pass:

- `uv run pre-commit run --all-files`: Ruff's linter and formatter, mypy, deptry, import-linter
  and a few file hygiene hooks. A bare `uv run ruff check .` covers a wider set of files and is
  not the gate. `uv run invoke install-hooks` runs the hooks before every push, and
  `uv run invoke format` fixes what the formatter and linter can fix.
- `uv run pytest`. It runs in parallel by default. Add `-n0` to run one test in a single process,
  and name a file or directory to run part of the suite.
- `uv run sphinx-build -W --keep-going -b html docs docs/_build/html`, when the change touches
  `docs/` or a docstring.
- `uv build`, when the change touches packaging.

[Make a change and open a pull request](docs/contributing/make-a-change.md) walks through them, and
through the changelog entry, in order.

## Standards

- [CONSTITUTION.md](CONSTITUTION.md) is the project's binding set of principles. A change that
  departs from it says so in its description.
- [CONTEXT.md](CONTEXT.md) is the glossary. Issues, code, tests and documentation use its terms.
- Code is formatted by Ruff at its default line length of 88 characters, for Python 3.13.
- Tests follow the [testing standard](docs/contributing/standards/testing.md), with coverage floors
  of 90% for the project and 85% for the lines a pull request changes.
- Docstrings, Cotton component annotations and comments follow the
  [code documentation standard](docs/contributing/standards/code-documentation.md).
- Where code lives, and when a new abstraction is worth adding, follows the
  [Django standard](docs/contributing/standards/django.md).
- Pages under `docs/` follow the
  [documentation standard](docs/contributing/standards/documentation.md) and the
  [writing style](docs/contributing/standards/writing-style.md).
- The reasons behind the design are in the [decision records](docs/adr/). A change that
  contradicts one says which, and why it should be reopened.

## Questions

Open an issue with the **General question** form.

## Security

Don't describe a security vulnerability in a public issue or pull request. Open an issue that asks
a maintainer for a private contact, with no details of the vulnerability in it.
