# ORCID and ROR lookups

A portal finds people in ORCID and organizations in ROR through two classes, `Orcid` and `Ror`. Every request to either registry goes through one module, so all of them share the same timeouts, cache and search limit.

## The two classes

`Orcid` and `Ror` are in `fairdm.contrib.contributors.services.registries`. They are two plain classes with no shared base, and both offer the same four methods. The Contributors tab searches them, and the profile sync and the import transforms fetch records through the same module. Each class's docstring lists the keys of the records it returns.

| Method | Use it to |
|---|---|
| {py:meth}`~fairdm.contrib.contributors.services.registries.Orcid.search`, {py:meth}`~fairdm.contrib.contributors.services.registries.Ror.search` | Search by name, or by identifier when the term is one |
| {py:meth}`~fairdm.contrib.contributors.services.registries.Orcid.fetch`, {py:meth}`~fairdm.contrib.contributors.services.registries.Ror.fetch` | Fetch one record |
| {py:meth}`~fairdm.contrib.contributors.services.registries.Orcid.known`, {py:meth}`~fairdm.contrib.contributors.services.registries.Ror.known` | Find the person or organization the portal already holds under the record's identifier |
| {py:meth}`~fairdm.contrib.contributors.services.registries.Orcid.profile`, {py:meth}`~fairdm.contrib.contributors.services.registries.Ror.profile` | Find that profile, or make a new one from the record |
| {py:meth}`~fairdm.contrib.contributors.services.registries.Orcid.affiliations` | List every organization on a person's public ORCID record |
| {py:meth}`~fairdm.contrib.contributors.services.registries.Ror.resolve` | Find the ROR ID of an organization a Funder Registry, GRID or Ringgold ID names |

A profile is never matched by name, only by identifier. Saving an identifier queues the sync that every `ContributorIdentifier` queues, so a worker fills in the rest of the profile later.

## Requests and limits

Search terms go in a request's parameters and never into its address. No identifier reaches an address unless it matches `ORCID_PATTERN` or `ROR_PATTERN` in `fairdm.contrib.contributors.models`.

| Name | Value | What it sets |
|---|---|---|
| `RESULTS_SHOWN` | `10` | The most matches a search returns |
| `TIMEOUT` | `5` | The seconds a registry has to answer a search or lookup |
| `FETCH_TIMEOUT` | `10` | The seconds a registry has to answer {py:func}`~fairdm.contrib.contributors.services.registries.fetch_record` |
| `SEARCHES_PER_MINUTE` | `60` | The most registry searches one person may make in a minute, counted by {py:func}`~fairdm.contrib.contributors.services.registries.count_search` |
| `KEPT` | `300` | The seconds an answer is kept in the default cache |

A failure raises {py:class}`~fairdm.contrib.contributors.services.registries.RegistryUnavailable`, a person past the search limit raises {py:class}`~fairdm.contrib.contributors.services.registries.SearchLimitReached`, and a 429 from {py:func}`~fairdm.contrib.contributors.services.registries.fetch_record` raises {py:class}`~fairdm.contrib.contributors.services.registries.RegistryRateLimited`. A third registry can make its requests through {py:func}`~fairdm.contrib.contributors.services.registries.ask`, which caches the answer and reads it with a function of its own.
