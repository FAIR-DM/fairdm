# ORCID and ROR lookups

`Orcid` and `Ror` find people in ORCID and organizations in ROR. Every request to either registry goes through the same module, so all of them share its timeouts, its cache and its search limit.

```python
from fairdm.contrib.contributors.services.registries import Orcid, Ror

found = Orcid().search("Byron", affiliation="Geological Survey")
person = Orcid().profile(found["results"][0])
organization = Ror().profile(Ror().fetch("02mhbdp94"))
```

The [accounts guide](../guides/accounts-and-profiles.md#orcid-identity) teaches how the lookups feed a profile, and [Import people from ORCID](../how-to/import-people-from-orcid.md) uses them in bulk. All names on this page are in `fairdm.contrib.contributors.services.registries`.

## Orcid

`Orcid` has no base class and no constructor arguments. A record is a dictionary of `id`, `shown_id` (the ORCID iD), `name`, `given`, `family`, `employer` (the first current employer, or `""`) and `detail` (what tells namesakes apart). A person is never matched by name, only by iD. See {py:class}`~fairdm.contrib.contributors.services.registries.Orcid`.

| Method | Returns | What it does |
|---|---|---|
| `identifier_in(text)` | `str` or `None` | The bare iD when `text` is one or the address of one |
| `search(term, affiliation="")` | `{"results", "more"}` | A name search, or an iD lookup when `term` is one. At most `RESULTS_SHOWN` records of people with a public name, and whether the registry holds more. `affiliation` is part of the name of an organization on the person's record. Raises `RegistryUnavailable` |
| `fetch(identifier)` | record or `None` | One person's public record from the iD or its address. `None` for a malformed identifier, which is refused before any request, for no such record and for a record with no public name. Raises `RegistryUnavailable` |
| `known(record)` | `Person` or `None` | The person the portal already holds under the record's iD |
| `profile(record)` | `Person` | The person the portal holds under the iD, or a new one with the name and the iD, no email address, an unusable password and no account |
| `affiliations(orcid_id)` | `list` | Every organization on the person's public record, current ones first and then the most recently ended |
| `queries_for(term, affiliation="")` | `list` | The fielded name queries a search tries in turn, the strictest first, none when the term has no words |

Each row of `affiliations` is a dictionary of `name`, `ror` (the ROR ID, or `""` when none could be found), `current`, `start` and `end` (partial dates `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, `""` when ORCID gives none) and `department`. The list is empty when ORCID could not be reached. ORCID names an organization by its ROR ID or by a Funder Registry, Ringgold or GRID ID, and the last three are resolved through `Ror().resolve`. Saving an identifier queues the sync every `ContributorIdentifier` queues, so a worker fills in the rest of the profile later.

The helpers `words_of(text)`, `all_words(field, words)`, `results_from(body)`, `found_in(entry)`, `record_of(...)`, `read_record(orcid_id, body)`, `date_of(date)`, `ror_for(source, value)` and `affiliations_from(body)` shape ORCID's answers for the methods above.

```python
Orcid().identifier_in("https://orcid.org/0000-0002-1825-0097")  # "0000-0002-1825-0097"
```

## Ror

`Ror` has the same four methods and the same shape of result. A record is a dictionary of `id` (the ROR address), `shown_id` (the address without its scheme), `name` (ROR's display name), `detail` (its kind and where it is), `place`, `kind`, `parent` (the name of the organization it is part of, or `""`), `others` (aliases and acronyms) and `domains` (lower case). See {py:class}`~fairdm.contrib.contributors.services.registries.Ror`.

| Method | Returns | What it does |
|---|---|---|
| `identifier_in(text)` | `str` or `None` | The bare ROR ID when `text` is one or the address of one |
| `search(term)` | `{"results", "more"}` | A name search, or an ID lookup when `term` is one. At most `RESULTS_SHOWN` active organizations. Raises `RegistryUnavailable` |
| `fetch(identifier)` | record or `None` | One organization's record. `None` for a malformed identifier, which is refused before any request, for no such record and for an organization that is not active. Raises `RegistryUnavailable` |
| `data(identifier)` | `dict` or `None` | The record as ROR gives it, whatever its status. `fetch` and `data` for one ID ask ROR once |
| `known(record)` | `Organization` or `None` | The organization the portal already holds under the record's ROR ID |
| `profile(record)` | `Organization` | The organization the portal holds under the ID, or a new one made from ROR's whole record, with its display name, other names and acronyms, place, links, ROR ID and the record itself. Raises `RegistryUnavailable` when it is not held and ROR cannot be asked |
| `resolve(source, value)` | `str` or `None` | The bare ROR ID of an organization another registry identifies. `source` is `FUNDREF`, `GRID` or `RINGGOLD`. An identifier that no organization holds, or that several do, finds nothing. Raises `RegistryUnavailable` |

The helpers `results_from(body)`, `record_of(item)`, `whole_record(body)` and `sole_id_from(body)` shape ROR's answers.

```python
Ror().resolve("GRID", "grid.10894.34")
```

## Limits

Search terms go in a request's parameters and never into its address. No identifier reaches an address unless it matches `ORCID_PATTERN` or `ROR_PATTERN` of `fairdm.contrib.contributors.models`.

| Name | Value | What it sets |
|---|---|---|
| `RESULTS_SHOWN` | `10` | The most matches a search returns |
| `TIMEOUT` | `5` | Seconds a registry has to answer a search or lookup made through `ask` |
| `FETCH_TIMEOUT` | `10` | Seconds a registry has to answer `fetch_record` |
| `SEARCHES_PER_MINUTE` | `60` | The most registry searches one person may make in a minute |
| `KEPT` | `300` | Seconds an answer is kept in the default cache |

## Functions

| Function | Returns | What it does |
|---|---|---|
| {py:func}`~fairdm.contrib.contributors.services.registries.count_search` `(user)` | `None` | Counts one search against the person in the default cache for the minute it began in. Raises `SearchLimitReached` past `SEARCHES_PER_MINUTE`. A cache that keeps nothing cannot count and never refuses |
| {py:func}`~fairdm.contrib.contributors.services.registries.ask` `(address, parse, *, params=None, headers=None, missing_ok=False)` | what `parse` returns | Requests an address and reads its answer with `parse`, unless it is kept. The answer is kept under the address, the parameters and the active language. A 404 is an answer when `missing_ok` is true, and `None`. A failed request, a status other than 200 or a `parse` that cannot read the answer raises `RegistryUnavailable`, and a failure is not kept |
| {py:func}`~fairdm.contrib.contributors.services.registries.fetch_record` `(address, headers=None)` | `dict` or `None` | Fetches one record for a profile, uncached, as the sync and the transforms do. `None` on a 404. Raises `RegistryRateLimited` on a 429, `requests.RequestException` for another failure and `ValueError` for an answer that is not JSON. Retrying is the caller's |
| {py:func}`~fairdm.contrib.contributors.services.registries.seconds_to_wait` `(retry_after)` | `int` or `None` | Reads a `Retry-After` header, a number of seconds or an HTTP date, as whole seconds that are never negative. `None` when it says nothing |

```python
from fairdm.contrib.contributors.services.registries import count_search

count_search(ada)
```

## Exceptions

| Exception | Base | Raised when | Attributes |
|---|---|---|---|
| {py:class}`~fairdm.contrib.contributors.services.registries.RegistryUnavailable` | `Exception` | A registry could not be asked, answered with a status other than success or answered in a form it does not document | |
| {py:class}`~fairdm.contrib.contributors.services.registries.SearchLimitReached` | `RegistryUnavailable` | A person searched more than `SEARCHES_PER_MINUTE` times in a minute | |
| {py:class}`~fairdm.contrib.contributors.services.registries.RegistryRateLimited` | `requests.RequestException` | A registry answered 429 | `retry_after`, the seconds it asked to wait or `None` |

```python
from fairdm.contrib.contributors.services.registries import RegistryUnavailable

try:
    Ror().fetch("02mhbdp94")
except RegistryUnavailable:
    ...
```
