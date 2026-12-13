# Identifying

This page lists `Identifying`, the one place a person's ORCID iD is read and kept in step with their linked ORCID account, the identifier types a person is offered, the connect guard in `SocialAccountAdapter` and the two receivers that call it. It does not cover the `ContributorIdentifier` model, which is in [ContributorIdentifier](contributor-identifier.md), or the pages that draw the iD, which are in [Onboarding steps](onboarding-steps.md).

## The Identifying class

`Identifying(person)` is in `fairdm.contrib.contributors.services.identifying`. `person` is the person whose identifiers it reads and changes.

| Member | Returns | What it does |
|---|---|---|
| `orcid_account()` | `SocialAccount` or `None` | The person's allauth account of provider `orcid` |
| `orcid()` | `str` or `None` | The ORCID iD, only when the person has that account and their profile holds an ORCID identifier equal to the account's `uid`. An account with no matching identifier, or an identifier with no account, gives `None` |
| `link_orcid(account)` | `None` | Puts the account's iD on the profile. When any profile already holds the iD, the person's own or another, nothing changes. Otherwise the person's own ORCID identifier takes the new value, or one is created. A save that loses a race for the same value leaves the profile as it was |
| `unlink_orcid(account)` | `None` | Deletes the person's ORCID identifier whose value is the account's `uid`. Call it with the account allauth sent, because the row is already gone |
| `FORMATS` | `dict` | For each type a person is offered, its `label`, `pattern` and `example` |
| `normalise(type_, value)` | `str` or `None` | Upper-cases a value, removes its spaces and returns it when it matches the type's pattern, else `None`. A pattern is applied with `fullmatch`, so a trailing newline or a non-ASCII digit does not match |
| `holder_of(type_, value, exclude=None)` | identifier or `None` | The identifier row, in any identifier model, that holds the value. An ISNI is compared with its spaces removed on both sides, so either spelling finds it. `exclude` is a contributor whose own identifiers are not counted |

`FORMATS`, `normalise` and `holder_of` are members of the `Identifying` class and take no person.

`other_identifiers()` returns the person's identifiers of the offered types. `save_other_identifiers(rows)` takes pairs of a type and a value, in one transaction. It updates or creates the identifier of each type given, deletes the offered types not given, and leaves every other type of identifier alone. The method checks each value with `holder_of` inside the transaction, so a value another profile holds, in any identifier model and for an ISNI in either spelling, raises a `ValidationError` and changes nothing.

## Identifier types a person is offered

`fairdm.core.vocabularies.PERSON_IDENTIFIER_TYPES` is `(RESEARCHER_ID, ISNI)`. The ORCID iD is never typed: it is proved by signing in to ORCID. The published person collection of the identifier types vocabulary does not list ISNI, so the portal names the offered types in its own code.

| Type | Format | Stored as |
|---|---|---|
| ResearcherID | One to three capital letters, a hyphen, four digits, a hyphen and four digits, such as `A-1234-2008` | Upper case |
| ISNI | Fifteen digits and a digit or `X`, with or without a space between groups of four | Upper case, without spaces |

## Linking from a signed-in account

`SocialAccountAdapter.pre_social_login` treats an ORCID login whose state process is `connect`, for a signed-in person, as a connect and not a sign-in. It never claims another profile. In that case:

- A claimed profile of someone else holding the iD refuses the connect with an error message.
- An ORCID account of a different iD already linked to the person refuses it the same way. The person unlinks the first account on the connections page.
- An account that already belongs to the person has its iD put on the profile through `link_orcid`, because allauth sends no signal for an existing account.
- Anything else is left to allauth, which links the account to the person. An unclaimed profile holding the iD keeps it and is not claimed.

A refusal redirects to the address the person started from, which allauth keeps in the login's state, and falls back to the connections page. It never follows a `next` read from the callback. Sign-up and sign-in behave as before.

## Receivers

`link_orcid_on_connect` is connected to allauth's `social_account_added` and `unlink_orcid_on_disconnect` to `social_account_removed`, both in `ContributorsConfig.ready()`. Each acts only for the `orcid` provider and on the user of the login or account it was sent, never on `request.user`, because `request` is `None` when an ORCID sign-in claims an unclaimed profile.
