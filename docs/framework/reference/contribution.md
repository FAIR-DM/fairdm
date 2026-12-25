# Contribution

{py:class}`~fairdm.contrib.contributors.models.Contribution` is one contributor's credit on one project, dataset, sample or measurement. It carries the roles, the level of access a person has and whether they appear in the citation.

A credit is created and changed through the [Crediting service](crediting.md), which `add_to()` calls. The model is an `OrderedModel`, so every row also has an `order`. The guide to [contributors and credit](../guides/contributors-and-credit.md) teaches how credits, roles and levels work together, and [Contribution levels and record access](contribution-levels-and-record-access.md) lists what each level allows.

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `content_type` | `ForeignKey` to `ContentType`, `CASCADE` | None, required | No, no | The type of object this contribution is attributed to. |
| `object_id` | `CharField(max_length=23)` | None, required | No, no | The id of the object this contribution is attributed to. |
| `content_object` | `GenericForeignKey` over the two fields above | | | The credited record. It declares no help text |
| `contributor` | `ForeignKey` to `Contributor`, `PROTECT`, reverse accessor `contributions` | None, required | No, no | The person or organization that contributed to the project or dataset. |
| `roles` | `MultiConceptField` on the contributor roles vocabulary | Empty | No, yes | The roles assigned to the contributor for this contribution. |
| `affiliation` | `ForeignKey` to `Organization`, `SET_NULL`, no reverse accessor | `None` | Yes, yes | The organization that the contributor is affiliated with for this contribution. |
| `level` | `PositiveSmallIntegerField`, choices `ContributionLevel` | `None` | Yes, yes | What the person may do on this record: view, edit or manage. Empty for an organization, which holds no access. |
| `in_citation` | `BooleanField`, database default `True` | `True` | No, no | Whether the person is named in the record's citation and in the creator lists of its metadata. When off, they are still credited and listed on the record. An organization is always named. |
| `order` | `PositiveIntegerField` from `OrderedModel`, not editable, indexed | The next free place on first save | No, no | |

A contributor who holds a credit cannot be deleted, because `PROTECT` raises `ProtectedError`. The `affiliation` is kept on the credit and does not follow the person's profile. `level` takes a `ContributionLevel` value.

| Name | Value | Label |
|---|---|---|
| `VIEW` | 1 | Can view |
| `EDIT` | 2 | Can edit |
| `MANAGE` | 3 | Can manage |

The levels are ordered integers, so "at least this level" is a comparison. `Meta` names the model "contributor" and orders rows by `object_id` and `order`.

```{literalinclude} ../example/reference/contribution.py
:language: python
:caption: reference/contribution.py
:start-at: def at_least_edit(
:end-before: def credit_with_affiliation(
```

## Constraints and index

Two database rules keep the credits of a record consistent.

### `unique_contribution_per_contributor_object`

- **What it does**: Allows one row for each contributor and record. The violation message is "This contributor is already credited on this object."

### `contribution_object_idx`

- **What it does**: Indexes `content_type` and `object_id`, for the lookup of a record's credits.

A role from any other vocabulary is refused before it is written, so `roles.add()` and `roles.set()` raise a `ValidationError`. The roles a record's type offers are the collection named by its `CONTRIBUTOR_ROLES` attribute.

## Creating a credit

One class method makes a credit.

### `add_to()`

- **Signature**: `add_to(contributor, obj, roles=None, affiliation=None)`, a class method.
- **Default**: `roles` and `affiliation` are `None`.
- **What it does**: Credits `contributor` on `obj` through `Crediting.credit()`. A credit already there is kept and the roles are added to it. `affiliation` is set only on a credit this call creates, and is listed on the record too when it is not already. A person credited for the first time starts at `VIEW`, and an organization has no level. A sample or measurement held as its base class is credited under its real type. {py:meth}`Contributor.add_to() <fairdm.contrib.contributors.models.Contributor.add_to>` and the `add_contributor(contributor, with_roles=None)` method that every project, dataset, sample and measurement has make the same call, so crediting the same contributor again adds roles and never a second row.
- **Accepts**: A contributor, a record, role addresses and an organization.
- **Returns**: The `Contribution`.
- **Raises**: A `ValidationError` for a superuser and for the account that stands for visitors. For a role the record's type does not offer it has the code `role_not_offered`.

