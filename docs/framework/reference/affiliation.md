# Affiliation

{py:class}`~fairdm.contrib.contributors.models.Affiliation` joins one person to one organization. Its type says how far the organization has verified the person and what the person may do there, and its dates say when.

```python
from fairdm.contrib.contributors.models import Affiliation, Organization, Person

Affiliation.objects.create(
    person=Person.objects.get(name="Ada Lovelace"),
    organization=Organization.objects.get(name="GFZ Helmholtz Centre"),
    type=Affiliation.MembershipType.MEMBER,
    is_primary=True,
)
```

The rows are what `Organization.members`, `Person.primary_organization` and the `manage_organization` permission read. Joining and leaving are done by the [affiliating service](affiliating.md), and the guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches when each state applies. `OrganizationMember` is another name for the same class.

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

```python
from fairdm.contrib.contributors.models import Affiliation

affiliation = Affiliation.objects.get(person__name="Ada Lovelace")
affiliation.type  # 1
affiliation.is_primary  # True
```

## Membership types

`Affiliation.MembershipType` is an `IntegerChoices`. The integers are ordered, so "at least a member" is a comparison.

| Name | Value | Label | Meaning |
|---|---|---|---|
| `PENDING` | 0 | Pending | Declared and not verified. It does not count as a member |
| `MEMBER` | 1 | Member | Verified. The lowest type that counts as a member |
| `ADMIN` | 2 | Admin | May keep the organization's record, as `is_managed_by()` says |
| `OWNER` | 3 | Owner | Holds `manage_organization` |

```python
from fairdm.contrib.contributors.models import Affiliation

Affiliation.objects.filter(type__gte=Affiliation.MembershipType.MEMBER)  # verified
Affiliation.MembershipType.OWNER.label  # "Owner"
```

The rights each type confers are in [Organization](organization.md#management-of-an-organization).

## Members

| Member | Returns | What it does |
|---|---|---|
| `start_display` | Property, `str` | The start as precisely as it was recorded, such as `2015`, or an empty string |
| `end_display` | Property, `str` | The end in the same way, such as `May 2019`, or an empty string |
| `clean()` | `None` | Refuses a second affiliation of the same person and organization with the message *person* is already a member of *organization*., keyed to `organization` |
| `save()` | `None` | When `is_primary` is set, demotes the person's other primary affiliation and saves in one transaction |
| `__str__()` | `str` | The person and the organization joined by ` - ` |

```python
from fairdm.contrib.contributors.models import Affiliation

past = Affiliation.objects.get(person__name="Grace Hopper", end_date__isnull=False)
past.start_display  # "2015"
past.end_display  # "May 2019"
```

## Manager and queryset

`Affiliation.objects` is an `AffiliationManager` built from {py:class}`~fairdm.contrib.contributors.managers.AffiliationQuerySet`, so every method is available on the manager and on any queryset.

| Method | Returns | What it does |
|---|---|---|
| `primary()` | `Affiliation` or `None` | The affiliation marked primary. It returns one row, so it cannot be chained |
| `current()` | Queryset | Affiliations with no `end_date` |
| `past()` | Queryset | Affiliations with an `end_date` |
| `owners()` | Queryset | Current affiliations of type `OWNER`. An ended owner affiliation confers no ownership |
| `managers()` | Queryset | Current affiliations of type `OWNER` or `ADMIN`. A caller that asks who could vouch for a person leaves that person out |

```python
from fairdm.contrib.contributors.models import Affiliation, Organization

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
gfz.affiliations.owners()
gfz.affiliations.managers()
Affiliation.objects.filter(person__name="Ada Lovelace").primary()
```
