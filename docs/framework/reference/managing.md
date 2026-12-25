# Managing

`Managing` is the one class that decides who manages an organization: who may ask to, who decides, and who is a member, an administrator or the owner. Its refusals are sentences a page can show as they are.

```python
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused

managing = Managing(survey, by=ada)
try:
    request = managing.take_control(ada, position="Librarian")
except ManagingRefused as refused:
    message = str(refused)
```

The [contributors guide](../guides/contributors-and-credit.md#managing-organizations) teaches how the routes are used, and the [accounts guide](../guides/accounts-and-profiles.md#the-review-page) how a community manager decides the requests that go to them. The models are in [Affiliation](affiliation.md) and [OrganizationRequest](organization-request.md), and a person's address at an organization is found by [Affiliating](affiliating.md#confirmed_email_at).

## The Managing class

`Managing(organization, by=None)` takes the organization and the person acting, `None` when nobody acts. Every method that writes locks the organization's row in a transaction and reads the route again inside it, so two people acting together get one answer. A database constraint that stops a write is a refusal as well. See {py:class}`~fairdm.contrib.contributors.services.managing.Managing`.

| Attribute | Type | What it holds |
|---|---|---|
| `organization` | `Organization` | The organization |
| `by` | `Person` or `None` | The person acting |

### route_for

`route_for(person)` returns a `Route` and changes nothing. The first line that fits decides:

| `kind` | When |
|---|---|
| `manager` | The person has a current owner or administrator affiliation. An ended one does not count |
| `managers` | The organization has managers. The person's `email` is evidence only and never decides |
| `domain` | Nobody manages the organization and the person has a verified address at one of its domains |
| `community` | None of the above |

See {py:meth}`~fairdm.contrib.contributors.services.managing.Managing.route_for`.

```python
managing.route_for(ada).kind  # "domain"
```

### has_waiting_request

`has_waiting_request(person)` returns `True` when the person has a pending `OrganizationRequest` for the organization. See {py:meth}`~fairdm.contrib.contributors.services.managing.Managing.has_waiting_request`.

```python
managing.has_waiting_request(ada)
```

### take_control

`take_control(person, position="", note="")` returns the recorded `OrganizationRequest` and follows the route:

| Route | What is saved |
|---|---|
| `domain` | The person becomes the owner. An existing affiliation of any type or state is raised, its end date cleared and the higher of its type and owner kept. The request is recorded approved, with the evidence `email-domain`, the address as its detail, `goes_to` `domain` and the person as decider. A request of theirs already waiting is the one decided |
| `managers`, `community` | A waiting request is recorded with the evidence `email-domain` and the address when the person has one, `word` otherwise. `goes_to` is the route, and the position and note are kept. No affiliation changes |
| `manager` | Refused |

Refused with "You already manage %(organization)s." on the `manager` route, and with "You already have a request to manage %(organization)s waiting." when one waits and the route is not `domain`. Nothing is saved. See {py:meth}`~fairdm.contrib.contributors.services.managing.Managing.take_control`.

```python
managing.take_control(ada, position="Librarian", note="Listed on the staff page")
```

### people_waiting

`people_waiting()` returns a `Waiting`: the current pending affiliations and the waiting requests that go to the managers, each oldest first. See {py:meth}`~fairdm.contrib.contributors.services.managing.Managing.people_waiting`.

```python
managing.people_waiting().count
```

### Changing people

These methods act as `by`. Each takes the row as it was read, locks the organization, reads the row again, and refuses it when it is gone, belongs to another organization, is the acting person's own or is the current owner's. The caller decides who may use them. An affiliation must be current, with no end date.

| Method | The row must be | The result | Refused with |
|---|---|---|---|
| `list_as_member(affiliation)` | A pending affiliation | The type becomes member. Returns the affiliation | That person is not waiting. |
| `decline(affiliation)` | A pending affiliation | The affiliation is deleted. Returns `None` | That person is not waiting. |
| `make_manager(affiliation)` | A member whose person `can_sign_in()` | The type becomes administrator. Returns the affiliation | Only a member can be made a manager. `%(person)s has not joined, so cannot manage anything.` |
| `make_member(affiliation)` | An administrator | The type becomes member, the affiliation kept. Returns it | Only a manager can be made a member. |
| `remove(affiliation)` | A member or a pending person | The affiliation is deleted. Returns `None` | Only a member can be removed. Make a manager a member first. |
| `hand_over(affiliation)` | An administrator, with `by` the current owner | The administrator becomes the owner and the former owner an administrator. Returns the affiliation | Only the owner can hand over ownership. Ownership can only be handed to a manager. The sentence of `Organization.transfer_ownership` for a person who has not joined or is deactivated |
| `approve_request(request, decider=GoesTo.MANAGERS)` | A request that is pending and goes to `decider` | The person becomes the owner when the organization has no current owner and an administrator otherwise. The request records its status, who decided and when. Returns the request | That request is decided. |
| `decline_request(request, note="", decider=GoesTo.MANAGERS)` | A request that is pending and goes to `decider` | The request records declined, who decided, when and the note. The person gets nothing. Returns the request | That request is decided. |

`decider` is a value of `OrganizationRequest.GoesTo`. The default `MANAGERS` is what the organization's people page decides, and the review page passes `COMMUNITY` through `Reviewing.decide_request`.

The checks every method shares refuse with these sentences:

| Sentence | When |
|---|---|
| That change was already made by someone else. | The row no longer exists |
| That does not belong to %(organization)s. | The row belongs to another organization |
| You cannot change your own standing. | The row is the acting person's own |
| The owner of %(organization)s cannot be changed here. | The row is the current owner's |
| That change conflicts with one made at the same time. | A database constraint stopped the write |

```python
managing = Managing(survey, by=owner)
managing.list_as_member(pending_affiliation)
managing.hand_over(administrator_affiliation)
```

### Helpers

| Method | Returns |
|---|---|
| `changing(row)` | A context manager that opens the transaction, applies the shared checks above and yields the row read again |
| `holds(affiliation, *kinds)` | `True` when the affiliation has no end date and its type is one of `kinds` |
| `awaits(request, decider)` | `True` when the request is pending and goes to `decider` |
| `refuse_unless(allowed, message)` | Nothing, or raises `ManagingRefused(message)` when `allowed` is false |
| `lock()` | Nothing. Locks the organization's row until the surrounding transaction ends, so call it inside `transaction.atomic()` |
| `raise_affiliation(person, kind)` | The person's affiliation, current and of at least `kind`. An existing one has its end date cleared and keeps the higher type |

## Route

`Route` is a named tuple returned by `route_for`. See {py:class}`~fairdm.contrib.contributors.services.managing.Route`.

| Field | Type | What it holds |
|---|---|---|
| `kind` | `str` | `manager`, `managers`, `domain` or `community` |
| `email` | `str` or `None` | The person's first verified address at the organization's domains |
| `managers` | queryset | The organization's current owner and administrator affiliations |

## Waiting

`Waiting` is a named tuple returned by `people_waiting`. See {py:class}`~fairdm.contrib.contributors.services.managing.Waiting`.

| Field | Type | What it holds |
|---|---|---|
| `affiliations` | list | The current pending affiliations, oldest first |
| `requests` | list | The waiting requests that go to the managers, oldest first |
| `count` | property | `len(affiliations) + len(requests)` |

## ManagingRefused

`ManagingRefused` is an `Exception` whose message is the sentence the person reads, in their language. See {py:class}`~fairdm.contrib.contributors.services.managing.ManagingRefused`.

```python
try:
    managing.make_member(owner_affiliation)
except ManagingRefused as refused:
    str(refused)  # "You cannot change your own standing."
```

## OrganizationPeopleView

`OrganizationPeopleView` draws the people of one organization at `manage/organizations/<uuid>/people/`, named `onboarding:organization-people`. The organization is found by its `uuid`, and a missing one is a 404. A visitor is sent to sign in, and a signed-in person for whom `Organization.is_editable_by` is false gets 403. See {py:class}`~fairdm.contrib.onboarding.organization_views.OrganizationPeopleView`.

The page posts one `action` with the primary key of the row, an affiliation as `aff` or a request as `req`. The row is fetched among the organization's own, so another organization's row is a 404, and an unknown `action` redirects to the page. A change that is made shows its message as a success and a `ManagingRefused` shows its sentence as an error. Either way the page redirects to itself.

| `action` | Field | `Managing` method | Message on success |
|---|---|---|---|
| `list-join` | `aff` | `list_as_member` | %(person)s is listed as a member. |
| `decline-join` | `aff` | `decline` | %(person)s is not listed. |
| `make-member` | `aff` | `make_member` | %(person)s is now a member. |
| `make-manager` | `aff` | `make_manager` | %(person)s is now a manager. |
| `transfer` | `aff` | `hand_over` | %(person)s now owns the page. |
| `remove` | `aff` | `remove` | %(person)s is no longer listed. |
| `approve-manage` | `req` | `approve_request` | %(person)s can now manage %(organization)s's page. |
| `decline-manage` | `req` | `decline_request` | %(person)s's request is declined. |

The hand-over button is drawn only for the current owner, and a transfer posted by anyone else is refused by `hand_over`. Rows are drawn with `c-onboarding.person-row`, which takes `person` for the avatar, `name`, a `meta` slot for the line of facts, an `actions` slot for the buttons and the default slot for anything beneath.

```python
from django.urls import reverse

reverse("onboarding:organization-people", kwargs={"uuid": survey.uuid})
```

## Views before the people page

These four views all require sign-in.

| View | Address | Name | What it does |
|---|---|---|---|
| `ManageOrganizationsView` | `manage/organizations/` | `onboarding:organization-manage` | Lists what the person manages with `people_waiting().count`, their requests and the picker. `stage=results` answers with the picker's results alone |
| `OrganizationPickView` | `manage/organizations/pick/` | `onboarding:organization-pick` | Reads `org` (a portal uuid) or `ror` (a registry ID) and answers an htmx request with `HX-Redirect` to the take-control page. A registry ID is fetched through `count_search` and `Ror().fetch`, and added with `Ror().profile`. A request without `HX-Request` is a 400, a malformed or unknown ID a 404, and a registry that does not answer shows the picker again with `retry` |
| `NewOrganizationView` | `manage/organizations/new/` | `onboarding:organization-new` | Adds an organization from `NewOrganizationForm` and redirects to its people page with a success message. `?name=` fills in the name. `stage=results` and `stage=search` answer with the parent picker's results and search, and `stage=parent` with the parent a row chose, held in the hidden `parent` field with a link (`data-parent-change`) to choose again, or the picker with `retry` when the registry cannot give it |
| `TakeControlView` | `manage/organizations/<uuid>/` | `onboarding:organization-take-control` | Reads `Managing.route_for` for the person and posts `TakeControlForm` to `Managing.take_control` |

`new/` is routed before `<uuid>/`, so `new` is never read as a uuid.

```python
reverse("onboarding:organization-take-control", kwargs={"uuid": survey.uuid})
```

## TakeControlForm

`TakeControlForm(data, route=kind)` has a `position` (up to 255 characters, optional) and a `note` (optional), and no `form` tag. `route` is `domain`, `managers` or `community`, and on `domain` the form has no `note`. See {py:class}`~fairdm.contrib.onboarding.organization_forms.TakeControlForm`.

```python
from fairdm.contrib.onboarding.organization_forms import TakeControlForm

list(TakeControlForm(route="domain").fields)  # ["position"]
```

## NewOrganizationForm

`NewOrganizationForm(data, person=person)` adds an organization with the person as its owner. See {py:class}`~fairdm.contrib.onboarding.organization_forms.NewOrganizationForm`.

| Field | Type | What it takes |
|---|---|---|
| `name` | `CharField` | Refused when the portal holds an organization of that name, whatever its case |
| `parent` | hidden `CharField` | `org:<uuid>` for an organization the portal holds or `ror:<id>` for one the registry lists. Optional |
| `type` | `ChoiceField` | The kind, from `OrganizationType` |
| `city` | `CharField` | Optional |
| `website` | `URLField` | `assume_scheme="https"`, so an address typed without a scheme gets `https://` |
| `profile` | `CharField` | Optional |

| Method | Returns |
|---|---|
| `parent_of(value)` | `None` for no parent, the `Organization` for a portal parent or the registry's record for a registry parent. Raises `ValidationError` with the code `invalid` ("Choose the parent again.") for a malformed value, an unknown organization or a registry that does not hold the record, and `unavailable` ("The registry did not answer. Try again in a moment.") when it cannot be asked. A person past the search limit gets the limit's own error |
| `clean_parent()` | `parent_of` of the field, adding nothing |
| `chosen_parent(value=None)` | `{"value", "name"}` of the parent, or `None` when none is chosen or the value names none |
| `save()` | The new `Organization`. A registry parent is added with `Ror().profile` and then the organization through `Affiliating.create_organization`, in one transaction, so a failure keeps neither. Raises `AffiliationRefused` |

```python
form = NewOrganizationForm(
    {"name": "Geological Survey", "type": "other"}, person=ada
)
```

## OrganizationPicker

`OrganizationPicker` subclasses `AffiliationPicker`. It has no ORCID group and lists nothing until a name is typed. `portal` holds the portal's matches, the person's own among them, as dictionaries with `organization`, `url`, `facts` (place, kind, what it is part of, its other names and whether it has managers) and `managed` (`None` with `parent=True`). See {py:class}`~fairdm.contrib.onboarding.picker.OrganizationPicker`.

| Name | What it does |
|---|---|
| `organization_results(person, query, here, parent=False)` | Builds the context of the picker's results: the portal's matches, the registry's and, for a name that matches nothing, `new_row`. With `parent=True` each row leads to the new-organization address with `stage=parent` and a `parent` of `org:<uuid>` or `ror:<id>` |
| `new_organization_address()` | The address of `onboarding:organization-new`, which a name that matches nothing leads to with a `name` |
| `registry_id_of(organization)` | The organization's registry ID, or `None` when it holds none |

The picker is drawn by `c-onboarding.organization-results`, and `c-onboarding.affiliation-search` draws its search with `label`, `placeholder` and `organizations=True`. Without them it keeps the where-you-work step's search. Repeated rows are drawn with `c-onboarding.organization-row`, which takes `organization` for the avatar and name, an optional `href` that makes the name a link, a `meta` slot for the line of facts and an `actions` slot.

## The menu entry

The "Manage an organisation" entry of the Community menu uses `fairdm.menus.is_signed_in(request, **kwargs)` as its `check`, so it is shown to signed-in people only.

```python
from fairdm.menus import is_signed_in

is_signed_in(request)
```
