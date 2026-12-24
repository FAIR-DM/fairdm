# Crediting

Every change to who is credited on a record goes through one class, `Crediting`. It refuses any change that would leave the record with nobody who can manage it.

## The Crediting class

`Crediting(record)` is in `fairdm.contrib.contributors.services.crediting` and takes a project, dataset, sample or measurement of any registered type. Its signatures, arguments and return values are in the {py:class}`generated API reference <fairdm.contrib.contributors.services.crediting.Crediting>`.

| Method | Use it to |
|---|---|
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.add` | Credit a person or organization on the record |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credit` | Credit a contributor and add roles to a credit already there, as `add_to` does |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.update` | Change a credit's roles, and a person's level and organization |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.remove` | Remove a credit |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.move` | Move a credit one place earlier or later |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.make_creator` | Credit the person who made the record as its manager |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.offered_roles` | List the roles the record's type offers |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.credited_from` | Find who is credited from each organization |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.list_organization` | List an organization on the record |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.would_leave_no_manager` | Ask whether a change would leave nobody to manage the record |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.last_manager_refusal` | Build the refusal for that change |
| {py:meth}`~fairdm.contrib.contributors.services.crediting.Crediting.locked` | Hold the record's row while a method of your own changes contributors |

### Refusal codes

Each refusal is a `ValidationError` with one of these codes. When several apply to one `update`, the error holds them all in its `error_list` and nothing is saved.

| Method | Raises when | Code |
|---|---|---|
| `add` | The contributor is already listed | `duplicate` |
| `add` | The contributor is a superuser | `superuser` |
| `add` | The contributor is the placeholder account that stands for every visitor | `anonymous` |
| `credit` | A role is not in the group the record's type offers, and the codes `add` raises for a contributor who cannot be listed | `role_not_offered` |
| `update` | A role is not in the group the record's type offers | `role_not_offered` |
| `update` | `level` is below what the person holds from a record above | `below_inherited` |
| `update` | The change would leave the record with nobody who counts as able to manage it | `last_manager` |
| `remove` | The credit is an organization that people on the record are credited from | `credited_from` |
| `remove` | The credit is the only thing that makes the record manageable | `last_manager` |
| `move` | `direction` is neither `"up"` nor `"down"` | `direction` |
| `move` | The credit is not listed on this record | `not_listed` |

The `credited_from` refusal carries the people in `params["people"]`, and the `last_manager` refusal carries `name` and `kind`.

### The last manager

`update` and `remove` refuse a change that takes a record from at least one person who can manage it, as `RecordAccess(record).managers()` counts them, to none. The rule holds whoever asks. A record that has no manager already may lose or raise anyone. A level a person holds from a record above counts, so lowering a manager who also manages through the dataset is allowed.

### Order

A record lists its people in one order and its organizations in another. `Contribution.objects.for_entity(record).people()` and `.organizations()` read the two lists, each by `order` then `pk`. `Contribution.in_citation` is false for a person left out of the citation, and `Contribution.objects.cited()` leaves those credits out of the citations, their downloads and the creator lists of a record's metadata.

## The Contributors tab

`ContributionList` in `fairdm.contrib.contributors.plugins.tab` is the [plugin](../plugins-and-addons/plugins.md) behind the **Contributors** tab. It is registered on `Project`, `Dataset`, `Sample` and `Measurement`, with the label "Contributors", the icon `users` and order 150. Registered sample and measurement types inherit it.

The tab is one page, `contributors/tab/page.html`, whose body is the Cotton component `c-contributor.tab.region`. Every change answers with that region drawn again, and htmx draws the sheets that collect a change into the page. The views share `ContributorsBase` in `plugins/tab_base.py`, which opens only when the record's overview would. The views that change anything answer 403 to a signed-in person who cannot manage the record and send a visitor to sign in.

| Class | Extra view `name` | Method | What it does |
|---|---|---|---|
| `ContributionList` | none | GET | The two lists, and for a manager the people who hold access from a record above |
| `AddPerson` | `add-person` | GET | The sheet's search of the portal's people |
| `AddPersonStep` | `add-person-step` | GET, POST | The later steps: who they are, their affiliation, their roles. A POST adds the person |
| `AddOrganization` | `add-organization` | GET, POST | The organization sheet and its steps. A POST lists the organization |
| `EditCredit` | `edit` | GET, POST | Sets a contributor's roles and, for a person, the affiliation and the level |
| `CreditOrganization` | `credit-organization` | GET, POST | Gives an organization that is only someone's affiliation roles of its own |
| `RemoveCredit` | `remove` | POST | Removes a contributor and answers with an Undo |
| `UndoRemove` | `undo` | POST | Puts a removed contributor back from the signed token in `undo`, valid for five minutes |
| `Reorder` | `reorder` | GET, POST | Saves the order of the people and which of them the citation names |

Addresses resolve with the plugin `reverse`, and an extra view's name is prefixed with the plugin's:

```python
from fairdm.contrib.plugins import reverse

reverse(dataset, "contribution-list")
reverse(dataset, "contribution-list-add-person")
reverse(dataset, "contribution-list-edit", pk=contribution.pk)
reverse(sample, "contribution-list-remove", pk=contribution.pk)
```

Everyone added to a record that offers the role holds Project Member, ticked and locked in the roles field, and keeps it on edit. A registry search counts against the [search limit](orcid-and-ror-lookups.md). A registry that cannot be reached, or a person who has searched too often, is told so in the step and nothing is added.

The edit page draws the three levels with {py:func}`~fairdm.contrib.contributors.plugins.shared.level_choices`, which disables any level below the one the person holds from above. A project that builds its own step on the tab can call the same helpers the views use: {py:func}`~fairdm.contrib.contributors.plugins.tab_base.role_by_slug`, {py:func}`~fairdm.contrib.contributors.plugins.tab_base.first_name_of`, {py:func}`~fairdm.contrib.contributors.plugins.tab_base.initials_of`, {py:func}`~fairdm.contrib.contributors.plugins.tab_base.affiliation_choices`, {py:func}`~fairdm.contrib.contributors.plugins.tab_people.split_name` and {py:func}`~fairdm.contrib.contributors.plugins.tab_people.portal_organization`.
