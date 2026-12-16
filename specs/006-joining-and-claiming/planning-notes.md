# FS-006 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/planning-notes.md (all of it: the setting-up steps, and the home page's "Finish onboarding" panel, which FS-021 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/planning-notes.md (all of it: the "Where you work" step, which FS-005 also takes for affiliations)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/planning-notes.md (all of it: the "Personal identifiers" step and Your identity, which FS-004 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/planning-notes.md (all of it: taking control of an organisation, with the people page FS-005 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/048-community-review/planning-notes.md

Sam's notes for research and planning, in his words, grouped by the step or page they were written for.

## Setting up a profile in steps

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
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` | The frame, the steps, the fields and the summary grid (the faked ORCID page is not ported) |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/base.html` | The frame: logo on the page background, Finish later, steps that link, progress on a phone, django-mvp's messages |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/name.html` | Name in parts with a live citation preview, "Why we ask" alert, other names as rows |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/about.html` | About you: profile image, biography, links |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/check.html` | The confirm page (only its name, other names and about you rows here) |
| `fairdm/templates/fairdm/dashboard.html` (getting-started blocks), `fairdm/contrib/onboarding/templates/onboarding/partials/dashboard_setup.html` | "Finish onboarding" at the top of the sidebar, and at the top of the page on a phone. Put in a place of its own, not `dashboard.getting_started` (decisions D6) |

Parity screens: Name at /welcome/name/ as regular.user2, About you at /welcome/about-you/ and
Confirm at /welcome/confirm/ as regular.user, Home with setting up left at / as regular.user2 after
Finish later.

### The shared pieces this feature builds or reuses

In the hand-over's words. Research answers each by name.

- **A row: mark or avatar, name, meta line, actions at the end.** Becomes `c-list` with
  `c-contributor.row` and its actions slot, as `welcome/affiliations.html` already does. Built by
  feature 2, reused by all. (Both exist on `main` already. Say where this feature uses one, or
  that the first sibling to need it adopts it.)
- **"Why we ask".** daisy-cotton's alert as it is, and the form field's help text. Feature 2.
- **Fields with a label, an asterisk when required and help text.** Django forms rendered with
  crispy everywhere. The prototype's `welcome/name.html` still builds "What should we call you?"
  and the name fields by hand: they become a crispy form here.
- **Repeatable rows with an add button.** django-mvp's formset component
  (`c-mvp.form.formset layout="tabular"`) as it is, for other names (`OtherNameFormSet`) and links
  (`LinkFormSet`, at most 3). Features 2 and 5.
- **A web address with https:// joined in front.** No widget of its own: a plain `URLField` laid
  out with crispy's `PrependedText(field, "https://")`, which django-mvp-forms' daisyui template
  pack already draws (`daisyui/layout/prepended_appended_text.html`). `HttpsInput` and its
  template go. Setting up (About you). Note that Django 6.0's `URLField` assumes `https` for an
  address typed without a scheme.
- **Profile image.** django-mvp-forms `ImageInput(aspect_ratio=1, show_input=False, height=9,
  mask="circle")`, as `PersonProfileForm` uses it. As it is. Feature 2.

### Duplication to remove

