# Table schema

A registered sample or measurement type knows the columns of its import and export file, and its table schema holds them. Reach for this page to find a column's kind, role and group, the order the columns come in, the widget that reads each kind of cell and the public address of the Frictionless Table Schema.

The same schema decides the columns of [Records export](records-export.md) and [Records import](records-import.md), and [Location](location.md#columns-in-a-file) describes the four location columns. [Import and export](../guides/import-and-export.md) teaches how a type's file is read and how a portal registers a definition of its own. The formats a portal reads are set by [`IMPORT_FORMATS`](../../portal-developers/reference/settings.md#import_formats).

```pycon
>>> from fairdm.registry import registry
>>> from sediments.models import SedimentSample
>>> schema = registry.get_for_model(SedimentSample).get_table_schema()
>>> schema.headings[:3]
['portal_id', 'local_id', 'name']
```

## TableSchema

{py:class}`~fairdm.contrib.import_export.schema.TableSchema` is every column of one type's file, in order. `ModelConfiguration.get_table_schema()` returns it, built by `build_table_schema`, and a configuration overrides the method to build its own. Nothing is read from the type's own table, so a stored record, and who may see it, never changes the result.

| Attribute | Type | Holds |
|---|---|---|
| `model` | class | The sample or measurement model |
| `config` | `ModelConfiguration` | The configuration the schema was built from |
| `columns` | `list[Column]` | The columns, in the order a file has them |
| `kind` | property | `sample` or `measurement` |
| `slug` | property | The model's lower-case name, which names the schema and a file |
| `name` | property | The type's plural name, capitalised |
| `singular` | property | The type's name for one record |
| `importable` | property | The columns not written on export only |
| `required` | property | The columns a new record needs a value in |
| `headings` | property | The name of every column |

| Method | Returns |
|---|---|
| `get(name)` | The column with a heading, or `None` |
| `as_frictionless()` | The [Frictionless descriptor](#the-table-schema-address) of the file |
| `groups()` | A `(key, title, columns)` triple for each of `ids`, `own` and `shared` that has columns |

## Column

{py:class}`~fairdm.contrib.import_export.schema.Column` is one column of a file.

| Attribute | Default | Holds |
|---|---|---|
| `name` | | The heading an export writes. The model field's name, never translated |
| `label` | | What the column is called on screen |
| `kind` | | How its cells are read, a key of `KIND_LABELS` |
| `role` | `"field"` | `key`, `match`, `field` or `export` |
| `required` | `False` | Whether a new record needs a value |
| `description` | `""` | What goes in it |
| `attribute` | `None` | The model attribute it fills |
| `model_field` | `None` | The model field behind it |
| `unit` | `""` | The unit numbers are given in |
| `allowed` | `[]` | `(value, meaning)` pairs for a list. The value is what a cell holds |
| `max_length` | `None` | The most characters a text cell holds |
| `decimals` | `None` | The most decimal places a number has |
| `minimum`, `maximum` | `None` | The range of a number |
| `example` | `""` | A value as a cell would hold it |
| `aliases` | `[]` | Other headings the column is recognised by |
| `group` | `"own"` | `ids`, `own` or `shared` |

| Property or method | Returns |
|---|---|
| `widget(dataset=None, user=None)` | The widget that reads and writes the column's cells, from `widget_for` |
| `as_frictionless()` | The column's field of the Frictionless descriptor |
| `kind_label` | What the kind is called on screen |
| `importable` | `False` for a column written on export only |
| `shown_aliases` | The aliases, without repeats and without the heading or label, ignoring case |
| `format_hint` | How a cell is written, in a few words and the active language |

### Kinds

`KIND_LABELS` names every kind. A reference to a record of another model has no kind, and that field gets no column.

| Kind | Cell | Frictionless type | Widget |
|---|---|---|---|
| `id` | A portal ID | `string` | `TextCellWidget` |
| `text` | Any text | `string` | `TextCellWidget` |
| `integer` | A whole number | `integer` | `NumberCellWidget` |
| `number` | A number | `number` | `NumberCellWidget` |
| `boolean` | Yes or no | `boolean` | `BooleanCellWidget` |
| `date` | A date | `date` | `DateCellWidget` |
| `datetime` | A date and time | `datetime` | `DateCellWidget` |
| `time` | A time of day | `time` | `DateCellWidget` |
| `partial_date` | A year, a year and month, or a full date | `string` | `PartialDateCellWidget` |
| `concept` | One concept of a vocabulary | `string` | `ConceptCellWidget` |
| `choice` | One of the model field's choices | `string` | `ChoiceCellWidget` |
| `sample` | A sample, by portal ID or Local ID | `string` | `SampleCellWidget` |
| `quantity` | A number with a unit | `number` | `QuantityCellWidget` |
| `latitude` | Decimal degrees, WGS 84 | `number` | `NumberCellWidget` |
| `longitude` | Decimal degrees, WGS 84 | `number` | `NumberCellWidget` |

### Roles and groups

| Role | Meaning |
|---|---|
| `key` | The portal ID. A row with one updates that record |
| `match` | The Local ID. A row with no portal ID updates the record of the dataset that has it |
| `field` | Read on import and written on export |
| `export` | Written on export and ignored on import, such as `sample_name` |

| Group | Section of the guide |
|---|---|
| `ids` | Identifying the record |
| `own` | About the type, which holds the type's own fields |
| `shared` | Shared by every sample or measurement: status and the location columns |

## The order of the columns

1. The identifier columns: `portal_id`, `local_id` and `name`. A measurement also has `sample`, which is required, and `sample_name`, which has the role `export`.
2. The type's own fields, in the order the model declares them.
3. `status`, for a sample.
4. The location columns.

The `resource_fields` of the configuration narrow the schema. An optional field it leaves out gets no column. A field a new record cannot be saved without keeps its column, and so do the identifiers. `exclude` removes optional fields the same way. `status` and the location columns appear when `resource_fields` is empty or names them.

| Function | Builds |
|---|---|
| {py:func}`~fairdm.contrib.import_export.schema.build_table_schema` `(config)` | The whole schema, walking the order above |
| {py:func}`~fairdm.contrib.import_export.schema.identifier_columns` `(model, is_measurement)` | The first group |
| {py:func}`~fairdm.contrib.import_export.schema.field_column` `(model_field, role="field", group="own", description=None, aliases=())` | The column of one model field |
| {py:func}`~fairdm.contrib.import_export.schema.kind_of` `(model_field)` | The field's kind, or an empty string for a reference to another model |
| {py:func}`~fairdm.contrib.import_export.schema.is_required` `(model_field)` | `False` for a blank field, a nullable field that is not a `CharField`, a field with a default and a `BooleanField` |
| {py:func}`~fairdm.contrib.import_export.schema.stored_range` `(model_field)` | The `(minimum, maximum)` the field's validators and, for a decimal field, its digits allow |
| {py:func}`~fairdm.contrib.import_export.schema.concept_choices` `(model_field)` | A `(preferred label, definition)` pair for each concept the field allows |
| {py:func}`~fairdm.contrib.import_export.schema.concept_definition` `(record)` | A concept's definition, or an empty string |
| {py:func}`~fairdm.contrib.import_export.schema.location_columns` `(is_measurement, declared)` | The four location columns, or the named ones with the coordinates they need |
| {py:func}`~fairdm.contrib.import_export.schema.example_for` `(column)` | An example from the column's kind and constraints, never from a stored record |
| {py:func}`~fairdm.contrib.import_export.schema.number_example` `(column)` | An example number inside the column's range and decimal places |

## Widgets

A widget reads a cell into the value a model field stores and writes a stored value back as a cell, and a value it writes reads back as the same value. A cell it cannot read is refused with a message that names the problem. Every widget subclasses {py:class}`~fairdm.contrib.import_export.widgets.CellWidget`, and a kind with no widget gets {py:class}`~fairdm.contrib.import_export.widgets.TextCellWidget`.

| Function | Returns |
|---|---|
| {py:func}`~fairdm.contrib.import_export.widgets.widget_for` `(column, dataset=None, user=None)` | The widget of a column. A `sample` column gets a `SampleCellWidget` of the dataset and user |
| {py:func}`~fairdm.contrib.import_export.widgets.render_cell` `(column, instance)` | The cell of a record: its portal ID for `portal_id`, the sample's name for `sample_name`, a point's latitude or longitude for those columns, and otherwise the attribute written by the widget |

`WIDGETS` maps each kind but `sample` to its class.

| Kind | An export writes | An import also reads |
|---|---|---|
| `date` | `2024-06-30` | `30.06.2024` |
| `datetime` | ISO 8601 in UTC with seconds, `2024-06-30T14:05:42Z` | A date and time with no zone, read in the active time zone |
| `time` | `14:05:42` | `14:05` |
| `boolean` | `yes` or `no` | `y`, `true`, `t`, `1`, `ja`, `x` and `✓` for yes, and `n`, `false`, `f`, `0` and `nein` for no |
| `partial_date` | `2024`, `2024-06` or `2024-06-30` | The same three forms |
| `concept` | The concept's preferred label | A label in any language, a code or the concept's web address |
| `quantity` | The number in the field's unit | A number, or a number and a unit that converts to the field's, such as `12 ppm` |
| `sample` | The sample's portal ID | A portal ID, or a Local ID or name in the dataset |

A spreadsheet's own date or time cell reads the same as its text, and an empty cell reads as `None`. A number is written with a point for decimals, and `12,5` is refused with a message that says so, since a comma could also be a thousands separator. A number is refused too with more decimal places than the column allows or outside its `minimum` and `maximum`. A `sample` cell never reveals a sample the person importing may not see: a portal ID or Local ID that matches nothing visible is refused in the same words as one that does not exist.

```pycon
>>> from fairdm.contrib.import_export.widgets import BooleanCellWidget
>>> column = schema.get("local_id")
>>> BooleanCellWidget(column).clean("ja")
True
```

## The column guide

`c-import.guide` lays the columns out as one table for each group. A row shows the heading, whether the column is required, finds the record or is export only, what it holds, how to write it and an example.

| Prop | Type | Takes |
|---|---|---|
| `schema` | `TableSchema` | The type's table schema |

```html
<c-import.guide :schema="schema" />
```

## Import definitions

An {py:class}`~fairdm.contrib.import_export.definitions.ImportDefinition` names a kind of file, the record type its rows fill and the formats it is offered in. FairDM builds one for every registered sample and measurement type, named after the model in lower case, such as `sedimentsample`.

| Attribute | Holds |
|---|---|
| `name` | The name pages and addresses know the definition by |
| `model` | The registered model its rows fill |
| `formats` | The names of the file formats it is offered in |
| `kind` | `sample` or `measurement` |

| Method | Returns |
|---|---|
| `table_schema()` | The type's schema, from its configuration |
| `resource(dataset, **options)` | The resource that imports a file of the type into a dataset, with `mode`, `empty`, `user` and `columns` as `build_resource` takes them |

{py:class}`~fairdm.contrib.import_export.definitions.ImportDefinitions` holds a portal's definitions in `import_definitions`, and `register` and `get_definition` in the same module are its methods of those names.

| Method | Returns or does |
|---|---|
| `format_names()` | The lower-case title of each format in `IMPORT_FORMATS` that can import, such as `csv` and `xlsx` |
| `built_in()` | One definition for each registered type, samples first |
| `register(definition)` | Adds a definition of your own. Raises `ValueError` when the name is known or the model is not registered |
| `all(kind=None)` | The built-in definitions then the added ones, limited to `sample` or `measurement` when `kind` is given |
| `get(name)` | The definition with a name, or `None` |

## The Table Schema address

Every definition is published as a [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/) at `table-schemas/<name>/`, open to everyone, where `<name>` is the definition's name. {py:class}`~fairdm.contrib.import_export.views.TableSchemaView` answers with a JSON file and raises 404 for an unknown name.

| | |
|---|---|
| URL name | `table_schema` |
| Content-Disposition | `attachment; filename="<name>-table-schema.json"` |

The document has the type's `name`, a `title`, the `fields` and `missingValues`, which holds the empty cell. Each field has a `name`, a `title`, a `type` and a `description`, and these keys when they apply:

| Key | Appears for |
|---|---|
| `constraints` | `required`, `unique` (the portal ID only), `maxLength`, `minimum`, `maximum`, `enum` and, for a partial date, `pattern`. A concept with no listed values has `maxLength` of 0 |
| `format` | `default`, for a date, a date and time and a time |
| `trueValues`, `falseValues` | `["yes"]` and `["no"]`, for a boolean |
| `unit` | A column with a unit |
| `readOnImport` | `false`, for a column an import ignores |

The schema has no `primaryKey`, because a file of new records leaves the portal ID empty.

```json
{
  "name": "sedimentsample",
  "fields": [
    {"name": "portal_id", "type": "string", "constraints": {"unique": true}}
  ],
  "missingValues": [""]
}
```
