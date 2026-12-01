# Implementation Plan: Add, end and remove the organisations you work at, with ROR

**Input**: [spec.md](spec.md), [research.md](research.md), [decisions.md](decisions.md),
[planning-notes.md](planning-notes.md)

## Summary

The "Where you work" step is added to the setting-up steps that specification 044 built. It is a
view in `fairdm.contrib.onboarding` that shows the person's organizations as contributor rows and,
under them, the Contributors tab's organization picker open on the page. Three things the picker
needs do not exist on `main` and are built in `fairdm.contrib.contributors`: a service that adds an
organization (from ROR or by name), makes its owner and decides whether a new affiliation is
confirmed; ROR's domain list; and the start date and department of an ORCID employment. The
department is a new field on `Affiliation`. The picker's markup is the tab's own, given a ROR group,
a wording for the person's own ORCID record and a plus icon, through new optional inputs that leave
the tab's steps as they are.

## Technical Context

- Django, htmx, Cotton, crispy forms with the form pack, django-mvp-forms 0.11 (`PartialDateField`,
  `PartialDateInput`), allauth (`EmailAddress`).
- No other repository changes. A web address with `https://` in front is not part of this feature.
- The prototype's `AffiliationsStep` is read as the design. Its code is rebuilt: the faked ORCID
  records, the prototype's own ROR client and the department held in `person.config` are not
  carried over.

## Constitution Check

- **Established code over custom code.** The Contributors tab's picker, `Ror`, `Orcid`,
  `apply_ror_record`, `PartialDateField`, `c-list`, `c-contributor.row` and `StepView` are reused.
  Nothing replaces a package.
- **Cotton components, never `{% include %}`.** The prototype's two partials become components.
- **No custom authentication.** Not touched.
- **A change to a component the Contributors tab uses** is additive: every new input is optional
  and the tab's tests must pass unchanged.

## What already exists

| Piece | Where the search stopped |
|---|---|
| Organization search over name and other names | This repo: the tab's `affiliation_results` filters on `name__icontains`. Other names are added to its query (`alternative_names`) |
| ROR search and record | This repo: `Ror` in `services/registries.py`. Gains `domains` and a raw fetch |
| ORCID employments | This repo: `Orcid().affiliations`. Gains `start` and `department` |
| ROR details onto an organization | This repo: `apply_ror_record` in `tasks.py` |
| Organization by ROR ID | This repo: `Ror().known` and `Ror().profile` (`profile` gains the details) |
| Partial dates, limits and spans | An installed package: django-mvp-forms `PartialDateField` |
| The list of rows with a menu | This repo: `c-list`, `c-contributor.row` with its actions slot, `c-mvp.dropdown` |
| A picker's rows and foot | This repo: `c-contributor.tab.pick`, `.affiliation-results`, `.foot` |
| Confirmed emails | An installed package: allauth `EmailAddress` |
| The frame, `StepView`, the `?next=` return, `Onboarding.mark` | This repo, specification 044 |
| Wording of a department | New code: one `CharField` on `Affiliation` |
| The service that adds an organization and makes its owner | New code, once, here |
| Who the managers are, which domains count | New code in the same service module |

## Modules

### `fairdm/contrib/contributors/models.py` and a migration

`Affiliation.department`: a `CharField(max_length=255, blank=True)` with `verbose_name` and
`help_text` ("The department or group, for this organization only"). It answers D8 and FR-010. One
migration, `0030_affiliation_department`, adds it. The control room's affiliation inline lists it.
No data migration: the prototype's `config["departments"]` was never on `main`.

### `fairdm/contrib/contributors/services/registries.py`

