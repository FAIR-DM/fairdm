# Implementation Plan: Take control of an organisation's page and manage its people

**Input**: [spec.md](spec.md), [research.md](research.md), [decisions.md](decisions.md),
[planning-notes.md](planning-notes.md)

## Summary

People take control of an organization's page, and its managers look after who belongs to it. A
new model, `OrganizationRequest`, and a service class, `Managing`, in `fairdm.contrib.contributors`
decide how control is routed and carry out every change to who manages an organization. Four pages
in `fairdm.contrib.onboarding` are ported from the accepted prototype: the page that lists what a
person manages and searches for an organization, the page for taking control, the people page and
the form that adds an organization. The organization picker that the where-you-work step uses is
given a second use. Adding an organization and making its owner stays one service,
`Affiliating.create_organization`, extended with a parent, a website and a description.

## Technical Context

- Django, htmx, Cotton, crispy forms with the daisyUI pack, allauth `EmailAddress`.
- No other repository changes. The rows are `c-list` with `c-contributor.row`. The pages use
  `FairDMTemplateView` and `page_view.html`.
- The prototype's templates, wording and stylesheet rules are the design. Its code is rebuilt on
  what `main` has: see "What already exists" in research.md.

## Constitution Check

- **Established code over custom code.** The picker, `Ror`, `Organization.domains()`,
  `transfer_ownership()`, `AffiliationQuerySet.managers()`, `c-list` and crispy are reused. The
  only new classes are one model, one service and four views with their forms.
- **Cotton components, never `{% include %}`.** The prototype's `org_results.html` partial is not
  ported. Anything repeated becomes a component.
- **No custom authentication.** Not touched.
- **No leading-underscore names, line length 88, no compatibility aliases.** Every task carries
  them.

## Modules

### `fairdm/contrib/contributors/models.py` and migration `0031`

`OrganizationRequest`: `person` (FK to the user model, related name `organization_requests`),
`organization` (FK to `Organization`, related name `manage_requests`), `evidence` (`email-domain`
or `word`), `evidence_detail` (the address), `goes_to` (`managers`, `community`, `domain`),
`position`, `note`, `status` (`pending`, `approved`, `declined`), `created`, `decided_by` (FK,
null), `decided` (null) and `decision_note`. Every field has a `verbose_name` and `help_text`.
A `UniqueConstraint` on `person` and `organization` with the condition `status="pending"` holds
FR-007. Ordered by newest first. Registered in the admin as a read-only listing.

### `fairdm/contrib/contributors/services/affiliating.py`

- `confirmed_email_at(organization)` returns the first verified address of the person's at the
  organization, or None. `has_confirmed_email_at` calls it.
- `create_organization` gains `parent`, `website` and `profile` (a description) and a `kind`
  default. It still makes the owner affiliation in one transaction. A website without a scheme is
  stored with `https://`. The existing callers keep working with the same arguments.

### `fairdm/contrib/contributors/services/managing.py`

`ManagingRefused` (the message is the sentence the person reads) and `Managing(organization)`:

- `route_for(person)` returns a small named result: `kind` (`manager`, `domain`, `managers`,
  `community`), the person's `email` at the organization's domains when there is one and the
  `managers`. The order is the one FR-004 gives.
- `take_control(person, position="", note="")` follows the route. `domain` makes the person owner
  (raising an existing affiliation, never adding a second) and records an approved request decided
  by their email. `managers` and `community` record a waiting request. A person who manages it, or
  who already has a request waiting, is refused.
- `waiting_for(managers)`: the waiting affiliations and the waiting requests addressed to managers,
  and their count.
- `list_as_member(affiliation)`, `decline(affiliation)` (deletes it), `approve_request(request,
  by)`, `decline_request(request, by, note)`, `make_manager(affiliation)`,
  `make_member(affiliation)`, `remove(affiliation)` and `hand_over(affiliation)`. Each takes the
  `by` person where the rule needs them and refuses what the spec forbids: a change to one's own
  row, to the owner's row, making a manager of a member who has not joined, and a hand-over by
  anyone but the owner. `hand_over` calls `Organization.transfer_ownership()` and turns its
  `ValidationError` into `ManagingRefused`. Approving makes the person owner when there is none and
  an administrator otherwise, raising an existing affiliation.

