# ContributorIdentifier

{py:class}`~fairdm.contrib.contributors.models.ContributorIdentifier` is an external identifier of a contributor, such as a person's ORCID iD or an organization's ROR ID. Saving one queues a fetch of the contributor's record from the registry that issued it.

```python
from fairdm.contrib.contributors.models import ContributorIdentifier, Person
from fairdm.core.vocabularies import ORCID

ada = Person.objects.get(name="Ada Lovelace")
ContributorIdentifier.objects.create(
    related=ada, type_id=ORCID, value="0000-0002-1825-0097"
)
```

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

```python
from fairdm.contrib.contributors.models import ContributorIdentifier
from fairdm.core.vocabularies import ORCID

orcid = ContributorIdentifier.objects.get(type_id=ORCID, value="0000-0002-1825-0097")
orcid.get_absolute_url()  # "https://orcid.org/0000-0002-1825-0097"
```

## Members

| Member | Returns | What it does |
|---|---|---|
| `resolver_url` | Property, `str` or `None` | The address the identifier resolves to. The same as `get_absolute_url()` |
| `get_root_url()` | `str` or `None` | The resolver's base address for the type, from `IdentifierLookup` in `fairdm.contrib.contributors.choices` |
| `get_absolute_url()` | `str` or `None` | The root and the value joined, or `None` for a type with no resolver |
| `clean()` | `None` | Refuses a second identifier of the same type on the contributor, and a value already used by any identifier model |

`clean()` raises these errors, each keyed to its field.

| Field | Message |
|---|---|
| `type` | This contributor already has an identifier of type '*type*'. |
| `value` | The identifier '*value*' is already in use. |

```python
from django.core.exceptions import ValidationError

from fairdm.contrib.contributors.models import ContributorIdentifier, Person
from fairdm.core.vocabularies import ORCID

ada = Person.objects.get(name="Ada Lovelace")
second = ContributorIdentifier(related=ada, type_id=ORCID, value="0000-0002-1825-0098")
try:
    second.clean()
except ValidationError as error:
    error.message_dict["type"]  # ["This contributor already has an identifier of type ..."]
```

## Syncing

Creating an identifier, or changing its `value` or `type`, queues {py:func}`~fairdm.contrib.contributors.tasks.sync_contributor_identifier` once the transaction commits. The hook is `dispatch_sync_task()`, which logs a warning and queues nothing when the task cannot be dispatched. The task reads the registry that matches the type, ORCID or ROR, and ignores any other.

| Task | Takes | What it does |
|---|---|---|
| `sync_contributor_identifier` | `identifier_pk` | Fetches the record, applies it to the contributor and records the outcome with `record_fetch()` or `record_failed_fetch()`. It returns `True` on success and `False` otherwise. A failed request is retried up to three times with a growing delay, a 429 with `Retry-After` after the wait it asks for, and the task is limited to ten a minute |
| `refresh_all_contributors` | | Queues a sync for up to 100 ORCID and ROR identifiers whose contributor was never synced or was last synced more than seven days ago, and returns how many it queued |

The weekly task named "Refresh profiles from ORCID and ROR" runs `refresh_all_contributors` on Mondays at 03:00 in the portal's time zone. It is created when the database is migrated, and a portal that changes, renames or disables it keeps its choice. Run a sync without a worker as the how-to on [syncing a profile without Celery](../how-to/sync-a-profile-from-orcid-or-ror-without-celery.md) shows.

A fetched record changes the contributor through two functions in `fairdm.contrib.contributors.tasks`. Neither saves.

| Function | What it does |
|---|---|
| {py:func}`~fairdm.contrib.contributors.tasks.apply_orcid_record` `(data, person)` | Fills a blank `name`, and the first and last names, from the ORCID record |
| {py:func}`~fairdm.contrib.contributors.tasks.apply_ror_record` `(data, organization)` | Sets the city, country and location from the ROR record's first place, and fills a blank name |

The task reads the contributor again under a row lock and saves nothing when the identifier is gone or the person's name is withheld. See [WithheldProfile](withheld-profile.md).

```python
from fairdm.contrib.contributors.tasks import refresh_all_contributors

refresh_all_contributors()  # the number of syncs queued
```
