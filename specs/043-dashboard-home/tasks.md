# Tasks: A signed-in person's home page shows their own work

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**How tests run**: from the worktree's own virtual environment against the shared test PostGIS
(`. ../fairdm-043-env.sh; .venv/bin/python -m pytest tests/test_contrib/test_dashboard -n0`).

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new
public name, no test of text content or design preferences.

**Format**: `[ID] [Story] Description`.

## Phase 1: User Story 1 — A signed-in person returns to their own work (P1)

### Group 1

- [ ] T001 [US1] Tests: `tests/test_templates/test_overview_row.py`, as plan.md "Tests" lists
  them. They fail because the component does not exist.
- [ ] T002 [US1] `fairdm/templates/cotton/overview/row.html`: `c-overview.row`, from the
  `ov-rows` markup in `project_detail.html`. The new tests go green.
- [ ] T003 [US1] The project overview's datasets list, the sample overview's measurements and
  related samples lists, and the measurement overview's list (`grep -rn ov-row__main fairdm`)
  draw each row with `c-overview.row`. Their output stays as it is: the existing tests for those
  pages pass unchanged.

### Group 2

- [ ] T004 [US1] Tests: `tests/test_contrib/test_dashboard/test_panels.py` for `welcome`,
  `your_work`, `organizations` and `tools`, as plan.md "Tests" lists them, with the query-count
  tests. They fail because the app does not exist.
- [ ] T005 [US1] `fairdm/contrib/dashboard/` (`__init__.py`, `apps.py`, `panels.py` for the four
  functions above and `reverse_or_empty`), registered in `fairdm/conf/settings/apps.py`. The
  panel tests go green.
- [ ] T006 [US1] Tests in `tests/test_views/test_generic.py` for the page's name, the `dash`
  context, the visitor unchanged and the signed-in query count. `FairDMHomeView` gains
  `dashboard_work_limit`, `get_dashboard_context`, the title "Dashboard" and no greeting lead.
  `dashboard_context` is added to `panels.py` with `start_new`'s place held for group 4.

### Group 3

- [ ] T007 [US1] Tests: `tests/test_templates/test_dashboard.py`, for the work, organizations and
  tools panels, the welcome heading with its one profile link, the empty states, the wide column
  before the side column, and the unfilled places leaving no element. They fail because the page
  has no content.
- [ ] T008 [US1] `fairdm/templates/fairdm/dashboard.html` with the welcome, the profile link, the
  columns and every place as a block, in the order plan.md gives. The CSS rules `.record-portal`,
  `.dash-work`, `.ov-state--public`, `.dash-tools` and `.dash-tool*` go to the end of
  `fairdm/static/css/fairdm.css`.
- [ ] T009 [US1] The components `c-dashboard.work`, `c-dashboard.organizations` and
  `c-dashboard.tools` ported from the prototype, drawing rows with `c-overview.row`. The page tests
  go green.
- [ ] T010 [US1] Documentation: the five user pages that name the old title or describe the
  signed-in home page, and the `CHANGELOG.md` entries under Added and Changed.

## Phase 2: User Story 2 — A signed-in person starts something new (P1)

### Group 4

- [ ] T011 [US2] Tests: `start_new` in `tests/test_contrib/test_dashboard/test_panels.py` and the
  start cards and dialog in `tests/test_templates/test_dashboard.py`, as plan.md "Tests" lists
  them. They fail because the panel does not exist.
- [ ] T012 [US2] `start_new` in `panels.py` and into `dashboard_context`.
- [ ] T013 [US2] The component `c-dashboard.start` with the three cards and the import dialog that
  narrows as the person types, the block `dashboard.start` drawing it, and the CSS rules
  `.dash-start*`, `.dash-stretch`, `.dash-modal__lead` and `.dash-pick*`. The tests go green.

## Phase 3: User Story 3 — A portal developer adds or replaces a panel on the dashboard (P2)

### Group 5

- [ ] T014 [US3] Tests: `tests/test_templates/test_dashboard_places.py` as plan.md "Tests" lists
  them, with test-only templates. They go green against the blocks T008 and T013 made.
- [ ] T015 [US3] Documentation: `docs/developers/reference/dashboard-page.md` and
  `docs/developers/how-to/add-a-panel-to-the-dashboard.md`, both reachable from their indexes,
  and a line about the dashboard in the developer page that lists the home page's places.
