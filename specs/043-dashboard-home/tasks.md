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

- [x] T001 [US1] Tests: `tests/test_templates/test_overview_row.py`, as plan.md "Tests" lists
  them. They fail because the component does not exist.
- [x] T002 [US1] `fairdm/templates/cotton/overview/row.html`: `c-overview.row`, from the
  `ov-rows` markup in `project_detail.html`. The new tests go green.
- [x] T003 [US1] The project overview's datasets list and the sample overview's measurements and
  related samples lists draw each row with `c-overview.row`. The measurement overview has no
  `ov-rows` list and is left alone. Their output stays as it is: the existing tests for those
  pages pass unchanged, and the report carries a whitespace-normalised diff of the three lists'
  rendered HTML before and after.

### Group 2

- [x] T004 [US1] Tests: the `TestDashboard` class in `tests/test_views/test_generic.py` for the
  work, organizations, tools and welcome methods, the page's name, the visitor unchanged and the
  one page-level query-count test, as plan.md "Tests" lists them. They fail because the methods
  do not exist.
- [x] T005 [US1] `FairDMHomeView` gains `dashboard_work_limit`, `get_welcome`, `get_work`,
  `get_memberships`, `get_tools` and `get_dashboard_context`, the title "Dashboard" and no
  greeting lead. The panel tests go green. No new app and no new module.

### Group 3

- [x] T006 [US1] Tests: `tests/test_templates/test_dashboard.py`, for the work, organizations and
  tools panels, the welcome heading with its one profile link and the empty states. They fail
  because the page has no content.
- [x] T007 [US1] `fairdm/templates/fairdm/dashboard.html` with the welcome, the profile link, the
  columns and every place as a block, in the order plan.md gives. The CSS rules `.record-portal`,
  `.dash-work`, `.ov-state--public`, `.dash-tools` and `.dash-tool*` go to the end of
  `fairdm/static/css/fairdm.css`.
- [x] T008 [US1] The components `c-dashboard.work`, `c-dashboard.organizations` and
  `c-dashboard.tools`, in `fairdm/templates/cotton/dashboard/`, ported from the prototype, drawing rows with `c-overview.row`. The page tests
  go green.
- [x] T009 [US1] Documentation: the five user pages that name the old title or describe the
  signed-in home page, and the `CHANGELOG.md` entries under Added and Changed.

## Phase 2: User Story 2 — A signed-in person starts something new (P1)

Starts after Phase 1 has converged: both phases write `generic.py`, the dashboard template and
`fairdm.css`.

### Group 4

- [x] T010 [US2] Tests: the start method in `tests/test_views/test_generic.py`, the start cards
  and dialog in `tests/test_templates/test_dashboard.py` and the narrowing in
  `tests/test_browser/test_dashboard.py`, as plan.md "Tests" lists them. They fail because the
  panel does not exist.
- [x] T011 [US2] `get_start` on `FairDMHomeView` and into `get_dashboard_context`.
- [x] T012 [US2] The component `c-dashboard.start` (in `fairdm/templates/cotton/dashboard/`) with the three cards and the import dialog that
  narrows as the person types, the block `dashboard.start` drawing it, and the CSS rules
  `.dash-start*`, `.dash-stretch`, `.dash-modal__lead` and `.dash-pick*`. The tests go green.

## Phase 3: User Story 3 — A portal developer adds or replaces a panel on the dashboard (P2)

Starts after Phase 2 has converged.

### Group 5

- [x] T013 [US3] Tests: `tests/test_templates/test_dashboard_places.py` as plan.md "Tests" lists
  them, with test-only templates. They go green against the blocks T007 and T012 made, and pin that the direct children of the two columns are exactly the panels drawn.
- [x] T014 [US3] Documentation: `docs/developers/reference/dashboard-page.md` and
  `docs/developers/how-to/add-a-panel-to-the-dashboard.md`, both reachable from their indexes,
  and a line about the dashboard in the developer page that lists the home page's places.

### Review fixes

- [x] T015 [US1] A query-count test for the rendered page with organizations that carry images.
- [x] T016 [US1] The user page and the changelog say the lists show what changed most recently,
  whoever changed it.
- [x] T017 [US1] The mark-slot test, the access-label test and the organizations offer link no
  longer depend on markup position or on a route every portal has.
