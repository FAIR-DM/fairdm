# Managing

`Managing` is the one class that decides who manages an organization: who may ask to, who decides, and who is a member, an administrator or the owner.

Its refusals are sentences a page can show as they are. A person asking to manage the survey gets either the recorded request or the sentence that says why not.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def start(
:end-before: def route_for(
```

The [contributors guide](../guides/contributors-and-credit.md#managing-organizations) teaches how the routes are used, and the [accounts guide](../guides/accounts-and-profiles.md#the-review-page) how a community manager decides the requests that go to them. The models are in [Affiliation](affiliation.md) and [OrganizationRequest](organization-request.md), and a person's address at an organization is found by {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.confirmed_email_at`.

## The Managing class

{py:class}`Managing(organization, by=None) <fairdm.contributors.services.managing.Managing>` takes the organization and the person acting, `None` when nobody acts. Every method that writes locks the organization's row in a transaction and reads the route again inside it, so two people acting together get one answer. A database constraint that stops a write is a refusal as well.

| Attribute | Type | What it holds |
|---|---|---|
| `organization` | `Organization` | The organization |
| `by` | `Person` or `None` | The person acting |

### {py:meth}`~fairdm.contributors.services.managing.Managing.route_for`

- **Signature**: `route_for(person)`
- **What it does**: Reads the route that decides a request from the person and changes nothing. The first line that fits decides: `manager` when the person has a current owner or administrator affiliation (an ended one does not count), `managers` when the organization has managers (the person's `email` is evidence only and never decides), `domain` when nobody manages the organization and the person has a verified address whose whole host is one of its domains, and `community` otherwise. A verified address on a host beneath a domain, such as `me@mail.example.org` at `example.org`, sends the request to the `community` and is kept as its evidence. It never makes the person owner at once.
- **Accepts**: A `Person`.
- **Returns**: A `Route`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def route_for(
:end-before: def has_waiting_request(
```

### {py:meth}`~fairdm.contributors.services.managing.Managing.has_waiting_request`

- **Signature**: `has_waiting_request(person)`
- **What it does**: Asks whether the person has a pending `OrganizationRequest` for the organization.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def has_waiting_request(
:end-before: def take_control(
```

### {py:meth}`~fairdm.contributors.services.managing.Managing.take_control`

- **Signature**: `take_control(person, position="", note="")`
- **Default**: `position` and `note` are empty.
- **What it does**: Records a request and follows the route. On `domain` the person becomes the owner: an existing affiliation of any type or state is raised, its end date cleared and the higher of its type and owner kept, and the request is recorded approved with the evidence `email-domain`, the address as its detail, `goes_to` `domain` and the person as decider. A request of theirs already waiting is the one decided. On `managers` and `community` a waiting request is recorded with the evidence `email-domain` and the address when the person has one, `word` otherwise. `goes_to` is the route, the position and note are kept, and no affiliation changes. On `manager` it is refused.
- **Accepts**: A `Person`, a position of up to 255 characters and a note.
- **Returns**: The recorded `OrganizationRequest`.
- **Raises**: `ManagingRefused` "You already manage %(organization)s." on the `manager` route, and "You already have a request to manage %(organization)s waiting." when one waits and the route is not `domain`. Nothing is saved.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def take_control(
:end-before: def people_waiting(
```

### {py:meth}`~fairdm.contributors.services.managing.Managing.people_waiting`

- **Signature**: `people_waiting()`
- **What it does**: Collects the current pending affiliations and the waiting requests that go to the managers, each oldest first.
- **Returns**: A `Waiting`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def people_waiting(
:end-before: def list_as_member(
```

### Changing people

These methods act as `by`. Each takes the row as it was read, locks the organization, reads the row again, and refuses it when it is gone, belongs to another organization, is the acting person's own or is the current owner's. The caller decides who may use them. An affiliation must be current, with no end date.

#### {py:meth}`~fairdm.contributors.services.managing.Managing.list_as_member`

- **Signature**: `list_as_member(affiliation)`
- **What it does**: Changes a pending affiliation to member.
- **Returns**: The affiliation.
- **Raises**: `ManagingRefused` "That person is not waiting."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def list_as_member(
:end-before: def decline(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.decline`

- **Signature**: `decline(affiliation)`
- **What it does**: Deletes a pending affiliation.
- **Returns**: `None`.
- **Raises**: `ManagingRefused` "That person is not waiting."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def decline(
:end-before: def make_manager(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.make_manager`

- **Signature**: `make_manager(affiliation)`
- **What it does**: Changes a member's type to administrator.
- **Accepts**: A member whose person `can_sign_in()`.
- **Returns**: The affiliation.
- **Raises**: `ManagingRefused` "Only a member can be made a manager.", and "%(person)s has not joined, so cannot manage anything."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def make_manager(
:end-before: def make_member(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.make_member`

- **Signature**: `make_member(affiliation)`
- **What it does**: Changes an administrator's type to member and keeps the affiliation.
- **Returns**: The affiliation.
- **Raises**: `ManagingRefused` "Only a manager can be made a member."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def make_member(
:end-before: def remove(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.remove`

- **Signature**: `remove(affiliation)`
- **What it does**: Deletes the affiliation of a member or a pending person.
- **Returns**: `None`.
- **Raises**: `ManagingRefused` "Only a member can be removed. Make a manager a member first."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def remove(
:end-before: def hand_over(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.hand_over`

- **Signature**: `hand_over(affiliation)`
- **What it does**: Makes an administrator the owner and the former owner an administrator. `by` has to be the current owner.
- **Returns**: The affiliation.
- **Raises**: `ManagingRefused` "Only the owner can hand over ownership." and "Ownership can only be handed to a manager.", or the sentence of `Organization.transfer_ownership` for a person who has not joined or is deactivated.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def hand_over(
:end-before: def approve_request(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.approve_request`

- **Signature**: `approve_request(request, decider=GoesTo.MANAGERS)`
- **Default**: `decider` is `MANAGERS`, which is what the organization's people page decides. The review page passes `COMMUNITY` through `Reviewing.decide_request`.
- **What it does**: Makes the person the owner when the organization has no current owner and an administrator otherwise. The request records its status, who decided and when.
- **Accepts**: A request that is pending and goes to `decider`, a value of `OrganizationRequest.GoesTo`.
- **Returns**: The request.
- **Raises**: `ManagingRefused` "That request is decided."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def approve_request(
:end-before: def decline_request(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.decline_request`

- **Signature**: `decline_request(request, note="", decider=GoesTo.MANAGERS)`
- **Default**: `note` is empty and `decider` is `MANAGERS`.
- **What it does**: Records the request as declined, with who decided, when and the note. The person gets nothing.
- **Accepts**: A request that is pending and goes to `decider`.
- **Returns**: The request.
- **Raises**: `ManagingRefused` "That request is decided."

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def decline_request(
:end-before: def refused_change(
```

The checks every method shares refuse with these sentences:

| Sentence | When |
|---|---|
| That change was already made by someone else. | The row no longer exists |
| That does not belong to %(organization)s. | The row belongs to another organization |
| You cannot change your own standing. | The row is the acting person's own |
| The owner of %(organization)s cannot be changed here. | The row is the current owner's |
| That change conflicts with one made at the same time. | A database constraint stopped the write |

### Helpers

The methods above are built from these helpers, and a project that adds its own change can call them.

#### {py:meth}`~fairdm.contributors.services.managing.Managing.changing`

- **Signature**: `changing(row)`
- **What it does**: Opens the transaction, applies the shared checks above and reads the row again.
- **Returns**: A context manager that yields the row.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def changing(
:end-before: def holds(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.holds`

- **Signature**: `holds(affiliation, *kinds)`
- **What it does**: Asks whether the affiliation has no end date and its type is one of `kinds`.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def holds(
:end-before: def awaits(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.awaits`

- **Signature**: `awaits(request, decider)`
- **What it does**: Asks whether the request is pending and goes to `decider`.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def awaits(
:end-before: def refuse_unless(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.refuse_unless`

- **Signature**: `refuse_unless(allowed, message)`
- **What it does**: Refuses when `allowed` is false.
- **Returns**: Nothing.
- **Raises**: `ManagingRefused(message)`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def refuse_unless(
:end-before: def raise_affiliation(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.lock`

- **Signature**: `lock()`
- **What it does**: Locks the organization's row until the surrounding transaction ends, so call it inside `transaction.atomic()`.
- **Returns**: Nothing.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def lock(
:end-before: def route_fields(
```

#### {py:meth}`~fairdm.contributors.services.managing.Managing.raise_affiliation`

- **Signature**: `raise_affiliation(person, kind)`
- **What it does**: Gives the person a current affiliation of at least `kind`. An existing one has its end date cleared and keeps the higher type.
- **Returns**: The person's affiliation.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def raise_affiliation(
:end-before: def lock(
```

## {py:class}`~fairdm.contributors.services.managing.Route`

- **Type**: A named tuple.
- **What it does**: Is what `route_for` returns.

| Field | Type | What it holds |
|---|---|---|
| `kind` | `str` | `manager`, `managers`, `domain` or `community` |
| `email` | `str` or `None` | The person's first verified address at one of the organization's domains, an exact one before one beneath a domain |
| `managers` | queryset | The organization's current owner and administrator affiliations |

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def route_fields(
:end-before: def waiting_fields(
```

## {py:class}`~fairdm.contributors.services.managing.Waiting`

- **Type**: A named tuple.
- **What it does**: Is what `people_waiting` returns.

| Field | Type | What it holds |
|---|---|---|
| `affiliations` | list | The current pending affiliations, oldest first |
| `requests` | list | The waiting requests that go to the managers, oldest first |
| `count` | property | `len(affiliations) + len(requests)` |

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def waiting_fields(
:end-before: def people_page_address(
```

## {py:class}`~fairdm.contributors.services.managing.ManagingRefused`

- **Type**: An `Exception`.
- **What it does**: Carries the sentence the person reads, in their language, as its message.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def refused_change(
:end-before: def changing(
```

## {py:class}`~fairdm.contrib.onboarding.organization_views.OrganizationPeopleView`

- **Address**: `manage/organizations/<uuid>/people/`, named `onboarding:organization-people`.
- **What it does**: Draws the people of one organization. The organization is found by its `uuid`, and a missing one is a 404. A visitor is sent to sign in, and a signed-in person for whom `Organization.is_editable_by` is false gets 403.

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

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def people_page_address(
:end-before: def take_control_address(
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

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def take_control_address(
:end-before: def take_control_form(
```

## {py:class}`~fairdm.contrib.onboarding.organization_forms.TakeControlForm`

- **Signature**: `TakeControlForm(data, route=kind)`
- **What it does**: Asks for a `position` (up to 255 characters, optional) and a `note` (optional), and has no `form` tag. On the `domain` route the form has no `note`.
- **Accepts**: `route` is `domain`, `managers` or `community`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def take_control_form(
:end-before: def new_organization_form(
```

## {py:class}`~fairdm.contrib.onboarding.organization_forms.NewOrganizationForm`

- **Signature**: `NewOrganizationForm(data, person=person)`
- **What it does**: Adds an organization with the person as its owner.

| Field | Type | What it takes |
|---|---|---|
| `name` | `CharField` | Refused when the portal holds an organization of that name, whatever its case |
| `parent` | hidden `CharField` | `org:<uuid>` for an organization the portal holds or `ror:<id>` for one the registry lists. Optional |
| `type` | `ChoiceField` | The kind, from `OrganizationType` |
| `city` | `CharField` | Optional |
| `website` | `URLField` | `assume_scheme="https"`, so an address typed without a scheme gets `https://` |
| `profile` | `CharField` | Optional |

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def new_organization_form(
:end-before: def organization_results(
```

The form has four methods.

| Method | Returns |
|---|---|
| `parent_of(value)` | `None` for no parent, the `Organization` for a portal parent or the registry's record for a registry parent. Raises `ValidationError` with the code `invalid` ("Choose the parent again.") for a malformed value, an unknown organization or a registry that does not hold the record, and `unavailable` ("The registry did not answer. Try again in a moment.") when it cannot be asked. A person past the search limit gets the limit's own error |
| `clean_parent()` | `parent_of` of the field, adding nothing |
| `chosen_parent(value=None)` | `{"value", "name"}` of the parent, or `None` when none is chosen or the value names none |
| `save()` | The new `Organization`. A registry parent is added with `Ror().profile` and then the organization through `Affiliating.create_organization`, in one transaction, so a failure keeps neither. Raises `AffiliationRefused` |

## {py:class}`~fairdm.contrib.onboarding.picker.OrganizationPicker`

- **Signature**: `OrganizationPicker(person, query, here="", parent=False)`
- **Default**: `here` is empty and `parent` is `False`.
- **What it does**: Builds the results of the picker that finds an organization to manage. It subclasses `AffiliationPicker`, has no ORCID group, and lists nothing until a name is typed. Each portal row leads to the pick address of its organization and each registry row to the pick address of its registry ID.
- **Accepts**: The signed-in person, what they typed, the address of the page that holds the picker, and whether the rows choose the parent of a new organization.

The picker is drawn by `c-onboarding.organization-results`, and `c-onboarding.affiliation-search` draws its search with `label`, `placeholder` and `organizations=True`. Without them it keeps the where-you-work step's search. Repeated rows are drawn with `c-onboarding.organization-row`, which takes `organization` for the avatar and name, an optional `href` that makes the name a link, a `meta` slot for the line of facts and an `actions` slot.

### {py:meth}`~fairdm.contrib.onboarding.picker.OrganizationPicker.facts_of`

- **Signature**: `facts_of(organization)`
- **What it does**: Writes the line of facts under a portal organization's name: its place, its kind, what it is part of, its registry ID and, unless the rows choose a parent, whether it has managers.
- **Returns**: The facts joined with a dot.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def picker_facts(
:end-before: def picker_address(
```

### {py:meth}`~fairdm.contrib.onboarding.picker.OrganizationPicker.address`

- **Signature**: `address(**picked)`
- **Accepts**: `org`, `ror` or `org_name`.
- **What it does**: Finds the address a row leads to: the new-organization address for a name that matches nothing, the new-organization address with `stage=parent` when the rows choose a parent, and the pick address otherwise.
- **Returns**: The address.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def picker_address(
:end-before: def menu_check(
```

### {py:func}`~fairdm.contrib.onboarding.picker.organization_results`

- **Signature**: `organization_results(person, query, here, parent=False)`
- **What it does**: Builds the context of the picker's results. `portal` holds a dictionary for each portal row with `organization`, `url`, `facts` and `managed` (`None` with `parent=True`), and a name that matches nothing adds `new_row` unless the rows choose a parent.
- **Returns**: The context of `affiliation_results.html`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def organization_results(
:end-before: def new_organization_address(
```

### {py:func}`~fairdm.contrib.onboarding.picker.new_organization_address`

- **Signature**: `new_organization_address()`
- **What it does**: Finds the address of `onboarding:organization-new`, which a name that matches nothing leads to with a `name`.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def new_organization_address(
:end-before: def registry_id_of(
```

### {py:func}`~fairdm.contrib.onboarding.picker.registry_id_of`

- **Signature**: `registry_id_of(organization)`
- **What it does**: Reads the registry ID the organization holds.
- **Returns**: The bare ROR ID, or `None` when it holds none.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def registry_id_of(
:end-before: def picker_facts(
```

## The menu entry

The "Manage an organisation" entry of the Community menu uses `fairdm.menus.is_signed_in(request, **kwargs)` as its `check`, so it is shown to signed-in people only.

```{literalinclude} ../example/reference/managing.py
:language: python
:caption: reference/managing.py
:start-at: def menu_check(
```
