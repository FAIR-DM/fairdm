# JSON-LD writer

The JSON-LD writer describes a project, dataset, sample, measurement, person or organization as schema.org, which search engines and Google Dataset Search read. Reach for this page to find what each kind carries, the functions that write it and the class to subclass to describe a kind differently.

The `jsonld` format of the [metadata format list](../guides/the-rest-api.md) calls {py:func}`~fairdm.contrib.formats.writers.jsonld.write`, and so does the head of every record page: the page's `json_ld` context entry is {py:class}`~fairdm.contrib.formats.writers.jsonld.JsonLd` output, so the script in the page and the downloaded file are the same description. The format is served as `application/ld+json` with the profile `https://schema.org/`. The `json` format, `application/json`, is registered beside it and is the API's own serializer. The writer is in `fairdm.contrib.formats.writers.jsonld`, and `CONTEXT` there is `https://schema.org/`.

```python
from fairdm.contrib.formats.writers import jsonld

text = jsonld.write(sample, request)
```

## What each kind gives

| Record | schema.org type | Carries |
|---|---|---|
| Project | `ResearchProject` | Address, name, abstract, creators, other contributors and publisher |
| Dataset | `Dataset` | Address, name, identifier, abstract, licence, keywords, creators, other contributors, publisher, collection period, the variables measured, the project and the site's catalogue |
| Sample | `Thing` | `additionalType` naming the sample type, address, name, identifier, notes, creators, other contributors, publisher, its location as `spatialCoverage` and `isPartOf` naming the dataset |
| Measurement | `Dataset` | The same, with `measurementTechnique` naming the measurement type |
| Person, organization | `Person`, `Organization` | What `Contributor.to_public_schema_org()` gives |

Every kind gives the address of its page as both `@id` and `url`, and a person's or organization's ORCID iD or ROR ID and the link they gave are `sameAs`. A dataset's `isPartOf` names its project and a sample's or measurement's names its dataset, each as a node with its own `@id`. A creator or contributor is the person's or organization's own description, with the ORCID iD or ROR ID as `@id` and the affiliation their page shows. A project the reader may not open is not named. A person whose name is withheld is described under the placeholder name.

No kind carries an email address. A dataset names its variables only to a viewer who may see its records and never gives a value, and a sample or measurement carries no result.

## Functions

| Function | Returns |
|---|---|
| {py:func}`~fairdm.contrib.formats.writers.jsonld.write` `(record, request)` | The indented JSON text, the writer of the `jsonld` format |
| {py:func}`~fairdm.contrib.formats.writers.jsonld.project_data` `(project, request)` | The `ResearchProject` dictionary, which the project admin's JSON export writes |
| {py:func}`~fairdm.contrib.formats.writers.jsonld.contributor_data` `(contributor, request)` | The `Person` or `Organization` dictionary, with its context and the address of its page, and no email address |
| {py:func}`~fairdm.contrib.formats.writers.jsonld.people_of` `(contributors)` | A `Person` or `Organization` for each contributor, as `to_public_schema_org()` gives it |
| {py:func}`~fairdm.contrib.formats.writers.jsonld.address_of` `(record, request)` | The absolute address of a record's page |
| {py:func}`~fairdm.contrib.formats.writers.overview_of` `(record, request)` | The overview plugin of a project, dataset, sample or measurement, set up for the request. The DataCite and JSON-LD writers read the record's page through it |

## JsonLd

`JsonLd(overview, page)` describes a project, dataset, sample or measurement from its overview plugin and the page context gathered so far. The page head and the format both build one, and a subclass overrides `describe`, `dataset_data` or `thing_data` to change how a kind is described.

| Attribute | Holds |
|---|---|
| `overview` | The record's overview plugin, set up for the request |
| `page` | The page context gathered so far |

| Method | Returns |
|---|---|
| `describe()` | The dictionary for the record's kind. A project goes to `project_data`, a dataset to `dataset_data` and a sample or measurement to `thing_data` with its type's name |
| `dataset_data()` | The `Dataset` dictionary |
| `thing_data(type_name)` | The `Thing` dictionary of a sample, or the `Dataset` of a measurement, with the type's name |
| `cited_by()` | The contributors a sample's or measurement's citation names, in the citation's order |
| `credited_beyond(creators)` | The contributors the record credits who are not among the creators |
| `publisher_of()` | The citation's publisher as an `Organization`, or `None` |
| `variables_of()` | The labels of the fields of the records of the dataset the viewer may see |
| `add_people(data, creators)` | Adds the creators and the other contributors to `data` |

```python
from fairdm.contrib.formats.writers import overview_of
from fairdm.contrib.formats.writers.jsonld import JsonLd

overview = overview_of(sample, request)
JsonLd(overview, overview.get_context_data()).describe()["@type"]  # "Thing"
```
