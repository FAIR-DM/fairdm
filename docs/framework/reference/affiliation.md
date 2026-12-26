# Affiliation

{py:class}`~fairdm.contrib.contributors.models.Affiliation` joins one person to one organization. Its type says how far the organization has verified the person and what the person may do there, and its dates say when.

The rows are what `Organization.members`, `Person.primary_organization` and the `manage_organization` permission read. Joining and leaving are done by the [affiliating service](affiliating.md), and the guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches when each state applies. `OrganizationMember` is another name for the same class.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def start(
:end-before: def fields(
```

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `person` | `ForeignKey` to `Person`, `CASCADE`, reverse accessor `affiliations` | None, required | No, no | The person that is a member of the organization. |
| `organization` | `ForeignKey` to `Organization`, `CASCADE`, reverse accessor `affiliations` | None, required | No, no | The organization that the person is a member of. |
| `type` | `IntegerField`, indexed, choices `MembershipType` | `MEMBER` (1) | No, no | The verification state / role of the person within the organization. |
| `is_primary` | `BooleanField` | `False` | No, no | Denotes whether this is the primary affiliation of the contributor. |
| `start_date` | `PartialDateField` | `None` | Yes, yes | When the affiliation began. Supports year, year-month, or full date precision. |
| `end_date` | `PartialDateField` | `None` | Yes, yes | When the affiliation ended. Leave blank for active affiliations. Setting an end date ends any rights the affiliation's type would otherwise confer, such as manage_organization for an owner. |
| `department` | `CharField(max_length=255)` | `""` | No, yes | The department or group, for this organization only. |
| `added` | `DateTimeField(auto_now_add=True)` | Set on creation | No, no | The date and time this record was added to the database. |
| `modified` | `DateTimeField(auto_now=True)` | Set on every save | No, no | The date and time this record was last modified. |

`Meta` names the model "affiliation", sets `default_related_name` to `affiliations` and declares two constraints.

| Constraint | Rule |
|---|---|
| `unique_affiliation_person_organization` | A person holds at most one affiliation with an organization |
| `unique_primary_affiliation_per_person` | A person has at most one primary affiliation |

The model also carries `tracker`, a `FieldTracker` that records which fields changed since the row was loaded.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def fields(
:end-before: def membership_types(
```

## Membership types

`Affiliation.MembershipType` is an `IntegerChoices`. The integers are ordered, so "at least a member" is a comparison.

| Name | Value | Label | Meaning |
|---|---|---|---|
| `PENDING` | 0 | Pending | Declared and not verified. It does not count as a member |
| `MEMBER` | 1 | Member | Verified. The lowest type that counts as a member |
| `ADMIN` | 2 | Admin | May keep the organization's record, as `is_managed_by()` says |
| `OWNER` | 3 | Owner | Holds `manage_organization` |

The rights each type confers are in [Organization](organization.md#management-of-an-organization).

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def membership_types(
:end-before: def display_dates(
```

## Members

The model has two date properties and three methods.

### `start_display`

- **Type**: A property, `str`.
- **What it does**: Writes the start as precisely as it was recorded, such as `2015`.
- **Returns**: The text, or an empty string.

### `end_display`

- **Type**: A property, `str`.
- **What it does**: Writes the end in the same way, such as `May 2019`.
- **Returns**: The text, or an empty string.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def display_dates(
:end-before: def clean(
```

### `clean()`

- **Signature**: `clean()`
- **What it does**: Refuses a second affiliation of the same person and organization with the message *person* is already a member of *organization*., keyed to `organization`.
- **Returns**: `None`.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def clean(
:end-before: def save(
```

### `save()`

- **Signature**: `save()`
- **What it does**: When `is_primary` is set, demotes the person's other primary affiliation and saves in one transaction.
- **Returns**: `None`.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def save(
:end-before: def text(
```

### `__str__()`

- **Signature**: `__str__()`
- **What it does**: Joins the person and the organization with ` - `.
- **Returns**: `str`.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def text(
:end-before: def primary(
```

## Manager and queryset

`Affiliation.objects` is an `AffiliationManager` built from {py:class}`~fairdm.contrib.contributors.managers.AffiliationQuerySet`, so every method is available on the manager and on any queryset.

### `primary()`

- **Signature**: `primary()`
- **What it does**: Finds the affiliation marked primary. It returns one row, so it cannot be chained.
- **Returns**: An `Affiliation` or `None`.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def primary(
:end-before: def current(
```

### `current()`

- **Signature**: `current()`
- **What it does**: Keeps the affiliations with no `end_date`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def current(
:end-before: def past(
```

### `past()`

- **Signature**: `past()`
- **What it does**: Keeps the affiliations with an `end_date`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def past(
:end-before: def owners(
```

### `owners()`

- **Signature**: `owners()`
- **What it does**: Keeps the current affiliations of type `OWNER`. An ended owner affiliation confers no ownership.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def owners(
:end-before: def managers(
```

### `managers()`

- **Signature**: `managers()`
- **What it does**: Keeps the current affiliations of type `OWNER` or `ADMIN`. A caller that asks who could vouch for a person leaves that person out.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/affiliation.py
:language: python
:caption: reference/affiliation.py
:start-at: def managers(
```
