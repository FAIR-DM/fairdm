# Import and export

A portal reads and writes a type's files through one description of its columns, so a file it exports is laid out the way it expects to read it back. Metadata formats such as JSON-LD and DataCite are written by a second, separate list that any package can add to.

Researchers keep their data in spreadsheets and move it between tools as files, so a portal that offered only forms would leave most of its data outside. This guide builds on [registering a type](../../portal-developers/guides/registering-a-type.md) and [records](records.md). It follows a file of sediment samples in and out, then shows how a record is written for a harvester or a search engine.

The columns of a file come from the registry. A sample type's schema is a call away:

```pycon
>>> from fairdm.contrib.import_export.definitions import get_definition
>>> schema = get_definition("sedimentsample").table_schema()
>>> schema.headings[:6]
['portal_id', 'local_id', 'name', 'core_number', 'depth', 'collected_on']
>>> [column.name for column in schema.required]
['name', 'core_number']
```

## One description of the columns

A `TableSchema` lists a type's `Column` objects in the order a file has them: the identifiers, the fields the type declares in the order its model declares them, the sample's status and the location columns. A column has a `kind` that decides how its cell is written and read back, a `role` that says what the cell does and a group the column guide sorts it into.

| Role | Cell |
|---|---|
| `key` | The portal ID. A row that has one updates that record |
| `match` | The Local ID. A row without a portal ID updates the record of the dataset that has it |
| `field` | Read on import and written on export |
| `export` | Written on export only, such as a measurement's `sample_name` |

A kind is a `depth` as a `quantity`, a `collected_on` as a `partial_date`, a `texture` as a `concept`. Each has a widget that reads a cell into the value the model field stores and writes it back, so what a widget writes it reads again. The [table schema reference](../reference/table-schema.md) lists every kind and cell form. A relation to a record of another model has no kind and gets no column. The registration's `resource_fields` narrow the schema, but a field a new record can't be saved without keeps its column.

Both directions read the schema because a file is the only place where the two meet. A column added to the model reaches the export, the import, the template and the guide on the page together, and the file an export writes needs no translation to be uploaded. FairDM also publishes each schema as a [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/) at `/table-schemas/<name>/`, open to everyone, so a script can check a file before it sends it:

```json
{
  "name": "core_number",
  "title": "Core number",
  "type": "string",
  "description": "The number printed on the core tube.",
  "constraints": {"required": true, "maxLength": 50}
}
```

## Import definitions

An `ImportDefinition` names a kind of file: a name, the registered model its rows fill and the formats it is offered in. FairDM builds one for each registered sample and measurement type, named after the model in lower case, such as `sedimentsample` and `grainsizemeasurement`. A portal or a package adds another when one type is filled from files that differ. The sediment cores portal's repository keeps its core sheets as spreadsheets, so the portal's own app, `cores`, offers the sediment samples in two formats:

```{literalinclude} ../example/cores/config.py
:language: python
:caption: cores/config.py
```

FairDM imports each installed app's `config` module in the order the apps are listed, which is where a type registers itself. List the app after the app whose type it names. A definition that is registered before the type is refused, as is a name that is taken. `register` raises a `ValueError` for each:

```text
ValueError: An import definition named 'core-sheets' exists.
ValueError: ImportJob is not registered.
```

The new definition has the columns of the type's own and a Table Schema of its own at `/table-schemas/core-sheets/`. The built-in `sedimentsample` is unchanged.

## How a file comes in

A person who holds the dataset's `import_data` permission uploads a file at `/datasets/<uuid>/import/sedimentsample/`. Anyone else is answered `404`, as for any other page of a record they may not open. The import has three steps, and it writes nothing until the third:

1. **Upload.** The file is read once, its headings are matched to columns and an `ImportJob` keeps the file and the choices. A heading that matches no column is matched by hand first.
2. **Check.** A dry run reads every row and keeps its outcome as an `ImportRow`.
3. **Import.** The rows the check showed are written in one transaction.

The check and the import run on the portal's Celery worker, as the tasks `check_job`, `import_job` and `undo_job`, so a portal that imports files has to run one. Here is the check run by hand on a job the upload made:

```pycon
>>> from fairdm.contrib.import_export.runner import ImportRun
>>> run = ImportRun(job)
>>> run.check()
>>> job.refresh_from_db()
>>> job.status, job.summary
('checked', {'new': 2})
```

Every row ends as one of five outcomes: `new`, `update`, `unchanged`, `skipped` (shown as left out, with a note) or `problem`. A row finds its record by portal ID first, then by Local ID inside the dataset, and never by name. A job with any problem row imports nothing, and each problem names its column and says why:

```python
{"column": "core_number", "message": "A Core number is needed here, and this cell is empty."}
```

`perform(user)` writes the job's rows. It locks the dataset, checks the rows again and writes only if each outcome is what the check showed. When the dataset changed in between, it writes nothing and shows the new outcomes, so the person never imports a row they haven't read. [ADR 0046](../../adr/0046-an-import-keeps-one-row-per-file-row-with-its-outcome.md) records why a job keeps one row for each row of the file.

