# JSON-LD writer

`fairdm.contrib.formats.writers.jsonld` writes a project, dataset, sample, measurement, person or organization as schema.org JSON-LD. The `jsonld` format of the [metadata format list](../../../portal-developers/how-to/forms-filters-and-the-api/add-a-metadata-format.md) calls it, and so does the head of every record page: the page's `json_ld` entry is this writer's output, so the script in the page and the downloaded file are the same description.

The `jsonld` format is served as `application/ld+json` with the profile `https://schema.org/`. The `json` format, `application/json`, is registered beside it and is the API's own serializer.

## What each kind gives

| Record | schema.org type | Carries |
|---|---|---|
| Project | `ResearchProject` | Address, name, abstract, creators, other contributors and publisher |
| Dataset | `Dataset` | Address, name, identifier, abstract, licence, keywords, creators, other contributors, publisher, collection period, the variables measured, the project and the site's catalogue |
| Sample | `Thing` | `additionalType` naming the sample type, address, name, identifier, notes, creators, other contributors, publisher, its location as `spatialCoverage` and `isPartOf` naming the dataset |
| Measurement | `Dataset` | The same, with `measurementTechnique` naming the measurement type and the location the page shows the reader |
| Person, organization | `Person`, `Organization` | What `Contributor.to_public_schema_org()` gives |

Every kind gives the address of its page as both `@id` and `url`. A person or organization's ORCID iD or ROR ID, and the link they gave, are then `sameAs`. A dataset's `isPartOf` names its project, and a sample's or measurement's names its dataset, each as a node with its own `@id`. A project's creators are the contributors its citation names, as a dataset's are, and its publisher is the one the citation names. A creator or contributor of a project, dataset, sample or measurement is the person's or organization's own description: the ORCID iD or ROR ID as `@id`, and the affiliation their page shows. A project the reader may not open is not named.

No kind carries an email address. A person whose name is withheld is described under the placeholder name. A dataset names its variables only to a viewer who may see its records and never gives a value, and a sample or measurement carries no result.

## Functions and the `JsonLd` class

`fairdm.contrib.formats.writers.overview_of(record, request)` gives a project's, dataset's, sample's or measurement's overview plugin set up for the request. The DataCite and JSON-LD writers both read the record's page through it.

| Function | Returns |
|---|---|
| `write(record, request)` | The indented JSON text, the writer of the `jsonld` format |
| `project_data(project, request)` | The `ResearchProject` dictionary, which is what the project admin's JSON export writes |
| `contributor_data(contributor, request)` | The `Person` or `Organization` dictionary, with its context and the address of its page |
| `people_of(contributors)` | A `Person` or `Organization` for each contributor, as `Contributor.to_public_schema_org()` gives it |
| `address_of(record, request)` | The absolute address of a record's page |

`JsonLd(overview, page)` describes a project, dataset, sample or measurement from its overview plugin and the page context gathered so far. The page head and the format both build one. Subclass it and override a method to change how a kind is described.

| Method | Returns |
|---|---|
| `describe()` | The dictionary for the record's kind |
| `dataset_data()` | The `Dataset` dictionary |
| `thing_data(type_name)` | The `Thing` dictionary of a sample or measurement |
| `cited_by()` | The contributors a sample's or measurement's citation names, in the citation's order |
| `credited_beyond(creators)` | The contributors the record credits who are not among the creators |
| `publisher_of()` | The citation's publisher as an `Organization`, or `None` |
| `variables_of()` | The labels of the fields of the records of the dataset the viewer may see |

```python
from fairdm.contrib.formats.writers import jsonld

jsonld.write(sample, request)  # a Thing whose additionalType is "Rock sample"
```
