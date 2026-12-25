# Transforms

A transform converts a `Contributor` to and from an external metadata format, with the same two methods whatever the format: `export` and `import_data`. FairDM ships five, and a transform of your own subclasses `BaseTransform`.

```python
from fairdm.contrib.contributors.models import Person
from fairdm.contrib.contributors.utils.transforms import DataCiteTransform

ada = Person.objects.get(name="Ada Byron")
DataCiteTransform().export(ada)["nameType"]  # "Personal"
```

[Add a transform for another format](../how-to/add-a-transform-for-another-format.md) shows how to write one. Every transform is in `fairdm.contrib.contributors.utils.transforms`.

## BaseTransform

`BaseTransform` is the base class. A transform is an instance, so call `DataCiteTransform().export(...)`. See {py:class}`~fairdm.contrib.contributors.utils.transforms.BaseTransform`.

| Member | Returns | What it does |
|---|---|---|
| `export(contributor)` | `dict` | Converts a contributor to the external format. Raises `NotImplementedError` unless overridden |
| `import_data(data, instance=None, save=True)` | `Contributor` | Converts external data to a contributor, updating `instance` when given and saving when `save` is true. Raises `NotImplementedError` unless overridden |
| `validate(data)` | `bool` | `True` when `data` is a `dict`. Override to check more |
| `dictget(data, path, default="")` | any | Reads a nested value by a list of keys and indexes, and returns `default` when the path does not exist |

```python
BaseTransform().dictget({"person": {"names": [{"given": "Ada"}]}}, ["person", "names", 0, "given"])
# "Ada"
```

## DataCiteTransform

DataCite Metadata Schema 4.4 creator or contributor. See {py:class}`~fairdm.contrib.contributors.utils.transforms.DataCiteTransform`.

| Method | What it does |
|---|---|
| `export(contributor)` | `name`, and `nameType` `"Personal"` or `"Organizational"`. With a default identifier, `nameIdentifiers` of `nameIdentifier`, `nameIdentifierScheme` and `schemeURI`. For a person, `givenName`, `familyName` and, with a primary affiliation, `affiliation` of `name` and, when the organization has an identifier, `affiliationIdentifier` and `affiliationIdentifierScheme` `"ROR"` |
| `import_data(data, instance=None, save=True)` | Makes an `Organization` for `nameType` `"Organizational"` and a `Person` otherwise. Reads `name`, and for a person `givenName` and `familyName`. When saving, each of `nameIdentifiers` whose scheme is the notation of a contributor identifier type becomes a `ContributorIdentifier`, and others are ignored |

```python
from fairdm.contrib.contributors.utils.transforms import DataCiteTransform

DataCiteTransform().import_data({"name": "Geological Survey", "nameType": "Organizational"})
```

## SchemaOrgTransform

Schema.org `Person` or `Organization` as JSON-LD. See {py:class}`~fairdm.contrib.contributors.utils.transforms.SchemaOrgTransform`.

| Method | What it does |
|---|---|
| `export(contributor)` | `@type`, `name`. A person adds `givenName`, `familyName`, `@id` as the ORCID address, `email` and `affiliation` as an `Organization` with its ROR address as `@id`. An organization adds `@id` as its ROR address. Either adds `address` (`PostalAddress` with `addressLocality` and `addressCountry`) when it has a city or a location, `description` from the profile and `url` from the first link |
| `import_data(data, instance=None, save=True)` | `Organization` for `@type` `"Organization"`, `Person` otherwise. Reads `name`, a person's `givenName`, `familyName` and `email`, `description` as the profile and `url` as the links. When saving, an `@id` containing `orcid.org/` or `ror.org/` becomes the identifier of that type |

`export` includes a person's email address. A page uses `Contributor.to_public_schema_org()` instead.

```python
SchemaOrgTransform().export(survey)["@type"]  # "Organization"
```

## CSLJSONTransform

CSL-JSON author. See {py:class}`~fairdm.contrib.contributors.utils.transforms.CSLJSONTransform`.

| Method | What it does |
|---|---|
| `export(contributor)` | A person with a given or family name exports `given` and `family`, anyone else `literal` as the name. Adds `ORCID` as an address when the default identifier is an ORCID iD, and for a person `affiliation` as a list of the primary organization's `name` |
| `import_data(data, instance=None, save=True)` | A row with `given` or `family` is a `Person`, otherwise an `Organization` named by `literal`. With no `instance` and an `ORCID`, finds the contributor holding that iD first. When saving, `ORCID` becomes an identifier |

