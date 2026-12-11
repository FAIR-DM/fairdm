# Affiliating

This page lists `Affiliating`, the one place a person's affiliations to organizations are added, ended and removed, and the parts it reads: `AffiliationQuerySet.managers()`, `Organization.domains()`, the department on `Affiliation` and the ORCID and ROR lookups it relies on. It does not cover the `Affiliation` model's fields, which are in [Contributor models](contributor-models.md), or the screens that call it, which are in [Onboarding steps](onboarding-steps.md).

## The Affiliating class

`Affiliating(person)` is in `fairdm.contrib.contributors.services.affiliating`. `person` is the person whose affiliations it changes. A refusal is an `AffiliationRefused`, an exception whose message is the sentence the person reads, so a page can show it as it is.

| Method | Returns | What it does |
|---|---|---|
| `has_confirmed_email_at(organization)` | `bool` | True when `confirmed_email_at(organization)` finds an address, so one of the person's verified email addresses is at one of `organization.domains()`, as `Organization.has_email_at` decides |
| `confirmed_email_at(organization)` | `str` or `None` | The first of the person's verified email addresses that is at one of `organization.domains()`, in the order they were added, or `None` when none is. An unverified address never counts |
| `create_organization(name, kind, city, *, parent=None, website='', profile='', department='', start='', end='', primary=False)` | `Organization` | Makes an organization the portal does not hold and the person's affiliation to it of owner type, together or not at all. `parent` makes it part of another organization, `profile` is its description and `website` becomes the only entry of its `links`, both empty for none. The affiliation takes the primary rule of `affiliate`. Raises `AffiliationRefused`, making nothing, when `end` is given, because a new organization has no past owner |
| `affiliate(organization, *, department, start, end, primary)` | `Affiliation` | Adds the organization to the person's affiliations. It is of member type when the person has a verified email address at the organization or nobody else manages it, and pending otherwise. It is primary when the person has no current affiliation or `primary` is set, and never when it has ended. `start` and `end` are partial dates (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), empty for none. Raises `AffiliationRefused`, changing nothing, when the person already has an affiliation to the organization |
| `end(affiliation)` | `None` | Sets Until to the current year and clears primary. No other affiliation becomes primary. Raises `AffiliationRefused` for owner type and for an affiliation that has already ended |
| `remove(affiliation)` | `None` | Deletes the affiliation and leaves the organization. Raises `AffiliationRefused` for owner type |
| `make_primary(affiliation)` | `None` | Makes a current affiliation the person's only primary one. Raises `AffiliationRefused` for an ended affiliation |

`end`, `remove` and `make_primary` also refuse an affiliation that is not the person's.

## Managers

`AffiliationQuerySet.managers()` returns the current owner and administrator affiliations of an organization. The caller leaves out the person adding with `.exclude(person=...)`. An ended affiliation is not a manager.

## Domains

`Organization.has_email_at(address, domains=None)` says whether an email address is at the organization. The whole host is compared in lower case, and it matches a domain exactly or as a subdomain, so `user@mail.example.org` is at `example.org` while `user@evil-example.org` and `user@example.org.evil.net` are not. A caller that checks several addresses passes the domains it has read, so they are read once. Without them, the method reads `domains()`.

`Organization.domains()` returns the internet domains whose email addresses belong to the organization, in lower case. They are ROR's, read from the organization's stored ROR record. An organization that holds a ROR ID and has no stored record asks ROR once and keeps the record. When ROR cannot be asked, no domains are returned and nothing is stored. Only an organization that holds no ROR ID takes the domains of the organization it is part of.

## Department

`Affiliation.department` holds the department or group for one person at one organization. It is not an organization of its own.

## Registries

`Ror().data(identifier)` returns the raw ROR record, or `None`. A record from `Ror().search` and `Ror().fetch` has `domains`. `Ror().profile(record)` makes a new organization through `RORTransform().import_data`, so it carries ROR's aliases and acronyms, its place, its links and its ROR identifier, and finds the organization the portal already holds under the ID first.

Each row of `Orcid().affiliations(orcid_id)` also has `start`, `end` and `department`: the dates as partial-date strings and the department, each empty when the record has none.
