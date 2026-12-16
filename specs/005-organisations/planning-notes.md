# FS-005 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/planning-notes.md (the three notes that bear on the ROR lookup)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/planning-notes.md
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/planning-notes.md

The maintainer's notes for research and planning, in his words, grouped by topic. Each one was answered by name when the feature was planned.

## The ROR lookup field

Suggestions from the maintainer for research and planning. The plan answers each one by name.

### Single and multiple, ready to use

"Most views will require single and multi select fields/widgets to go with them. We don't want end
users wiring things up themselves."

### Build on django-tomselect and django-mvp-forms

"We will use django-tomselect by default for view-backed implementations. Any other autocomplete
libraries we have installed can be removed. django-mvp-forms already provides reasonable stylistic
support for django-tomselect."

### Resistant to abuse

"Finally, we need to worry a little about performance as well. I'm not sure if you've taken into
account that these pages will be public and therefore open to abuse. We need to ensure that an autocomplete view is resistant to malicious users
hammering the endpoint with large numbers of requests."

## Saying where you work

Notes for the build. Each one must be answered by name.

### The prototype

This feature comes from the prototype on the `prototype-onboarding` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "4. Add where you work, with ROR". Its
record of decisions is https://github.com/FAIR-DM/fairdm/issues/779 and the hand-over's "Decisions
and design rules". The step is `AffiliationsStep` in `fairdm/contrib/onboarding/views.py`, its form
`AffiliationDetailsForm` in `forms.py`, and its ROR and domain helpers (`ror_search`, `ror_record`,
`shape_ror`, `organization_for_ror`, `domains_of`, `domain_email`, `managers_of`, `make_manager`)
in `services.py`. The prototype is served on the project's development server; the screen is
/welcome/where-you-work/ as `regular.user@example.com` after
`python manage.py seed_onboarding_prototype`.

Build order (hand-over, "The build"): FS-006 first, which builds the setting-up frame this step
sits in. This feature is second. FS-005 reuses its picker and its add-an-organization service.

### The look this feature ports

Ported, never redrawn. Each lands in `main` where FS-006 puts the setting-up app, and the plan
names each file:

- `fairdm/contrib/onboarding/templates/onboarding/welcome/affiliations.html`: the person's
  organizations as contributor rows with a menu, and the picker section.
- `fairdm/contrib/onboarding/templates/onboarding/partials/affiliation_search.html`: the
  Contributors tab's picker as a page section, the search at the top and the results open under it.
- `fairdm/contrib/onboarding/templates/onboarding/partials/affiliation_details.html`: the details
  step swapped in for the picker, with the tab's own foot.
- The prototype's changes to `fairdm/contrib/contributors/templates/cotton/contributor/tab/affiliation_results.html`
  (`orcid_label`, `theirs_label`, `pick_icon` and the `ror` group) and to `tab/pick.html` (the
  `icon` prop). These change components the Contributors tab already uses, so the tab's own steps
  must render as before.
- From `fairdm/contrib/onboarding/static/onboarding/onboarding.css`, the rules this step uses that
  FS-006 does not already port (`.ob-picker-results`, and any of `.ob-section`, `.ob-grid-2`,
  `.ob-stack` still missing).

Screens to compare, at 390 and 1280 pixels wide, on a fresh seed: the step as
`regular.user@example.com` with the picker open, the details step for a portal organization, and
the details step for a name neither the portal nor ROR knows.

### The shared pieces this feature builds or reuses

In the hand-over's words, from "The shared pieces":

- **Organisation picker (portal plus ROR, htmx).** "`partials/affiliation_search.html` (the
  contributors tab's `affiliation_search` markup), `c-contributor.tab.affiliation-results` with new
  `orcid_label`, `pick_icon` and `ror` context, `c-contributor.tab.pick` with a new `icon` prop,
  `c-contributor.tab.foot`; `AffiliationsStep.results` and `details`" becomes "The contributors
  tab's own picker, given the onboarding wording and the ROR group. Feature 4." This feature builds
  it. FS-005 replaces the older `OrganizationSearch` with it.
- **A partial date.** "django-mvp-forms `PartialDateField` and `PartialDateInput`, the script loaded
  once with the affiliations page" becomes "As it is. Feature 4."
- **A row: mark or avatar, name, meta line, actions at the end.** Becomes "`c-list` with
  `c-contributor.row` and its actions slot, as `welcome/affiliations.html` already does. Built by
  feature 2, reused by all." This feature reuses it for the person's organizations.
- **Fields with a label, an asterisk when required and help text.** "`AffiliationDetailsForm`
  rendered with `as_crispy_field`" becomes "Django forms rendered with crispy everywhere."
- **ORCID and ROR records.** "`services.ORCID_RECORDS` (faked, read through allauth's test
  provider), `ror_search`, `ror_record`, `shape_ror`" becomes "allauth's ORCID provider and
  `fairdm/contrib/contributors/tasks.py` (`apply_orcid_record`, `apply_ror_record`). Features 1 and
  4." On `main` the Contributors tab already searches ROR and reads ORCID affiliations through
  `fairdm/contrib/contributors/services/registries.py` (`Ror`, `Orcid().affiliations`): use those,
  never a second client.
- **Duplication to remove.** "`AffiliationsStep.post` and `NewOrganization.post` both create an
  organisation and make its owner. One service." This feature builds the service, FS-005 calls it.

### Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- Reuse the portal's components before drawing new ones.
- Required fields marked with an asterisk, the rest explained in help text, no "(optional)".
- An empty value shows an em dash. One card per step, no cards inside cards.

### For the plan to settle

