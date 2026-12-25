# Crediting

`Crediting` is the one class that adds, changes and removes the credits on a project, dataset, sample or measurement. It refuses every change that would leave the record with nobody who can manage it.

```python
from loans.models import Loan
from sediments.models import SedimentSample

from fairdm.contrib.contributors.services.crediting import Crediting

sample = SedimentSample.objects.get(core_number="C-14")
crediting = Crediting(sample)
crediting.credit(archivist, roles=["https://w3id.org/fairdm/vocabularies/contributor-roles/storage"])
```

The [contributors guide](../guides/contributors-and-credit.md#crediting-a-contributor) teaches how a credit is made. This page lists what the class offers.

## The Crediting class

`Crediting(record)` takes a record of any registered type. A sample or measurement held as its base class is credited as its real type, so `Crediting(Sample.objects.get(pk=pk))` and `Crediting(sedimentsample)` change the same rows. Every method that changes a credit runs inside {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.locked`.

| Attribute | Type | What it holds |
|---|---|---|
| `record` | model instance | The record, as its real type |

### add

`add(contributor, *, organization=None)` returns the new `Contribution`. It lists the contributor last among their kind. A person starts at `ContributionLevel.VIEW` and an organization at no level. A person given `organization` is credited from it, and the organization is listed on the record if it is not already. `organization` is ignored for an organization. Raises `duplicate`, `superuser` and `anonymous`. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.add`.

```python
crediting.add(ada, organization=survey)
```

### credit

`credit(contributor, *, roles=(), organization=None)` returns the contribution, new or already there. A contributor already listed keeps their level, organization and place, and only gains the roles. Anyone else is listed with `add` first. `roles` are the URIs of contributor role concepts. Raises `role_not_offered`, and the codes of `add`. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credit`.

```python
crediting.credit(ada, roles=[STORAGE])
```

### update

`update(contribution, *, roles, level=None, organization=UNCHANGED)` returns nothing. `roles` are role concepts, and they replace the roles held. `level` is a `ContributionLevel` for a person, and `None` leaves it. `organization` is an `Organization` or `None` for no organization, and `UNCHANGED` leaves it. `level` and `organization` are ignored for an organization. Raises `role_not_offered`, `below_inherited` and `last_manager`, all together in `error_list` when several apply. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.update`.

```python
from fairdm.contrib.contributors.choices import ContributionLevel

crediting.update(contribution, roles=[], level=ContributionLevel.EDIT)
```

### remove

`remove(contribution)` deletes the credit and the level it held. Raises `credited_from` and `last_manager`. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.remove`.

```python
crediting.remove(contribution)
```

### move

`move(contribution, direction)` moves a credit one place earlier (`"up"`) or later (`"down"`) among the credits of its kind, so people move among people and organizations among organizations. The first moving earlier and the last moving later change nothing. Raises `direction` and `not_listed`. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.move`.

```python
crediting.move(contribution, "up")
```

### make_creator

`make_creator(user, *, roles=())` lists the person who made the record at `ContributionLevel.MANAGE` and returns their contribution. For a superuser it does nothing and returns `None`. The `roles` it adds are not checked against the type's offered roles. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.make_creator`.

```python
crediting.make_creator(request.user, roles=[COLLECTION])
```

### offered_roles

`offered_roles()` returns the concepts of the roles the record's `CONTRIBUTOR_ROLES` names, in that collection's order. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.offered_roles`.

```python
[role.name for role in crediting.offered_roles()]
```

### credited_from

`credited_from()` returns a dictionary from an organization's id to the people credited from it on this record, in their order. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credited_from`.

```python
crediting.credited_from()[survey.pk]
```

### list_organization

`list_organization(organization)` lists the organization with `add` unless it already is listed. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.list_organization`.

```python
crediting.list_organization(survey)
```

### would_leave_no_manager

`would_leave_no_manager(contribution, level=None)` returns `True` when removing the contribution, or giving it a `level` below manage, takes the record from one person who counts as able to manage it to none. A record that has no manager already may lose or raise anyone. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.would_leave_no_manager`.

```python
crediting.would_leave_no_manager(contribution)
```

### last_manager_refusal

`last_manager_refusal(contribution)` returns the `ValidationError` of code `last_manager` for the person who must stay. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.last_manager_refusal`.

```python
raise crediting.last_manager_refusal(contribution)
```

### locked

`locked()` is a context manager. It opens one transaction and holds the record's row for its length, so two changes to one record wait for each other. A private record is found too. Read the record's contributors only inside the block. See {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.locked`.

```python
with crediting.locked():
    crediting.credit(ada)
    crediting.credit(grace)
```

### UNCHANGED

`UNCHANGED` is the value of `organization` that leaves it as it is in `update`.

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

```python
from django.core.exceptions import ValidationError

try:
    crediting.remove(contribution)
except ValidationError as refused:
    codes = [error.code for error in refused.error_list]
```

## Ordering and citation

A record lists its people in one order and its organizations in another. `Contribution.objects.for_entity(record).people()` and `.organizations()` read the two lists, each by `order` then `pk`. `Contribution.objects.cited()` leaves out the credits whose `in_citation` is false, in citations, their downloads and the creator lists of a record's metadata.

```python
from fairdm.contrib.contributors.models import Contribution

Contribution.objects.for_entity(sample).people()
Contribution.objects.for_entity(sample).cited()
```

## The Contributors tab

`ContributionList` is the plugin behind the **Contributors** tab. It is registered against `Project`, `Dataset`, `Sample` and `Measurement`, with the label "Contributors", the icon `users`, the path `contributors` and order `150`. Registered sample and measurement types inherit it. See {py:class}`~fairdm.contrib.contributors.plugins.tab.ContributionList`.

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

```python
from fairdm.contrib.plugins import reverse

reverse(sample, "contribution-list")
reverse(sample, "contribution-list-add-person")
reverse(sample, "contribution-list-edit", pk=contribution.pk)
reverse(sample, "contribution-list-remove", pk=contribution.pk)
```

Everyone added to a record whose type offers the role holds Project Member, ticked and locked in the roles field. A registry search counts against the [search limit](orcid-and-ror-lookups.md#limits). A registry that cannot be reached, or a person who has searched too often, is told so in the step and nothing is added.

### Helpers

A project that builds a step of its own on the tab can call the helpers the views use.

| Function | Returns |
|---|---|
| {py:func}`~fairdm.contrib.contributors.plugins.shared.level_choices` `(record, floor=None)` | The three levels as the edit page draws them, each with `value`, `label`, `hint` and `disabled`. A level below `floor` is disabled |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_base.role_by_slug` `(slug)` | The contributor role with that slug, or `None` |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_base.first_name_of` `(person, new_name=None)` | The first of a person's given names, or the family name when there are none |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_base.initials_of` `(record, organization=False)` | The initials an avatar shows for a registry record |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_base.affiliation_choices` `(person)` | `(theirs, others)`: the organizations on the person's profile, current first, and every other organization by name |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_people.split_name` `(typed)` | `first_name` and `last_name` from a name typed whole, the last word being the family name |
| {py:func}`~fairdm.contrib.contributors.plugins.tab_people.portal_organization` `(entry)` | The portal's organization for one picked from ROR, found by ROR ID and then by name, and made when neither matches |

```python
from fairdm.contrib.contributors.plugins.tab_people import split_name

split_name("Ada Augusta Byron")  # {"first_name": "Ada Augusta", "last_name": "Byron"}
```
