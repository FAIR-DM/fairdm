# Identifying

`Identifying` reads a person's ORCID iD and the other identifiers they hold, and keeps the profile's ORCID identifier in step with the ORCID account they signed in with.

```python
from allauth.socialaccount.models import SocialAccount

from fairdm.contrib.contributors.services.identifying import Identifying

account = SocialAccount.objects.get(user=ada, provider="orcid")
Identifying(ada).link_orcid(account)
Identifying(ada).orcid()  # "0000-0002-1825-0097"
```

The [accounts guide](../guides/accounts-and-profiles.md#orcid-identity) teaches why an iD counts only when it was signed in with. The model of an identifier is in [ContributorIdentifier](contributor-identifier.md), and the pages that draw it are in [Onboarding steps](onboarding-steps.md#identifiersstepview).

## The Identifying class

`Identifying(person)` takes the person whose identifiers it reads and changes, and holds them as `person`. See {py:class}`~fairdm.contrib.contributors.services.identifying.Identifying`.

| Member | Kind | Returns |
|---|---|---|
| `FORMATS` | class attribute | For each offered type, its `label`, `pattern` and `example` |
| `normalise(type_, value)` | classmethod | The stored form, or `None` |
| `shown(type_, value)` | staticmethod | The form a reader is shown |
| `holder_of(type_, value, exclude=None)` | staticmethod | The identifier row holding the value, or `None` |
| `orcid_account()` | method | The person's `SocialAccount` of provider `orcid`, or `None` |
| `orcid()` | method | The iD the person proved, or `None` |
| `link_orcid(account)` | method | `None` |
| `unlink_orcid(account)` | method | `None` |
| `other_identifiers()` | method | A queryset of `ContributorIdentifier` |
| `save_other_identifiers(rows)` | method | `None` |

### FORMATS

`FORMATS` maps each type a person is offered to a dictionary of `label`, `pattern` and `example`. The pattern is applied with `fullmatch` to a value in upper case without spaces, so a trailing newline or a non-ASCII digit never matches.

| Type | Pattern | Example |
|---|---|---|
| `RESEARCHER_ID` | One to three capital letters, a hyphen, four digits, a hyphen, four digits | `A-1234-2008` |
| `ISNI` | Fifteen digits and a digit or `X` | `0000 0001 2345 6789` |

```python
from fairdm.core.vocabularies import RESEARCHER_ID

Identifying.FORMATS[RESEARCHER_ID]["example"]  # "A-1234-2008"
```

### normalise

`normalise(type_, value)` upper-cases a typed value, removes its spaces and returns it when it matches the type's pattern, `None` when it does not. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.normalise`.

```python
Identifying.normalise(RESEARCHER_ID, "a-1234-2008")  # "A-1234-2008"
```

### shown

`shown(type_, value)` writes an ISNI of sixteen characters in four groups of four and any other value as it is. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.shown`.

```python
Identifying.shown(ISNI, "0000000123456789")  # "0000 0001 2345 6789"
```

### holder_of

`holder_of(type_, value, exclude=None)` finds the row that holds the value in any identifier model. An ISNI is compared with its spaces removed on both sides, so either spelling finds it. `exclude` is a contributor whose own identifiers are not counted. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.holder_of`.

```python
Identifying.holder_of(ORCID, "0000-0002-1825-0097", exclude=ada)
```

### orcid_account

`orcid_account()` returns the person's allauth `SocialAccount` of provider `orcid`, or `None`. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.orcid_account`.

```python
Identifying(ada).orcid_account()
```

### orcid

`orcid()` returns the iD only when the person has an ORCID account and their profile holds an ORCID identifier equal to its `uid`. An account with no matching identifier, or an identifier with no account, gives `None`. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.orcid`.

```python
Identifying(ada).orcid()
```

### link_orcid

`link_orcid(account)` puts the account's iD on the profile. When any profile already holds the iD, the person's own or another, nothing changes. Otherwise the person's own ORCID identifier takes the new value, or one is created. A save that loses a race for the same value leaves the profile as it was. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.link_orcid`.

```python
Identifying(ada).link_orcid(account)
```

### unlink_orcid

`unlink_orcid(account)` deletes the person's ORCID identifier whose value is the account's `uid`. Pass the account allauth sent, because its row is already gone. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.unlink_orcid`.

```python
Identifying(ada).unlink_orcid(account)
```

### other_identifiers

`other_identifiers()` returns the person's `ContributorIdentifier` rows of the offered types, ordered by type. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.other_identifiers`.

```python
Identifying(ada).other_identifiers()
```

### save_other_identifiers

`save_other_identifiers(rows)` takes `(type, value)` pairs, one for each type, with each value already as stored. In one transaction it updates or creates the identifier of each type given and deletes the offered types not given. A type that is not offered is never touched. It raises a `ValidationError` without a code, "Another profile in the portal already holds one of these.", and saves nothing, when another profile holds a value in any identifier table, an ISNI in either spelling. See {py:meth}`~fairdm.contrib.contributors.services.identifying.Identifying.save_other_identifiers`.

```python
Identifying(ada).save_other_identifiers([(RESEARCHER_ID, "A-1234-2008")])
```

## The offered types

`PERSON_IDENTIFIER_TYPES` is `(RESEARCHER_ID, ISNI)`, the types a person may type beside their ORCID iD. The iD itself is never typed, because signing in to ORCID is what proves it.

```python
from fairdm.core.vocabularies import PERSON_IDENTIFIER_TYPES
```

## SocialAccountAdapter

`SocialAccountAdapter.pre_social_login` treats an ORCID login whose process is `connect`, for a signed-in person, as a connect and never claims another profile. `guard_connect` decides the connect, and `refuse_connect` stops it with an error message and a redirect. See {py:class}`~fairdm.contrib.contributors.adapters.SocialAccountAdapter`.

| Case | Result |
|---|---|
| The person already has an ORCID account of another iD | Refused: "Another ORCID iD is already linked to your account. Unlink it before linking this one." |
| A claimed profile of someone else holds the iD | Refused: "This ORCID iD is already held by another profile on this portal. Contact the portal's staff if it is yours." |
| The account already belongs to the person | Its iD is put on the profile with `link_orcid`, because allauth sends no signal for an existing account |
| Anything else | Left to allauth, which links the account. An unclaimed profile holding the iD keeps it and is not claimed |

A refusal redirects to the address the person started from, which allauth keeps in the login's state, and falls back to the connections page. It never follows a `next` read from the callback.

## Receivers

Both receivers are connected in `ContributorsConfig.ready()`. Each acts only for the `orcid` provider and on the user of the login or account it was sent, never on `request.user`, because `request` is `None` when an ORCID sign-in claims an unclaimed profile.

| Receiver | Signal | Calls |
|---|---|---|
| {py:func}`~fairdm.contrib.contributors.signals.link_orcid_on_connect` | allauth `social_account_added` | `Identifying(user).link_orcid(account)` |
| {py:func}`~fairdm.contrib.contributors.signals.unlink_orcid_on_disconnect` | allauth `social_account_removed` | `Identifying(user).unlink_orcid(account)` |
