# Contributors and credit

People and organizations are records like any other, and a credit is the one row that ties one of them to a project, dataset, sample or measurement. Every change to a credit goes through a single class, `Crediting`, which refuses any change that would leave a record with nobody who can manage it.

A credit does two jobs. It names who did the work, with the roles they held, and it says what each person may do on the record. Code that wrote credit rows itself would have to repeat the rules that tie those two together, so FairDM keeps them in one place. This guide builds on the [records guide](records.md) and adds to the loans addon from the [plugins guide](plugins.md): when a loan is approved, the person who approved it is credited on the sample. How a researcher sees credit on their own profile is in [Contributor credit](../../users/explanation/contributor-credit.md).

```{literalinclude} ../example/loans/credits.py
:language: python
:caption: loans/credits.py
```

## People and organizations

`Contributor` is the base of `Person` and `Organization`, and a query on it returns each row as its own type. A `Person` is also the portal's user model, so a person who can sign in and a person who is only named on a record are the same kind of row. An `Organization` is a contributor that holds no level, because an organization has no account to sign in with.

```pycon
>>> from fairdm.contrib.contributors.models import Contributor
>>> type(Contributor.objects.get(name="Geological Survey")).__name__
'Organization'
```

## Ghost people

A ghost is a person with a name and no email address, made so that someone can be credited who has no account. The loans addon makes one when it enters a loan from the lab's paper register:

```{literalinclude} ../example/loans/paper_register.py
:language: python
:caption: loans/paper_register.py
```

`create_unclaimed` leaves the person active and unclaimed, with no email address and an unusable password. Its `account_state` is `ghost`, `Person.objects.ghost()` lists every one, and `can_sign_in()` is false. Ghosts appear on the records they are credited on like anyone else. They never count as someone who can manage a record, for the reason the next sections give. A ghost becomes a real account when its owner [claims it](accounts-and-profiles.md#claiming-and-merging).

## Crediting a contributor

`Crediting(record)` takes a project, dataset, sample or measurement of any type. A sample held as its base class is credited as its real type, so `Crediting(Sample.objects.get(pk=...))` and `Crediting(sedimentsample)` change the same rows. The two methods you reach for are `add` and `credit`:

- **`add(contributor, organization=None)`** lists a contributor last among their kind. A person starts at the view level and an organization at no level.
- **`credit(contributor, roles=(), organization=None)`** adds roles to a credit already there, or lists the contributor with `add` first. A person already listed keeps their level, organization and place.

`lend` above uses `credit`, so a decider who is already on the sample's team keeps their level and gains the role. `update`, `remove`, `move` and `make_creator` cover the rest of a credit's life, and {py:class}`~fairdm.contrib.contributors.services.crediting.Crediting` lists them all with their arguments. The person's shortcuts `person.add_to(record, roles=[...])`, `Contribution.add_to` and the `add_contributor` method of every record all call `credit`.

## Roles and levels

A role says what someone did. A record's type offers its own set, named by its `CONTRIBUTOR_ROLES` attribute, and `offered_roles()` returns them in order. A sample offers `collection`, `preparation`, `storage`, `destruction` and `restoration`, so the addon credits the person who decides a loan as `storage`, an archivist. A dataset offers `data-collector` and others that a sample doesn't. A role from another set is refused.

A level says what a person may do. `ContributionLevel` has three, each including the ones before it: `VIEW` (Can view), `EDIT` (Can edit) and `MANAGE` (Can manage). A role carries no rights. Crediting a person as an archivist leaves them at the view level, and only `update(contribution, roles=..., level=...)` raises it. A level held on a project or dataset above the record counts on it too.

## What Crediting refuses

Every refusal is a `ValidationError` with a code, and nothing is saved when one is raised:

| Method | Refuses when | Code |
|---|---|---|
| `add` | The contributor is already listed | `duplicate` |
| `add`, `credit` | The contributor is a superuser | `superuser` |
| `add`, `credit` | The contributor is the placeholder account for every visitor | `anonymous` |
| `credit`, `update` | A role is not one the record's type offers | `role_not_offered` |
| `update` | The level is below one the person holds from a record above | `below_inherited` |
| `update`, `remove` | The change leaves nobody able to manage the record | `last_manager` |
| `remove` | The contributor is an organization that people on the record are credited from | `credited_from` |
| `move` | `direction` is neither `"up"` nor `"down"` | `direction` |
| `move` | The credit is not on this record | `not_listed` |

A page attaches the error to a field, and a test asserts on the code:

```python
from django.core.exceptions import ValidationError

from fairdm.contrib.contributors.services.crediting import Crediting

crediting = Crediting(sample)
try:
    crediting.remove(contribution)
except ValidationError as refused:
    codes = [error.code for error in refused.error_list]
```

When the contribution is the only manager's, `codes` is `["last_manager"]` and the message reads "Ada Byron is the only person who can manage this sample. Give someone else “Can manage” first." When several refusals apply to one `update`, the error holds them all in `error_list`.

## The last manager

A record always has someone who can manage it, and `Crediting` is how that stays true. A person counts as a manager when they can sign in and hold the manage level on the record or on one above it. `update` and `remove` refuse any change that takes a record from one such person to none, whoever asks. A record that has no manager already may lose or raise anyone, so the rule never traps a record that started without one. `would_leave_no_manager` asks the question without making the change.

```{admonition} Never write a credit by hand
:class: warning

`Contribution.objects.create()` and a queryset's `delete()` skip every rule on this page. A hand-deleted credit can leave a record nobody manages, and a hand-written one can list a superuser or a role the record doesn't offer. Credit through `Crediting`, and reorder with `move`. `contribution.up()` and `contribution.down()` swap places with a row on another record, because a contribution has no `order_with_respect_to`.
```

Credits changed in your own method hold the record's row with `crediting.locked()`, so two changes to one record wait for each other and each reads the contributors the other left.

## Affiliations

A person's affiliations say where they work, and a credit can name the organization the person was credited from on that record. Pass it as `organization` to `add` or `credit`, and the organization is listed on the record too. It is kept with the credit and doesn't follow the person's profile. Removing that organization from the record is refused with `credited_from` until those people are credited from another organization or from none.

`Affiliating(person)` is the one place a person's affiliations change. `affiliate` adds an organization as a member when the person has a verified email address at its domains or nobody manages it, and as pending otherwise, for its managers to decide. It makes the person's first affiliation primary. `end`, `remove` and `make_primary` change one affiliation, and `create_organization` makes an organization the portal doesn't hold together with its owner's affiliation. Each refusal is an `AffiliationRefused` whose message the person can read as it is. An owner is never ended or removed.

```python
from fairdm.contrib.contributors.services.affiliating import Affiliating

affiliation = Affiliating(person).affiliate(
    organization, department="", start="2024", end="", primary=False
)
```

## Managing organizations

`Managing(organization, by=person)` decides who manages an organization. `route_for(person)` says where a wish to manage it goes: `manager` when they already do, `managers` when it has managers to decide, `domain` when nobody manages it and the person has a verified address at its domains, and `community` otherwise. `take_control` follows the route. A domain address makes the person the owner at once, and the other routes record a waiting request for the managers or a community manager to decide. The rest of its methods, such as `make_manager` and `hand_over`, look after the people of an organization, and each refuses with a `ManagingRefused` the person can read. The organization's own page for this is `onboarding:organization-people`, and the [accounts guide](accounts-and-profiles.md#the-review-page) shows how a community manager decides the requests that go to them.
