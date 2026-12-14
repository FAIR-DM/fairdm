# Managing

This page lists `Managing`, the one place that decides who manages an organization, and the results it returns. It does not cover the `Affiliation` and `OrganizationRequest` models, which are in [Affiliation](affiliation.md) and [OrganizationRequest](organization-request.md), or how a person's email address at an organization is found, which is in [Affiliating](affiliating.md).

## The Managing class

`Managing(organization, by=None)` is in `fairdm.contrib.contributors.services.managing`. `organization` is the organization and `by` the person acting, none when nobody acts. A refusal is a `ManagingRefused`, an exception whose message is the sentence the person reads, so a page can show it as it is. Every method that writes locks the organization's row in a transaction and reads the route again inside it, so two people acting together get one answer, and a database constraint that stops a write is a refusal as well.

| Method | Returns | What it does |
|---|---|---|
| `route_for(person)` | `Route` | Says where the person's wish to manage the organization goes. It does not change anything |
| `take_control(person, position='', note='')` | `OrganizationRequest` | Follows the route: makes the person the owner or records a waiting request. Raises `ManagingRefused`, saving nothing, when the person already manages the organization or already has a request waiting for it |
| `people_waiting()` | `Waiting` | Returns what waits for the organization's managers to decide |
| `has_waiting_request(person)` | `bool` | True when the person has a waiting request to manage the organization |
| `list_as_member(affiliation)` | `Affiliation` | Makes a waiting person a member |
| `decline(affiliation)` | `None` | Deletes a waiting person's affiliation |
| `approve_request(request, decider=GoesTo.MANAGERS)` | `OrganizationRequest` | Approves a request to manage and raises the person |
| `decline_request(request, note='', decider=GoesTo.MANAGERS)` | `OrganizationRequest` | Declines a request to manage, saving the note for the person |
| `make_manager(affiliation)` | `Affiliation` | Makes a member an administrator |
| `make_member(affiliation)` | `Affiliation` | Makes an administrator a member |
| `remove(affiliation)` | `None` | Deletes a member's or a waiting person's affiliation |
| `hand_over(affiliation)` | `Affiliation` | Makes an administrator the owner and the owner an administrator |

## The route

`route_for` decides by the first line that fits:

| `kind` | When |
|---|---|
| `manager` | The person is a {term}`manager`: they have a current owner or administrator affiliation. An ended one does not count |
| `managers` | The organization has managers. The person's `email` is carried as evidence and never decides |
| `domain` | Nobody manages the organization and the person has a verified address at one of its domains |
| `community` | None of the above |

