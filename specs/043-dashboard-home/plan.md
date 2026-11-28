# Implementation Plan: A signed-in person's home page shows their own work

**Branch**: `043-dashboard-home` | **Spec**: [spec.md](spec.md) | **Research**: [research.md](research.md)

## Summary

The signed-in home page becomes the dashboard the prototype shows. Its data is gathered by one
`get_*` method on `FairDMHomeView` per panel, the shape the landing page already has, each reading
in a fixed number of queries. The page template gives every
panel, and every panel a later feature adds, a named block (a "place"), as the landing page does.
The panels the feature builds are four Cotton components ported from the prototype: start (with the
import dialog), work, organizations and tools. The record row they all draw becomes the component
`c-overview.row`, which the overview pages adopt.

## Technical Context

- **Language and framework**: Python 3.13, Django 6.0, django-cotton, django-mvp (the shell, cards,
  avatar, modal), Alpine (loaded by the shell).
- **New dependencies**: none.
- **Storage**: none. Nothing is stored, indexed or cached (D5).
- **Testing**: pytest with pytest-django against the shared PostGIS, from the worktree's own
  `.venv` (`. ../fairdm-043-env.sh; .venv/bin/python -m pytest <path> -n0`). Tests sit in
  `Test<Subject>` classes in the module that mirrors the source file. No test of wording or layout.
- **Standards that bind every task**: no leading-underscore names, line length 88, no
  compatibility aliases, no test of text or design preferences, Cotton components and never
  `{% include %}` partials, a Google-style docstring on every new public name, a
  `help_text` and `verbose_name` on any model field (there is none here).

## Constitution Check

- **Privacy first**: every list starts from `with_level`, which reads contributions only. A record
  the person holds no level on is neither listed nor counted. A superuser's rights do not widen it.
- **Simplicity**: no model, no setting, no cache. One module of small functions, four components,
  one row component.
- **Established packages over custom code**: `with_level`, `c-overview.panel`, `c-mvp.avatar`,
  `c-mvp.card`, `c-mvp.modal` and Alpine are reused. The only new component is the row, extracted
  from markup already repeated four times.
- **Works without custom JavaScript**: the import dialog lists every dataset with scripts off.
  Narrowing is Alpine's enhancement.

## Modules

### `fairdm/views/generic.py`

The home view already publishes one `get_*` method per landing section that a portal overrides
(`get_hero`, `get_counts`, `get_latest_datasets`). The dashboard follows it, with no new app, no
new module and no new class (Article X, and D10).

- `FairDMHomeView.dashboard_work_limit = 5` (a class attribute, documented as `latest_limit` is):
  how many datasets and how many projects the work panels list.
- `get_dashboard_context(self, context)`: `context.update(dash={...})` from the methods below, in
  page order. `get_dashboard_context` reads the work panel first and hands its two counts to
  `get_welcome`, so the welcome costs no query of its own.
- `get_welcome(holds_records)`: `{"title", "profile_url"}`. The name is the first name, else the
  full name, else the email address. Two greetings: "Welcome, <name>" and "Welcome back, <name>"
  for a person who holds any dataset or project (D7).
- `get_work()`: `{"datasets", "dataset_count", "projects", "project_count"}`. Datasets are
  `Dataset.all_objects.with_level(person, VIEW)`, projects `Project.objects.with_level(person,
  VIEW)`, each ordered `-modified` and sliced to `dashboard_work_limit`. Each dataset row is
  annotated `n_samples` and `n_measurements` (distinct counts), each project row `n_datasets`.
  Each row carries `access` (the highest of manage, edit, view the person holds, from one id query
  per level per list over the rows shown) and, for a dataset, `state`: published when
  `data_is_public`, else public or private from `visibility` (D2). A project's `state` is public or
  private. Counts are `count()` over the same querysets.
- `get_start()`: `{"create_project", "create_dataset", "importable"}`. `importable` is the datasets
  the person holds the edit level on, `with_level(person, EDIT)`, with their project selected, most
  recently changed first, no cap (D4), each as `{"name", "project", "url"}`, the url from
  `safe_reverse("dataset:imports", uuid=...)`.
