# Transforms

A transform converts a `Contributor` to and from an external metadata format, with the same two methods whatever the format: `export` and `import_data`.

FairDM ships five transforms, and a transform of your own subclasses `BaseTransform`. Every transform is in `fairdm.contributors.utils.transforms`, and the steps to [add one for another format](../how-to/add-a-transform-for-another-format.md) show how to write your own.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def datacite_name_type
:end-before: def import_organization
```

## {py:class}`~fairdm.contributors.utils.transforms.BaseTransform`

`BaseTransform` is the base class. A transform is an instance, so you call `DataCiteTransform().export(...)`.

Its type parameter is the kind of contributor `import_data` takes and returns, for type checkers: `ORCIDTransform` subclasses `BaseTransform[Person]`, `RORTransform` subclasses `BaseTransform[Organization]`, and a transform that makes either subclasses `BaseTransform[Contributor]`.

### `BaseTransform.export`

- **Signature**: `export(contributor)`
- **What it does**: Converts a contributor to the external format. A subclass overrides it.
- **Accepts**: A `Contributor`.
- **Returns**: A `dict`.
- **Raises**: `NotImplementedError` unless overridden.

### `BaseTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **Default**: `instance` is `None` and `save` is `True`.
- **What it does**: Converts external data to a contributor, updating `instance` when given and saving when `save` is true. A subclass overrides it.
- **Accepts**: The external data, and an `instance` of the transform's kind of contributor.
- **Returns**: A contributor of the transform's kind.
- **Raises**: `NotImplementedError` unless overridden.

### `BaseTransform.validate`

- **Signature**: `validate(data)`
- **What it does**: Checks the data before it is imported. Override it to check more.
- **Accepts**: The external data.
- **Returns**: `True` when `data` is a `dict`.

### `BaseTransform.dictget`

- **Signature**: `dictget(data, path, default="")`
- **Default**: `default` is `""`.
- **What it does**: Reads a nested value, and gives `default` when the path does not exist.
- **Accepts**: The data and a list of keys and indexes.
- **Returns**: The value, or `default`.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def read_nested_value
:end-before: def datacite_name_type
```

## {py:class}`~fairdm.contributors.utils.transforms.DataCiteTransform`

`DataCiteTransform` reads and writes a DataCite Metadata Schema 4.4 creator or contributor.

### `DataCiteTransform.export`

- **Signature**: `export(contributor)`
- **What it does**: Writes `name`, and `nameType` `"Personal"` or `"Organizational"`. With a default identifier it adds `nameIdentifiers` of `nameIdentifier`, `nameIdentifierScheme` and `schemeURI`. For a person it adds `givenName`, `familyName` and, with a primary affiliation, `affiliation` of `name` and, when the organization has an identifier, `affiliationIdentifier` and `affiliationIdentifierScheme` `"ROR"`.
- **Accepts**: A `Contributor`.
- **Returns**: A `dict`.

### `DataCiteTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **What it does**: Makes an `Organization` for `nameType` `"Organizational"` and a `Person` otherwise. It reads `name`, and for a person `givenName` and `familyName`. When saving, each of `nameIdentifiers` whose scheme is the notation of a contributor identifier type becomes a `ContributorIdentifier`, and others are ignored.
- **Accepts**: A DataCite creator as a `dict`.
- **Returns**: A `Contributor`.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def import_organization
:end-before: def schema_org_type
```

## {py:class}`~fairdm.contributors.utils.transforms.SchemaOrgTransform`

`SchemaOrgTransform` reads and writes a Schema.org `Person` or `Organization` as JSON-LD.

### `SchemaOrgTransform.export`

- **Signature**: `export(contributor, include_email=False)`
- **What it does**: Writes `@type` and `name`. A person adds `givenName`, `familyName`, `@id` as the ORCID address, `email` only when `include_email` is true, and `affiliation` as an `Organization` with its ROR address as `@id`. An organization adds `@id` as its ROR address. Either adds `address` (`PostalAddress` with `addressLocality` and `addressCountry`) when it has a city or a location, `description` from the profile and `url` from the first link.
- **Accepts**: A `Contributor`, and `include_email`, which is `False` unless the caller asks for the address.
- **Returns**: A `dict`.

```{admonition} The email address is written only when asked for
:class: warning

