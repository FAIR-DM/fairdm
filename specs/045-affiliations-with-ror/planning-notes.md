# Planning notes: FS-045 Add, end and remove the organisations you work at, with ROR

Notes for the build. Each one must be answered by name.

## The prototype

This feature comes from the prototype on the `prototype-onboarding` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "4. Add where you work, with ROR". Its
record of decisions is https://github.com/FAIR-DM/fairdm/issues/779 and the hand-over's "Decisions
and design rules". The step is `AffiliationsStep` in `fairdm/contrib/onboarding/views.py`, its form
`AffiliationDetailsForm` in `forms.py`, and its ROR and domain helpers (`ror_search`, `ror_record`,
`shape_ror`, `organization_for_ror`, `domains_of`, `domain_email`, `managers_of`, `make_manager`)
in `services.py`. The prototype is served at http://devserver:8000; the screen is
http://devserver:8000/welcome/where-you-work/ as `regular.user@example.com` after
`python manage.py seed_onboarding_prototype`.

Build order (hand-over, "The build"): FS-044 first, which builds the setting-up frame this step
sits in. This feature is second. FS-047 reuses its picker and its add-an-organization service.

## The look this feature ports

Ported, never redrawn. Each lands in `main` where FS-044 puts the setting-up app, and the plan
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
  FS-044 does not already port (`.ob-picker-results`, and any of `.ob-section`, `.ob-grid-2`,
  `.ob-stack` still missing).

Screens to compare, at 390 and 1280 pixels wide, on a fresh seed: the step as
`regular.user@example.com` with the picker open, the details step for a portal organization, and
the details step for a name neither the portal nor ROR knows.

## The shared pieces this feature builds or reuses

In the hand-over's words, from "The shared pieces":

- **Organisation picker (portal plus ROR, htmx).** "`partials/affiliation_search.html` (the
  contributors tab's `affiliation_search` markup), `c-contributor.tab.affiliation-results` with new
  `orcid_label`, `pick_icon` and `ror` context, `c-contributor.tab.pick` with a new `icon` prop,
  `c-contributor.tab.foot`; `AffiliationsStep.results` and `details`" becomes "The contributors
  tab's own picker, given the onboarding wording and the ROR group. Feature 4." This feature builds
  it. FS-047 replaces the older `OrganizationSearch` with it.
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
  organisation and make its owner. One service." This feature builds the service, FS-047 calls it.

## Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- Reuse the portal's components before drawing new ones.
- Required fields marked with an asterisk, the rest explained in help text, no "(optional)".
- An empty value shows an em dash. One card per step, no cards inside cards.

## For the plan to settle

- Where the department is stored (D8). The prototype's `person.config["departments"]` is not
  carried over.
- Where ROR's domains for an organization are kept so the email check does not ask ROR on every
  add. The prototype caches them in `Organization.synced_data`.
- Reading the start date and department from an ORCID employment (D11): `Orcid().affiliations`
  on `main` returns the end year and whether it is current only.
- The `independent` answer (D10) lives on the setting-up record FS-044 builds.