An import can be undone. `ImportUndo(job).undo(user)` deletes the records the import added and puts back what it changed, unless any of them has changed since. It compares a digest of each record with the one it stored, so a record edited or given measurements by someone else stops the undo and nothing is touched ([ADR 0047](../../adr/0047-undo-compares-a-digest-of-each-touched-record.md)). The file is deleted when the job ends, and a job left unfinished is discarded after 30 days.

:::{admonition} A file has limits
:class: note

`FileReader` reads `csv`, `tsv`, `xlsx` and `ods`, up to 20 MB and 50,000 rows. A file over a limit or of another format, JSON included, is refused with a `FileProblem` whose `code`, such as `format`, names the reason. The first sheet of a workbook is the one read.
:::

## How a file goes out

`TableExport(schema)` writes the rows of a queryset as a file under the same schema. The formats are `EXPORT_FORMATS`, in the order the menu shows them: CSV, Excel, OpenDocument, TSV and JSON. Rows come out in primary-key order, whatever the table's sort, so two downloads of the same data compare line by line:

```pycon
>>> from fairdm.contrib.import_export.exports import TableExport
>>> response = TableExport(schema).response(samples, "csv", "Sediment samples")
>>> response["Content-Disposition"]
'attachment; filename="sediment-samples.csv"'
```

A CSV starts with a byte order mark, so Excel reads text in any script. An Excel file has the rows on its first sheet, a guide to the columns on its second and the allowed values of each column with a fixed list on its third, which the cells offer as a dropdown. `TableExport(schema).workbook()` with no rows writes the same workbook empty, which is the template an upload starts from. A key that is not a format raises `ValueError: Unknown export format: 'pdf'`.

A records table gives its type's file through `RecordExportMixin`, the first base of `DataTableView`, which answers `?export=<format>` with the rows the table lists for that viewer. `&scope=all` asks for every row instead of the filtered ones. A format the table doesn't offer is answered `404` and sends no file, and a viewer's file never holds a record the table wouldn't list.

## Formats for a record

A record is also written for programs that don't read tables. `formats`, in `fairdm.contrib.formats.registry`, is the list of every `MetadataFormat` the portal offers, and each is defined once there. The portal ships seven:

| Key | Media type | Kinds |
|---|---|---|
| `json` | `application/json` | All six |
| `jsonld` | `application/ld+json` | All six |
| `datacite` | `application/vnd.datacite.datacite+json` | All six |
| `datacite-xml` | `application/vnd.datacite.datacite+xml` | Project, dataset, sample, measurement |
| `text`, `bibtex`, `ris` | `text/x-bibliography` and others | Project, dataset, sample, measurement |

The kinds are project, dataset, sample, measurement, person and organization. A package adds a format with `formats.register(MetadataFormat(...))` from an app's `ready()`, as [the portal developer's guide shows](../../portal-developers/guides/the-api.md#a-format-of-its-own), and a second format with a key or media type that is already taken stops the portal when it starts:

```text
ImproperlyConfigured: The metadata formats 'RIS' and 'Another' both have the key 'ris'. Give one of them another.
```

A format's `writer` is a function of the record and the request that returns text. One definition serves a format at the record's API address, on its page and in its viewer. `FormatsViewSetMixin` is on `BaseViewSet` and adds a renderer for each format to the retrieve action only, so a list answers JSON alone:

```text
GET /api/v1/samples/sediment-samples/<uuid>/?format=jsonld
```

```json
{
  "@context": "https://schema.org/",
  "@type": "Thing",
  "additionalType": "Sediment sample",
  "isPartOf": {"@type": "Dataset", "...": "..."}
}
```

A key no format has is `404`. A format the record's kind lacks is `406` with a reason, such as `A person has no datacite-xml format.`

The JSON-LD writer, `fairdm.contrib.formats.writers.jsonld`, describes a project as a `ResearchProject`, a dataset or measurement as a `Dataset`, a sample as a `Thing` and a person or organization as a `Person` or `Organization`. The page head carries the same output for search engines. The DataCite writer builds the record in DataCite's own terms. A sample is a `PhysicalObject`, and a record nobody is credited on gets the creator `(:unav)`:

```text
GET /api/v1/samples/sediment-samples/<uuid>/?format=datacite
```

```json
{
  "creators": [{"name": "(:unav)"}],
  "types": {"resourceTypeGeneral": "PhysicalObject", "resourceType": "Sediment sample"}
}
```

Both read the record's overview plugin, so a name, a citation or a creator reads the same in a file as on the page. The JSON-LD writer leaves out email addresses. The [JSON-LD](../reference/jsonld.md) and [DataCite](../reference/datacite.md) references list what each kind gives, and [how to add a transform for another format](../how-to/add-a-transform-for-another-format.md) converts people and organizations to a format of your own.