```python
CSLJSONTransform().export(ada)  # {"given": "Ada", "family": "Byron"}
```

## ORCIDTransform

ORCID Public API v3.0 record, for `Person` only. See {py:class}`~fairdm.contrib.contributors.utils.transforms.ORCIDTransform`.

| Member | Returns | What it does |
|---|---|---|
| `fetch_from_api(orcid_id)` | `dict` | Static. Fetches the public record through the registries module with a 10 second timeout. Raises `requests.HTTPError` "ORCID has no record %s" when there is none, and `requests.RequestException` when the request fails |
| `export(contributor)` | `dict` | `orcid-identifier.path`, and `person` with `name` (`credit-name`, `given-names`, `family-name`), `biography`, `other-names` and `researcher-urls`. Raises `TypeError` "ORCID export only supports Person instances" for an organization |
| `import_data(data, instance=None, save=True)` | `Person` | Records the fetch, reads the name (the credit name, else the given and family names together), the biography, other names and researcher URLs. When saving, in one transaction, saves the person and the ORCID identifier |
| `update_or_create(orcid, force=False, **kwargs)` | `(Person, bool)` | Class method. Finds a person by `kwargs` or by an identifier of that value. Fetches and updates them when `force` is true or they were last synced more than a day ago. Creates one when none is found |
| `get_or_create(orcid)` | `(Person, bool)` | Class method. Finds a person by identifier value, or fetches the record and creates one |

```python
person, created = ORCIDTransform.get_or_create("0000-0002-1825-0097")
```

## RORTransform

ROR schema version 2 record, for `Organization` only. See {py:class}`~fairdm.contrib.contributors.utils.transforms.RORTransform`.

| Member | Returns | What it does |
|---|---|---|
| `clean_ror_id(ror_id_or_link)` | `str` | Static. The bare ID without the `https://ror.org/` prefix |
| `fetch_from_api(ror_id)` | `dict` | Static. Fetches the record from `api.ror.org/v2`. Raises `requests.HTTPError` "ROR has no record %s" when there is none |
| `export(contributor)` | `dict` | `id` as the ROR address, `name`, `aliases` (alternative names longer than five characters), `acronyms` (the rest), `addresses` with `city`, `lat` and `lng`, `country.country_code` and `links`. Raises `TypeError` "ROR export only supports Organization instances" for a person |
| `import_data(data, instance=None, save=True)` | `Organization` | Reads the display name, the aliases and acronyms as alternative names, the place and the links. When saving, saves the organization and its ROR identifier |
| `display_name(data)` | `str` | The name ROR displays, or `""` |
| `import_location(data, org)` | `None` | Sets `city`, `country` and `location` on `org` from the first location's `geonames_details`, without saving. Changes nothing when the record names no place |
| `update_or_create(ror_id, force=False, **kwargs)` | `(Organization, bool)` | Class method, as for ORCID |
| `get_or_create(ror_id)` | `(Organization, bool)` | Class method, as for ORCID |

```python
org, created = RORTransform.get_or_create("https://ror.org/02mhbdp94")
RORTransform.clean_ror_id("https://ror.org/02mhbdp94")  # "02mhbdp94"
```

## Format functions

Four functions wrap the three format transforms.

| Function | Returns |
|---|---|
| {py:func}`~fairdm.contrib.contributors.utils.transforms.contributor_to_datacite` `(contributor)` | `DataCiteTransform().export(contributor)` |
| {py:func}`~fairdm.contrib.contributors.utils.transforms.contributor_to_schema_org` `(contributor)` | `SchemaOrgTransform().export(contributor)` |
| {py:func}`~fairdm.contrib.contributors.utils.transforms.contributor_to_csljson` `(contributor)` | `CSLJSONTransform().export(contributor)` |
| {py:func}`~fairdm.contrib.contributors.utils.transforms.csljson_to_contributor` `(data, save=True)` | `CSLJSONTransform().import_data(data, save=save)` |

```python
from fairdm.contrib.contributors.utils.transforms import contributor_to_csljson

contributor_to_csljson(ada)
```
