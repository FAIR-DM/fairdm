# DataCite writer

`fairdm.contrib.formats.writers.datacite` writes a project, dataset, sample, measurement, person or organization as DataCite metadata. The `datacite` and `datacite-xml` formats of the [metadata format list](../../../portal-developers/how-to/forms-filters-and-the-api/add-a-metadata-format.md) call it. Where a value comes from is explained in [Publication and DOIs](../../../users/explanation/publication-and-dois.md).

## `DataCite`

`DataCite(record, request)` describes one record. The request is the current request: the writer reads the record's citation from the record's overview plugin set up for it, so the request needs a user and a site.

| Member | Returns | What it does |
|---|---|---|
| `data` | `dict` | The record in DataCite's JSON form, worked out once for each writer. A person or organization gives a DataCite creator |
| `to_json()` | `str` | The dictionary as indented JSON |
| `to_xml()` | `str` | The same dictionary as DataCite XML, schema kernel 4.7. Raises `ValueError` for a person or organization, which have no DataCite XML |
| `creators()` | `list[dict]` | The creators the record's citation names. A sample or measurement whose citation names nobody gets its dataset's creators, and a record nobody is credited on gets `(:unav)` |
| `identifiers(parts)` | `tuple` | The record's DOI, or else its permalink with the type `URL`, and the other identifiers as alternate identifiers |

```python
from fairdm.contrib.formats.writers.datacite import DataCite

writer = DataCite(dataset, request)
writer.data["publisher"]  # the current site's name
writer.to_xml()
```

## Writers of the formats

| Function | Format | Returns |
|---|---|---|
| `write_json(record, request)` | `datacite` | The JSON text |
| `write_xml(record, request)` | `datacite-xml` | The XML text |

Both take the arguments a format's `writer` takes, so they are the `writer` of the two formats.
