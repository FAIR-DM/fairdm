# Planning notes: FS-043 A signed-in person's home page shows their own work

Notes for the build. Each one must be answered by name.

## The prototype

This feature comes from the prototype on the `prototype-dashboard` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "feature 1, A signed-in person's home page
is a dashboard of their own work", cut down on 2026-11-28 to the layout, the welcome, Start something
new with the import dialog, the person's datasets and projects, their organizations and Tools. Its
record of decisions, with the design rules for the page, is
https://github.com/FAIR-DM/fairdm/issues/735. Its panels are gathered in
`fairdm/contrib/dashboard/panels.py` (`header`, `start_new`, `your_work`, `organizations`, `tools`,
`dashboard_context`) and wired in by `FairDMHomeView.get_dashboard_context` in
`fairdm/views/generic.py`. Seed it with `python manage.py seed_dashboard_prototype`.

## The look this feature ports

Ported, never redrawn. Each lands at the same path in `main`, and the plan names each file:

- `fairdm/templates/fairdm/dashboard.html`
- `fairdm/contrib/dashboard/templates/dashboard/panels/start.html`
- `fairdm/contrib/dashboard/templates/dashboard/panels/work.html`
- `fairdm/contrib/dashboard/templates/dashboard/panels/organizations.html`
- `fairdm/contrib/dashboard/templates/dashboard/panels/tools.html`
- From the end of `fairdm/static/css/fairdm.css`, the block headed "The signed-in dashboard": the
  rules `.record-portal`, `.dash-start*`, `.dash-stretch`, `.dash-work`, `.dash-tool*`, and the ones
  the import dialog and the state marks need, `.dash-modal__lead`, `.dash-pick*` and
  `.ov-state--public`.

Screens to compare, at 390 and 1280 wide: `/` as `regular.user@example.com`, `/` as
`regular.user2@example.com` (with the later panels absent), and the Import dialog. The dev database
has drifted since the prototype was built, so run the seed command again before comparing.

The prototype's `dashboard.html` includes panels this feature does not build (getting started, pick
up, attention, role panels, in use, news, community, people). Each becomes an empty named place, not
an include of a template that does not exist yet. The Tools panel's "Show the getting-started list"
row belongs to https://github.com/FAIR-DM/fairdm/issues/769 and is not ported.

## Shared piece: the record row

A record row (mark, title, quiet facts line, figure at the end) — every `dashboard/panels/*.html`
row, the overview pages' `ov-rows` — Already the overview's `ov-rows` markup. Make it
`c-overview.row`. Built by Feature 1.

The overview pages adopt it too: the project overview's datasets list
(`fairdm/core/project/templates/project/project_detail.html`) and the sample overview's measurements
and related samples (`fairdm/core/sample/templates/sample/sample_overview.html`), and every other
overview list drawn with `ov-row__main` (`grep -rn ov-row__main fairdm`, which on 2026-11-28 also
finds `measurement_overview.html`). Their output stays
as it is, so the existing tests are the proof.

## The page's name

The page is named "Dashboard" in place of "My Dashboard" (`FairDMHomeView.get_page_title`), and the
greeting under the title (`get_page_lead`) goes: the welcome is the page's heading. The user
documentation that names the old title is updated: `docs/users/home.md`, `docs/users/tutorial.md`,
`docs/users/account/sign-in.md`, `docs/users/account/sign-up.md` and
`docs/users/account/create-an-account.md`.

## The places

The landing page already gives portals named blocks (`landing.*`), documented in
`docs/developers/reference/home-page.md` and `docs/developers/how-to/add-a-section-to-the-home-page.md`,
with the demo portal filling one. The dashboard's places follow the same pattern, so a portal
developer learns one way for both pages. The demo portal filling a dashboard place is a good test.

## Prototype rows decided by the specification

- "No caching" (feature 1): no cache. Each panel reads a fixed number of queries (FR-017, D5).
- "The import dialog is a plain list with no search": the dialog lists every dataset the person may
  import into and narrows as they type (FR-011, D4).
- The prototype's organizations panel counts requests to join and links them to the Members tab,
  which on `main` lists no pending requests. Not ported (D6).
- The prototype's organizations "Manage" link opens the profile edit page, which on `main` holds no
  affiliations. Not ported (D6).
- The prototype's "see all" links for datasets and projects open the profile's tabs, which list
  public records only. Not ported: the panels count every record and link nowhere until
  https://github.com/FAIR-DM/fairdm/issues/775 delivers the full list (D3).
