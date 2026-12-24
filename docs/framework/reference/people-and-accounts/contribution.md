# Contribution

`Contribution` is a contributor's credit on one project, dataset, sample or measurement. It is an `OrderedModel`, so each row has an `order`.

## Import

Import `Contribution` from `fairdm.contrib.contributors.models`.

## Fields

| Field | Type | Default | What it holds | What it accepts |
|---|---|---|---|---|
| `content_type` | `ForeignKey` to `ContentType` | None, required | The type of the credited record | A content type |
| `object_id` | `CharField(max_length=23)` | None, required | The credited record's primary key as text | A key |
| `content_object` | `GenericForeignKey` | | The credited record | |
| `contributor` | `ForeignKey` to `Contributor` | None, required | The person or organization credited. A contributor who holds a credit cannot be deleted: deleting them raises `ProtectedError`. Reached from the contributor as `contributions` | A contributor |
| `roles` | `MultiConceptField` on the contributor roles vocabulary | Empty | The roles on this credit | Concepts of the contributor roles vocabulary |
| `affiliation` | `ForeignKey` to `Organization` | `None` | The organization a person is credited from on this record. Kept on the credit and not read from the profile. Deleting the organization sets this to `None`. No reverse accessor | An organization, or `None` |
| `level` | `PositiveSmallIntegerField` | `None` | What a person may do on the record. Empty for an organization | A value of `ContributionLevel`. See [Contribution levels and record access](../roles-and-permissions/contribution-levels-and-record-access.md) |

## Ordering and rules

`Contribution.Meta` orders rows by `object_id` and `order`.

Two rules protect the data:

- A named constraint, `unique_contribution_per_contributor_object`, allows one row for each contributor and record. `clean()` refuses a second row with the message `This contributor is already credited on this object.`
- A role from any other vocabulary is refused before it is written: `roles.add()` and `roles.set()` raise `ValidationError`.

The roles a record's type offers are the collection named by its `CONTRIBUTOR_ROLES` attribute, the address of one of the contributor roles vocabulary's collections.

## Members

| Member | Returns | What it does |
|---|---|---|
| `Contribution.add_to(contributor, obj, roles=None, affiliation=None)` | `Contribution` | Credits `contributor` on `obj`. A credit already there is kept and `roles` (role addresses) are added to it. `affiliation` is set only on a credit created by this call, and the organization is listed on the record too if it is not already, as the Contributors tab does. A person credited for the first time starts at the view level. A sample or measurement held as its base class is credited under its real type. It refuses what `Crediting.credit` refuses: a superuser, the visitor account, and a role the record's type does not offer |
| `is_person()` | `bool` | Whether the contributor is a `Person` |
| `get_absolute_url()` | `str` | The contributor's profile address |

Saving a credit for a superuser raises `ValueError` outside debug mode. Only a new credit, or one moved to another contributor, is checked, so a person made a superuser after being credited keeps an editable credit.

`add_to` on the contribution, `Contributor.add_to` and the `add_contributor(contributor, with_roles=None)` method that every project, dataset, sample and measurement has all call `Crediting.credit`. Crediting the same contributor again adds roles and does not make a second row.

## Manager

`Contribution.objects` is a `ContributionManager`. A record's `contributors` relation uses the same manager, so `dataset.contributors.people()` works. The methods:

| Method | Returns | What it does |
|---|---|---|
| `by_role(role)` | Queryset | Credits whose roles include the role with this address |
| `for_entity(obj)` | Queryset | Credits on one record |
| `by_contributor(contributor)` | Queryset | Credits by one contributor across all records |
| `people()` | Queryset | Credits of people, ordered by `order` then `pk`. Reads the contributor's polymorphic type and loads no contributor |
| `organizations()` | Queryset | Credits of organizations, ordered by `order` then `pk` |

Move a credit through `Crediting.move`. Do not use `contribution.up()` or `contribution.down()` from `OrderedModel`. A contribution has no `order_with_respect_to`, so they swap places with a row on another record. See [Crediting](crediting.md).
