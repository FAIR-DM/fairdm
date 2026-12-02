# Tasks: Add, end and remove the organisations you work at, with ROR

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**How tests run**: from the worktree's own virtual environment against the shared test PostGIS
(`. ../fairdm-045-env.sh; .venv/bin/python -m pytest tests/test_contrib/test_onboarding -n0`).

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new
public name, no test of text content or design preferences, translatable strings.

**Format**: `[ID] [Story] Description`.

## Phase 1: User Story 1 — A person adds an organization they work at (P1)

### Group 1

- [x] T001 [US1] Tests: the registries' new parts in
  `tests/test_contrib/test_contributors/test_services/test_registries.py` and the whole of
  `test_affiliating.py`, `test_managers.py` and `test_models.py`, as plan.md "Tests" lists them. They fail because the code does not exist.
- [x] T002 [US1] `Affiliation.department` and its migration, the control room's inline listing it,
  `Ror.data`, `domains` on a ROR record, `Ror.profile` making a new organization through
  `RORTransform().import_data`, `AffiliationQuerySet.managers()`, `Organization.domains()`, and the
  start, end and department of an ORCID employment.
- [x] T003 [US1] `fairdm/contrib/contributors/services/affiliating.py` with the `Affiliating` class
  (`has_confirmed_email_at`, `create_organization`, `affiliate`, `end`, `remove`, `make_primary`)
  and `AffiliationRefused`.
- [x] T018 [US1] Long lines wrapped and the developer reference page for the affiliating service.
  The new tests go green and `makemigrations --check` is clean.

### Group 2

- [x] T004 [US1] Tests: the Contributors tab's steps render as before, and the results component
  draws a ROR group, the heading inputs and the plus icon when they are given
  (`test_contributors/test_plugins/`); `test_onboarding/test_picker.py`, which includes the details of an ORCID pick keeping its dates and department. They fail because the
  inputs and `picker.py` do not exist.
- [x] T005 [US1] The optional `icon` on `pick.html` and the optional `orcid_label`,
  `pick_icon` and `ror` on `affiliation_results.html`.
- [x] T006 [US1] `fairdm/contrib/onboarding/picker.py`: the picker's results for a person and a
  query. The tests go green.
- [x] T019 [US1] The developer reference documents the organization picker.
- [x] T020 [US1] The picker's results component tests sit in the module of the tab they test and
  the picker's long lines are wrapped.

### Group 3

- [x] T007 [US1] Tests: `test_forms.py` for `AffiliationDetailsForm`, and the adding part of
  `test_views.py` (each source, the type of the affiliation, primary rules, the refused
  form shown in place, ROR unavailable on a pick). They fail because the code does not exist.
- [x] T008 [US1] `AffiliationDetailsForm`, `AffiliationsStepView` with the page, `stage=results`,
  `stage=search`, `stage=details` and the `add` action, the `affiliations` URL, and the step added
  to `STEPS` second. Step numbers in the existing tests are updated.
- [x] T009 [US1] The page and the two components ported: `welcome/affiliations.html`,
  `cotton/onboarding/affiliation_search.html`, `cotton/onboarding/affiliation_details.html`, and
  the rules `onboarding.css` still lacks. The tests go green.

### Group 4

- [x] T010 [US1] Tests: `independent` and continue in `test_views.py`, the model field
  in `test_models.py`. They fail because the code does not exist.
- [x] T011 [US1] `Onboarding.independent` and its migration, the `independent` and `continue`
  actions, and adding an organization clearing the answer. The tests go green.

## Phase 2: User Story 2 — A person keeps their organizations up to date (P2)

### Group 5

- [x] T012 [US2] Tests: the list (order, primary marked, the menu items for each state), the
  `primary`, `ended` and `remove` actions, the owner refusal, and another person's affiliation
  returning 404, in `test_views.py`. They fail because the actions do not exist.
- [x] T013 [US2] The person's organizations as contributor rows with the menu on the page, and the
  three actions on the view. The tests go green.

## Phase 3: Reaching the step again, the confirm page and the documentation (US1, US2)

### Group 6

- [x] T014 [US1] Tests: `?next=profile` returns to the editing page, a person who has finished
  setting up returns there, the editing page's notice links to the step, and the confirm page lists
  the organizations. They fail because none of it exists.
- [x] T015 [US1] The `profile` return in `StepView`, the notice and link in the editing page's
  template, and the "Where you work" line in `welcome/confirm.html`. The tests go green.
- [x] T016 [US1] Documentation: `docs/users/set-up-your-profile.md`,
  `docs/developers/reference/onboarding-steps.md`, a developer reference page for the affiliation
  service, the `CHANGELOG.md` entry, and the last sentence of specification 020's FR-010.
- [x] T017 [US1] The delivered screens match the prototype's look where a reader sees a difference.
- [x] T021 [US1] The dashboard tests count the where-you-work step.
- [x] T022 [US1] A long docstring is wrapped.
- [x] T023 [US1] The independent answer's migration follows the route migration on main.
- [x] T024 [US1] The page buttons are hidden while the details form is open, and labels and spelling match the prototype.
- [x] T025 [US1] The way back after adding an organization is kept, and an ORCID entry with no ROR ID offers the portal organization of that name.
- [x] T026 [US1] Ending an ended affiliation is refused, a too-long name is refused in place, the ROR lookups count against the search limit, and one initials rule serves the step.
- [x] T027 [US1] The step says when ROR cannot be searched, and the two reference pages are accurate.
- [x] T028 [US1] The browser test for setting up a profile goes through the where-you-work step.
- [x] T029 [US1] The confirm page's line for no organization reads "Not affiliated with an organization".
