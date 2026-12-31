# ContributorIdentifier

{py:class}`~fairdm.contributors.models.ContributorIdentifier` is an external identifier of a contributor, such as a person's ORCID iD or an organization's ROR ID. Saving one queues a fetch of the contributor's record from the registry that issued it.

The class extends `AbstractIdentifier`, the base of every identifier model in FairDM, so `value`, `get_root_url()` and `get_absolute_url()` come from there. A contributor reads its identifiers as `identifiers`. How a person claims a profile with an ORCID iD is taught in the guide to [accounts and profiles](../guides/accounts-and-profiles.md), and the lookups themselves are in [ORCID and ROR lookups](orcid-and-ror-lookups.md).

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `type` | `ConceptField` on the identifier types vocabulary, limited to its `contributor` collection, no reverse accessor | None, required | No, no | The kind of identifier, from the contributor identifier types. |
| `related` | `ForeignKey` to `Contributor`, `CASCADE`, reverse accessor `identifiers` | None, required | No, no | The contributor this identifier belongs to. |
| `value` | `CharField(max_length=255)`, unique, indexed | None, required | No, no | The identifier as the issuing service writes it. |

`value` is unique across every identifier model, so no two records of any kind share one. The model has no `added` or `modified` field. Assign a type through `type_id` with the address of a concept, as `ORCID` and `ROR` in `fairdm.core.vocabularies` are.

The contributor collection offers six types.

| Concept | Resolves to |
|---|---|
| `orcid` | `https://orcid.org/` followed by the value |
| `researcher-id` | Nothing. `get_absolute_url()` returns `None` |
| `ror` | `https://ror.org/` followed by the value |
| `wikidata` | `https://www.wikidata.org/wiki/` followed by the value |
| `isni` | `https://isni.org/isni/` followed by the value without spaces |
| `crossref-funder-id` | `https://doi.org/` followed by the value |

A contributor holds at most one identifier of each type. The constraint `contributoridentifier_unique_type` enforces it on `related` and `type`.

```{literalinclude} ../example/reference/contributor_identifier.py
:language: python
:caption: reference/contributor_identifier.py
:start-at: def add_orcid(
:end-before: def resolver_address(
```

## Members

The members below turn an identifier into an address and check it.

### `resolver_url`

- **Signature**: `resolver_url`, a property.
- **What it does**: Gives the address the identifier resolves to. It is the same as `get_absolute_url()`.
- **Returns**: A `str` or `None`.

### `get_root_url()`

- **Signature**: `get_root_url()`
- **What it does**: Gives the resolver's base address for the type, from `IdentifierLookup` in `fairdm.contributors.choices`.
- **Returns**: A `str` or `None`.

### `get_absolute_url()`

- **Signature**: `get_absolute_url()`
- **What it does**: Joins the root and the value, or gives `None` for a type with no resolver.
- **Returns**: A `str` or `None`.

```{literalinclude} ../example/reference/contributor_identifier.py
:language: python
:caption: reference/contributor_identifier.py
:start-at: def resolver_address(
:end-before: def second_of_a_type(
```

### `clean()`

- **Signature**: `clean()`
- **What it does**: Refuses a second identifier of the same type on the contributor, and a value already used by any identifier model.
- **Returns**: `None`.
- **Raises**: A `ValidationError` keyed to the field, with the messages below.

| Field | Message |
|---|---|
| `type` | This contributor already has an identifier of type '*type*'. |
| `value` | The identifier '*value*' is already in use. |

```{literalinclude} ../example/reference/contributor_identifier.py
:language: python
:caption: reference/contributor_identifier.py
:start-at: def second_of_a_type(
:end-before: def refresh(
```

### `store_ror_without_its_address()`

- **Signature**: `store_ror_without_its_address()`
- **What it does**: Runs as a hook before every save. A `ror` identifier is stored as the bare ID, so `https://ror.org/02nr0ka47` and `02nr0ka47` are saved as `02nr0ka47`. Other types are left as given.

## Syncing

Creating an identifier, or changing its `value` or `type`, queues {py:func}`~fairdm.contributors.tasks.sync_contributor_identifier` once the transaction commits. The hook is `dispatch_sync_task()`, which logs a warning and queues nothing when the task cannot be dispatched. The task reads the registry that matches the type, ORCID or ROR, and ignores any other.

### `sync_contributor_identifier`

- **Signature**: `sync_contributor_identifier(identifier_pk)`, a task.
- **What it does**: Fetches the record, applies it to the contributor and records the outcome with `record_fetch()` or `record_failed_fetch()`. A failed request is retried up to three times with a growing delay, a 429 with `Retry-After` after the wait it asks for, and the task is limited to ten a minute. It reads the contributor again under a row lock and saves nothing when the identifier is gone or the person's name is [withheld](withheld-profile.md).
- **Accepts**: `identifier_pk`.
- **Returns**: `True` on success and `False` otherwise.

### `refresh_all_contributors`

- **Signature**: `refresh_all_contributors()`, a task.
- **What it does**: Queues a sync for up to 100 ORCID and ROR identifiers whose contributor was never synced or was last synced more than seven days ago. The weekly task named "Refresh profiles from ORCID and ROR" runs it on Mondays at 03:00 in the portal's time zone. It is created when the database is migrated, and a portal that changes, renames or disables it keeps its choice. Run a sync without a worker as the how-to on [syncing a profile without Celery](../how-to/sync-a-profile-from-orcid-or-ror-without-celery.md) shows.
- **Returns**: How many syncs it queued.

```{literalinclude} ../example/reference/contributor_identifier.py
:language: python
:caption: reference/contributor_identifier.py
:start-at: def refresh(
:end-before: def fill_a_name(
```

A fetched record changes the contributor through two functions in `fairdm.contributors.tasks`. Neither saves.

### {py:func}`~fairdm.contributors.tasks.apply_orcid_record`

- **Signature**: `apply_orcid_record(data, person)`
- **What it does**: Fills a blank `name`, and the first and last names, from the ORCID record.

### {py:func}`~fairdm.contributors.tasks.apply_ror_record`

- **Signature**: `apply_ror_record(data, organization)`
- **What it does**: Sets the city, country and location from the ROR record's first place, and fills a blank name.

```{literalinclude} ../example/reference/contributor_identifier.py
:language: python
:caption: reference/contributor_identifier.py
:start-at: def fill_a_name(
```
