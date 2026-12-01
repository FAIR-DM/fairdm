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

- [ ] T001 [US1] Tests: `tests/test_contrib/test_onboarding/test_models.py` and `test_steps.py`,
  as plan.md "Tests" lists them. They fail because the app does not exist.
- [ ] T002 [US1] The app `fairdm.contrib.onboarding` (`apps.py`, `models.py` with `Onboarding`,
  its migration, `steps.py` with the registry, the three steps registered in `ready`), added to
  `INSTALLED_APPS`. The new tests go green and `makemigrations --check` is clean.
- [ ] T003 [US1] Documentation: `docs/developers/reference/onboarding-steps.md` and the
  `CHANGELOG.md` entry under Added.

### Group 2

- [ ] T004 [US1] Tests: `test_services.py` (`run_of_steps`, `is_held`), `test_forms.py` (name
  form, other names) and the name-step part of `test_views.py`, as plan.md lists them. They fail
  because the code does not exist.
- [ ] T005 [US1] `services.py` (`start`, `run_of_steps`, `is_held`), the name form and other
  names formset in `forms.py`.
- [ ] T006 [US1] `StepView`, `StepsIndexView`, `NameStepView`, `FinishLaterView` and `urls.py`,
  included in `fairdm/conf/urls.py`. The view tests go green.
- [ ] T007 [US1] The frame and the name step, ported: `static/onboarding/onboarding.css`,
  `welcome/base.html`, `welcome/name.html`, with the crispy form, the formset component and the
  live preview.
- [ ] T008 [US1] Documentation: `docs/users/set-up-your-profile.md`, the first steps.

### Group 3

- [ ] T009 [US1] Tests: the link and about parts of `test_forms.py` and `test_views.py`, as
  plan.md lists them. They fail because the code does not exist.
- [ ] T010 [US1] `AboutForm`, `LinkForm` and `link_formset_class` in `forms.py`.
- [ ] T011 [US1] `AboutStepView` with skip, and `welcome/about.html`, ported. The tests go green.
- [ ] T012 [US1] Documentation: the about you part of the user page.

### Group 4

- [ ] T013 [US1] Tests: the confirm and change-and-return parts of `test_views.py`. They fail
  because the view does not exist.
- [ ] T014 [US1] `ConfirmStepView`, the `?next=confirm` return on the two other steps, and
  `welcome/confirm.html`, ported with an em dash for each empty value. The tests go green.
- [ ] T015 [US1] Documentation: the confirm part of the user page.

### Group 5

- [ ] T016 [US1] Tests: `test_middleware.py`. They fail because the middleware does not exist.
- [ ] T017 [US1] `OnboardingMiddleware` and its entry in `MIDDLEWARE`. The tests go green.

## Phase 2: User Story 2 — A person picks up setting up from the home page (P2)

Starts after Phase 1 has converged: both phases write the dashboard template, `generic.py` and
`fairdm.css`.

### Group 6

- [ ] T018 [US2] Tests: `setup_status` in `test_services.py`, `TestDashboard.get_setting_up` in
  `tests/test_views/test_generic.py` and the panel tests in `tests/test_templates/test_dashboard.py`.
  They fail because the code does not exist.
- [ ] T019 [US2] `setup_status`, `FairDMHomeView.get_setting_up` and the `dash["setting_up"]`
  entry.
- [ ] T020 [US2] The component `c-dashboard.setting-up`, the block `dashboard.setting_up` in
  `fairdm/templates/fairdm/dashboard.html` and the grid rules in `fairdm.css`. The tests go
  green, and the existing places tests pass.
- [ ] T021 [US2] Documentation: `dashboard-page.md`, the dashboard how-to, the user page on the
  home screen, FS-043's FR-013 list and the `CHANGELOG.md` entry.

## Phase 3: User Story 3 — A portal developer replaces or removes the setting-up panel (P3)

### Group 7

- [ ] T022 [US3] Tests: the new place in `tests/test_templates/test_dashboard_places.py`, as plan.md
  lists them. They fail until the place is exercised from a portal template.
- [ ] T023 [US3] Any change the tests show is needed so a portal can replace, keep with
  `{{ block.super }}` or empty the place, at every width. The tests go green.
- [ ] T024 [US3] The end to end test `tests/test_browser/test_onboarding.py`: name step to the
  dashboard.
