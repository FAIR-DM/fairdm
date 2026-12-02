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
| An organization made from a ROR record, with its names and place | This repo: `RORTransform().import_data` in `utils/transforms.py` |
| Organization by ROR ID | This repo: `Ror().known` and `Ror().profile` (`profile` makes the new organization through `import_data`) |
| Who owns an organization | This repo: `AffiliationQuerySet.owners()`, with `managers()` added beside it |
| Partial dates, limits and spans | An installed package: django-mvp-forms `PartialDateField` |
| The list of rows with a menu | This repo: `c-list`, `c-contributor.row` with its actions slot, `c-mvp.dropdown` |
| A picker's rows and foot | This repo: `c-contributor.tab.pick`, `.affiliation-results`, `.foot` |
| Confirmed emails | An installed package: allauth `EmailAddress` |
| The frame, `StepView`, the `?next=` return, `Onboarding.mark` | This repo, specification 044 |
| Wording of a department | New code: one `CharField` on `Affiliation` |
| The class that adds an organization, makes its owner and changes a person's affiliations | New code, once, here, shaped like `Crediting` |
| Which domains count for an organization | New code: `Organization.domains()` |

## Modules

### `fairdm/contrib/contributors/models.py` and a migration

`Affiliation.department`: a `CharField(max_length=255, blank=True)` with `verbose_name` and
`help_text` ("The department or group, for this organization only"). It answers D8 and FR-010. One
migration, `0030_affiliation_department`, adds it. The control room's affiliation inline lists it.
`department` and `independent` are unindexed: no query filters or orders on them. No data migration: the prototype's `config["departments"]` was never on `main`.

### `fairdm/contrib/contributors/services/registries.py`

