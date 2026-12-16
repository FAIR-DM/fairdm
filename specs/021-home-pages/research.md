# FS-021 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/043-dashboard-home/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/research.md (the opening, and the rows and bullets about the home page's setting-up panel: two rows of Assumptions checked, two rows of Planning notes, answered, "The dashboard's panel" under What already exists and "How the home page learns what is left" under Unknowns settled; all of it is also FS-006's, which holds the steps)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 043 (the signed-in dashboard, all of which is in this file) and 044 (setting up a profile in steps, whose steps are FS-006's; only what it says about the home page's setting-up panel is here). The visitor's landing page had no specification of its own.

## The dashboard

From 043. The first part was written at specification time. The second part is the build's.

### Assumptions checked

Each item is something the specification takes as already working. Checked 2026-11-28 against
`main` at `7f5768d1f`, and against the prototype branch served on the project's development server, whose `uv.lock` and
`pyproject.toml` are the same as `main`'s, so it renders with the same component packages.

| Assumption | How it was checked | Result |
|---|---|---|
| `/` routes a signed-in person to `fairdm/dashboard.html` through `get_dashboard_context` | Read `MVPHomeView` in the installed django-mvp (`mvp/views/extra.py`) and `FairDMHomeView` in `fairdm/views/generic.py`; `tests/test_views/test_generic.py::test_a_signed_in_user_gets_the_dashboard` | As stated. `FairDMHomeView` does not override `get_dashboard_context` today |
| The signed-in page on `main` is titled "My Dashboard" with a greeting and nothing else | Read `fairdm/templates/fairdm/dashboard.html` (one `extends` line) and `get_page_title`, `get_page_lead` | As stated |
| `main`'s greeting falls back to the username | Read `get_page_lead`, and `Person` (`USERNAME_FIELD = "email"`, `username = None`) | Greets a person with no first name as "Welcome, None!". Hence D7 |
| A portal extends the landing page through named blocks | Read `fairdm/templates/fairdm/landing.html` (`landing.*` blocks), `docs/developers/reference/home-page.md`, the how-to, and `test_a_portal_template_adds_a_section_through_a_block` | Present. The dashboard's places follow the pattern |
| The records a person holds a level on can be listed, from the record or the project above | Read `with_level` in `fairdm/core/managers.py` | Present. It reads contributions only, so a superuser gets their own records. Inactive or anonymous users get none |
| `Dataset.all_objects` reaches private datasets | Read `fairdm/core/dataset/models.py` | As stated: the default manager excludes private ones |
| Importing needs the edit level | Read `can_import` in `fairdm/contrib/import_export/plugins.py` and `fairdm/contrib/contributors/access.py` (`"import_data": ContributionLevel.EDIT`) | As stated |
| The published state needs both flags | Read `Dataset.data_is_public` and the project overview's dataset rows | As stated. Hence D2 |
| No page lists a person's private datasets or projects | Read `ContributorDatasets` (`get_public_datasets`, which is `get_visible()`), `DatasetListView` (`outside_private_projects()` on the default manager) and `ProjectListView` (`get_visible()`); CONTEXT.md, "Visibility" | As stated. Hence D3 |
| The Members tab lists no pending requests, and joining is not yet possible | Read `OrganizationMembers.get_queryset` (type of member or above, current) and `docs/users/account/organization.md` (Request to join is disabled) | As stated. Hence D6 |
| The profile edit page holds no affiliations | Requested `/contributor/<uuid>/update/` as `regular.user@example.com` on the prototype server | 200, no affiliation on the page. Hence D6 |
| Every page the panels link to is routed | Reversed on the prototype server: `project-create`, `dataset-create`, `dataset:imports`, `organization-list`, `account_api_tokens`, `api:api-docs`, `account-center`, `admin:dj_control_room_djcontrolroomdashboard_changelist`; read `fairdm/core/*/urls.py` and `fairdm/conf/urls.py` on `main` | All routed. None was added by the prototype |
| The creation pages need a signed-in person | Read `ProjectCreateView` and `DatasetCreateView` (`LoginRequiredMixin`) | As stated |
| The prototype's dashboard renders for both accounts | Requested `/` signed in as `regular.user@example.com` and `regular.user2@example.com` on the prototype server | 200 for both, with the import dialog, the public profile link, the organizations panel and Tools |
| The seeded accounts still show what `PROTOTYPE.md` says | Counted on the prototype server's database | They have drifted: `regular.user2` holds three datasets, and `regular.user` runs no organization. The seed is run again before the screens are compared |
| The overview pages draw their record lists with `ov-rows` | `grep -rn ov-rows fairdm` and `ov-row__main` | The `ov-rows` lists are the project overview's datasets, and the sample overview's measurements and related samples. The measurement overview's `ov-row__main` is its "Measured on" specimen block, not a list, and is not adopted |

The host has no GDAL, so `manage.py` was run inside the prototype's container, not against `main`
directly. Everything about `main` above was read from its code.

### Planning notes answered

| Note | Answer |
|---|---|
| The prototype and its panel functions | **Adopted.** Each panel's function becomes a `get_*` method on `FairDMHomeView`, cut to the panels this feature builds and reduced to the queries the specification asks for |
| The look this feature ports | **Adopted.** Markup and the CSS rules are copied across and cleaned. The four panel templates become Cotton components (see "What already exists"), with the same markup |
| Each later panel becomes an empty named place | **Adopted.** One empty block per panel in the dashboard template |
| The Tools panel's "Show the getting-started list" row | **Not adopted.** It belongs to issue 769 |
| Shared piece: the record row | **Adopted.** `c-overview.row`, adopted by the project, sample and measurement overview lists |
| The page's name | **Adopted.** "Dashboard" in `get_page_title`, the greeting removed, five user pages updated |
| The places follow the landing page's blocks | **Adopted.** Blocks named `dashboard.<panel>`, documented beside the landing page's |
| "No caching" | **Adopted** (D5) |
| The import dialog's plain list | **Not adopted.** The dialog narrows as the person types (D4) |
| The organizations panel's request count and Manage link | **Not adopted** (D6) |
| "See all" links to the profile's tabs | **Not adopted** (D3) |

