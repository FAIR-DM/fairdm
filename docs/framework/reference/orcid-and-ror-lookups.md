# ORCID and ROR lookups

Every request to ORCID or ROR goes through one module, so all of them share its timeouts, its cache and its search limit.

`Orcid` finds people in ORCID and `Ror` finds organizations in ROR. The lookups [feed a profile](../guides/accounts-and-profiles.md#orcid-identity), and the how-to guide to [import people from ORCID](../how-to/import-people-from-orcid.md) uses them in bulk. All names on this page are in `fairdm.contrib.contributors.services.registries`.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def find_and_make_profiles
:end-before: def orcid_id_in_address
```

## {py:class}`~fairdm.contrib.contributors.services.registries.Orcid`

`Orcid` has no base class and no constructor arguments. A record is a dictionary of `id`, `shown_id` (the ORCID iD), `name`, `given`, `family`, `employer` (the first current employer, or `""`) and `detail` (what tells namesakes apart). A person is never matched by name, only by iD.

### `Orcid.identifier_in`

- **Signature**: `identifier_in(text)`
- **What it does**: Reads the bare iD out of `text`.
- **Accepts**: An iD or the address of one.
- **Returns**: The iD as a `str`, or `None`.

### `Orcid.search`

- **Signature**: `search(term, affiliation="")`
- **Default**: `affiliation` is `""`.
- **What it does**: Searches by name, or looks an iD up when `term` is one. It returns at most `RESULTS_SHOWN` records of people with a public name.
- **Accepts**: A name, an iD or the address of one. `affiliation` is part of the name of an organization on the person's record.
- **Returns**: `{"results", "more"}`, where `more` says whether the registry holds more.
- **Raises**: `RegistryUnavailable`.

### `Orcid.fetch`

- **Signature**: `fetch(identifier)`
- **What it does**: Fetches one person's public record.
- **Accepts**: An iD or its address.
- **Returns**: The record, or `None` for a malformed identifier (refused before any request), for no such record and for a record with no public name.
- **Raises**: `RegistryUnavailable`.

### `Orcid.known`

- **Signature**: `known(record)`
- **What it does**: Finds the person the portal already holds under the record's iD.
- **Accepts**: A record from `search` or `fetch`.
- **Returns**: A `Person`, or `None`.

### `Orcid.profile`

- **Signature**: `profile(record)`
- **What it does**: Finds the person the portal holds under the iD, or makes one with the name and the iD, no email address, an unusable password and no account. Saving an identifier queues the sync every `ContributorIdentifier` queues, so a worker fills in the rest of the profile later.
- **Accepts**: A record from `search` or `fetch`.
- **Returns**: A `Person`.

### `Orcid.affiliations`

- **Signature**: `affiliations(orcid_id)`
- **What it does**: Lists every organization on the person's public record, current ones first and then the most recently ended. ORCID names an organization by its ROR ID or by a Funder Registry, Ringgold or GRID ID, and the last three are resolved through `Ror().resolve`.
- **Accepts**: A bare iD.
- **Returns**: A `list` of dictionaries of `name`, `ror` (the ROR ID, or `""` when none could be found), `current`, `start` and `end` (partial dates `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, `""` when ORCID gives none) and `department`. The list is empty when ORCID could not be reached.

### `Orcid.queries_for`

- **Signature**: `queries_for(term, affiliation="")`
- **Default**: `affiliation` is `""`.
- **What it does**: Builds the fielded name queries a search tries in turn, the strictest first.
- **Accepts**: A name and, optionally, an organization's name.
- **Returns**: A `list` of queries, empty when the term has no words.

The helpers `words_of(text)`, `all_words(field, words)`, `results_from(body)`, `found_in(entry)`, `record_of(...)`, `read_record(orcid_id, body)`, `date_of(date)`, `ror_for(source, value)` and `affiliations_from(body)` shape ORCID's answers for the methods above.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def orcid_id_in_address
:end-before: def resolve_grid_id
```

## {py:class}`~fairdm.contrib.contributors.services.registries.Ror`

`Ror` has the same methods as `Orcid`, apart from `affiliations` and `queries_for`, and the same shape of result. A record is a dictionary of `id` (the ROR address), `shown_id` (the address without its scheme), `name` (ROR's display name), `detail` (its kind and where it is), `place`, `kind`, `parent` (the name of the organization it is part of, or `""`), `others` (aliases and acronyms) and `domains` (lower case).

### `Ror.identifier_in`

- **Signature**: `identifier_in(text)`
- **What it does**: Reads the bare ROR ID out of `text`.
- **Accepts**: An ID or the address of one.
- **Returns**: The ID as a `str`, or `None`.

### `Ror.search`

- **Signature**: `search(term)`
- **What it does**: Searches by name, or looks an ID up when `term` is one. It returns at most `RESULTS_SHOWN` active organizations.
- **Accepts**: A name, a ROR ID or the address of one.
- **Returns**: `{"results", "more"}`, where `more` says whether the registry holds more.
- **Raises**: `RegistryUnavailable`.

### `Ror.fetch`

- **Signature**: `fetch(identifier)`
- **What it does**: Fetches one organization's record.
- **Accepts**: A ROR ID or its address.
- **Returns**: The record, or `None` for a malformed identifier (refused before any request), for no such record and for an organization that is not active.
- **Raises**: `RegistryUnavailable`.

### `Ror.data`

- **Signature**: `data(identifier)`
- **What it does**: Reads the record as ROR gives it, whatever its status. `fetch` and `data` for one ID ask ROR once.
- **Accepts**: A ROR ID or its address.
- **Returns**: A `dict`, or `None`.

### `Ror.known`

- **Signature**: `known(record)`
- **What it does**: Finds the organization the portal already holds under the record's ROR ID.
- **Accepts**: A record from `search` or `fetch`.
- **Returns**: An `Organization`, or `None`.

### `Ror.profile`

- **Signature**: `profile(record)`
- **What it does**: Finds the organization the portal holds under the ID, or makes one from ROR's whole record, with its display name, other names and acronyms, place, links, ROR ID and the record itself.
- **Accepts**: A record from `search` or `fetch`.
- **Returns**: An `Organization`.
- **Raises**: `RegistryUnavailable` when the organization is not held and ROR cannot be asked.

### `Ror.resolve`

- **Signature**: `resolve(source, value)`
- **What it does**: Finds the ROR ID of an organization another registry identifies. An identifier that no organization holds, or that several do, finds nothing.
- **Accepts**: `source`, which is `FUNDREF`, `GRID` or `RINGGOLD`, and the identifier.
- **Returns**: The bare ROR ID as a `str`, or `None`.
- **Raises**: `RegistryUnavailable`.

The helpers `results_from(body)`, `record_of(item)`, `whole_record(body)` and `sole_id_from(body)` shape ROR's answers.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def resolve_grid_id
:end-before: def limits
```