`Route` is a named tuple of `kind`, `email` (the person's first verified address at the organization's domains, or `None`) and `managers` (the organization's current owner and administrator affiliations, from `AffiliationQuerySet.managers()`). The address is found by `Affiliating.confirmed_email_at`, so the domains are those of `Organization.domains()`.

## Taking control

`take_control` follows the route:

- `domain`: the person becomes the owner. An existing affiliation of any type or state is raised, its end date cleared and the higher of its type and owner kept, and none is added. The request is recorded as approved, with the evidence `email-domain`, the address as its detail, `goes_to` `domain`, and decided now by the person.
- `managers` and `community`: a waiting request is recorded, with the evidence `email-domain` and the address when the person has one and `word` otherwise. `goes_to` is `managers` or `community`, and the position and note are kept. No affiliation changes.
- `manager`: refused.

```python
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused

managing = Managing(organization, by=person)
try:
    request = managing.take_control(person, position="Librarian")
except ManagingRefused as refused:
    message = str(refused)
```

## What waits

`people_waiting()` returns a `Waiting` named tuple: `affiliations`, the organization's current pending affiliations, and `requests`, its waiting requests that go to the managers, each oldest first. Its `count` property is both together.

## Looking after people

These methods act as `by`, the person given to `Managing`. Each takes the affiliation or request as it was read, locks the organization, reads the row again and refuses with a `ManagingRefused` when it is gone. They check only what is named here, so the caller decides who may use them: the people page lets a manager and a community manager use every method but `hand_over`.

Every method refuses:

- a row of another organization,
- the acting person's own row, and
- the owner's row. The owner is never removed or made a member.

Each method then has one precondition. An affiliation must be current, with no end date.

| Method | The row must be | The result |
|---|---|---|
| `list_as_member` | A pending affiliation | The type becomes member |
| `decline` | A pending affiliation | The affiliation is deleted |
| `make_manager` | A member whose person `Person.can_sign_in()`. A profile made with `Person.objects.create_unclaimed` cannot | The type becomes administrator |
| `make_member` | An administrator | The type becomes member and the affiliation is kept |
| `remove` | A member or a pending person | The affiliation is deleted |
| `hand_over` | An administrator, and `by` is the current owner | The administrator becomes the owner and the former owner an administrator, in one step |
| `approve_request`, `decline_request` | A request that is pending and goes to `decider` | The request records its status, who decided it and when, and for a decline the note |

`hand_over` calls `Organization.transfer_ownership`, so a person who has not joined or whose account is deactivated is refused with that method's sentence.

Approving makes the person the owner when the organization has no current owner and an administrator otherwise. An existing affiliation of any type or state is raised, its end date cleared and the higher of its type and the new one kept, and none is added. Declining a request gives the person nothing.

`decider` is a value of `OrganizationRequest.GoesTo` and names who is deciding. It defaults to `MANAGERS`, so the organization's own people page decides only the requests that go to its managers. The review page for community managers passes `COMMUNITY` through `Reviewing.decide_request`. A request that goes to another decider is refused with "That request is decided.", as is a second decision, and nothing changes.

```python
managing = Managing(organization, by=owner)
managing.list_as_member(pending_affiliation)
managing.hand_over(administrator_affiliation)
```

## The people page

`OrganizationPeopleView` in `fairdm.contrib.onboarding.organization_views` draws the people of one organization at `manage/organizations/<uuid>/people/`, named `onboarding:organization-people`. The organization is found by its `uuid`, and a missing one is a 404. A visitor is sent to sign in, and a signed-in person for whom `Organization.is_editable_by` is false gets a 403.

The page posts one `action` with the primary key of the row it acts on, an affiliation as `aff` or a request as `req`. The row is fetched among the organization's own, so another organization's row is a 404. The page posts no membership type.

| `action` | Field | `Managing` method |
|---|---|---|
| `list-join` | `aff` | `list_as_member` |
| `decline-join` | `aff` | `decline` |
| `make-member` | `aff` | `make_member` |
| `make-manager` | `aff` | `make_manager` |
| `transfer` | `aff` | `hand_over` |
| `remove` | `aff` | `remove` |
| `approve-manage` | `req` | `approve_request` |
| `decline-manage` | `req` | `decline_request` |

A change that is made shows a success message. A `ManagingRefused` shows its sentence as an error. Either way the page redirects to itself. The hand-over button is drawn only for the organization's current owner, and a transfer posted by anyone else is refused by `hand_over`.

The rows are drawn with the `c-onboarding.person-row` component: a `person` for the avatar, a `name`, a `meta` slot for the line of facts, an `actions` slot for the buttons, and the default slot for anything beneath.

## The pages that lead to the people page

`fairdm.contrib.onboarding.organization_views` holds four views in front of it. All take `LoginRequiredMixin`.

| View | Address | Name | What it does |
|---|---|---|---|
| `ManageOrganizationsView` | `manage/organizations/` | `onboarding:organization-manage` | Lists what the person manages with `people_waiting().count`, their requests, and the picker. `stage=results` answers with the picker's results alone. |
| `OrganizationPickView` | `manage/organizations/pick/` | `onboarding:organization-pick` | Reads `org` (a portal uuid) or `ror` (a registry ID) and answers an htmx request with `HX-Redirect` to the take-control page. A registry ID is fetched through `count_search` and `Ror().fetch`, and added with `Ror().profile`. A request without `HX-Request` is a 400, a malformed or unknown ID a 404, and a registry that does not answer shows the picker again with `retry`. |
| `NewOrganizationView` | `manage/organizations/new/` | `onboarding:organization-new` | Adds an organization from `NewOrganizationForm` and redirects to its people page with a success message. `?name=` fills in the name. `stage=results` and `stage=search` answer with the parent picker's results and the picker, and `stage=parent` with the parent a row chose, held in a hidden `parent` field with a link to choose again (`data-parent-change`), or the picker again with `retry` when the registry cannot give it. It is routed before `manage/organizations/<uuid>/`, so `new` is never read as a uuid. |
| `TakeControlView` | `manage/organizations/<uuid>/` | `onboarding:organization-take-control` | Reads `Managing.route_for` for the person and posts `TakeControlForm` (position, and a note on every route but `domain`) to `Managing.take_control`. |

`OrganizationPicker` in `fairdm.contrib.onboarding.picker` subclasses `AffiliationPicker`. It has no ORCID group and lists nothing until a name is typed. The portal's matches, the person's own among them, are in `portal`: a dictionary for each with its `organization`, `url`, `facts` (place, kind, what it is part of, its other names and whether it has managers) and `managed` (None with `parent=True`). `c-onboarding.organization-results` draws them, and `c-onboarding.affiliation-search` draws the search with `label`, `placeholder` and `organizations=True`; without them it keeps the where-you-work step's search. With `parent=True` each row leads to the new-organization address with `stage=parent` and a `parent` of `org:<uuid>` or `ror:<id>`. `new_organization_address()` returns the address of `onboarding:organization-new`, which a name that matches nothing leads to with a `name`.

Repeated rows are drawn with `c-onboarding.organization-row`: an `organization` for the avatar and name, an optional `href` that makes the name a link, a `meta` slot for the line of facts and an `actions` slot.

`organization_results(person, query, here, parent=False)` in `fairdm.contrib.onboarding.picker` builds the context of the picker's results: the portal's matches, the registry's and, for a name that matches nothing, `new_row`. `registry_id_of(organization)` in `organization_views` returns the organization's registry ID, or `None` when it holds none.

## Adding an organization

`NewOrganizationForm(data, person=person)` in `fairdm.contrib.onboarding.organization_forms` takes a `name` (refused when the portal holds an organization of that name, whatever its case), a `type` (the kind, from `OrganizationType`), a `city`, a `website`, a `profile` and a hidden `parent`. The website is a plain `URLField` with `assume_scheme="https"`, so Django adds `https://` to an address typed without a scheme, and the page draws the prefix with crispy's `PrependedText`.

The parent is `org:<uuid>` for an organization the portal holds or `ror:<id>` for one the registry lists. `parent_of(value)` reads it and returns `None`, the organization, or the registry's record, and raises a `ValidationError` for a malformed value, an unknown organization, a registry that does not hold the record, a registry that cannot be asked or a person past the search limit. `clean_parent` uses it and adds nothing. `chosen_parent(value)` returns the parent's `value` and `name` for showing it, or `None`.

`save()` adds a registry parent with `Ror().profile` and then the organization through `Affiliating.create_organization`, inside one `transaction.atomic()`: when the second fails, the first is not kept. The person is the organization's owner.

The "Manage an organisation" entry in the Community menu uses `is_signed_in(request, **kwargs)` from `fairdm.menus` as its `check`, so the entry is shown to signed-in people only. It returns whether the request's user is signed in.