### Build research (2026-11-28, against `main` at `7f5768d1f`)

- **The host has no GDAL.** The branch's tests, mypy and the full check run with a shared
  GDAL environment and a shared test PostGIS database.
- **The prototype's panel code** is `fairdm/contrib/dashboard/panels.py` on its branch: `Scope`,
  `header`, `start_new`, `your_work`, `organizations`, `tools`, `dashboard_context`. Its
  `your_work` already answers the levels with `with_level` and two extra id queries for the
  access label per list, a fixed number whatever the records held.
- **No new app is needed.** The package's own components live in `fairdm/templates/cotton/`
  (`cotton/overview/panel.html`), so the four panels go in `cotton/dashboard/` there, and the
  panel data are `get_*` methods on `FairDMHomeView`, as the landing page's are (D10).
- **Alpine is loaded by the shell** (`mvp/base.html`), and `c-mvp.modal` names its `<dialog>`
  through `aria-label`. The dialog narrows with Alpine's `x-data` and `x-show`, and lists
  everything when scripts do not run.

### What already exists

| Piece the plan would write | Where the search stopped |
|---|---|
| The records a person holds a level on | This repo: `with_level` in `fairdm/core/managers.py` |
| Whether a dataset is published | This repo: `Dataset.data_is_public` |
| The panel frame: heading, count, action | This repo: `c-overview.panel` |
| Reversing a page's address, `None` when the portal does not route it | This repo: `safe_reverse` in `fairdm/core/overview.py` |
| The person's current memberships | This repo: `Person.current_affiliations()` in `fairdm/contrib/contributors/models.py` |
| Narrowing a list as the person types, with a name that cannot reach an expression | This repo: `data-name` with `x-show="!q \|\| $el.dataset.name.includes(q.toLowerCase())"` in `contributor/tab/person_form.html` |
| Where a panel's data is gathered | This repo: `get_*` methods on `FairDMHomeView`, as the landing page's sections |
| The record row (mark, title, facts, end) | New code, `c-overview.row`, extracted from `ov-rows` markup the overview pages repeat |
| Avatar or initial for an organization | An installed package: `c-mvp.avatar` |
| The import dialog's box | An installed package: `c-mvp.modal` |
| Narrowing the dialog's list | The browser and an installed package: Alpine, loaded by the shell |
| The start cards | An installed package: `c-mvp.card` |
| A place a portal fills | Django: template blocks, as the landing page does |
| The four panels as templates | New code: Cotton components `c-dashboard.work`, `c-dashboard.organizations`, `c-dashboard.tools`, `c-dashboard.start` in `fairdm/templates/cotton/dashboard/`, ported from the prototype's includes (the standard is Cotton components, never `{% include %}`) |

## The setting-up panel

From 044. Read against `main` on 2026-12-01, with the prototype on `prototype-onboarding` as the agreed
design (`PROTOTYPE.md`, "2. Onboarding in six steps", "The shared pieces", "The look").

Only the rows and bullets about the home page's setting-up panel are here. 044's other rows and bullets are in FS-006's research, which holds the steps.

### Assumptions checked

Each one is something the specification takes as already working on `main`, checked against the
code at the commit the branch starts from.

| Assumption | How it was checked | Result |
|---|---|---|
| The dashboard has a named `dashboard.getting_started` place, empty, at the top of the wide column, and a portal can replace any place | Read `fairdm/templates/fairdm/dashboard.html` and 043's FR-013 to FR-015; `tests/test_templates/test_dashboard_places.py` fills `dashboard.getting_started` | Holds. The place belongs to issue 769, so setting up takes a new one |
| The shared test database and the project's environment run the dashboard tests | `tests/test_templates/test_dashboard_places.py` run from a checkout of the branch against a shared PostGIS database | Holds. Six tests pass |

### Planning notes, answered

Each of the maintainer's notes (`planning-notes.md`) answered under its own words.

| Note | Adopted? | Reason |
|---|---|---|
| A row: mark or avatar, name, meta line, actions at the end becomes `c-list` with `c-contributor.row` | Adopted for the pieces, **not used by this feature** | Nothing in the three steps or the panel is a contributor row: the confirm step is a labelled summary and the panel is a list of parts left. The first sibling that lists people or organisations (the organisations step, FS-006) adopts the two components, which are on `main` already. Nothing is built here |
| The home page draws the onboarding panels twice. One copy once the dashboard can order its sidebar above the main column on a phone | Adopted | The panel's place is one block, drawn once. The page's grid puts it first on a narrow screen and at the top of the side column from `lg` up (decision D13) |

### What already exists

One line per piece the plan would write, with the first place on the checklist where the search
stopped.

- **The dashboard's panel**: a new component in `fairdm/templates/cotton/dashboard/`, beside the
  existing ones, drawn with `c-overview.panel`, which exists on `main`.

### Unknowns settled

- **How the home page learns what is left**: the view's `get_dashboard_context` gains one entry,
  `dash["setting_up"]`, as 043 built every other panel's data. The prototype's `onboarding_tasks`
  template tag is not ported.