A page never asks for it. `Contributor.to_public_schema_org()` always leaves it out.
```

### `SchemaOrgTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **What it does**: Makes an `Organization` for `@type` `"Organization"` and a `Person` otherwise. It reads `name`, a person's `givenName`, `familyName` and `email`, `description` as the profile and `url` as the links. When saving, an `@id` containing `orcid.org/` or `ror.org/` becomes the identifier of that type.
- **Accepts**: A Schema.org object as a `dict`.
- **Returns**: A `Contributor`.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def schema_org_type
:end-before: def csl_json_author
```

## {py:class}`~fairdm.contributors.utils.transforms.CSLJSONTransform`

`CSLJSONTransform` reads and writes a CSL-JSON author.

### `CSLJSONTransform.export`

- **Signature**: `export(contributor)`
- **What it does**: A person with a given or family name exports `given` and `family`, anyone else `literal` as the name. It adds `ORCID` as an address when the default identifier is an ORCID iD, and for a person `affiliation` as a list of the primary organization's `name`.
- **Accepts**: A `Contributor`.
- **Returns**: A `dict`.

### `CSLJSONTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **What it does**: Makes a `Person` for a row with `given` or `family`, and otherwise an `Organization` named by `literal`. With no `instance` and an `ORCID`, it finds the contributor holding that iD first. When saving, `ORCID` becomes an identifier.
- **Accepts**: A CSL-JSON author as a `dict`.
- **Returns**: A `Contributor`.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def csl_json_author
:end-before: def get_or_create_person
```

## {py:class}`~fairdm.contributors.utils.transforms.ORCIDTransform`

`ORCIDTransform` reads and writes an ORCID Public API v3.0 record, for `Person` only.

### `ORCIDTransform.fetch_from_api`

- **Signature**: `fetch_from_api(orcid_id)`, a static method.
- **What it does**: Fetches the public record through the registries module with a 10 second timeout.
- **Accepts**: A bare ORCID iD.
- **Returns**: A `dict`.
- **Raises**: `requests.HTTPError` "ORCID has no record %s" when there is none, and `requests.RequestException` when the request fails.

### `ORCIDTransform.export`

- **Signature**: `export(contributor)`
- **What it does**: Writes `orcid-identifier.path`, and `person` with `name` (`credit-name`, `given-names`, `family-name`), `biography`, `other-names` and `researcher-urls`.
- **Accepts**: A `Person`.
- **Returns**: A `dict`.
- **Raises**: `TypeError` "ORCID export only supports Person instances" for an organization.

### `ORCIDTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **What it does**: Records the fetch and reads the name (the credit name, else the given and family names together), the biography, other names and researcher URLs. When saving, in one transaction, it saves the person and the ORCID identifier.
- **Accepts**: An ORCID record as a `dict`.
- **Returns**: A `Person`.

### `ORCIDTransform.update_or_create`

- **Signature**: `update_or_create(orcid, force=False, **kwargs)`, a class method.
- **Default**: `force` is `False`.
- **What it does**: Finds a person by `kwargs` or by an identifier of that value. It fetches and updates them when `force` is true or they were last synced more than a day ago, and creates one when none is found.
- **Accepts**: An ORCID iD and the fields to find the person by.
- **Returns**: `(Person, bool)`, where the flag says whether the person was created.

### `ORCIDTransform.get_or_create`

- **Signature**: `get_or_create(orcid)`, a class method.
- **What it does**: Finds a person by identifier value, or fetches the record and creates one.
- **Accepts**: An ORCID iD.
- **Returns**: `(Person, bool)`, where the flag says whether the person was created.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def get_or_create_person
:end-before: def get_or_create_organization
```

## {py:class}`~fairdm.contributors.utils.transforms.RORTransform`

`RORTransform` reads and writes a ROR schema version 2 record, for `Organization` only.

### `RORTransform.clean_ror_id`

- **Signature**: `clean_ror_id(ror_id_or_link)`, a static method.
- **What it does**: Strips the `https://ror.org/` prefix.
- **Accepts**: A ROR ID or its address.
- **Returns**: The bare ID as a `str`.