```{literalinclude} ../example/reference/contribution.py
:language: python
:caption: reference/contribution.py
:start-at: def credit_with_affiliation(
:end-before: def read_a_credit(
```

## Members

The members below are what a credit does on its own.

### `clean()`

- **Signature**: `clean()`
- **What it does**: Refuses a second credit of the same contributor on the same record. It waits until the content type, the object id and the contributor are all set, so an inline formset validates cleanly.
- **Returns**: `None`.

### `save()`

- **Signature**: `save(*args, **kwargs)`
- **What it does**: Outside debug mode, refuses to credit a superuser. Only a new credit, or one moved to another contributor, is checked, so a person made a superuser after being credited keeps an editable credit.
- **Returns**: `None`.
- **Raises**: A `ValueError` whose message starts "Superusers cannot be contributors."

### `gives_credit_to_new_contributor()`

- **Signature**: `gives_credit_to_new_contributor()`
- **What it does**: Is what `save()` checks.
- **Returns**: `True` for a new credit, or one whose stored contributor differs from its own.

### `is_person()`

- **Signature**: `is_person()`
- **What it does**: Tells whether the contributor is a `Person`.
- **Returns**: A `bool`.

### `get_absolute_url()`

- **Signature**: `get_absolute_url()`
- **Returns**: The credited contributor's profile address.

### `__str__()`

- **Signature**: `__str__()`
- **Returns**: The contributor.

### `__repr__()`

- **Signature**: `__repr__()`
- **Returns**: `<contributor: roles>`.

```{literalinclude} ../example/reference/contribution.py
:language: python
:caption: reference/contribution.py
:start-at: def read_a_credit(
:end-before: def narrow_credits(
```

:::{admonition} Move a credit with Crediting
:class: warning
Move a credit through the [Crediting service](crediting.md). `OrderedModel` supplies `up()`, `down()`, `top()`, `bottom()`, `to()`, `above()`, `below()` and `swap()`, but a contribution has no `order_with_respect_to`, so they act across every record's credits and swap places with a row on another record.
:::

## Manager

`Contribution.objects` is a `ContributionManager`, built from {py:class}`~fairdm.contrib.contributors.managers.ContributionQuerySet` and the ordered-model manager. A record's `contributors` relation uses the same manager, so `dataset.contributors.people()` works.

### `cited()`

- **Signature**: `cited()`
- **What it does**: Keeps credits whose `in_citation` is on.
- **Returns**: A queryset.

### `by_role()`

- **Signature**: `by_role(role)`
- **What it does**: Keeps credits whose roles include that role.
- **Accepts**: `role`, the address of a role concept.
- **Returns**: A queryset.

### `for_entity()`

- **Signature**: `for_entity(obj)`
- **What it does**: Keeps credits on one record.
- **Accepts**: `obj`, a record.
- **Returns**: A queryset.

### `by_contributor()`

- **Signature**: `by_contributor(contributor)`
- **What it does**: Keeps credits by one contributor across every record.
- **Accepts**: A contributor.
- **Returns**: A queryset.

### `people()`

- **Signature**: `people()`
- **What it does**: Keeps credits of people, ordered by `order` then `pk`. It reads the contributor's polymorphic type and loads no contributor.
- **Returns**: A queryset.

### `organizations()`

- **Signature**: `organizations()`
- **What it does**: Keeps credits of organizations, ordered by `order` then `pk`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/contribution.py
:language: python
:caption: reference/contribution.py
:start-at: def narrow_credits(
```
