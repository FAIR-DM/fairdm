# Records export

A table of the samples or measurements of one registered type answers `?export=<format>` with its rows as a file, and draws an Export menu that links to it.

The columns of a file come from the type's [table schema](table-schema.md), and an exported file imports back into the same records. A portal's own table gets the menu by building on the mixin below.

```{literalinclude} ../example/reference/records_export.py
:language: python
:caption: reference/records_export.py
:start-at: def export_cores(
```

## Formats

`EXPORT_FORMATS` in `fairdm.contrib.import_export.exports` lists the formats in the order the menu shows them, each an {py:class}`~fairdm.contrib.import_export.exports.ExportFormat` of `key`, `label`, `hint`, `content_type` and `extension`.

### {py:func}`~fairdm.contrib.import_export.exports.format_for`

- **Signature**: `format_for(key)`
- **Accepts**: A format's key.
- **Returns**: The format with that key, or `None`.

These are the formats.

| Key | Label | Content type | What a file is |
|---|---|---|---|
| `csv` | CSV | `text/csv; charset=utf-8` | UTF-8, starting with a byte order mark so Excel reads text in any script. A cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return is written with a single quote in front, so a spreadsheet never runs it as a formula. An import reads a file with one |
| `xlsx` | Excel | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` | A workbook of three sheets, below |
| `ods` | OpenDocument | `application/vnd.oasis.opendocument.spreadsheet` | A spreadsheet of the rows |
| `tsv` | TSV | `text/tab-separated-values; charset=utf-8` | UTF-8, tab-separated. A cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return is written with a single quote in front, so a spreadsheet never runs it as a formula; an import takes that quote off again |
| `json` | JSON | `application/json` | A list with one object per row, keyed by the column headings |

An Excel file holds the rows on its first sheet, the column guide on its second and the allowed values of each column that has a fixed list on its third. Each sheet is named by `sheet_title`: the type's plural name, then `Column guide` and `Allowed values`, in the active language. A name loses `[ ] : * ? / \`, is cut to `SHEET_NAME_LIMIT` (31) characters, and gets ` (2)` and so on when another sheet has it. Every heading carries a note of the column's label, kind and unit, how to write it, whether a new record needs it and whether an import ignores it. A required heading is shaded one colour, an export-only heading another. Every string is stored as text, so a name that starts with `=` is never run as a formula, and control characters a spreadsheet cannot hold are left out.

## {py:class}`~fairdm.contrib.import_export.exports.TableExport`

- **Signature**: `TableExport(schema)`
- **What it does**: Writes the rows of one type in any format. It keeps the `schema` that decides the columns.
- **Accepts**: The type's table schema.

A `TableExport` has these methods.

### {py:meth}`~fairdm.contrib.import_export.exports.TableExport.rows`

- **Signature**: `rows(queryset)`
- **What it does**: Reads the records in chunks of 500. A measurement's `sample` and `sample_name` cells are empty unless its `sample_open` annotation is true.
- **Returns**: Yields a list of cells for each record, one per column.

### {py:meth}`~fairdm.contrib.import_export.exports.TableExport.response`

- **Signature**: `response(queryset, key, filename_stem)`
- **What it does**: Writes the rows in primary-key order as an attachment named from the slugified stem and the format's extension.
- **Accepts**: A queryset, a format key and the stem of the file's name.
- **Returns**: An `HttpResponse` of the rows in the format with `key`.
- **Raises**: `ValueError` for an unknown key.

### {py:meth}`~fairdm.contrib.import_export.exports.TableExport.workbook`

- **Signature**: `workbook(rows=())`
- **What it does**: Writes an Excel workbook. With no rows it is the same workbook with no data, which the import's template download uses.
- **Returns**: The bytes of the workbook.

### {py:meth}`~fairdm.contrib.import_export.exports.TableExport.sheet_title`

- **Signature**: `sheet_title(name, taken)`
- **Returns**: A sheet name Excel accepts that no sheet in `taken` has.

The methods `write_text`, `write_data`, `note_for`, `write_allowed` and `write_guide` write one part of the workbook each.

The module holds these constants.

| Constant | Value |
|---|---|
| `SHEET_NAME_LIMIT` | 31 |
| `FORBIDDEN_IN_SHEET_NAME` | The pattern of characters Excel does not allow in a sheet name |
| `SAMPLE_COLUMNS` | `("sample_name", "sample")` |
| `BYTE_ORDER_MARK` | U+FEFF, which starts a CSV file |
| `MIN_VALIDATED_ROWS` | 5,000, the fewest rows a list validation covers |
| `SPARE_VALIDATED_ROWS` | 1,000, the rows it covers past the data |
| `TEXT_KEYS` | `("csv", "tsv")`, the formats whose cells are guarded against formulas |

## Cells that would run as formulas

{py:class}`~fairdm.contrib.import_export.formulas.FormulaGuard` keeps a CSV or TSV cell from running as a formula. Its `TRIGGERS` are the characters `=`, `+`, `-`, `@`, a tab and a carriage return that start such a cell, and its `GUARD` is the single quote an export writes in front of one. All three methods are class methods.

- `neutralise(value)` returns a text starting with a trigger, or with a guard followed by a trigger, with `GUARD` in front. Any other value is returned unchanged.
- `guarded(text)` says whether a text is one or more guards followed by a trigger.
- `restore(value)` takes one `GUARD` off a cell that `guarded` says an export wrote, and returns any other cell unchanged. An import of a CSV or TSV file reads every cell through it, so `FormulaGuard.restore(FormulaGuard.neutralise(value))` is always the original.

## What a file holds

The headings are the type's file columns in their order, with the portal ID first. A cell is written by the widget an import reads the column with. Rows are in primary-key order whatever order the table is sorted in, so two downloads of the same data compare line by line. A measurement file has a `sample` and a `sample_name` column, both empty for a measurement whose sample the viewer may not open.

## {py:class}`~fairdm.contrib.import_export.mixins.RecordExportMixin`

- **What it does**: Is the first base of `DataTableView`, so a records table built on it needs no configuration. A request without `export` is left to the view.

The mixin has these methods.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.get`

