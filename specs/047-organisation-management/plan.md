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
null), `decided` (null) and `decision_note`. Every field has a `verbose_name` and `help_text`. `decided_by` is `SET_NULL`. One index on
(`organization`, `status`, `goes_to`) serves the people page's query. `OrganizationRequestFactory`
in `fairdm/factories/contributors.py` with a fixture.
A `UniqueConstraint` on `person` and `organization` with the condition `status="pending"` holds
FR-007. Ordered by newest first. 

### `fairdm/contrib/contributors/services/affiliating.py`

- `confirmed_email_at(organization)` returns the first verified address of the person's at the
  organization, or None. `has_confirmed_email_at` calls it.
- `create_organization` gains `parent`, `website` and `profile` (a description) and a `kind`
  default. It still makes the owner affiliation in one transaction. The existing callers keep working with the same arguments.

### `fairdm/contrib/contributors/services/managing.py`

`ManagingRefused` (the message is the sentence the person reads) and `Managing(organization, by)`,
where `by` is the acting person. Every write runs in `transaction.atomic()` after locking the
organization row with `select_for_update()`, then re-reads the route and the owner. An
`IntegrityError` from either constraint becomes `ManagingRefused`. Every method refuses the acting
person's own row and the owner's row, and an affiliation or request that belongs to another
organization. Each method has one precondition:

- `list_as_member`, `decline`: the affiliation is pending.
- `make_manager`: a current member who can sign in (`Person.can_sign_in()`).
- `make_member`: a current administrator.
- `remove`: a member or a pending person.
- `hand_over`: `by` is the current owner and the target is a current administrator.
- `approve_request`, `decline_request`: the request is waiting and goes to managers.

Raising an existing affiliation sets its end date to None and its type to the higher of the two.
Methods:

- `route_for(person)` returns a small named result: `kind` (`manager`, `domain`, `managers`,
  `community`), the person's `email` at the organization's domains when there is one and the
  `managers`. The order is the one FR-004 gives.
- `take_control(person, position="", note="")` follows the route. `domain` makes the person owner
  (raising an existing affiliation, never adding a second) and records an approved request decided
  by their email. `managers` and `community` record a waiting request. A person who manages it, or
  who already has a request waiting, is refused.
- `waiting_for(managers)`: the waiting affiliations and the waiting requests addressed to managers,
  and their count.
- `list_as_member(affiliation)`, `decline(affiliation)` (deletes it), `approve_request(request)`,
  `decline_request(request, note)`, `make_manager(affiliation)`,
  `make_member(affiliation)`, `remove(affiliation)` and `hand_over(affiliation)`. `hand_over` calls `Organization.transfer_ownership()` and turns its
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
- `OrganizationPickView` (`manage/organizations/pick/`): refuses a request without the
  `HX-Request` header with 400. A portal row answers with `HX-Redirect`. A registry row reads the ID
  through `count_search` and `Ror().fetch`, as `ror_record` does, and adds the organization with
  `Ror().profile`. An ID that fetches nothing is a 404, and a registry that does not answer shows
  the picker again with the error. The redirect target is always reversed from the organization's
  uuid.
- `TakeControlView` (`manage/organizations/<uuid>/`): the route for this person, `TakeControlForm`
  (position, and a note when the route needs one) and the decision made by `Managing`.
- `OrganizationPeopleView` (`manage/organizations/<uuid>/people/`): open to managers and community
  managers (`Organization.is_editable_by`), refused to others. One `post` method maps each posted
  action name to exactly one `Managing` method and posts no type value. Every posted affiliation
  and request is fetched with `get_object_or_404(..., organization=self.organization)`. Messages
  come from the service.
- All four views take `LoginRequiredMixin`.
- `NewOrganizationView` (`manage/organizations/new/`) with `NewOrganizationForm` (name, kind, city,
  website drawn with `PrependedText(field, "https://")`, description, and a hidden parent that the
  picker fills). The form saves through `Affiliating.create_organization`. `clean_parent` accepts only
  `org:<uuid of an existing organization>` or `ror:<id>` whose record the registry returns, and
  anything else is a field error, as is a registry that does not answer. A registry parent is added
  with `Ror().profile` and the organization created in one `transaction.atomic()`. The website is a
  plain `URLField`: Django adds `https://` itself.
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

`OrganizationCreateView`, `OrganizationCreateForm`, their export, the import that becomes unused
and their test class (decision D12).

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
