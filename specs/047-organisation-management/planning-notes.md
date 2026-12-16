# Planning notes: Take control of an organisation's page and manage its people

This feature comes from an accepted prototype: branch `prototype-onboarding`, hand-over
`PROTOTYPE.md` at its root, issue https://github.com/FAIR-DM/fairdm/issues/779. It is the
prototype's feature 7, "Manage an organisation's page". Read `PROTOTYPE.md` with
`git show origin/prototype-onboarding:PROTOTYPE.md`. The prototype is served on
http://devserver:8000 with seeded accounts (`PROTOTYPE.md`, "Seeded accounts"): sign in as
`regular.user@example.com`, open /manage/organizations/, then GFZ, and search "Potsdam" for the
request route.

It depends on "Add, end and remove the organisations you work at, with ROR"
(https://github.com/FAIR-DM/fairdm/issues/785) for its organisation picker and its
add-an-organisation service.

## Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- A web address with `https://` in front is a plain `URLField` laid out with crispy's
  `PrependedText`, no widget. This is the website field on the new-organisation form.
- Reuse the portal's components before drawing new ones.
- Required fields are marked with an asterisk, the rest explained in help text, no "(optional)".
- An empty value shows an em dash.
- One card per step, no cards inside cards.
- Hand-built fields in `organizations/new.html` and `take_control.html` become Django forms
  rendered with crispy ("Fields with a label, an asterisk when required and help text").

## The look: files to port

Port these, never redraw them from `main`'s components. Each screen is checked side by side
against the prototype at 390 and 1280 pixels wide.

| Prototype file | What it makes | Where it lands in `main` (for the plan to confirm) |
|---|---|---|
| `fairdm/contrib/onboarding/templates/onboarding/organizations/manage.html` | Manage an organisation: organisations you manage, your requests, find an organisation, how control is decided | The contributors app's templates, beside the organization pages |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/take_control.html` | Take control: the route for this person, position and note, the request | Same |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/new.html` | Add an organisation under a parent | Same |
| `fairdm/contrib/onboarding/templates/onboarding/organizations/managers.html` | The people page: waiting, managers, members, groups within it | Same |
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` (the `ob-row`, `ob-stack`, `ob-field` rules these pages use) | Spacing and rows | Replaced by the shared row component and spacing utilities, per the shared pieces below |

## The shared pieces this feature builds or reuses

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
  owner. One service." FS-045 builds it, this feature calls it.
- "`OrganizationSearch` renders three modes from one template with branches. One component." It
  goes: the picker replaces it.
- "Inline `style=` attributes across the templates stand in for spacing utilities."

## Things for research and the plan to settle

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