- `get_organizations()`: `person.current_affiliations().order_by("-is_primary", "-type")`. Each
  row: `organization`, `type` (display), `primary` (D6: no pending count, no Manage link). The
  avatar reads the organization's image, so the queryset selects what the avatar needs and the
  query count stays fixed.
- `get_tools()`: `{"tokens_url", "docs_url", "account_url", "control_room_url"}`, each from
  `fairdm.core.overview.safe_reverse` (`None` when the portal does not route it), the control room
  only for a superuser.
- `get_page_title`: "Dashboard" for a signed-in person. `get_page_lead`: no longer greets a
  signed-in person (return the class `page_lead` only for a visitor, as today; check what
  `MVPHomeView` does with an empty lead and what the visitor's landing page reads).
- `landing_template_name`, the visitor's page and its context stay untouched (FR-018).

### Templates

- `fairdm/templates/cotton/overview/row.html` (new): `c-overview.row`, the markup of one `ov-rows`
  item: `<li class="record-<kind>">` holding the mark (`ov-mark`), `ov-row__main` with the title
  link (`ov-row__title`) and a meta line, and `ov-row__end`. Props: `kind` (the record class),
  `icon`, `href`, `title`, and slots `mark` (replaces the icon, for an avatar), `meta` and `end`
  (which may be absent). The `<li>` passes the caller's attributes through (`data-type`,
  `data-search`). The three real `ov-rows` lists adopt it: the project overview's datasets list and
  the sample overview's measurements and related samples. The measurement overview draws no
  `ov-rows` list (its `ov-row__main` is the "Measured on" specimen block) and is left alone.
- `fairdm/templates/fairdm/dashboard.html` (ported): extends `page_view.html`. The heading block is
  the welcome, the actions block holds the single public-profile link. The content is
  `<div class="ov record-portal dash">` with `.ov-body`, `.ov-main` and `.ov-side` as the prototype
  draws them, and one block per place, in this order.
  - Wide column: `dashboard.getting_started`, `dashboard.start`, `dashboard.pick_up`,
    `dashboard.attention`, `dashboard.roles`, `dashboard.work`, `dashboard.in_use`,
    `dashboard.main_end`.
  - Side column: `dashboard.news`, `dashboard.this_month`, `dashboard.organizations`,
    `dashboard.people`, `dashboard.tools`, `dashboard.side_end`.
  - Blocks for `start`, `work`, `organizations` and `tools` hold their component. Every other
    block is empty and has no wrapper, so it renders nothing (FR-014).
  - The header comment documents the places the way `landing.html`'s does.
