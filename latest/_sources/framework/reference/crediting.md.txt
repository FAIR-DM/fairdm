# Crediting

`Crediting` is the one class that adds, changes and removes the credits on a project, dataset, sample or measurement. It refuses every change that would leave the record with nobody who can manage it.

A credit is made with `credit`, which lists a contributor if they are not listed yet and gives them roles, as the loans app does when a loan is approved.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def start(
:end-before: def add(
```

The methods below make, change and remove [a credit](../guides/contributors-and-credit.md#crediting-a-contributor).

## The Crediting class

`Crediting(record)` takes a record of any registered type. A sample or measurement held as its base class is credited as its real type, so `Crediting(Sample.objects.get(pk=pk))` and `Crediting(sedimentsample)` change the same rows. Every method that changes a credit runs inside {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.locked`.

| Attribute | Type | What it holds |
|---|---|---|
| `record` | model instance | The record, as its real type |

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.add`

- **Signature**: `add(contributor, *, organization=None)`
- **Default**: `organization` is `None`.
- **What it does**: Lists the contributor last among their kind. A person starts at `ContributionLevel.VIEW` and an organization at no level. A person given `organization` is credited from it, and the organization is listed on the record if it is not already.
- **Accepts**: A `Person` or an `Organization`. `organization` is ignored for an organization.
- **Returns**: The new `Contribution`.
- **Raises**: `duplicate`, `superuser` and `anonymous`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def add(
:end-before: def credit(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credit`

- **Signature**: `credit(contributor, *, roles=(), organization=None)`
- **Default**: `roles` is empty and `organization` is `None`.
- **What it does**: Gives the contributor roles. A contributor already listed keeps their level, organization and place, and only gains the roles. Anyone else is listed with `add` first.
- **Accepts**: `roles` are the URIs of contributor role concepts.
- **Returns**: The contribution, new or already there.
- **Raises**: `role_not_offered`, and the codes of `add`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def credit(
:end-before: def update(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.update`

- **Signature**: `update(contribution, *, roles, level=None, organization=UNCHANGED)`
- **Default**: `level` is `None`, which leaves it, and `organization` is `UNCHANGED`, which leaves it.
- **What it does**: Replaces the roles the contribution holds, and sets the level and the organization when they are given. `level` and `organization` are ignored for an organization.
- **Accepts**: `roles` are role concepts. `level` is a `ContributionLevel` for a person. `organization` is an `Organization`, or `None` for no organization.
- **Returns**: Nothing.
- **Raises**: `role_not_offered`, `below_inherited` and `last_manager`, all together in `error_list` when several apply.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def update(
:end-before: def remove(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.remove`

- **Signature**: `remove(contribution)`
- **What it does**: Deletes the credit and the level it held.
- **Accepts**: A `Contribution` on the record.
- **Returns**: Nothing.
- **Raises**: `credited_from` and `last_manager`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def remove(
:end-before: def move(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.move`

- **Signature**: `move(contribution, direction)`
- **What it does**: Moves a credit one place earlier or later among the credits of its kind, so people move among people and organizations among organizations. The first moving earlier and the last moving later change nothing.
- **Accepts**: `direction` is `"up"` for earlier or `"down"` for later.
- **Returns**: Nothing.
- **Raises**: `direction` and `not_listed`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def move(
:end-before: def make_creator(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.make_creator`

- **Signature**: `make_creator(user, *, roles=())`
- **Default**: `roles` is empty.
- **What it does**: Lists the person who made the record at `ContributionLevel.MANAGE`. For a superuser it does nothing. The `roles` it adds are not checked against the type's offered roles.
- **Accepts**: The person who made the record, and role URIs.
- **Returns**: Their contribution, or `None` for a superuser.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def make_creator(
:end-before: def offered_roles(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.offered_roles`

- **Signature**: `offered_roles()`
- **What it does**: Reads the roles the record's `CONTRIBUTOR_ROLES` names.
- **Returns**: The role concepts, in that collection's order.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def offered_roles(
:end-before: def credited_from(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credited_from`

- **Signature**: `credited_from()`
- **What it does**: Groups the people credited from an organization on this record.
- **Returns**: A dictionary from an organization's id to the people credited from it, in their order.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def credited_from(
:end-before: def list_organization(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.list_organization`

- **Signature**: `list_organization(organization)`
- **What it does**: Lists the organization with `add` unless it already is listed.
- **Accepts**: An `Organization`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def list_organization(
:end-before: def would_leave_no_manager(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.would_leave_no_manager`

- **Signature**: `would_leave_no_manager(contribution, level=None)`
- **What it does**: Asks whether removing the contribution, or giving it a `level` below manage, takes the record from one person who counts as able to manage it to none. A record that has no manager already may lose or raise anyone.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def would_leave_no_manager(
:end-before: def last_manager_refusal(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.last_manager_refusal`

- **Signature**: `last_manager_refusal(contribution)`
- **What it does**: Builds the refusal for the person who must stay.
- **Returns**: The `ValidationError` of code `last_manager`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def last_manager_refusal(
:end-before: def locked(
```

### {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.locked`

- **Signature**: `locked()`
- **What it does**: Opens one transaction and holds the record's row for its length, so two changes to one record wait for each other. A private record is found too. Read the record's contributors only inside the block.
- **Returns**: A context manager.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def locked(
:end-before: def unchanged(
```

### UNCHANGED

- **Type**: A marker value.
- **What it does**: Is the value of `organization` that leaves it as it is in `update`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def unchanged(
:end-before: def error_codes(
```

## Error codes

Every refusal is a `ValidationError` with a code, and nothing is saved when one is raised. When several apply to one `update`, the error holds them all in `error_list`.

| Code | Raised by | When | Message |
|---|---|---|---|
| `anonymous` | `add`, `credit` | The contributor is the placeholder account that stands for every visitor | The account that stands for visitors cannot be a contributor. |
| `credited_from` | `remove` | The credit is an organization that people on the record are credited from | `%(name)s cannot be removed while %(names)s are credited from it.` |
| `below_inherited` | `update` | `level` is below what the person holds from a record above | They hold “%(level)s” from the %(kind)s above, and it cannot be lowered here. |
| `direction` | `move` | `direction` is neither `"up"` nor `"down"` | Choose to move earlier or later. |
| `duplicate` | `add` | The contributor is already listed | `%(name)s is already a contributor on this record.` |
| `last_manager` | `update`, `remove` | The change leaves nobody able to manage the record | `%(name)s is the only person who can manage this %(kind)s. Give someone else “Can manage” first.` |
| `not_listed` | `move` | The credit is not on this record | This contributor is not listed on this record. |
| `role_not_offered` | `credit`, `update` | A role is not one the record's type offers | Choose from the roles offered for this kind of record. |
| `superuser` | `add`, `credit` | The contributor is a superuser | `%(name)s is a superuser, and a superuser cannot be a contributor.` |

The `credited_from` error carries `name`, `names` and `people` in its `params`, and `people` holds the contributors. The `last_manager` error carries `name` and `kind`, and `below_inherited` carries `level`, `kind` and `source`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def error_codes(
:end-before: def ordering(
```

## Ordering and citation

A record lists its people in one order and its organizations in another. `Contribution.objects.for_entity(record).people()` and `.organizations()` read the two lists, each by `order` then `pk`. `Contribution.objects.cited()` leaves out the credits whose `in_citation` is false, in citations, their downloads and the creator lists of a record's metadata.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def ordering(
:end-before: def tab_addresses(
```

## The Contributors tab

{py:class}`ContributionList <fairdm.contrib.contributors.plugins.tab.ContributionList>` is the plugin behind the **Contributors** tab. It is registered against `Project`, `Dataset`, `Sample` and `Measurement`, with the label "Contributors", the icon `users`, the path `contributors` and order `150`. Registered sample and measurement types inherit it.

The tab is one page, `contributors/tab/page.html`, whose body is the cotton component `c-contributor.tab.region`. Every change answers with that region drawn again. The views share `ContributorsBase`, which opens only when the record's overview would. A view that changes anything answers 403 to a signed-in person who cannot manage the record, and sends a visitor to sign in.

| Class | `name` | Path under the tab | Methods | What it does |
|---|---|---|---|---|
| `ContributionList` | `contribution-list` | `contributors` | GET | The two lists, and for a manager the people who hold access from a record above |
| `AddPerson` | `add-person` | `add-person` | GET | The sheet's search of the portal's people and the registries |
| `AddPersonStep` | `add-person-step` | `add-person/details` | GET, POST | The later steps: who they are, their affiliation, their roles. A POST adds the person |
| `AddOrganization` | `add-organization` | `add-organization` | GET, POST | The organization sheet and its steps. A POST lists the organization |
| `EditCredit` | `edit` | `<int:pk>/edit` | GET, POST | Sets a contributor's roles, and for a person the affiliation and the level |
| `CreditOrganization` | `credit-organization` | `organization/<int:pk>/roles` | GET, POST | Gives an organization that is only someone's affiliation roles of its own |
| `RemoveCredit` | `remove` | `<int:pk>/remove` | POST | Removes a contributor and answers with an Undo |
| `UndoRemove` | `undo` | `undo` | POST | Puts a removed contributor back from the signed token in `undo`, valid for 300 seconds |
| `Reorder` | `reorder` | `reorder` | GET, POST | Saves the order of the people and which of them the citation names |

The plugin's `reverse` prefixes an extra view's name with the plugin's own:

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def tab_addresses(
:end-before: def level_choices(
```

Everyone added to a record whose type offers the role holds Project Member, ticked and locked in the roles field. A registry search counts against the [search limit](orcid-and-ror-lookups.md#limits). A registry that cannot be reached, or a person who has searched too often, is told so in the step and nothing is added.

### Tab helpers

A project that builds a step of its own on the tab can call the helpers the views use.

### {py:func}`~fairdm.contrib.contributors.plugins.shared.level_choices`

- **Signature**: `level_choices(record, floor=None)`
- **Default**: `floor` is `None`.
- **What it does**: Lists the three levels as the edit page draws them. A level below `floor` is disabled.
- **Returns**: One item for each level, with `value`, `label`, `hint` and `disabled`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def level_choices(
:end-before: def role_by_slug(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_base.role_by_slug`

- **Signature**: `role_by_slug(slug)`
- **Returns**: The contributor role with that slug, or `None`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def role_by_slug(
:end-before: def first_name_of(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_base.first_name_of`

- **Signature**: `first_name_of(person, new_name=None)`
- **Default**: `new_name` is `None`.
- **What it does**: Reads the first of a person's given names.
- **Returns**: The first given name, or the family name when there are none.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def first_name_of(
:end-before: def initials_of(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_base.initials_of`

- **Signature**: `initials_of(record, organization=False)`
- **Default**: `organization` is `False`.
- **What it does**: Works out the initials an avatar shows for a registry record.
- **Returns**: The initials as a string.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def initials_of(
:end-before: def affiliation_choices(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_base.affiliation_choices`

- **Signature**: `affiliation_choices(person)`
- **What it does**: Splits the organizations into the ones on the person's profile and the rest.
- **Returns**: `(theirs, others)`: the organizations on the person's profile, current first, and every other organization by name.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def affiliation_choices(
:end-before: def split_name(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_people.split_name`

- **Signature**: `split_name(typed)`
- **What it does**: Splits a name typed whole, the last word being the family name.
- **Returns**: A dictionary with `first_name` and `last_name`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def split_name(
:end-before: def portal_organization(
```

### {py:func}`~fairdm.contrib.contributors.plugins.tab_people.portal_organization`

- **Signature**: `portal_organization(entry)`
- **What it does**: Finds the portal's organization for one picked from ROR, by ROR ID and then by name, and makes it when neither matches.
- **Accepts**: A dictionary with the organization's `name` and `ror`.
- **Returns**: The `Organization`.

```{literalinclude} ../example/reference/crediting.py
:language: python
:caption: reference/crediting.py
:start-at: def portal_organization(
```
