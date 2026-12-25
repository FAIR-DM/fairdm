# Contribution

{py:class}`~fairdm.contrib.contributors.models.Contribution` is one contributor's credit on one project, dataset, sample or measurement. It carries the roles, the level of access a person has and whether they appear in the citation.

```python
from fairdm.contrib.contributors.models import Contribution, Person
from sediments.models import SedimentSample

core = SedimentSample.objects.get(core_number="C-14")
ada = Person.objects.get(name="Ada Lovelace")
Contribution.add_to(ada, core, roles=["https://w3id.org/fairdm/vocabularies/contributor-roles/collection"])
```

A credit is created and changed through the [Crediting service](crediting.md), which `add_to()` calls. The model is an `OrderedModel`, so every row also has an `order`. The guide to [contributors and credit](../guides/contributors-and-credit.md) teaches how credits, roles and levels work together, and [Contribution levels and record access](contribution-levels-and-record-access.md) lists what each level allows.

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `content_type` | `ForeignKey` to `ContentType`, `CASCADE` | None, required | No, no | The type of object this contribution is attributed to. |
| `object_id` | `CharField(max_length=23)` | None, required | No, no | The id of the object this contribution is attributed to. |
| `content_object` | `GenericForeignKey` over the two fields above | | | The credited record. It declares no help text |
| `contributor` | `ForeignKey` to `Contributor`, `PROTECT`, reverse accessor `contributions` | None, required | No, no | The person or organisation that contributed to the project or dataset. |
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

```python
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Contribution

Contribution.objects.filter(level__gte=ContributionLevel.EDIT)
```

## Constraints and index

| Name | Rule |
|---|---|
| `unique_contribution_per_contributor_object` | One row for each contributor and record. The violation message is "This contributor is already credited on this object." |
| `contribution_object_idx` | An index on `content_type` and `object_id`, for the lookup of a record's credits |

A role from any other vocabulary is refused before it is written, so `roles.add()` and `roles.set()` raise a `ValidationError`. The roles a record's type offers are the collection named by its `CONTRIBUTOR_ROLES` attribute.

## Creating a credit

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `add_to(contributor, obj, roles=None, affiliation=None)` | A contributor, a record, role addresses and an organization | `Contribution` | A class method. Credits `contributor` on `obj` through `Crediting.credit()`. A credit already there is kept and the roles are added to it. `affiliation` is set only on a credit this call creates, and is listed on the record too when it is not already. A person credited for the first time starts at `VIEW`, and an organization has no level. A sample or measurement held as its base class is credited under its real type |

`add_to()` raises a `ValidationError` for a superuser, for the account that stands for visitors and for a role the record's type does not offer. The last has the code `role_not_offered`. {py:meth}`Contributor.add_to() <fairdm.contrib.contributors.models.Contributor.add_to>` and the `add_contributor(contributor, with_roles=None)` method that every project, dataset, sample and measurement has make the same call, so crediting the same contributor again adds roles and never a second row.

```python
from fairdm.contrib.contributors.models import Contribution, Organization, Person
from sediments.models import SedimentSample

core = SedimentSample.objects.get(core_number="C-14")
ada = Person.objects.get(name="Ada Lovelace")
gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
credit = Contribution.add_to(ada, core, affiliation=gfz)
credit.level  # 1
credit.affiliation  # <Organization: GFZ Helmholtz Centre>
Contribution.add_to(gfz, core).level  # None
```

## Members

| Member | Returns | What it does |
|---|---|---|
| `clean()` | `None` | Refuses a second credit of the same contributor on the same record. It waits until the content type, the object id and the contributor are all set, so an inline formset validates cleanly |
| `save()` | `None` | Outside debug mode, refuses to credit a superuser with a `ValueError` whose message starts "Superusers cannot be contributors." Only a new credit, or one moved to another contributor, is checked, so a person made a superuser after being credited keeps an editable credit |
| `gives_credit_to_new_contributor()` | `bool` | True for a new credit, or one whose stored contributor differs from its own. It is what `save()` checks |
| `is_person()` | `bool` | Whether the contributor is a `Person` |
| `get_absolute_url()` | `str` | The credited contributor's profile address |
| `get_update_url()` | `str` | Reverses the URL name `contribution-update`, which no URL configuration defines, so the call raises `NoReverseMatch` |
| `__str__()` | `str` | The contributor |
| `__repr__()` | `str` | `<contributor: roles>` |

```python
from fairdm.contrib.contributors.models import Contribution

credit = Contribution.objects.get(contributor__name="Ada Lovelace")
credit.is_person()  # True
credit.get_absolute_url()  # her profile address
```

:::{admonition} Move a credit with Crediting
:class: warning
Move a credit through the [Crediting service](crediting.md). `OrderedModel` supplies `up()`, `down()`, `top()`, `bottom()`, `to()`, `above()`, `below()` and `swap()`, but a contribution has no `order_with_respect_to`, so they act across every record's credits and swap places with a row on another record.
:::

## Manager

`Contribution.objects` is a `ContributionManager`, built from {py:class}`~fairdm.contrib.contributors.managers.ContributionQuerySet` and the ordered-model manager. A record's `contributors` relation uses the same manager, so `dataset.contributors.people()` works.

| Method | Takes | Returns | What it does |
|---|---|---|---|
| `cited()` | | Queryset | Credits whose `in_citation` is on |
| `by_role(role)` | `role`, the address of a role concept | Queryset | Credits whose roles include that role |
| `for_entity(obj)` | `obj`, a record | Queryset | Credits on one record |
| `by_contributor(contributor)` | A contributor | Queryset | Credits by one contributor across every record |
| `people()` | | Queryset | Credits of people, ordered by `order` then `pk`. It reads the contributor's polymorphic type and loads no contributor |
| `organizations()` | | Queryset | Credits of organizations, ordered by `order` then `pk` |

```python
from fairdm.contrib.contributors.models import Contribution
from sediments.models import SedimentSample

core = SedimentSample.objects.get(core_number="C-14")
Contribution.objects.for_entity(core).people()
core.contributors.cited().people()
Contribution.objects.by_role(
    "https://w3id.org/fairdm/vocabularies/contributor-roles/collection"
)
```
