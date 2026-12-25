# Affiliating

`Affiliating` is the one class that adds, ends and removes the organizations a person works at. Every refusal is an `AffiliationRefused` whose message the person can read as it is.

```python
from fairdm.contrib.contributors.services.affiliating import (
    Affiliating,
    AffiliationRefused,
)

try:
    affiliation = Affiliating(ada).affiliate(
        survey, department="Sediment lab", start="2024", end="", primary=False
    )
except AffiliationRefused as refused:
    message = str(refused)
```

The [contributors guide](../guides/contributors-and-credit.md#affiliations) teaches when to use it. The fields of the model are in [Affiliation](affiliation.md), and the screens that call it are in [Onboarding steps](onboarding-steps.md#affiliationsstepview).

## The Affiliating class

`Affiliating(person)` takes the person whose affiliations it changes, and holds them as `person`. See {py:class}`~fairdm.contrib.contributors.services.affiliating.Affiliating`.

### has_confirmed_email_at

`has_confirmed_email_at(organization)` returns `True` when `confirmed_email_at` finds an address. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.has_confirmed_email_at`.

```python
Affiliating(ada).has_confirmed_email_at(survey)
```

### confirmed_email_at

`confirmed_email_at(organization)` returns the first verified address of the person, in the order they were added, that is at one of `organization.domains()`, or `None`. An unverified address never counts. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.confirmed_email_at`.

```python
Affiliating(ada).confirmed_email_at(survey)  # "ada@survey.example"
```

### create_organization

`create_organization(name, kind, city, *, parent=None, website="", profile="", department="", start="", end="", primary=False)` makes an organization the portal does not hold, and the person's affiliation to it as its owner, together or not at all. It returns the `Organization`.

| Argument | What it takes |
|---|---|
| `kind` | One of the organization types |
| `parent` | The `Organization` it is part of, `None` for a top-level one |
| `website` | Becomes the only entry of the organization's `links`, empty for none |
| `profile` | Its description, empty for none |
| `department`, `start`, `primary` | As for `affiliate` |
| `end` | Has to be empty |

Raises `AffiliationRefused` and makes nothing when `end` is given. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.create_organization`.

```python
Affiliating(ada).create_organization("Geological Survey", "other", "Bern")
```

### affiliate

`affiliate(organization, *, department, start, end, primary)` returns the new `Affiliation`. `start` and `end` are partial dates (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), empty for unknown or still working there. Its type is member when the person has a verified address at the organization or nobody else manages it, and pending otherwise. It is the person's primary affiliation when they have no current one or `primary` is set, and never when it has ended. Raises `AffiliationRefused` and changes nothing when the person already has an affiliation to the organization, of any type. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.affiliate`.

```python
Affiliating(grace).affiliate(survey, department="", start="", end="", primary=False)
```

### end

`end(affiliation)` sets Until to the current year and clears primary. No other affiliation becomes primary. Returns `None`. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.end`.

```python
Affiliating(ada).end(affiliation)
```

### remove

`remove(affiliation)` deletes the affiliation and returns `None`. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.remove`.

```python
Affiliating(ada).remove(affiliation)
```

### make_primary

`make_primary(affiliation)` makes a current affiliation the person's only primary one and returns `None`. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.make_primary`.

```python
Affiliating(ada).make_primary(affiliation)
```

### require_theirs

`require_theirs(affiliation)` returns nothing, or raises when the affiliation is not the person's. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.require_theirs`.

### require_changeable

`require_changeable(affiliation, action)` returns nothing, or raises when the affiliation is not the person's or is an owner's. `action` is the word for what is refused, `end` or `remove`, in the person's language. See {py:meth}`~fairdm.contrib.contributors.services.affiliating.Affiliating.require_changeable`.

## AffiliationRefused

`AffiliationRefused` is an `Exception` whose message is the sentence the person reads. It has no code. See {py:class}`~fairdm.contrib.contributors.services.affiliating.AffiliationRefused`.

| Method | Refused with | When |
|---|---|---|
| `affiliate` | You are already affiliated with %(organization)s. | The person has an affiliation to it, of any type, or a concurrent one made it first |
| `create_organization` | You cannot have left an organization you have just added. Leave Until empty. | `end` is given |
| `end` | This affiliation has already ended. | It has an end date |
| `make_primary` | An affiliation that has ended cannot be your primary one. | It has an end date |
| `end`, `remove`, `make_primary` | That affiliation is not yours to change. | The affiliation belongs to somebody else |
| `end`, `remove` | You own %(organization)s. Hand it on to somebody else before you %(action)s your affiliation. | The affiliation is of owner type |

```python
try:
    Affiliating(ada).remove(owner_affiliation)
except AffiliationRefused as refused:
    str(refused)  # "You own Geological Survey. Hand it on to somebody else before you remove your affiliation."
```

## Where the email is read

An address is at an organization when its whole host, in lower case, equals one of the organization's domains or ends with a dot and one of them. `user@mail.example.org` is at `example.org`, while `user@evil-example.org` and `user@example.org.evil.net` are not.

| Name | Returns |
|---|---|
| `AffiliationQuerySet.managers()` | The current owner and administrator affiliations. An ended one is not a manager. A caller leaves out the person adding with `.exclude(person=...)` |
| `Organization.domains()` | The internet domains whose addresses belong to the organization, in lower case, from the ROR record it stores. An organization with a ROR ID and no stored record asks ROR once and keeps the answer. When ROR cannot be asked, none are returned and nothing is stored. Only an organization with no ROR ID takes the domains of the organization it is part of |
| `Organization.has_email_at(address, domains=None)` | `True` when the address is at the organization. A caller that checks several addresses passes the domains it read, so they are read once |

`Affiliation.department` holds the department or group for one person at one organization. It is not an organization of its own.

```python
survey.has_email_at("ada@mail.survey.example")
```

## Registry rows

`Ror().data(identifier)` returns the raw ROR record, or `None`, and a record from `Ror().search` and `Ror().fetch` carries `domains`. `Ror().profile(record)` makes an organization through `RORTransform().import_data`, with ROR's aliases, acronyms, place, links and identifier, and finds the organization the portal already holds under the ID first. Each row of `Orcid().affiliations(orcid_id)` carries `start`, `end` and `department`, the dates as partial-date strings and each empty when the record has none. The lookups are in [ORCID and ROR lookups](orcid-and-ror-lookups.md).