- `Ror.record_of` adds `domains` (ROR's `domains`, lower case, `[]` when it has none) and `city` and
  `country` strings to the record it returns. Callers that read `id`, `shown_id`, `name` and
  `detail` are unchanged.
- `Ror.data(identifier)` returns the raw ROR record, or None, so a record can be applied to an
  organization. `Ror.fetch` is written on top of it.
- `Ror.profile(record)` fills the organization it creates from the raw record: its place through
  `apply_ror_record`, and the raw record into `synced_data`, which carries `domains`. Existing
  callers get a better organization and no change of behaviour.
- `Orcid.affiliations_from` and `Orcid.affiliations` also return `start` (the start date as a
  partial date string, empty when absent), `end` (the end date likewise) and `department`
  (ORCID's `department-name`). The three keys are added to each row, so readers of `name`, `ror` and
  `current` are unchanged.

### `fairdm/contrib/contributors/services/affiliating.py` (new)

The one place that adds organizations and affiliations. Used by the step now and by FS-047 later.

| Name | What it does |
|---|---|
| `managers_of(organization, excluding=None)` | The owner and administrator affiliations that have not ended, other than `excluding`'s |
| `organization_domains(organization)` | ROR's domains for the organization: from `synced_data["domains"]`, else fetched once and stored, else its parent's. Empty when there are none |
| `has_confirmed_email_at(person, organization)` | True when one of the person's confirmed allauth addresses is at one of the domains, exactly or as a subdomain |
| `create_organization(name, kind, city, owner)` | Creates the organization and the owner's affiliation of owner type, in one transaction. Returns the organization |
| `organization_from_ror(record)` | The portal's organization for a ROR ID, or a new one with ROR's details. Never a second copy. Raises `RegistryUnavailable` when ROR cannot be asked |
| `affiliate(person, organization, *, department, start, end, primary)` | Creates the person's affiliation, of member type when `has_confirmed_email_at` or when there are no managers, else pending. Makes it primary when the person has no current affiliation or `primary` is set and it has not ended. Updates the existing affiliation when the person already has one to that organization (adding again with an Until, D7) |
| `end_affiliation(affiliation)` | Sets Until to the current year and clears primary. Raises `AffiliationRefused` for owner type |
| `remove_affiliation(affiliation)` | Deletes it. Raises `AffiliationRefused` for owner type |
| `make_primary(affiliation)` | Makes a current affiliation the only primary one |
| `AffiliationRefused` | An exception whose message is the sentence the person reads |

`AffiliationForm.save` in the Contributors forms keeps its own, older rule and is not changed here.

### `fairdm/contrib/contributors/templates/cotton/contributor/tab/`

- `pick.html` gains an optional `icon` input (default `chevron-right`).
- `affiliation_results.html` gains optional `orcid_label` and `theirs_label` (the group headings),
  `pick_icon`, and a `ror` list drawn as a group after the portal's, each row marked New. All are
  absent when the tab draws it, so the tab renders as before.

### `fairdm/contrib/onboarding/`

- `steps.py`: `Step(key="affiliations", label="Where you work", url_name="onboarding:affiliations",
  skippable=False, citable=True)` goes second in `STEPS`, as `docs/developers/reference/onboarding-steps.md`
  names. `about` becomes step 3 and `confirm` step 4.
- `models.py`: `Onboarding.independent`, a `BooleanField(default=False)` answering "I work at no
  organization" (D10), and its migration `0002_onboarding_independent`.
- `forms.py`: `AffiliationDetailsForm`, fields `type` and `city` (only for an organization added by
  name), `department`, `start`, `end` (`PartialDateField` with `PartialDateInput`, limited to
  today, `clean` comparing `PartialDateField.span` at each date's precision, FR-006) and `main`
  (left out when the person has no current affiliation). Rendered with crispy: required fields
  with an asterisk, the rest explained in help text.
- `picker.py` (new): `affiliation_results(person, query, here)` builds the picker's context: the
  person's ORCID organizations they do not have, the portal's organizations they do not have
  narrowed by name and other names, ROR's results the portal does not hold (three letters or more
  typed; a ROR failure sets `ror_unavailable` and leaves the rest), and the add-by-name row. The
  rows' addresses lead to `stage=details`.
- `views.py`: `AffiliationsStepView(StepView)` at `welcome/where-you-work/`.
  - `GET` with no stage draws the page. `stage=results`, `stage=search` and `stage=details` return
    the picker's parts for htmx.
  - `POST` actions `add`, `primary`, `ended`, `remove`, `independent` and `continue`. Each action
    on an affiliation looks it up with `person=request.user`, so another person's is a 404 (FR-015).
  - `add` runs the form, then the service. Success redirects through `HX-Redirect`. A refused form
    returns the details component with the entered values and 200.
  - `continue` with no affiliation and not `independent` shows the page again with a message and
    status 400. It marks the step done. Adding an organization sets `independent` to False.
  - The `?next=` return accepts `confirm` as before and `profile`, which goes to the person's
    editing page (`get_update_url`). A person who has finished setting up and arrives without a
    return still goes to the editing page.
- `urls.py`: `affiliations` at `welcome/where-you-work/`.
- `confirm.html`: a "Where you work" line between "Other names" and "About you": each current
  organization, the primary one marked, an em dash for none, "Not working at an organization" when
  `independent`, and a Change link with `?next=confirm`.
- The contributors editing page's notice (`contributors/plugins/update.html`) gains a sentence and a
  link to the step with `?next=profile` (D9).

### Templates, components and styles

| Piece | Lands in `main` as |
|---|---|
| `welcome/affiliations.html` | `fairdm/contrib/onboarding/templates/onboarding/welcome/affiliations.html`, ported, using Cotton components only |
| `partials/affiliation_search.html` | the component `cotton/onboarding/affiliation_search.html` (`<c-onboarding.affiliation-search>`) |
| `partials/affiliation_details.html` | the component `cotton/onboarding/affiliation_details.html` (`<c-onboarding.affiliation-details>`) |
| `.ob-picker-results`, `.ob-section`, `.ob-section__title`, `.ob-grid-2`, `.ob-stack` | `static/onboarding/onboarding.css`, whichever are missing |
| the `check.html` organisations part | `welcome/confirm.html` |

The view renders the two components by their template names for htmx.

### Documentation

`docs/users/set-up-your-profile.md` (the step and when an affiliation waits for managers, FR-017),
`docs/developers/reference/onboarding-steps.md` (the new step, `independent`, the new view and form),
a developer reference page for the affiliation service, `CHANGELOG.md`, and
`specs/020-profile-editing/spec.md` FR-010's last sentence (D9).

## Answers to the planning notes

Each is recorded in `research.md`, "Planning notes answered".

## Tests

All tests are in `tests/`, in the folders that mirror the code.

- `test_contributors/test_services/test_registries.py`: ROR `domains`, `Ror.data`, `profile` with
  details, ORCID `start`, `end`, `department`, using the recorded answers already in
  `tests/test_contrib/test_contributors/recorded`.
- `test_contributors/test_services/test_affiliating.py`: managers (current only), domains (own,
  parent's, none), confirmed email exact and subdomain, unconfirmed and other-domain refused,
  `create_organization` makes its owner, `organization_from_ror` never makes a second copy,
  `affiliate` type rules, primary rules, update on a repeat, `end_affiliation`, `remove_affiliation`,
  owner refusals, department kept.
- `test_contributors/test_plugins/`: the tab's steps unchanged, and the results component with
  `ror`, `orcid_label`, `pick_icon` set.
- `test_onboarding/test_forms.py`: the details form's dates, future refused, Until before Since
  refused at each precision, same year accepted, type and city only for a new organization, `main`
  absent for a first affiliation.
- `test_onboarding/test_picker.py`: groups, exclusions, ROR unavailable, ROR organization held under
  its ID listed as the portal's, add-by-name row.
- `test_onboarding/test_affiliations_view.py`: add from each source, the type of the new
  affiliation, primary rules, refusals shown in place with entered values, `independent`, continue
  refused, the actions and their refusals for the owner and for another person's affiliation, the
  return to the editing page and the confirm page.
- `test_onboarding/test_models.py` and `test_views.py`: step numbers now run to four.
- Rendered-page tests assert structure (the rows, the menu items present for each state), never
  wording or layout.

Every test that checks a page is mutated once before review: the markup removed, the condition
flipped.

## Order of work

1. Group 1: the department field, the registries, the service. Tests first.
2. Group 2: the tab components and the picker's context.
3. Group 3: the step, its form, templates, styles and the add action.
4. Group 4: the list's actions, "no organization" and continuing.
5. Group 5: the return to the editing page, the confirm part and the documentation.

## Look check before review

The step's screens are compared with the prototype's at 390 and 1280 pixels for the picker open,
the details of a portal organization, the details of a new organization, the list with every menu
item, and the confirm page's new line.
