# JSON-LD writer

`fairdm.contrib.formats.writers.jsonld` writes a project, dataset, sample, measurement, person or organization as schema.org JSON-LD. The `jsonld` format of the [metadata format list](../../../portal-developers/how-to/forms-filters-and-the-api/add-a-metadata-format.md) calls it, and so does the head of every record page: the page's `json_ld` entry is this writer's output, so the script in the page and the downloaded file are the same description.

The `jsonld` format is served as `application/ld+json` with the profile `https://schema.org/`. The `json` format, `application/json`, is registered beside it and is the API's own serializer.

## What each kind gives

| Record | schema.org type | Carries |
|---|---|---|
| Project | `ResearchProject` | Name, abstract and the people credited |
| Dataset | `Dataset` | Name, address, identifier, abstract, licence, keywords, creators, collection period, the variables measured, the project and the site's catalogue |
| Sample | `Thing` | `additionalType` naming the sample type, name, address, identifier, notes, creators and `isPartOf` naming the dataset |
| Measurement | `Thing` | The same, with `additionalType` naming the measurement type |
| Person, organization | `Person`, `Organization` | What `Contributor.to_public_schema_org()` gives |

No kind carries an email address. A person whose name is withheld is described under the placeholder name. A dataset names its variables only to a viewer who may see its records and never gives a value, and a sample or measurement carries no result.

## Functions and the `JsonLd` class

`fairdm.contrib.formats.writers.overview_of(record, request)` gives a project's, dataset's, sample's or measurement's overview plugin set up for the request. The DataCite and JSON-LD writers both read the record's page through it.

| Function | Returns |
|---|---|
| `write(record, request)` | The indented JSON text, the writer of the `jsonld` format |
| `project_data(project)` | The `ResearchProject` dictionary, which needs no request and is what the project admin's JSON export writes |
| `contributor_data(contributor)` | The `Person` or `Organization` dictionary, with its context |
| `creators_of(contributors)` | A `Person` or `Organization` for each contributor, named as the page names them |

`JsonLd(overview, page)` describes a project, dataset, sample or measurement from its overview plugin and the page context gathered so far. The page head and the format both build one. Subclass it and override a method to change how a kind is described.

| Method | Returns |
|---|---|
| `describe()` | The dictionary for the record's kind |
| `dataset_data()` | The `Dataset` dictionary |
| `thing_data(type_name)` | The `Thing` dictionary of a sample or measurement |
| `cited_by()` | The contributors a sample's or measurement's citation names, in the citation's order |
| `variables_of()` | The labels of the fields of the records of the dataset the viewer may see |

```python
from fairdm.contrib.formats.writers import jsonld

jsonld.write(sample, request)  # a Thing whose additionalType is "Rock sample"
```