- `fairdm/templates/cotton/dashboard/start.html`, `work.html`, `organizations.html`, `tools.html`
  (ported from the prototype's `dashboard/panels/*.html`): components that take their data as
  attributes (`:start="dash.start"` and the like). Each panel's `c-overview.panel` carries a
  `data-card` naming it, as the overview pages' panels do. Rows are `c-overview.row`. The record
  classes, state marks and labels are the prototype's. The prototype's request count, Manage link,
  "see all" links and "Show the getting-started list" row are left out (D3, D6, 769). The import
  dialog is `c-mvp.modal` with `x-data` holding the typed text and an input. Each row carries a
  `data-search` attribute with the lower-cased dataset and project names, and its `x-show`
  expression reads `$el.dataset.search`, as `person_form.html` does with `data-name`: a name never
  appears inside an `x-*` expression, because an editor of a record sets it. A no-match line shows
  when no row is left.

### Styles

`fairdm/static/css/fairdm.css`: the prototype's block "The signed-in dashboard", cut to the rules
this feature needs and nothing more: `.record-portal`, `.dash-start*`, `.dash-stretch`,
`.dash-modal__lead`, `.dash-pick*`, `.dash-work`, `.ov-state--public`, `.dash-tools`, `.dash-tool*`.
The search box added to the dialog uses the framework's own field classes and adds no rule unless
the compare against the prototype's screen needs one.

### Documentation

- `docs/developers/reference/dashboard-page.md` (new): every place in page order with its column
  and default content, `dashboard_work_limit`, `get_dashboard_context`. Linked from the reference
  index and the sibling of `home-page.md`.
- `docs/developers/how-to/add-a-panel-to-the-dashboard.md` (new): fill a place, add beside a
  FairDM panel with `{{ block.super }}`, replace one, empty one. Linked from the how-to index.
- User pages that name the old title or describe the signed-in home page: `docs/users/home.md`,
  `docs/users/tutorial.md`, `docs/users/account/sign-in.md`, `docs/users/account/sign-up.md`,
  `docs/users/account/create-an-account.md`.
- `CHANGELOG.md` entries under Added and Changed.

## Tests

All in classes named for the subject, in the module mirroring the source. Wording, layout and the
order of sections get no test (testing standard, "Not tested").

- `tests/test_templates/test_overview_row.py`: `c-overview.row` draws its mark, a link on the title
  with the href, the meta and end slots (and no end when none is given), the record class, and
  passes the caller's attributes to the `<li>`. The three adopting pages' existing tests stay green
  unchanged, and the Implementer's report carries a whitespace-normalised diff of the three
  lists' rendered HTML before and after as the evidence that their output did not change.
- `tests/test_views/test_generic.py`, a `TestDashboard` class beside the existing home view tests:
  - work: levels view, edit and manage on a dataset directly and through its project; a dataset
    holding no level not listed (public and private); a private dataset the person holds is
    listed; a superuser holding nothing lists nothing; most recently changed first; the limit and
    the full count; `access` is the highest level; the dataset state (published only when published
    and public, a published private dataset is private) and the project state (public or private);
    the sample, measurement and dataset counts.
  - organizations: current member, administrator and owner listed, pending and ended not, primary
    first.
  - tools: the four addresses, the control room for a superuser only, one case where a route is
    missing and the tool is left out while the page still renders.
  - welcome: the three name fallbacks and the two greetings.
  - start: only edit-level datasets (through the project too), none for a viewer, ordered, uncapped.
  - the page is named "Dashboard"; the visitor still gets the landing page and no `dash`.
  - one query-count test for the whole page (FR-017, SC-004): warm the page once, then compare a
    person holding one of each against one holding several of each: datasets (some editable, so the
    dialog grows), projects and current affiliations. The counts are equal.
- `tests/test_templates/test_dashboard.py`: rendered through the test client: the work panels list
  the right rows with their links and states, show the full count when more are held than listed,
  and offer no link to a full list; the empty states offer the create links; the organizations
  list and its empty offer; Tools with and without the control room; the import card opens a dialog
  (an element with `aria-haspopup="dialog"` and a `<dialog>` with an accessible name holding one
  link per importable dataset, each with its `data-search`) for an editor and is a link to the
  dataset creation page for someone who can import into none; the welcome heading carries one link
  to the public profile.
- `tests/test_templates/test_dashboard_places.py`: a test-only template extending
  `fairdm/dashboard.html` fills one place in each column, keeps a FairDM panel and adds before and
  after it with `{{ block.super }}`, replaces another and empties a third. In the stock page and in
  that page, the direct children of `.ov-main` and `.ov-side` are exactly the panels drawn, each
  identified by its `data-card` (so a wrapper round an empty place fails). The pattern is
  `test_a_portal_template_adds_a_section_through_a_block`.
- `tests/test_browser/test_dashboard.py`, marked `e2e`: an editor of two datasets opens the
  dialog, types part of one project's name and sees only that dataset's link, then types a text
  that matches none and sees the no-match line (FR-011, US2.4). One test, one code path.

## Order of work

1. Record row and its adoption (group 1), so the overview pages stay green first.
2. The view's panel methods (group 2), tested through the view and its context.
3. The page: the template, the three components, the styles, the user documentation (group 3).
4. The start cards and the import dialog (group 4).
5. The places proven from a portal template, and the developer documentation (group 5).

## Look check before the report

Ported markup and CSS are compared with the prototype's at 390 and 1280 wide, on a copy of the
same seeded data, as the orchestrator's brief states. This is a build step before S7 and is not a
task in the ledger.