- `Ror.record_of` adds `domains` (ROR's `domains`, lower case, `[]` when it has none). Callers
  that read `id`, `shown_id`, `name` and `detail` are unchanged.
- `Ror.data(identifier)` returns the raw ROR record, or None. `Ror.fetch` is written on top of it.
- `Ror.profile(record)` makes a new organization with `RORTransform().import_data(...)` on the raw
  record, which sets the display name, the aliases and acronyms (so a search by another name finds
  it), the place, the links, the ROR identifier and `synced_data` with its `domains`. It no longer
  builds the organization by hand. Existing callers get a fuller organization and the same
  get-or-create behaviour: it still finds the organization the portal holds under the ID first.
- `Orcid.affiliations_from` and `Orcid.affiliations` also return `start` (the start date as a
  partial date string, empty when absent), `end` (the end date likewise) and `department`
  (ORCID's `department-name`). The three keys are added to each row, so readers of `name`, `ror` and
  `current` are unchanged.

### Managers, domains and the service

- `AffiliationQuerySet.managers()` in `managers.py`, next to `owners()`: the current owner and
  administrator affiliations. The caller leaves out the person adding (D2).
- `Organization.domains()`: ROR's domains for the organization, from `synced_data["domains"]`. An
  organization that holds a ROR ID and has none fetches its record once and stores it. When ROR
  cannot be asked it returns no domains and stores nothing. Only an organization that holds no ROR
  ID takes its parent's (D3). A ROR ID whose record lists no domains does not.
- `fairdm/contrib/contributors/services/affiliating.py` (new): `class Affiliating`, shaped like
  `Crediting` and built on a person. It is the one place a person's affiliations are changed, used
  by the step now and by FS-047 later. `AffiliationRefused`, whose message is the sentence the person
  reads, sits beside it.

| Method | What it does |
|---|---|
| `has_confirmed_email_at(organization)` | True when one of the person's verified allauth addresses is at one of `organization.domains()`, exactly or as a subdomain, compared in lower case on the whole host |
| `create_organization(name, kind, city, *, department, start, end, primary)` | Creates the organization and the person's affiliation to it of owner type, with the department, the dates and the primary rules of `affiliate`, in one transaction. Refuses with `AffiliationRefused` when `end` is given, because an ended owner affiliation confers no ownership (D15). Returns the organization |
| `affiliate(organization, *, department, start, end, primary)` | Creates the person's affiliation, of member type when `has_confirmed_email_at(organization)` or when `organization.affiliations.managers()` without the person is empty, else pending. Primary when the person has no current affiliation or `primary` is set, and never for one that has ended. Refuses with `AffiliationRefused` when the person already has an affiliation to the organization, whatever its type |
| `end(affiliation)` | Sets Until to the current year and clears primary, making no other primary. `AffiliationRefused` for owner type |
| `remove(affiliation)` | Deletes it. `AffiliationRefused` for owner type |
| `make_primary(affiliation)` | Makes a current affiliation the only primary one |

A ROR organization is added with `Ror().profile(Ror().fetch(ror_id))`: the ID posted is always
fetched, so only ROR's own details ever reach a new organization, and `RegistryUnavailable` becomes
FR-004's "try again". FS-047's way of adding an organization and making its owner is
`create_organization` and that call.

`AffiliationForm.save` in the Contributors forms keeps its own, older rule and is not changed here.

### `fairdm/contrib/contributors/templates/cotton/contributor/tab/`

- `pick.html` gains an optional `icon` input (default `chevron-right`).
- `affiliation_results.html` gains optional `orcid_label` (the ORCID group's heading),
  `pick_icon`, and a `ror` list drawn as a group after the portal's, each row marked New. All are
  absent when the tab draws it, so the tab renders as before.

### `fairdm/contrib/onboarding/`

- `steps.py`: `Step(key="affiliations", label="Where you work", url_name="onboarding:affiliations",
  skippable=False, citable=True)` goes second in `STEPS`, as `docs/developers/reference/onboarding-steps.md`
  names. `about` becomes step 3 and `confirm` step 4.
- `models.py`: `Onboarding.independent`, a `BooleanField(default=False)` with a `verbose_name` and `help_text`, answering "I work at no
  organization" (D10), and its migration `0003_onboarding_independent`.
- `forms.py`: `AffiliationDetailsForm`, fields `type` and `city` (only for an organization added by
  name), `department`, `start`, `end` (`PartialDateField` with `PartialDateInput`, limited to
  today, `clean` comparing `PartialDateField.span` at each date's precision, FR-006) and `main`
  (left out when the person has no current affiliation). Rendered with crispy: required fields
  with an asterisk, the rest explained in help text.
- `picker.py` (new): `affiliation_results(person, query, here)` builds the picker's context. The
  person's ORCID iD is read through `Orcid().identifier_in`, and no ORCID group is offered when it
  returns None. Its organizations the person does not have are listed first, each with the start,
  end and department its record holds in its address, which `stage=details` hands to the form as
  initial values. The portal's organizations start from `affiliation_choices(person)[1]`, narrowed by
  name and other names, with the tab's held-ROR exclusion and its `PORTAL_RESULTS` cap, the ROR IDs
  the portal holds looked up in one query. ROR's results the portal does not hold follow when three
  letters or more are typed, after `count_search(person)`. A ROR failure, `SearchLimitReached`
  included, sets `ror_unavailable` and leaves the rest. The add-by-name row comes last. The rows'
  addresses lead to `stage=details`.
- `views.py`: `AffiliationsStepView(StepView)` at `welcome/where-you-work/`.
  - `GET` with no stage draws the page. `stage=results`, `stage=search` and `stage=details` return
    the picker's parts for htmx.
  - `POST` actions `add`, `primary`, `ended`, `remove`, `independent` and `continue`. Each action
    on an affiliation looks it up with `person=request.user`, so another person's is a 404 (FR-015).
  - `add` runs the form, then `Affiliating`. A ROR pick calls `Ror().profile(Ror().fetch(...))`. Success redirects through `HX-Redirect`. A refused form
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
- `test_contributors/test_managers.py`: `managers()` counts current owners and administrators only.
- `test_contributors/test_models.py`: `Organization.domains()` (own, the parent's only without a ROR ID, none, ROR unreachable stores nothing).
- `test_contributors/test_services/test_affiliating.py`: confirmed email exact and subdomain, `user@evil-example.org` and `user@example.org.evil.net` refused against `example.org`, `User@Mail.Example.ORG` accepted against `Example.org` (the matcher is mutated to a bare `endswith` once and the first case seen to fail), unconfirmed refused, `create_organization` makes its owner, `affiliate` type rules, primary rules, a repeat refused and nothing changed, `end` and `remove` and `make_primary`, owner refusals, department kept.
- `test_contributors/test_services/test_registries.py` also: `Ror.profile` twice for one ROR ID gives one organization, with its aliases and acronyms.
- `test_contributors/test_plugins/`: the tab's steps unchanged, and the results component with
  `ror`, `orcid_label`, `pick_icon` set.
- `test_onboarding/test_forms.py`: the details form's dates, future refused, Until before Since
  refused at each precision, same year accepted, type and city only for a new organization, `main`
  absent for a first affiliation.
- `test_onboarding/test_picker.py`: groups, exclusions, ROR unavailable and past the search limit (the portal's organizations still listed), a ROR organization held under its ID listed as the portal's, a ROR organization found by one of its other names, a person with no valid ORCID iD getting no ORCID group, the add-by-name row.
- `test_onboarding/test_views.py` (a class for the step): add from each source, the type of the new
  affiliation, primary rules, the details of an ORCID pick starting with its dates and department, refusals shown in place with entered values, `independent`, continue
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
