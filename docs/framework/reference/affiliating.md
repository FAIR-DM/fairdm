# Affiliating

`Affiliating` is the one class that adds, ends and removes the organizations a person works at. Every refusal is an `AffiliationRefused` whose message the person can read as it is.

It changes [the affiliations of a contributor](../guides/contributors-and-credit.md#affiliations), which the [`Affiliation`](affiliation.md) model stores, and the [affiliations step](onboarding-steps.md#affiliationsstepview) calls it from its screens.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def start(
:end-before: def has_confirmed_email_at(
```

## The Affiliating class

{py:class}`Affiliating(person) <fairdm.contributors.services.affiliating.Affiliating>` takes the person whose affiliations it changes, and holds them as `person`.

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.has_confirmed_email_at`

- **Signature**: `has_confirmed_email_at(organization)`
- **What it does**: Asks whether `confirmed_email_at` finds an address.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def has_confirmed_email_at(
:end-before: def confirmed_email_at(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.confirmed_email_at`

- **Signature**: `confirmed_email_at(organization, exact=False)`
- **What it does**: Reads the person's verified addresses in the order they were added, and stops at the first one at one of `organization.domains()`, or exactly at one of them when `exact` is `True`. An unverified address never counts.
- **Returns**: The address, or `None`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def confirmed_email_at(
:end-before: def create_organization(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.create_organization`

- **Signature**: `create_organization(name, kind, city, *, parent=None, website="", profile="", department="", start="", end="", primary=False)`
- **Default**: `parent` is `None`, and the other keywords are empty or `False`.
- **What it does**: Makes an organization the portal does not hold, and the person's affiliation to it as its owner, together or not at all.
- **Accepts**: `kind` is one of the organization types. `parent` is the `Organization` it is part of, `None` for a top-level one. `website` becomes the only entry of the organization's `links`. `profile` is its description. `department`, `start` and `primary` are as for `affiliate`. `end` has to be empty.
- **Returns**: The `Organization`.
- **Raises**: `AffiliationRefused` when `end` is given. Nothing is made.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def create_organization(
:end-before: def affiliate(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.affiliate`

- **Signature**: `affiliate(organization, *, department, start, end, primary)`
- **What it does**: Adds the affiliation. Its type is member when the person has a verified address at the organization or nobody else manages it, and pending otherwise. It is the person's primary affiliation when they have no current one or `primary` is set, and never when it has ended.
- **Accepts**: `start` and `end` are partial dates (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), empty for unknown or still working there.
- **Returns**: The new `Affiliation`.
- **Raises**: `AffiliationRefused` and changes nothing when the person already has an affiliation to the organization, of any type.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def affiliate(
:end-before: def end(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.end`

- **Signature**: `end(affiliation)`
- **What it does**: Sets Until to the current year and clears primary. No other affiliation becomes primary.
- **Returns**: `None`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def end(
:end-before: def remove(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.remove`

- **Signature**: `remove(affiliation)`
- **What it does**: Deletes the affiliation.
- **Returns**: `None`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def remove(
:end-before: def make_primary(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.make_primary`

- **Signature**: `make_primary(affiliation)`
- **What it does**: Makes a current affiliation the person's only primary one.
- **Returns**: `None`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def make_primary(
:end-before: def require_theirs(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.require_theirs`

- **Signature**: `require_theirs(affiliation)`
- **What it does**: Checks that the affiliation is the person's.
- **Returns**: Nothing.
- **Raises**: `AffiliationRefused` when it is not.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def require_theirs(
:end-before: def require_changeable(
```

### {py:meth}`~fairdm.contributors.services.affiliating.Affiliating.require_changeable`

- **Signature**: `require_changeable(affiliation, action)`
- **What it does**: Checks that the affiliation is the person's and is not an owner's.
- **Accepts**: `action` is the word for what is refused, `end` or `remove`, in the person's language.
- **Returns**: Nothing.
- **Raises**: `AffiliationRefused` when it is not the person's or is an owner's.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def require_changeable(
:end-before: def refused_removal(
```

## {py:class}`~fairdm.contributors.services.affiliating.AffiliationRefused`

- **Type**: An `Exception`.
- **What it does**: Carries the sentence the person reads as its message. It has no code.

| Method | Refused with | When |
|---|---|---|
| `affiliate` | You are already affiliated with %(organization)s. | The person has an affiliation to it, of any type, or a concurrent one made it first |
| `create_organization` | You cannot have left an organization you have just added. Leave Until empty. | `end` is given |
| `end` | This affiliation has already ended. | It has an end date |
| `make_primary` | An affiliation that has ended cannot be your primary one. | It has an end date |
| `end`, `remove`, `make_primary` | That affiliation is not yours to change. | The affiliation belongs to somebody else |
| `end`, `remove` | You own %(organization)s. Hand it on to somebody else before you %(action)s your affiliation. | The affiliation is of owner type |

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def refused_removal(
:end-before: def managers(
```

## Where the email is read

An address is at an organization when its whole host, in lower case, equals one of the organization's domains or ends with a dot and one of them. `user@mail.example.org` is at `example.org`, while `user@evil-example.org` and `user@example.org.evil.net` are not.

### {py:meth}`~fairdm.contributors.managers.AffiliationQuerySet.managers`

- **Signature**: `AffiliationQuerySet.managers()`
- **What it does**: Keeps the current owner and administrator affiliations. An ended one is not a manager. A caller leaves out the person adding with `.exclude(person=...)`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def managers(
:end-before: def domains(
```

### `Organization.domains()`

- **Signature**: `domains()`
- **What it does**: Reads the internet domains whose addresses belong to the organization, in lower case, from the ROR record it stores. An organization with a ROR ID and no stored record asks ROR once and keeps the answer. When ROR cannot be asked, none are returned and nothing is stored. Only an organization with no ROR ID takes the domains of the organization it is part of.
- **Returns**: A list of domains.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def domains(
:end-before: def has_email_at(
```

### `Organization.has_email_at(address, domains=None)`

- **Signature**: `has_email_at(address, domains=None, exact=False)`
- **Default**: `domains` is `None`, so the organization's own are read. `exact` is `False`, so a host beneath a domain counts.
- **What it does**: Asks whether the address is at the organization. A caller that checks several addresses passes the domains it read, so they are read once.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/affiliating.py
:language: python
:caption: reference/affiliating.py
:start-at: def has_email_at(
```

`Affiliation.department` holds the department or group for one person at one organization. It is not an organization of its own.

## Registry rows

`Ror().data(identifier)` returns the raw ROR record, or `None`, and a record from `Ror().search` and `Ror().fetch` carries `domains`. `Ror().profile(record)` makes an organization through `RORTransform().import_data`, with ROR's aliases, acronyms, place, links and identifier, and finds the organization the portal already holds under the ID first. Each row of `Orcid().affiliations(orcid_id)` carries `start`, `end` and `department`, the dates as partial-date strings and each empty when the record has none. The lookups are in [ORCID and ROR lookups](orcid-and-ror-lookups.md).
