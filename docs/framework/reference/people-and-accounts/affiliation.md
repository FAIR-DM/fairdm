# Affiliation

`Affiliation` links a `Person` to an `Organization`. An affiliation is current when it has no `end_date`, and an end date in the future still makes it past.

## Import

Import `Affiliation` from `fairdm.contrib.contributors.models`.

## Fields

| Field | Type | Default | What it holds | What it accepts |
|---|---|---|---|---|
| `person` | `ForeignKey` to `Person` | None, required | The person. Reached from the person as `affiliations` | A person |
| `organization` | `ForeignKey` to `Organization` | None, required | The organization. Reached from the organization as `affiliations` | An organization |
| `type` | `IntegerField`, indexed | `MembershipType.MEMBER` | The verification state and role | A value of `Affiliation.MembershipType` |
| `is_primary` | `BooleanField` | `False` | Whether this is the person's primary affiliation | `True` or `False` |
| `start_date` | `PartialDateField` | `None` | When the affiliation began | A year, a year and month, or a full date, as in [Model fields](../../../portal-developers/reference/model-fields.md) |
| `end_date` | `PartialDateField` | `None` | When it ended. Empty means current | As `start_date` |
| `department` | `CharField(max_length=255)` | `""` | The department or group, for this organization only | Text, may be empty |

## Membership types

`Affiliation.MembershipType` has four values. Each includes the rights of the ones before it, so they compare as integers.

| Name | Value | Meaning |
|---|---|---|
| `PENDING` | 0 | Declared and not yet verified |
| `MEMBER` | 1 | A regular member |
| `ADMIN` | 2 | Can manage memberships |
| `OWNER` | 3 | Full control of the organization |

## Constraints

Two database constraints apply:

- `unique_affiliation_person_organization` allows one affiliation for each person and organization. `clean()` refuses a second with the message `<person> is already a member of <organization>.` on `organization`.
- `unique_primary_affiliation_per_person` allows one primary affiliation for each person. `save()` demotes the person's other primary affiliation in the same transaction.

## Members

| Member | Returns | What it does |
|---|---|---|
| `start_display`, `end_display` | `str` properties | The date as precisely as it was recorded, or `""` |

## Manager

`Affiliation.objects` is an `AffiliationManager` with these methods, also available on `person.affiliations`:

| Method | Returns | What it does |
|---|---|---|
| `current()` | Queryset | Affiliations with no end date |
| `past()` | Queryset | Affiliations with an end date |
| `primary()` | `Affiliation` or `None` | The affiliation marked primary. Cannot be chained further |
| `owners()` | Queryset | Current affiliations of type `OWNER`. The one definition of ownership |
| `managers()` | Queryset | Current affiliations of type `OWNER` or `ADMIN`. Leave out one person with `.exclude(person=...)` to ask who else could vouch for them |
