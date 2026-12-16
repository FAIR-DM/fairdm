# FS-021 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/043-dashboard-home/planning-notes.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/planning-notes.md (The prototype, the home page's row of The look with its parity screens, and the first item of Duplication to remove; all of it is also FS-006's, which holds the steps)

The maintainer's notes for research and planning, in his words, grouped by the page they were written for. The old specifications are named by their numbers: 043 (the signed-in dashboard) and 044 (setting up a profile in steps, whose steps are FS-006's).

## The dashboard

From 043. Notes for the build. Each one must be answered by name.

### The prototype

This feature comes from the prototype on the `prototype-dashboard` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "feature 1, A signed-in person's home page
is a dashboard of their own work", cut down on 2026-11-28 to the layout, the welcome, Start something
new with the import dialog, the person's datasets and projects, their organizations and Tools. Its
record of decisions, with the design rules for the page, is
https://github.com/FAIR-DM/fairdm/issues/735. Its panels are gathered in
`fairdm/contrib/dashboard/panels.py` (`header`, `start_new`, `your_work`, `organizations`, `tools`,
`dashboard_context`) and wired in by `FairDMHomeView.get_dashboard_context` in
`fairdm/views/generic.py`. Seed it with `python manage.py seed_dashboard_prototype`.

### The look this feature ports

Ported, never redrawn. Each lands at the path below in `main`, and the plan names each file:

- `fairdm/templates/fairdm/dashboard.html`
- `fairdm/templates/cotton/dashboard/start.html`, `work.html`, `organizations.html` and `tools.html`, the prototype's four panel templates as Cotton components (decision D9)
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

### Shared piece: the record row

A record row (mark, title, quiet facts line, figure at the end) — every `dashboard/panels/*.html`
row, the overview pages' `ov-rows` — Already the overview's `ov-rows` markup. Make it
`c-overview.row`. Built by Feature 1.

The overview pages adopt it too: the project overview's datasets list
(`fairdm/core/project/templates/project/project_detail.html`) and the sample overview's measurements
and related samples (`fairdm/core/sample/templates/sample/sample_overview.html`), and every other
overview list drawn with `ov-row__main` (`grep -rn ov-row__main fairdm`, which on 2026-11-28 also
finds `measurement_overview.html`). Their output stays
as it is, so the existing tests are the proof.

### The page's name

The page is named "Dashboard" in place of "My Dashboard" (`FairDMHomeView.get_page_title`), and the
greeting under the title (`get_page_lead`) goes: the welcome is the page's heading. The user
documentation that names the old title is updated: `docs/users/home.md`, `docs/users/tutorial.md`,
`docs/users/account/sign-in.md`, `docs/users/account/sign-up.md` and
`docs/users/account/create-an-account.md`.

### The places

The landing page already gives portals named blocks (`landing.*`), documented in
`docs/developers/reference/home-page.md` and `docs/developers/how-to/add-a-section-to-the-home-page.md`,
with the demo portal filling one. The dashboard's places follow the same pattern, so a portal
developer learns one way for both pages. The demo portal filling a dashboard place is a good test.

### Prototype rows decided by the specification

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

## The setting-up panel

From 044. Only the notes about the home page's setting-up panel are here. 044's other notes are in FS-006's planning notes, which holds the steps.

### The prototype

This feature is specified from the prototype on the `prototype-onboarding` branch, recorded in
https://github.com/FAIR-DM/fairdm/issues/779. Its hand-over is `PROTOTYPE.md` at the branch's root.
This feature is its "2. Onboarding in six steps": the frame, the name, about you and confirm steps,
the `Onboarding` model and `OnboardingMiddleware`, the home page's "Finish onboarding" panel and the
getting-started block, and the `onboarding_tasks` template tag. Read it with
`git show origin/prototype-onboarding:<path>`.

Rules set for this build: no change to any other repository (daisy-cotton and django-mvp-forms
stay as they are). Signing up and in are allauth's alone. Reuse the portal's components before
drawing new ones. Required fields marked with an asterisk, the rest explained in help text, no
"(optional)". An empty value shows an em dash. One card per step, no cards inside cards.

### The look: ported, never redrawn

Each file below is ported to `main`. The plan names where each lands, and every merge is checked
side by side against the prototype's screens at 390 and 1280 pixels wide.

| Prototype file | What it makes |
|---|---|
| `fairdm/templates/fairdm/dashboard.html` (getting-started blocks), `fairdm/contrib/onboarding/templates/onboarding/partials/dashboard_setup.html` | "Finish onboarding" at the top of the sidebar, and at the top of the page on a phone. Put in a place of its own, not `dashboard.getting_started` (decisions D6) |

Parity screens: Name at /welcome/name/ as regular.user2, About you at /welcome/about-you/ and
Confirm at /welcome/confirm/ as regular.user, Home with setting up left at / as regular.user2 after
Finish later.

### Duplication to remove

- The home page draws the onboarding panels twice (`partials/dashboard_setup.html`, once for the
  sidebar and once for the top of a phone's page). One copy once the dashboard can order its
  sidebar above the main column on a phone.