## Limits

Search terms go in a request's parameters and never into its address. No identifier reaches an address unless it matches `ORCID_PATTERN` or `ROR_PATTERN` of `fairdm.contrib.contributors.models`.

### `RESULTS_SHOWN`

- **Type**: `int`.
- **Default**: `10`.
- **What it does**: Sets the most matches a search returns.

### `TIMEOUT`

- **Type**: `int`.
- **Default**: `5`.
- **What it does**: Sets the seconds a registry has to answer a search or lookup made through `ask`.

### `FETCH_TIMEOUT`

- **Type**: `int`.
- **Default**: `10`.
- **What it does**: Sets the seconds a registry has to answer `fetch_record`.

### `SEARCHES_PER_MINUTE`

- **Type**: `int`.
- **Default**: `60`.
- **What it does**: Sets the most registry searches one person may make in a minute.

### `KEPT`

- **Type**: `int`.
- **Default**: `300`.
- **What it does**: Sets the seconds an answer is kept in the default cache.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def limits
:end-before: def count_a_search
```

## Functions

These four sit beside the two classes in the same module.

### {py:func}`~fairdm.contrib.contributors.services.registries.count_search`

- **Signature**: `count_search(user)`
- **What it does**: Counts one search against the person in the default cache for the minute it began in. A cache that keeps nothing cannot count and never refuses.
- **Accepts**: The person who searches.
- **Returns**: `None`.
- **Raises**: `SearchLimitReached` past `SEARCHES_PER_MINUTE`.

### {py:func}`~fairdm.contrib.contributors.services.registries.ask`

- **Signature**: `ask(address, parse, *, params=None, headers=None, missing_ok=False)`
- **Default**: `params` and `headers` are `None`, and `missing_ok` is `False`.
- **What it does**: Requests an address and reads its answer with `parse`, unless it is kept. The answer is kept under the address, the parameters and the active language. A failure is not kept.
- **Accepts**: An address and a function that reads the decoded answer. A 404 is an answer when `missing_ok` is true, and gives `None`.
- **Returns**: What `parse` returns.
- **Raises**: `RegistryUnavailable` for a failed request, a status other than 200 or a `parse` that cannot read the answer.

### {py:func}`~fairdm.contrib.contributors.services.registries.fetch_record`

- **Signature**: `fetch_record(address, headers=None)`
- **Default**: `headers` is `None`.
- **What it does**: Fetches one record for a profile, uncached, as the sync and the transforms do. Retrying is the caller's.
- **Accepts**: An address.
- **Returns**: A `dict`, or `None` on a 404.
- **Raises**: `RegistryRateLimited` on a 429, `requests.RequestException` for another failure and `ValueError` for an answer that is not JSON.

### {py:func}`~fairdm.contrib.contributors.services.registries.seconds_to_wait`

- **Signature**: `seconds_to_wait(retry_after)`
- **What it does**: Reads a `Retry-After` header as whole seconds that are never negative.
- **Accepts**: A number of seconds or an HTTP date.
- **Returns**: An `int`, or `None` when it says nothing.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def count_a_search
:end-before: def fetch_or_none
```

## Exceptions

Each is in the same module.

### {py:class}`~fairdm.contrib.contributors.services.registries.RegistryUnavailable`

- **Signature**: `RegistryUnavailable`, an `Exception`.
- **What it does**: Is raised when a registry could not be asked, answered with a status other than success or answered in a form it does not document.

### {py:class}`~fairdm.contrib.contributors.services.registries.SearchLimitReached`

- **Signature**: `SearchLimitReached`, a `RegistryUnavailable`.
- **What it does**: Is raised when a person searched more than `SEARCHES_PER_MINUTE` times in a minute.

### {py:class}`~fairdm.contrib.contributors.services.registries.RegistryRateLimited`

- **Signature**: `RegistryRateLimited`, a `requests.RequestException`.
- **What it does**: Is raised when a registry answered 429.
- **Accepts**: `retry_after`, the seconds it asked to wait, or `None`, kept as an attribute.

```{literalinclude} ../example/reference/orcid_and_ror_lookups.py
:language: python
:caption: reference/orcid_and_ror_lookups.py
:start-at: def fetch_or_none
```
