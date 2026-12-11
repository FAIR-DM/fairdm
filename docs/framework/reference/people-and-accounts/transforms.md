# Transforms

The classes in `fairdm.contrib.contributors.utils.transforms` convert between a `Contributor` and an external format. A transform is an instance, and the contract is `export()` and `import_data()`.

## Base class

| Member of `BaseTransform` | Returns | What it does |
|---|---|---|
| `export(contributor)` | `dict` | Converts a contributor to the external format. Raises `NotImplementedError` unless overridden |
| `import_data(data, instance=None, save=True)` | `Contributor` | Converts external data to a contributor, updating `instance` when given. Raises `NotImplementedError` unless overridden |
| `validate(data)` | `bool` | Whether `data` is a `dict`. Override to check more |
| `dictget(data, path, default="")` | Any | Reads a nested value by a list of keys and indexes. Returns `default` when the path does not exist |

## Built-in transforms

The built-in transforms:

| Class | Format | Notes |
|---|---|---|
| `DataCiteTransform` | DataCite Metadata Schema 4.4 creator or contributor | Export adds the default identifier, the given and family names, and the primary affiliation |
| `SchemaOrgTransform` | Schema.org `Person` or `Organization` JSON-LD | Export includes the email address of a person. Use `to_public_schema_org()` for a page |
| `CSLJSONTransform` | CSL-JSON author | Import looks up an existing contributor by ORCID when no `instance` is given |
| `ORCIDTransform` | ORCID Public API v3.0 record | Exports and imports `Person` only. Export raises `TypeError` for an organization |
| `RORTransform` | ROR schema version 2 record | Exports and imports `Organization` only. Export raises `TypeError` for a person |

## Registry access

`ORCIDTransform` and `RORTransform` also talk to the registry:

| Member | Returns | What it does |
|---|---|---|
| `fetch_from_api(identifier)` | `dict` | Fetches the public record with a 10 second timeout. Raises `requests.RequestException` on failure, including a missing record |
| `update_or_create(identifier, force=False, **kwargs)` | `(contributor, created)` | Finds a contributor by `kwargs` or by identifier value. Fetches and updates it when `force` is true or it was last synced more than a day ago. Creates one when none is found |
| `get_or_create(identifier)` | `(contributor, created)` | Finds a contributor by identifier value, or fetches the record and creates one |

## RORTransform

`RORTransform` adds three more:

| Member | Returns | What it does |
|---|---|---|
| `clean_ror_id(ror_id_or_link)` | `str` | The bare ID without the `https://ror.org/` prefix |
| `display_name(data)` | `str` | The name ROR displays, or `""` |
| `import_location(data, org)` | `None` | Sets `city`, `country` and `location` on `org` from the record's first location, without saving. Changes nothing when the record names no place |

## Format functions

The functions `contributor_to_datacite`, `contributor_to_schema_org`, `contributor_to_csljson` and `csljson_to_contributor` wrap the three format transforms. To write your own, see [How to add a transform for another format](../../how-to/data-in-code/add-a-transform-for-another-format.md).
