# DataCite writer

The DataCite writer describes a project, dataset, sample, measurement, person or organization as DataCite metadata, the form a DOI is registered with and repositories harvest. Reach for this page to find where each DataCite property comes from and the two functions that write the formats.

The `datacite` and `datacite-xml` formats of the [metadata format list](../guides/the-rest-api.md) call {py:func}`~fairdm.contrib.formats.writers.datacite.write_json` and {py:func}`~fairdm.contrib.formats.writers.datacite.write_xml`. [Publication and DOIs](../../users/explanation/publication-and-dois.md) explains where a value comes from for a reader of the portal, and [ADR 0030](../../adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md) records what a credit carries.

```python
from fairdm.contrib.formats.writers.datacite import DataCite

writer = DataCite(dataset, request)
writer.data["publisher"]  # the current site's name
writer.to_xml()
```

## Formats

| Key | Media type | Extension | Kinds | Writer |
|---|---|---|---|---|
| `datacite` | `application/vnd.datacite.datacite+json` | `json` | Every kind, a person and an organization included | `write_json(record, request)` |
| `datacite-xml` | `application/vnd.datacite.datacite+xml` | `xml` | Project, dataset, sample, measurement | `write_xml(record, request)` |

Both functions take what a format's `writer` takes and return the text.

## DataCite

{py:class}`~fairdm.contrib.formats.writers.datacite.DataCite` `(record, request)` describes one record. The record's creators, year and publisher are the ones its citation gives, read from its overview plugin set up for the request, so the request needs a user and a site. The XML is written from the dictionary `data` holds, so the two formats never differ.

| Member | Returns | Does |
|---|---|---|
| `data` | `dict` | The record in DataCite's JSON form, worked out once for each writer. A person or organization gives a DataCite creator |
| `to_json()` | `str` | `data` as indented JSON |
| `to_xml()` | `str` | `data` as DataCite XML of schema kernel 4.7. Raises `ValueError` for a person or organization |
| `overview` | plugin | The record's overview plugin, set up for the request |
| `page` | `dict` | What the record's page gathers for the request's reader |
| `work` | `Citation` | The record's citation, as its overview gives it |
| `permalink` | `str` | The record's permalink, absolute for the request |
| `identifier` | `dict` | The record's DOI, or else its permalink, with `identifierType` `DOI` or `URL` |
| `identifiers(parts)` | `tuple` | The identifier list, and the alternate identifiers |
| `related_identifiers()` | `list[dict]` | The permalink as `IsVariantFormOf`, the dataset of a sample or measurement and the project of a dataset as `IsPartOf`, and a measurement's sample as `IsDerivedFrom`. Each is given by its DOI where it has one and else its permalink. A project or sample the reader may not open is left out |
| `relation(record, relation_type)` | `dict` | Another record named by its DOI, or else its permalink |
| `creators()` | `list[dict]` | The creators the record's citation names. A sample or measurement whose citation names nobody gets its dataset's creators, and a record nobody is credited on gets `(:unav)` |
| `contributors(parts)` | `list[dict]` | The contributors beyond the creators. A role DataCite has no type for is `Other`, and a person is given once for each type |
| `named(name)` | `dict` | A `CitedName` as a creator, personal when it has a family and a given part |
| `types()` | `dict` | `resourceTypeGeneral` and `resourceType`. A sample or measurement names its type |
| `dates(parts)` | `list[dict]` | A dataset's dates with DataCite's own date types, and any other record's from the project transform |
| `subjects()` | `list[dict]` | The keywords, with their scheme where they have one, and the tags |
| `version()` | `str` or `None` | A dataset's version, or `1.0` when it has none. Any other record gives `None` |
| `rights()` | `list[dict]` | The licence, named by SPDX identifier where one is known |
| `geo_locations()` | `list[dict]` | A sample's or measurement's own point, or a project's or dataset's box |
| `bare_doi(value)` | `str` | A DOI without `https://doi.org/`, `http://doi.org/` or `doi:` |

| Member of `data` | Present |
|---|---|
| `identifiers`, `creators`, `titles`, `publisher`, `publicationYear`, `types`, `url`, `schemaVersion` | Always. `publisher` is `(:unav)` when the citation has none, and `publicationYear` falls back to the year the record was added |
| `subjects`, `contributors`, `dates`, `alternateIdentifiers`, `relatedIdentifiers`, `version`, `rightsList`, `descriptions`, `geoLocations`, `fundingReferences`, `language` | When they have a value |
| `formats` | For a dataset, `["csv"]` |

A measurement never takes its sample's place, since the reader may not be allowed to open the sample. A project's and a dataset's `geoLocationBox` is `spatial_coverage()` for a visitor, as [Location](location.md#spatial-coverage) describes.

| Resource type | `resourceTypeGeneral` |
|---|---|
| Project | `Project` |
| Dataset, measurement | `Dataset` |
| Sample | `PhysicalObject` |

## Constants

| Name | Value |
|---|---|
| `SCHEMA_VERSION` | `http://datacite.org/schema/kernel-4` |
| `XML_SCHEMA_LOCATION` | `https://schema.datacite.org/meta/kernel-4.7/metadata.xsd` |
| `DOI_PREFIXES` | The three resolver forms `bare_doi` strips |
| `RESOURCE_TYPES` | The general type of each kind |
| `CONTRIBUTOR_TYPES` | The 22 contributor types DataCite allows. Any other role is written as `Other` |
| `UNAVAILABLE` | `(:unav)`, DataCite's value for a required property the record cannot give |