- **Signature**: `get(request, *args, **kwargs)`
- **Returns**: The file when the request has `export`, else the page.
- **Raises**: `Http404` when the table lists no type or the format is not in `EXPORT_FORMATS`, and sends no file.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.export_definition`

- **Signature**: `export_definition()`
- **Returns**: The import definition of the listed type, or `None` when the view lists no type or the type has no definition of its own.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.export_queryset`

- **Signature**: `export_queryset(definition=None)`
- **What it does**: A measurement is annotated with `sample_open`, whether its sample is open to the viewer, and the cells' relations load with the rows.
- **Returns**: The records of the file, in primary-key order.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.export_stem`

- **Signature**: `export_stem()`
- **Returns**: The words the file's name is made from: the record whose tab it is, the type's plural name and today's date.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.export_menu`

- **Signature**: `export_menu(context)`
- **Returns**: `None` when the table lists no type or no rows, else a dict of `filtered`, `shown`, `type_name` and `formats`, each format with `label`, `hint`, `shown_url` and `all_url`.

### {py:meth}`~fairdm.contrib.import_export.mixins.RecordExportMixin.get_context_data`

- **Signature**: `get_context_data(**kwargs)`
- **Returns**: The context with `export_menu` added.

The rows a request exports follow its query.

| Query | Rows |
|---|---|
| `?export=<key>` | Every row the table lists for the request's search and filters, from every page. The page number is ignored |
| `?export=<key>&scope=all` | Every row the table could list for the viewer |

The search and filters are read as the table reads them, and an export never holds a record the table would not list for that viewer.

## The menu

The `c-import.export-menu` component draws the `export_menu` of the context, and draws nothing for `None`. It takes one prop, `menu`. When a search or filter is set it offers the shown rows and every row, and otherwise only every row. The menu is a `<details>` element and opens without script. `fairdm/static/js/export-menu.js` closes it on Escape, which returns focus to its button, on a click outside and on choosing a file.

```{literalinclude} ../example/reference/templates/reference/records_export.html
:language: django
:caption: reference/templates/reference/records_export.html
:start-at: "{# example: export-menu #}"
```