### `RORTransform.fetch_from_api`

- **Signature**: `fetch_from_api(ror_id)`, a static method.
- **What it does**: Fetches the record from `api.ror.org/v2`.
- **Accepts**: A ROR ID.
- **Returns**: A `dict`.
- **Raises**: `requests.HTTPError` "ROR has no record %s" when there is none.

### `RORTransform.export`

- **Signature**: `export(contributor)`
- **What it does**: Writes `id` as the ROR address, `name`, `aliases` (alternative names longer than five characters), `acronyms` (the rest), `addresses` with `city`, `lat` and `lng`, `country.country_code` and `links`.
- **Accepts**: An `Organization`.
- **Returns**: A `dict`.
- **Raises**: `TypeError` "ROR export only supports Organization instances" for a person.

### `RORTransform.import_data`

- **Signature**: `import_data(data, instance=None, save=True)`
- **What it does**: Reads the display name, the aliases and acronyms as alternative names, the place and the links. When saving, it saves the organization and its ROR identifier.
- **Accepts**: A ROR record as a `dict`.
- **Returns**: An `Organization`.

### `RORTransform.display_name`

- **Signature**: `display_name(data)`
- **What it does**: Reads the name ROR displays.
- **Accepts**: A ROR record.
- **Returns**: The name as a `str`, or `""`.

### `RORTransform.import_location`

- **Signature**: `import_location(data, org)`
- **What it does**: Sets `city`, `country` and `location` on `org` from the first location's `geonames_details`, without saving. It changes nothing when the record names no place.
- **Accepts**: A ROR record and an `Organization`.
- **Returns**: `None`.

### `RORTransform.update_or_create`

- **Signature**: `update_or_create(ror_id, force=False, **kwargs)`, a class method.
- **Default**: `force` is `False`.
- **What it does**: Works as `ORCIDTransform.update_or_create` does, for an organization.
- **Accepts**: A ROR ID and the fields to find the organization by.
- **Returns**: `(Organization, bool)`, where the flag says whether it was created.

### `RORTransform.get_or_create`

- **Signature**: `get_or_create(ror_id)`, a class method.
- **What it does**: Works as `ORCIDTransform.get_or_create` does, for an organization.
- **Accepts**: A ROR ID or its address.
- **Returns**: `(Organization, bool)`, where the flag says whether it was created.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def get_or_create_organization
:end-before: def csl_json_of
```

## Format functions

Four functions wrap the three format transforms.

### {py:func}`~fairdm.contributors.utils.transforms.contributor_to_datacite`

- **Signature**: `contributor_to_datacite(contributor)`
- **What it does**: Calls `DataCiteTransform().export(contributor)`.
- **Returns**: A `dict`.

### {py:func}`~fairdm.contributors.utils.transforms.contributor_to_schema_org`

- **Signature**: `contributor_to_schema_org(contributor, include_email=False)`
- **What it does**: Calls `SchemaOrgTransform().export(contributor, include_email=include_email)`.
- **Returns**: A `dict`.

### {py:func}`~fairdm.contributors.utils.transforms.contributor_to_csljson`

- **Signature**: `contributor_to_csljson(contributor)`
- **What it does**: Calls `CSLJSONTransform().export(contributor)`.
- **Returns**: A `dict`.

### {py:func}`~fairdm.contributors.utils.transforms.csljson_to_contributor`

- **Signature**: `csljson_to_contributor(data, save=True)`
- **Default**: `save` is `True`.
- **What it does**: Calls `CSLJSONTransform().import_data(data, save=save)`.
- **Returns**: A `Contributor`.

```{literalinclude} ../example/reference/transforms.py
:language: python
:caption: reference/transforms.py
:start-at: def csl_json_of
```