- Where the department is stored (D8). The prototype's `person.config["departments"]` is not
  carried over.
- Where ROR's domains for an organization are kept so the email check does not ask ROR on every
  add. The prototype caches them in `Organization.synced_data`.
- Reading the start date and department from an ORCID employment (D11): `Orcid().affiliations`
  on `main` returns the end year and whether it is current only.
- The `independent` answer (D10) lives on the setting-up record FS-006 builds.

## Managing an organisation and adding one

This feature comes from an accepted prototype: branch `prototype-onboarding`, hand-over
`PROTOTYPE.md` at its root, issue https://github.com/FAIR-DM/fairdm/issues/779. It is the
prototype's feature 7, "Manage an organisation's page". Read `PROTOTYPE.md` with
`git show origin/prototype-onboarding:PROTOTYPE.md`. The prototype is served on
the project's development server with seeded accounts (`PROTOTYPE.md`, "Seeded accounts"): sign in as
`regular.user@example.com`, open /manage/organizations/, then GFZ, and search "Potsdam" for the
request route.

It depends on "Add, end and remove the organisations you work at, with ROR"
(https://github.com/FAIR-DM/fairdm/issues/785) for its organisation picker and its
add-an-organisation service.

### Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- A web address with `https://` in front is a plain `URLField` laid out with crispy's
  `PrependedText`, no widget. This is the website field on the new-organisation form.
- Reuse the portal's components before drawing new ones.
- Required fields are marked with an asterisk, the rest explained in help text, no "(optional)".
- An empty value shows an em dash.
- One card per step, no cards inside cards.
- Hand-built fields in `organizations/new.html` and `take_control.html` become Django forms
  rendered with crispy ("Fields with a label, an asterisk when required and help text").

### The look: files to port

Port these, never redraw them from `main`'s components. Each screen is checked side by side
against the prototype at 390 and 1280 pixels wide.

| Prototype file | What it makes | Where it lands in `main` (for the plan to confirm) |
|---|---|---|
| `fairdm/contrib/onboarding/templates/onboarding/organizations/manage.html` | Manage an organisation: organisations you manage, your requests, find an organisation, how control is decided | The contributors app's templates, beside the organization pages |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/take_control.html` | Take control: the route for this person, position and note, the request | Same |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/new.html` | Add an organisation under a parent | Same |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/managers.html` | The people page: waiting, managers, members, groups within it | Same |
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` (the `ob-row`, `ob-stack`, `ob-field` rules these pages use) | Spacing and rows | Replaced by the shared row component and spacing utilities, per the shared pieces below |

### The shared pieces this feature builds or reuses

In the hand-over's words, so the build's research answers each by name:

- **A row: mark or avatar, name, meta line, actions at the end.** `ob-row` in
  `organizations/manage.html:11,28`, `organizations/managers.html:13,26,47,72` → "`c-list` with
  `c-contributor.row` and its actions slot, as `welcome/affiliations.html` already does. Built by
  feature 2, reused by all."
- **Fields with a label, an asterisk when required and help text.** Hand-built fields remain in
  `organizations/new.html` and `take_control.html` → "Django forms rendered with crispy
  everywhere. Features 2, 6 and 7."
- **Organisation picker (portal plus ROR, htmx).** → "The contributors tab's own picker, given the
  onboarding wording and the ROR group. Feature 4. `organizations/new.html` and `manage.html` still
  use the older `OrganizationSearch` and `partials/org_results.html`, which feature 7 replaces with
  the same picker." The picker is used three ways here: to open an organisation for taking control,
  to bring a ROR organisation into the portal first, and to choose a new organisation's parent.
- **Organisation initials mark.** `ob-org-mark` in `partials/org_results.html:25,40`,
  `organizations/manage.html:12` → "The existing contributor avatar for organisations. Feature 7."
- **A web address with https:// joined in front.** → "a plain `URLField` laid out with crispy's
  `PrependedText(field, "https://")`." The new organisation's website.
- **ORCID and ROR records.** `ror_search`, `ror_record`, `shape_ror` → "allauth's ORCID provider
  and `fairdm/contrib/contributors/tasks.py` (`apply_orcid_record`, `apply_ror_record`)." Used here
  for an organisation's domains and for bringing a ROR organisation into the portal.

From "Duplication to remove":

- "`AffiliationsStep.post` and `NewOrganization.post` both create an organisation and make its
  owner. One service." FS-005 builds it, this feature calls it.
- "`OrganizationSearch` renders three modes from one template with branches. One component." It
  goes: the picker replaces it.
- "Inline `style=` attributes across the templates stand in for spacing utilities."

### Things for research and the plan to settle

- `main` has an unrouted `OrganizationCreateView` and `OrganizationCreateForm`
  (`fairdm/contrib/contributors/views/organization.py`). Decide whether the new form replaces them.
- The prototype's services (`control_route`, `make_manager`, `approve_request`, `managers_of`,
  `role_in`, `domain_email`, `domains_of`, `verified_emails`, `organization_for_ror`) sit in
  `fairdm/contrib/onboarding/services.py`. `main` already has `Organization.is_managed_by()`,
  `has_member()`, `owner()` and `transfer_ownership()`: use those where they cover the same
  question.
- Menu entry "Manage an organisation" in the Community group (`fairdm/menus.py` on the prototype).
- The organization overview's Manage menu shows "Manage members" as not available
  (`contributors/overview/organization.html`). It becomes the link to the people page.
- The development data needs an organisation with an owner, a pending member and a request to
  manage it (the prototype's seed has GFZ with Jan Becker and Mira Schulz).
