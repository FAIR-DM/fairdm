# Tasks: Set up a profile in six steps after joining

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**How tests run**: from the worktree's own virtual environment against the shared test PostGIS
(`. ../fairdm-044-env.sh; .venv/bin/python -m pytest tests/test_contrib/test_onboarding -n0`).

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new
public name, no test of text content or design preferences, translatable strings.

**Format**: `[ID] [Story] Description`.

## Phase 1: User Story 1 — A person who has just joined sets up their profile (P1)

### Group 1

- [x] T001 [US1] Tests: `tests/test_contrib/test_onboarding/test_models.py` (the record,
  `run_of_steps`, `is_held`, `status_for`), with `OnboardingFactory` in `fairdm/factories/` and the
  `onboarding` fixture in the package's `conftest.py`, as plan.md "Tests" lists them. They fail
  because the app does not exist.
- [x] T002 [US1] The app `fairdm.contrib.onboarding` (`apps.py`, `models.py` with `Onboarding` and its
  manager, its migration, `steps.py` with `Step` and `STEPS` holding the name step, to which later groups add theirs), added to
  `INSTALLED_APPS`. The record's `has_name`, `mark` and `run_of_steps`, and the manager's `start`,
  `is_held` and `status_for`, return step addresses as URL names for the templates to reverse.
  The new tests go green and `makemigrations --check` is clean.
- [x] T003 [US1] Documentation: `docs/developers/reference/onboarding-steps.md` and the
  `CHANGELOG.md` entry under Added.

### Group 2

- [x] T004 [US1] Tests: `test_forms.py` (name form, other names) and the name-step part of `test_views.py`, as plan.md lists them. They fail
  because the code does not exist.
- [x] T005 [US1] The name form and the other names formset in `forms.py`.
- [x] T006 [US1] `StepView`, `StepsIndexView`, `NameStepView`, `FinishLaterView` and `urls.py`,
  included in `fairdm/conf/urls.py`. The view tests go green.
- [x] T007 [US1] The frame and the name step, ported: `static/onboarding/onboarding.css`,
  `welcome/base.html`, `welcome/name.html`, with the crispy form, the formset component and the
  live preview.
- [x] T008 [US1] Documentation: `docs/users/set-up-your-profile.md`, the first steps.

### Group 3

- [x] T009 [US1] Tests: the link and about parts of `test_forms.py` and `test_views.py`, as
  plan.md lists them. They fail because the code does not exist.
- [x] T010 [US1] `AboutForm`, `LinkForm` and `link_formset_class` in `forms.py`.
- [x] T011 [US1] `AboutStepView` with skip, and `welcome/about.html`, ported. The tests go green.
- [x] T012 [US1] Documentation: the about you part of the user page.

### Group 4

- [x] T013 [US1] Tests: the confirm and change-and-return parts of `test_views.py`. They fail
  because the view does not exist.
- [x] T014 [US1] `ConfirmStepView`, the `?next=confirm` return on the two other steps, and
  `welcome/confirm.html`, ported with an em dash for each empty value. The tests go green.
- [x] T015 [US1] Documentation: the confirm part of the user page.

### Group 5

- [x] T016 [US1] Tests: `test_middleware.py`. They fail because the middleware does not exist.
- [x] T017 [US1] `OnboardingMiddleware` and its entry in `MIDDLEWARE`. The tests go green.
- [x] T025 [US1] The delivered screens match the prototype's look where a reader sees a difference.

### Group 9

- [x] T026 [US1] Tests for the review fixes: the skip and fourth-link tests read the stored
  record, one rendered-page test of the required marker on the name step, and the tests for T028
  and T029 and the skipped citable step of T027. Each fails before its fix.
- [x] T027 [US1] The setting-up panel line no longer says the profile goes live, the dashboard
  reference tables, the user guide's language switch claim, and `status_for` keeps a skipped
  citable step listed.
- [x] T028 [US1] The hold treats a route whose view comes from allauth as open.
- [x] T029 [US1] `validate_max` on the other names, and the preview's year from the current year.

## Phase 2: User Story 2 — A person picks up setting up from the home page (P2)

Starts after Phase 1 has converged: both phases write the dashboard template, `generic.py` and
`fairdm.css`.

### Group 6

- [x] T018 [US2] Tests, with the new place's cases in `test_dashboard_places.py` (a portal that
  fills it, empties it, keeps the panel with `{{ block.super }}` inside one element, and the page
  that already fills `getting_started`): `status_for` in `test_models.py`, `TestDashboard.get_setting_up` in
  `tests/test_views/test_generic.py` and the panel tests in `tests/test_templates/test_dashboard.py`.
  They fail because the code does not exist.
- [x] T019 [US2] `FairDMHomeView.get_setting_up` and the `dash["setting_up"]`
  entry.
- [x] T020 [US2] The component `c-dashboard.setting-up`, the block `dashboard.setting_up` in
  `fairdm/templates/fairdm/dashboard.html` and the grid rules in `fairdm.css`. The tests go
  green, and the existing places tests pass.
- [x] T021 [US2] Documentation: `dashboard-page.md`, the dashboard how-to, the user page on the
  home screen, FS-043's FR-013 list and the `CHANGELOG.md` entry.

## Phase 3: User Story 3 — A portal developer replaces or removes the setting-up panel (P3)

The places tests for the new place are written in group 6 (T018), red before the block is added
(T020). Story 3 has no code of its own: it holds the end to end test and the check that the place
behaves as a place.

### Group 7

- [x] T022 [US3] The end to end test `tests/test_browser/test_onboarding.py`: name step to the
  dashboard, the live preview, the add and remove of rows.