### `fairdm/contrib/onboarding/picker.py`

`OrganizationPicker(AffiliationPicker)`: no ORCID group, no "theirs" group (the person's own
organizations are listed with the others, so they can open one they manage), each portal row's
address asks `organization-pick` for the page for taking control, each registry row asks it to add
the organization first, and `parent=True` makes each row ask the new-organization view for the
chosen-parent fragment. The "new row" leads to the form that adds an organization with the typed
name. The tab's results component is used as it is.

### `fairdm/contrib/onboarding/organization_views.py`, `organization_forms.py`, `urls.py`

- `ManageOrganizationsView` (`manage/organizations/`): the organizations the person manages with
  their standing, the number waiting and the registry identifier, the person's requests, the
  picker and the explanation of how control is decided. Handles `stage=results` for htmx.
- `OrganizationPickView` (`manage/organizations/pick/`): answers a row with `HX-Redirect`. A
  registry row adds the organization with `Ror().profile` first; when the registry does not answer
  the page is shown again with the error.
- `TakeControlView` (`manage/organizations/<uuid>/`): the route for this person, `TakeControlForm`
  (position, and a note when the route needs one) and the decision made by `Managing`.
- `OrganizationPeopleView` (`manage/organizations/<uuid>/people/`): open to managers and community
  managers (`Organization.is_editable_by`), refused to others. One `post` method decides the action
  by name and calls `Managing`; messages come from the service.
- `NewOrganizationView` (`manage/organizations/new/`) with `NewOrganizationForm` (name, kind, city,
  website drawn with `PrependedText(field, "https://")`, description, and a hidden parent that the
  picker fills). The form saves through `Affiliating.create_organization`. A registry parent is
  added with `Ror().profile` in the same save, and an unanswered registry leaves the form with an
  error.
- Menu entry "Manage an organisation" in the Community group of `fairdm/menus.py`, for signed-in
  people.

### Templates and styles

Ported from the prototype to `fairdm/contrib/onboarding/templates/onboarding/organizations/`:
`manage.html`, `take_control.html`, `new.html`, `people.html`, with the rows as `c-list` and
`c-contributor.row`, the mark as `c-contributor.avatar`, the forms through crispy and the repeated
pieces as components under `cotton/onboarding/`. The rules of `onboarding.css` these pages use are
ported into the existing stylesheet only where no utility or component covers them. The overview
page's Manage menu links "Manage members" to the people page.

### Development data

`demo/seed/organization_management.py` and the command `seed_organization_management`: an
organization `regular.user` owns, with a person waiting to be listed as a member, a person asking
to manage it and a manager other than the owner; a ROR-style organization with domains and no
manager, to take control of by email; one with managers and one with no managers and no domains.

### Removed

`OrganizationCreateView`, `OrganizationCreateForm` and their tests, when a search of the tree shows
nothing else reads them (decision D12).

## Tests

Tests are written first and mirror the source tree.

- `tests/test_contrib/test_contributors/test_models.py`: the request's constraint.
- `tests/test_contrib/test_contributors/test_services/test_affiliating.py`: `confirmed_email_at`,
  the parent, the website and the description of `create_organization`.
- `tests/test_contrib/test_contributors/test_services/test_managing.py`: every route, every action,
  every refusal.
- `tests/test_contrib/test_onboarding/test_picker.py`, `test_organization_views.py`,
  `test_organization_forms.py`: access, routes, the redirect, the people page's actions, the form's
  errors and the `https://` rule.
- A mutation check on every template test, at S5.

Pages' wording and design preferences are not tested. The browser check at S5 covers every page at
390 and 1280 pixels.

## Documentation

The users' guide to organizations gains how to take control, who decides, managing people and
adding an organization. The developers' reference describes `Managing` and `OrganizationRequest`.
The glossary gains "manager" (decision D1).

## Risks

- The picker's rows are htmx buttons that swap a fragment. D13 answers how a row opens a page.
- `Organization.domains()` asks the registry once per organization without a stored record. The
  pages call it once per request, and a registry that does not answer gives no domains.