- The home page draws the onboarding panels twice (`partials/dashboard_setup.html`, once for the
  sidebar and once for the top of a phone's page). One copy once the dashboard can order its
  sidebar above the main column on a phone.
- Inline `style=` attributes across the templates stand in for spacing utilities.

## The "Where you work" step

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

## The "Personal identifiers" step

Notes for the build. Each one must be answered by name.

### The prototype

This feature comes from the prototype on the `prototype-onboarding` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "5. Personal identifiers". Its record of
decisions is https://github.com/FAIR-DM/fairdm/issues/779 and the hand-over's "Decisions and design
rules". The step is `AccountsStep` in `fairdm/contrib/onboarding/views.py`, Your identity is
`IdentityView` with `identity_context` and `handle_identity_post` in the same file, the rows are
`IdentifierForm`, `BaseIdentifierFormSet`, `IdentifierFormSet`, `identifier_formset` and
`save_identifiers` in `forms.py`, the types and their formats are `IDENTIFIER_FIELDS` and
`clean_identifier` in `services.py`, and linking is the `orcid_linked` receiver in `signals.py`
with `orcid_social_account`, `orcid_of` and `add_orcid_identifier` in `services.py`. The menu
entry is in `menus.py`. The prototype is served on the project's development server; the screens are
/welcome/personal-identifiers/ and
/account-center/identity/ as `regular.user@example.com` after
`python manage.py seed_onboarding_prototype`.

Build order (hand-over, "The build"): FS-006, then FS-005, then this feature. FS-006 builds the
setting-up frame, the confirm step and the home page's list this feature adds to. FS-005 builds the
domain rule Your identity reads for emails.

The prototype's ORCID sign-in is allauth's test provider (`dummy`) styled as ORCID's page, and
`orcid_provider_id` switches to it on the dev server. The build uses allauth's `orcid` provider,
which `main` already configures, and does not port the faked page or the switch. Because the
adapter only treats `orcid` as ORCID, the prototype never exercised the claim on connect that D2
guards against: the build must test it with the `orcid` provider.

### The look this feature ports

Ported, never redrawn. Each lands in `main` where FS-006 puts the setting-up app, and the plan
names each file:

- `fairdm/contrib/onboarding/templates/onboarding/welcome/accounts.html`: the "Personal
  identifiers" step, with the ORCID section and the identifier rows.
- `fairdm/contrib/onboarding/templates/onboarding/identity/identity.html`: Your identity in the
  Account Center's layout.
- `fairdm/contrib/onboarding/templates/onboarding/partials/identity.html`: Your identity's ORCID
  panel, ways to sign in, email addresses and identifier rows. The "profiles credited to your ORCID
  iD" notice at its top is left out: it comes with "Is this you?".
- The confirm step's ORCID iD and other identifiers rows from
  `fairdm/contrib/onboarding/templates/onboarding/welcome/check.html`, added to the confirm step
  FS-006 ports.
- The "Link your ORCID iD" entry of `onboarding_tasks` in
  `fairdm/contrib/onboarding/templatetags/onboarding.py`, added to the list FS-006 ports.
- From `fairdm/contrib/onboarding/static/onboarding/onboarding.css`, the rules these screens use
  that FS-006 and FS-005 do not already port (`.ob-orcid`, `.ob-mono`, `.ob-why--plain`,
  `.ob-actions--end` and any others the two templates use).

**One ORCID panel, not two** (hand-over, "Duplication to remove"): "The accounts step and the
identity page draw the ORCID panel twice (`welcome/accounts.html` and `partials/identity.html`).
One component." The build makes it one Cotton component used by the step and by Your identity, and
the step's section and Your identity's card both come from it. No card goes inside the step's card
(FS-006's frame rule).

The hand-over's "Inline `style=` attributes across the templates stand in for spacing utilities"
applies to `partials/identity.html`'s lists, which carry them.

Screens to compare, at 390 and 1280 pixels wide, on a fresh seed:

| Screen | Address | Signed in as |
|---|---|---|
| Personal identifiers | /welcome/personal-identifiers/ | regular.user |
| Your identity | /account-center/identity/ | regular.user |

Also compare the step for a person with no linked ORCID iD (regular.user2 after the name step).

### The shared pieces this feature builds or reuses

In the hand-over's words, from "The shared pieces":

- **Repeatable rows with an add button.** "`c-mvp.form.formset layout="tabular"` for other names
  (`OtherNameFormSet`), links (`LinkFormSet`, at most 3) and identifiers (`IdentifierFormSet`)"
  becomes "django-mvp's formset component as it is. Features 2 and 5." This feature reuses it for
  the identifier rows, at most one row per type.
- **A row: mark or avatar, name, meta line, actions at the end.** "`ob-row` in
  `partials/identity.html:38,46,65`, ..." becomes "`c-list` with `c-contributor.row` and its
  actions slot, as `welcome/affiliations.html` already does. Built by feature 2, reused by all."
  Your identity's ways to sign in and email rows are drawn with it, not with `ob-row`.
- **"Why we ask".** "`c-alert variant="info" icon="info"` in `welcome/name.html`; plain help lines
  `ob-why` elsewhere" becomes "daisy-cotton's alert as it is, and the form field's help text.
  Feature 2." The explanations on the step and Your identity use these.
- **Fields with a label, an asterisk when required and help text.** Becomes "Django forms rendered
  with crispy everywhere." The identifier rows' type and value fields follow it.
- **ORCID and ROR records.** "`services.ORCID_RECORDS` (faked, read through allauth's test
  provider), ..." becomes "allauth's ORCID provider and `fairdm/contrib/contributors/tasks.py`
  (`apply_orcid_record`, `apply_ror_record`). Features 1 and 4." Linking reaches the ORCID record
  through the existing fetch a new ORCID identifier queues, and through nothing faked.

### Where the code goes

- ResearcherID and ISNI, as the types offered beside the ORCID iD, are named in
  `fairdm/core/vocabularies.py` beside the other constants (D1). The constant `RESEARCHER_ID` does
  not exist there yet and is added.
- The guard on connect (D2, D3) belongs in `SocialAccountAdapter` in
  `fairdm/contrib/contributors/adapters.py`, which already decides what an ORCID sign-in claims.
  Sign-up behaviour on `main` must not change.
- Linking and unlinking put the iD on and take it off the profile through allauth's
  `social_account_added` and `social_account_removed` signals. On `main` nothing receives either.

## Taking control of an organisation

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

## The community manager's review page

### The prototype

This feature is specified from the prototype on the `prototype-onboarding` branch, recorded in
https://github.com/FAIR-DM/fairdm/issues/779. Its hand-over is `PROTOTYPE.md` at the branch's root.
This feature is its "8. Review requests as a community manager": the `ReviewRequests` view and
`domain_emails` in `fairdm/contrib/onboarding/views.py`, and the review page. Read it with
`git show origin/prototype-onboarding:<path>`. It is served on the project's development server: sign in as
`community-manager.user@example.com` and open /review/requests/.

It is built last. It depends on "Is this you?" and invitations
(https://github.com/FAIR-DM/fairdm/issues/790, https://github.com/FAIR-DM/fairdm/issues/791), which
create the claims and answers it reviews and build the credits-by-kind component, and on
https://github.com/FAIR-DM/fairdm/issues/787 for organization requests and the service that
approves one.

### Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- Reuse the portal's components before drawing new ones.
- Required fields are marked with an asterisk, the rest explained in help text, no "(optional)".
  The decline reason is a Django form field rendered with crispy, not a hand-built input.
- An empty value shows an em dash.
- One card per part, no cards inside cards.

### The look: files to port

Port these, never redraw them from `main`'s components. The page is checked side by side against
the prototype at 390 and 1280 pixels wide, on a fresh seed, signed in as community-manager.user
("Requests to review" at /review/requests/).

| Prototype file | What it makes | Where it lands in `main` (for the plan to confirm) |
|---|---|---|
| `fairdm/contrib/onboarding/templates/onboarding/review/requests.html` | The review page: claims side by side with the domain-email alert, organization requests, invitation answers, each part with its count | The onboarding app's templates, where "Set up a profile in six steps after joining" puts the app |
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` (the `ob-row`, `ob-stack`, `ob-grid-2`, `ob-eyebrow`, `ob-credit-list` rules this page uses) | Spacing, the two-column claim, rows | Replaced by the shared row component, the credits-by-kind component and spacing utilities, per the shared pieces below |

### The shared pieces this feature builds or reuses

In the hand-over's words, so the build's research answers each by name:

- **A row: mark or avatar, name, meta line, actions at the end.** `ob-row` in
  `review/requests.html:59,82` → "`c-list` with `c-contributor.row` and its actions slot, as
  `welcome/affiliations.html` already does. Built by feature 2, reused by all." The organization
  request and invitation answer rows use it.
- **An alert with a title.** `c-alert ... class="items-start"` holding daisyUI's title and text
  pattern in `review/requests.html` → "Kept in fairdm as the prototype draws it: daisy-cotton is not
  changed in this build. A `title` prop on daisy-cotton's alert is filed as
  https://github.com/django-mvp/daisy-cotton/issues/181 and waits for Sam. 'Is this you?' and the
  review page." The confirmed-email evidence on a claim.
- **A record's credits listed by kind.** `ob-credit-list` in `review/requests.html:25`;
  `services.credits_of` → "A Cotton component taking a contributor. Feature 3 builds it, 6 and 8
  reuse it." This page reuses it for the profile side of a claim.
- **Fields with a label, an asterisk when required and help text.** → "Django forms rendered with
  crispy everywhere." The decline reason here.
- **Joining a profile.** `services.join_profile` → "`fairdm/contrib/contributors/services/claiming.py`,
  which has `claim_via_orcid`, `claim_via_email` and `claim_via_token`. Feature 3." Approving a
  claim calls it, and it calls `merge_persons`.

### Things for research and the plan to settle

- The prototype's `is_community_manager` let superusers and Portal Administrators in. `main` has
  `PortalRoles.is_held_by(user, PortalRoles.COMMUNITY_MANAGER)`: use it (decisions D1).
- The prototype's services `verified_emails`, `domain_email` and `orcid_of` sit in
  `fairdm/contrib/onboarding/services.py`. Use whatever the sibling features have already put on
  `main` for the same questions.
- `merge_persons` does not check the discarded profile is unclaimed. The join must (decisions D10).
- Withholding a name has to reach every place the portal names a person: profile and record pages,
  contributor rows, the people list and search, citations and citation downloads
  (`fairdm/core/project/transforms.py`, the dataset citation code), the API serializers
  (`fairdm/api/serializers.py`) and the contributor transforms
  (`fairdm/contrib/contributors/utils/transforms.py`). Find them all, and consider one place the
  name is read from rather than a check in each. `Contribution.in_citation` exists and is not
  enough on its own (decisions D5).
- The prototype's "Requests to review" menu entry goes in the Community group of `fairdm/menus.py`,
  shown only to holders of the role.
