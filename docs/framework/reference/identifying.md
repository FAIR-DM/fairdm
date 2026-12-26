# Identifying

`Identifying` reads a person's ORCID iD and the other identifiers they hold, and keeps the profile's ORCID identifier in step with the ORCID account they signed in with.

An iD counts only when the person [signed in with it](../guides/accounts-and-profiles.md#orcid-identity). Each identifier is a [`ContributorIdentifier`](contributor-identifier.md) row, and the [identifiers step](onboarding-steps.md#identifiersstepview) draws them.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def start(
:end-before: def formats(
```

## The Identifying class

{py:class}`Identifying(person) <fairdm.contrib.contributors.services.identifying.Identifying>` takes the person whose identifiers it reads and changes, and holds them as `person`.

### FORMATS

- **Type**: A class attribute, a dictionary.
- **What it does**: Maps each type a person is offered to a dictionary of `label`, `pattern` and `example`. The pattern is applied with `fullmatch` to a value in upper case without spaces, so a trailing newline or a non-ASCII digit never matches.

| Type | Pattern | Example |
|---|---|---|
| `RESEARCHER_ID` | One to three capital letters, a hyphen, four digits, a hyphen, four digits | `A-1234-2008` |
| `ISNI` | Fifteen digits and a digit or `X` | `0000 0001 2345 6789` |

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def formats(
:end-before: def normalise(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.normalise`

- **Signature**: `normalise(type_, value)`, a class method.
- **What it does**: Upper-cases a typed value, removes its spaces and checks it against the type's pattern.
- **Returns**: The stored form, or `None` when it does not match.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def normalise(
:end-before: def shown(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.shown`

- **Signature**: `shown(type_, value)`, a static method.
- **What it does**: Writes an ISNI of sixteen characters in four groups of four and any other value as it is.
- **Returns**: The form a reader is shown.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def shown(
:end-before: def holder_of(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.holder_of`

- **Signature**: `holder_of(type_, value, exclude=None)`, a static method.
- **Default**: `exclude` is `None`.
- **What it does**: Finds the row that holds the value in any identifier model. An ISNI is compared with its spaces removed on both sides, so either spelling finds it.
- **Accepts**: `exclude` is a contributor whose own identifiers are not counted.
- **Returns**: The identifier row, or `None`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def holder_of(
:end-before: def orcid_account(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.orcid_account`

- **Signature**: `orcid_account()`
- **Returns**: The person's allauth `SocialAccount` of provider `orcid`, or `None`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def orcid_account(
:end-before: def orcid(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.orcid`

- **Signature**: `orcid()`
- **What it does**: Reads the iD only when the person has an ORCID account and their profile holds an ORCID identifier equal to its `uid`. An account with no matching identifier, or an identifier with no account, gives `None`.
- **Returns**: The iD the person proved, or `None`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def orcid(
:end-before: def link_orcid(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.link_orcid`

- **Signature**: `link_orcid(account)`
- **What it does**: Puts the account's iD on the profile. When any profile already holds the iD, the person's own or another, nothing changes. Otherwise the person's own ORCID identifier takes the new value, or one is created. A save that loses a race for the same value leaves the profile as it was.
- **Returns**: `None`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def link_orcid(
:end-before: def unlink_orcid(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.unlink_orcid`

- **Signature**: `unlink_orcid(account)`
- **What it does**: Deletes the person's ORCID identifier whose value is the account's `uid`.
- **Accepts**: The account allauth sent, because its row is already gone.
- **Returns**: `None`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def unlink_orcid(
:end-before: def other_identifiers(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.other_identifiers`

- **Signature**: `other_identifiers()`
- **What it does**: Reads the person's `ContributorIdentifier` rows of the offered types, ordered by type.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def other_identifiers(
:end-before: def save_other_identifiers(
```

### {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.save_other_identifiers`

- **Signature**: `save_other_identifiers(rows)`
- **What it does**: In one transaction, updates or creates the identifier of each type given and deletes the offered types not given. A type that is not offered is never touched.
- **Accepts**: `(type, value)` pairs, one for each type, with each value already as stored.
- **Returns**: `None`.
- **Raises**: A `ValidationError` without a code, "Another profile in the portal already holds one of these.", when another profile holds a value in any identifier table, an ISNI in either spelling. Nothing is saved.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def save_other_identifiers(
:end-before: def offered_types(
```

## The offered types

`PERSON_IDENTIFIER_TYPES` is `(RESEARCHER_ID, ISNI)`, the types a person may type beside their ORCID iD. The iD itself is never typed, because signing in to ORCID is what proves it.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def offered_types(
:end-before: def connect_receiver(
```

## {py:class}`~fairdm.contrib.contributors.adapters.SocialAccountAdapter`

`SocialAccountAdapter.pre_social_login` treats an ORCID login whose process is `connect`, for a signed-in person, as a connect and never claims another profile. `guard_connect` decides the connect, and `refuse_connect` stops it with an error message and a redirect.

| Case | Result |
|---|---|
| The person already has an ORCID account of another iD | Refused: "Another ORCID iD is already linked to your account. Unlink it before linking this one." |
| A claimed profile of someone else holds the iD | Refused: "This ORCID iD is already held by another profile on this portal. Contact the portal's staff if it is yours." |
| The account already belongs to the person | Its iD is put on the profile with `link_orcid`, because allauth sends no signal for an existing account |
| Anything else | Left to allauth, which links the account. An unclaimed profile holding the iD keeps it and is not claimed |

A refusal redirects to the address the person started from, which allauth keeps in the login's state, and falls back to the connections page. It never follows a `next` read from the callback.

## Receivers

Both receivers are connected in `ContributorsConfig.ready()`. Each acts only for the `orcid` provider and on the user of the login or account it was sent, never on `request.user`, because `request` is `None` when an ORCID sign-in claims an unclaimed profile.

### {py:func}`~fairdm.contrib.contributors.signals.link_orcid_on_connect`

- **Signature**: `link_orcid_on_connect(sender, request=None, sociallogin=None, **kwargs)`
- **What it does**: Receives allauth's `social_account_added` and calls `Identifying(user).link_orcid(account)`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def connect_receiver(
:end-before: def disconnect_receiver(
```

### {py:func}`~fairdm.contrib.contributors.signals.unlink_orcid_on_disconnect`

- **Signature**: `unlink_orcid_on_disconnect(sender, request=None, socialaccount=None, **kwargs)`
- **What it does**: Receives allauth's `social_account_removed` and calls `Identifying(user).unlink_orcid(account)`.

```{literalinclude} ../example/reference/identifying.py
:language: python
:caption: reference/identifying.py
:start-at: def disconnect_receiver(
```
