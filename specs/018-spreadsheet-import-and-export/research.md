# FS-018 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/039-table-columns/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/040-records-export/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/041-records-import/research.md (all of it)

Each section below keeps its own N-numbers and D-numbers. A D-number refers to the decisions section of the same topic in [decisions.md](decisions.md), an N-number to the planning notes of the same topic in [planning-notes.md](planning-notes.md), and an FR, US or SC number to the old specification of that topic, linked in the header of [decisions.md](decisions.md). The old specifications are named by their numbers: 039 (the columns of a sample or measurement type, https://github.com/FAIR-DM/fairdm/issues/695), 040 (export from any records table, https://github.com/FAIR-DM/fairdm/issues/696) and 041 (import into a dataset, https://github.com/FAIR-DM/fairdm/issues/697), all three now FS-018. The prototype's hand-over numbers them differently: its feature 1 is 040, its feature 2 is 039 and its feature 3 is 041.

## A type's columns and its Table Schema

From 039. Run on 2026-11-23 against `main` at `eed6473e` (django-mvp 0.36.1, django-mvp-forms 0.11) and the
prototype branch `prototype-import-export`, read with `git show` and never merged.

### Assumptions checked

- **`ModelConfiguration.get_resource_class()` exists and answers for every registered type.** It
  does. The demo portal registers five sample types (`customparentsample`, `customsample`,
  `rocksample`, `soilsample`, `watersample`) and three measurement types (`examplemeasurement`,
  `xrfmeasurement`, `icp_ms_measurement`). `get_table_schema()` sits beside it (FR-001).
- **The generated resource has no identifiers.** Confirmed: `rocksample`'s resource reads `name`,
  the four location columns and its own fields, with no portal ID and no Local ID. `customsample`,
  whose configuration lists `resource_fields`, reads exactly that list. Nothing in the resource is
  changed by this feature (D10).
- **`resource_fields` is the configuration attribute the rule in FR-003 reads.** In
  `fairdm/registry/config.py` it is the field list for the import and export resource alone.
- **No `get_table_schema()` exists yet.** Confirmed on a registered configuration.
- **Only `Sample` has a status field** (`Sample.status`, a `ConceptField`). `Measurement` has none
  (D8). Both models carry `uuid` (`s` or `m` prefix), `local_id`, `location`, `location_elevation`
  and `location_uncertainty`.
- **A Frictionless validator is available.** `frictionless` resolves and installs with the project's
  Python 3.13 environment (checked with `uv pip install --dry-run frictionless`). It is added to the
  `dev` dependency group, so the test suite validates the served Table Schema and a file written in
  the columns' cell form with the standard validator rather than a copy of the published JSON
  Schema.
- **The suite runs on the host.** The host has no GDAL. A worktree's own `.venv` (`uv sync --group
  dev --locked`) run with the micromamba GDAL, GEOS and PROJ libraries and the shared test PostGIS
  database passes `tests/test_registry/test_config.py` (106 passed).

### Planning notes, answered

- **N1 (the prototype).** Adopted. The prototype's behaviour is rebuilt test-first and its look is
  ported (N4).
- **N2 (the shared pieces).** Adopted, with one placement decision: the column model, the widgets,
  the import definitions and the guide all live in `fairdm/contrib/import_export/`, the app that
  already owns import and export, and `ModelConfiguration.get_table_schema()` calls the column model
  with a local import, the way `_component_class` imports the factories. The registry itself gains
  one method and no new import at module scope, so `fairdm.registry` keeps importing nothing from
  the contrib apps. `render_cell` is built here, beside the widgets (FR-007).
- **N3 (the pieces this feature does not build).** Adopted. Nothing for the import options form,
  the dataset-bound resource, the export menu or the workbook is written.
- **N4 (the look).** Adopted. The guide becomes the Cotton component
  `fairdm/templates/cotton/import/guide.html`, taking a table schema, and its stylesheet part moves
  into `fairdm/static/css/fairdm.css` as a section of its own. The house prefix for this area is
  `ie-` (import and export), renamed from `tx-`, and the colour variables the guide reads are
  declared once on the guide's root, as `.ov` declares the `--ov-*` ones. Features 040 and 041 reuse
  the prefix and add their own parts.
- **N5 (table roles on divs).** Adopted as decision D7, resolved in the plan: native table elements
  that keep their table roles explicitly, checked in Chrome's accessibility tree at both widths.
- **N6 (duplication to remove).** Adopted. `fairdm/utils/location/resources.py` already knows the
  four location columns. It gains `LOCATION_COLUMNS` and builds `location_fields()` from it, and the
  column model reads the names from there. The column model adds only what the guide needs on top of
  the names (label, description, range, example), which that module has no use for.
- **N7 (departures from the prototype).** Adopted: examples are made from kind and constraints
  (D4), the Table Schema lists every allowed value (D5), a sample the person may not see is refused
  as one that does not exist (D6), and the Table Schema's address depends on the type alone (D3).

### What the prototype provides and how it is rebuilt

| Prototype | Rebuilt as |
|---|---|
| `schema.py` `Column`, `TableSchema`, `schema_for`, `field_column`, `kind_of`, `location_columns`, `default_example` | `fairdm/contrib/import_export/schema.py`. `fill_examples` is not carried over: it read the first stored record (D4). `concept_choices` loses its 40-value cut. |
| `resources.py` widgets and `render_cell` | `fairdm/contrib/import_export/widgets.py`. `SampleWidget` refuses a sample the person may not see as one that does not exist (D6). The resource half (`CellField`, `build_resource`) is #697's and is not read here. |
| `definitions.py` | `fairdm/contrib/import_export/definitions.py`, without `resource()`, `export_rows()` and `definition_for_model()` (#697 and #696 add what they use) and without the `exports.FORMATS` import (see below). |
| `partials/guide.html`, the `tx-guide*` rules | `cotton/import/guide.html`, the `ie-guide*` rules. |
| `plugins.py` `ImportSchema` view | A plain view, `TableSchemaView`, at an address of the type's own (D3). |

The prototype's `exports.FORMATS` does not exist on `main`. A built-in definition's `formats` are the
names of the portal's `IMPORT_FORMATS` setting (`fairdm/conf/settings/addons.py`: CSV, TSV, XLS, XLSX
and ODS), the formats it reads. `IMPORT_EXPORT_FORMATS` also holds the export-only LaTeX, so it is
not used. The setting is read each time the definitions are asked for, never copied.

### What already exists

One line per new piece of code, the first place on the list where the search stopped.

| New piece | Where the search stopped |
|---|---|
| A way to read a number cell | New code. `import_export.widgets.FloatWidget` and `DecimalWidget` accept a decimal comma through Django's number localisation and give no range or places check, so a refusal with the point-written number is new code. `fairdm/utils/location/resources.py` `MeasureWidget` reads finite numbers only and is not reused: it has no range. |
| Boolean, date, time, partial date, choice, concept, sample, quantity cell widgets | New code on `import_export.widgets.Widget`, the package's own base. `BooleanWidget`, `DateWidget` and `ForeignKeyWidget` were read and do not refuse with a reason a person can act on or accept the forms the spec lists. |
| Which fields of a type a person can type into a file | This repo: `fairdm/utils/inspection.py` `FieldInspector.should_exclude_field`, the one rule for it. The prototype's `SKIPPED` set is not carried over. |
| The kind of a model field, the unit in a label, an example from a kind | New code. `kind_of` maps field classes to the spec's thirteen kinds, which nothing in the repo or in django-import-export does. The unit parse is one regular expression. `example_for` is a table of fixed examples. |
| `render_cell` and the text widget | New code on `import_export.widgets.Widget`. `CharWidget` was the candidate for text and does not strip, check the length or give a reason. |
| The four location columns' names | This repo: `fairdm/utils/location/resources.py`, made a constant there. |
| Latitude and longitude ranges | This repo: `fairdm/utils/location/forms.py` `LocationField` holds the rule. The column model takes -90 to 90 and -180 to 180 as written in the specification and the widget does not repeat `LocationField`'s other rules (they apply to the point as a whole, which is #697's). |
| Concept values of a field | `controlled_vocabularies.models.Record` filtered by `ConceptField.resolve_restriction()`, the package's own. |
| Quantity conversion | `quantityfield`'s `ureg` and `base_units` on the field, the package's own. |
| Which samples a person may see | This repo: `fairdm/core/managers.py` `visible_to(user)`. |
| The Frictionless Table Schema document | New code, a dict. `frictionless` is the validator in tests only: the served document is plain JSON and a portal needs no new runtime dependency to serve it. |
| An address and a view for the schema | New code: one `View` returning `JsonResponse`, mounted in `fairdm/contrib/import_export/urls.py`, which exists and registers no routes. |
| A registry of import definitions | New code, a module-level dict and three functions. Nothing in `fairdm/registry/` fits: the registry holds models and their configuration, and a project's own definition has no model registration. |
| The column guide | Cotton component, ported from the prototype. `c-import.guide` beside the components #697 adds under `cotton/import/`. |
| Guide stylesheet | `fairdm/static/css/fairdm.css`, a section of its own, ported. |
| Tags (`Required for new records`, `Finds the record`) | Ported with the guide as `ie-tag` rules. The daisyUI `badge` class was checked and is not used because the prototype's tag is the look to carry (a pill in the status colours). |

### Open points the plan settles

- The Table Schema's address: `table-schemas/<name>/`, the route named `table_schema`
  (`fairdm/conf/urls.py` includes `fairdm.contrib.import_export.urls` at the root with no
  namespace, as the other contrib apps are included). The plan, "The address", gives the rest.
- The guide's table markup (D7): the plan records the choice and how it was checked.

## Exporting a records table

From 040.

### Assumptions checked

Run before the specification was put up for review, against the development stack of the
prototype branch (whose records tables differ from `main` only by the added export), and against
`main` at `eed6473e` for the code and the lock file.

| What the specification assumes | Result |
|---|---|
| The portal-wide listings are routed and render | Holds. `/collections/samples/<type>/` and `/collections/measurements/<type>/` answer 200. Routed by `DataTableView.get_urls()` in `fairdm/contrib/collections/urls.py` |
| A dataset's and a project's Samples and Measurements tabs render | Holds. `/datasets/<uuid>/samples/`, `/datasets/<uuid>/measurements/`, `/projects/<uuid>/samples/` and `/projects/<uuid>/measurements/` answer 200 to a signed-in viewer. A private dataset's tab answers 404 to a visitor, so its rows never reach an export by that visitor |
| A contributor's Samples tab renders | Holds. `/contributor/<uuid>/samples/` answers 200 |
| Every records tab is a `DataTableView` | Holds. `RecordsTab` in `fairdm/contrib/collections/plugins.py` subclasses `DataTableView`, so a mixin on `DataTableView` reaches every tab and listing |
| A tab that lists rows always has one chosen type | Holds. `RecordsTab` picks the first type when none is asked for, and sets `chosen` to `None` only in the empty state |
| The title row has a place for actions | Holds. django-mvp's `table_view.html`, which `record_lists/records.html` and `collections/listing.html` extend, has a `page.actions` block |
| The table's query already limits rows to what the viewer may see | Holds. `RecordsTab.get_queryset` returns `type_rows(chosen, visible_records(), user)` |
| The filter set gives the matching rows across all pages | Holds. The prototype exports `get_filterset().qs`, which pagination does not touch |
| The formats can be written with what is installed | Holds. `tablib[ods,xlsx]` 3.10.0 is a runtime dependency (with `odfpy` 1.4.1 and `openpyxl` 3.1.5 in the lock file). The prototype's export answers `?export=csv` on a listing with `text/csv` |
| Tests of these tables run locally | Not without GDAL, which the host lacks. The suite runs in the development image, as the repository's `AGENTS.md` describes |

### Re-read against specification 039, as merged

Done at the start of the build, against `main` at `1da05c97`. Each row is something the specification
or the planning notes assumed about 039 and what is actually there.

| Assumed | Found |
|---|---|
| A definition gives a type's columns, formats and export rows | It gives `name`, `model`, `formats` and `table_schema()`. `formats` lists the formats an import reads (`csv`, `tsv`, `xls`, `xlsx`, `ods`) and has no JSON, so the five export formats are this feature's own list. There is no `export_rows`: the stable order is applied here |
| Cells are written by the widget import reads them with | `fairdm.contrib.import_export.widgets.render_cell(column, instance)`. It writes the portal ID from `instance.uuid`, the sample's name from `instance.sample` whoever may open that sample, a location column from the record's own `location`, and any other column through its widget |
| The Excel guide's content comes from 039 | The columns carry `label`, `kind_label`, `unit`, `format_hint`, `required`, `description`, `example` and `allowed`. The guide text of the workbook is built from those. The page guide (`c-import.guide`) is HTML and is not reused |
| The portal-wide listing and every tab share one view | Holds. `DataTableView` in `fairdm/contrib/collections/views.py`; `RecordsTab` subclasses it |

### What the checks found that the specification did not say

- **A measurement row can name a sample the viewer may not open.** `type_rows` annotates every
  measurement row of a tab with `sample_open`, and `SampleColumn` draws a dash where it is false, so
  such rows are in the table, contrary to the "Edge Cases" paragraph of the specification. The
  specification's own requirement settles it: SC-004 and FR-005 say an export holds nothing the
  viewer may not see, and a sample's name is something they may not see. The export writes an empty
  `sample_name` cell where the viewer may not open the sample (decisions.md, D11).
- **`render_cell` is not viewer-aware.** It writes `sample.name` unconditionally. This feature does
  not change it: the writer blanks the cell from the row's `sample_open` annotation, and a row
  without the annotation gets an empty cell, so the failure is closed.
- **A measurement's location cells hold its own location.** The table's latitude and longitude read
  `effective_location` (the measurement's own, else its sample's where the viewer may open the
  sample). The file holds `location` itself, as 039's column definition says, so a measurement with
  no location of its own has empty cells and an unchanged file does not copy a sample's place onto it.
- **`openpyxl` is not a declared dependency.** It arrives through `tablib[xlsx]`. The workbook writer
  imports it directly, so it is added to `[project] dependencies` (deptry reads a transitive import
  as an error).
- **The prototype's CSV starts with a byte order mark.** `("﻿" + data.export("csv"))`, so Excel
  reads UTF-8 text in other scripts correctly. The port keeps it and the import (specification 041)
  must read a file with one.
- **Spreadsheet formulas.** openpyxl turns a string starting with `=` into a formula. A sample's
  name is typed by a contributor and downloaded by anyone, so the workbook writes every string cell
  as text (decisions.md, D12).

### What already exists

| New piece | Where the search stopped |
|---|---|
| Writing CSV, TSV, JSON and OpenDocument | tablib (installed, `tablib[ods,xlsx]`): `Dataset.export(format)`. No new code but the call and the byte order mark |
| Writing the workbook | openpyxl (installed through tablib, now declared): sheets, comments, list validation. New code only for the three sheets' content |
| A column's cell text | This repo: `render_cell` and the widgets of specification 039 |
| A column's guide text | This repo: the columns' own `label`, `kind_label`, `unit`, `format_hint`, `description`, `example` |
| Which rows the table lists, and the search and filters on them | This repo and django-mvp: `get_queryset()`, `get_filterset().qs`, `result_count`, `refinements` in the view's context |
| Whether the viewer may open a measurement's sample | This repo: `Sample.objects.visible_to(user)`, the same `Exists` `type_rows` annotates |
| The Export menu's markup | Browser: `<details>`/`<summary>` with DaisyUI's `dropdown` classes, ported from the prototype. New code only for the component that wraps it |
| Closing the menu on Escape, outside click and choosing a file | New code, about 25 lines of script ported from the prototype: `<details>` closes on none of those itself |
| The file name | Django: `django.utils.text.slugify` |
| The download response | Django: `HttpResponse` with `Content-Disposition`. The records are read in batches by `QuerySet.iterator`, which streams nothing: the file is built and then sent (D4) |

## Importing into a dataset

From 041.

### Assumptions checked

Each assumption the specification makes about what already works, checked against `main` at
`eed6473e` with its locked dependencies installed.

- **The modal component exists.** django-mvp 0.36.1 is installed and ships
  `mvp/templates/cotton/mvp/modal.html`, so `c-mvp.modal` is available for the dialog of types.
- **The card choice widget exists.** django-mvp-forms 0.11.0 is installed and
  `mvp_forms/widgets.py` defines `CardSelect` (a `RadioSelect` drawn as cards with an icon, a
  description and a mark), for the import options.
- **The import permission exists at the edit level.** `fairdm/contrib/contributors/access.py`
  maps `import_data` to `ContributionLevel.EDIT`, so a person with the edit level on a dataset
  holds `dataset.import_data`.
- **Both types carry a Local ID.** `Sample.local_id` (`fairdm/core/sample/models.py`) and
  `Measurement.local_id` (migration `measurement/0008_measurement_local_id`) both exist.
- **The reading libraries are installed.** django-import-export, tablib with its `ods` and `xlsx`
  extras (odfpy and openpyxl), Celery and django-celery-beat are dependencies on `main`.
- **The old import module is unreachable.** `fairdm/contrib/import_export/urls.py` registers no
  routes. Its views include `DataImportView`, `DataExportView` and `DatasetPublishConfirm`, and
  `BaseFairDMResource` lives in its `resources.py`. The registry's `ResourceFactory` is in
  `fairdm/registry/factories.py` and is the default for `resource_class` in
  `fairdm/registry/config.py`.
- **The location defect is real.** `LocatedResourceMixin.import_instance`
  (`fairdm/utils/location/resources.py`) catches the field errors into `errors`, then returns
  when no location column is in the row, before `raise ValidationError(errors)`. A row with
  invalid fields and no location columns is therefore reported valid. The fix is a requirement
  of this feature (FR-017).

### What main holds after the two earlier features

Read at `4c32f3e7`, the merge of the export.

- **The import definition lookup is built.** `fairdm/contrib/import_export/definitions.py`:
  `ImportDefinition` (`name`, `model`, `formats`, `kind`, `table_schema()`), `import_definitions`
  with `all(kind)`, `get` and `register`, and the names `get_definition` and `register`. It has no
  resource method yet, which this feature adds.
- **The column model is built.** `schema.py`: `Column` (with `widget(dataset, user)`,
  `importable`), `TableSchema` (`importable`, `required`, `headings`, `get`, `groups`, `name`,
  `singular`, `slug`) and `ModelConfiguration.get_table_schema()`. It has no heading matcher: the
  prototype's `schema.match(heading)` is this feature's to add (D15).
- **The cell widgets are built.** `widgets.py`: `CellWidget` and one subclass per kind, `widget_for`
  and `render_cell`. `SampleCellWidget` looks up each cell on its own (the carried-over review
  finding).
- **The export is built.** `exports.py` `TableExport(schema)` with `rows`, `response` and
  `workbook(rows=())`; `mixins.py` `RecordExportMixin` on `DataTableView`; the menu component
  `cotton/import/export_menu.html`; the guide `cotton/import/guide.html`; `TableSchemaView` at
  `table-schemas/<slug:name>/`.
- **The old import module is still there.** `views.py` holds `BaseImportExportView`,
  `DataImportView`, `DataExportView` beside `DatasetPublishConfirm`, `DatasetPackageDownloadView`,
  `MetadataDownloadView` and `TableSchemaView`. `forms.py` holds `ImportForm` and `ExportForm`.
  `resources.py` holds `BaseFairDMResource`, `SampleResource` and `MeasurementResource`. The
  templates `import_export/import.html` and `cotton/import_export/**` serve the unrouted views.
  `utils.build_export_for_datatype` still builds its resource from
  `ModelConfiguration.get_resource_class()`, so removing the registry's resource component means
  rewriting it to write through `TableExport`.
- **The registry's resource component.** `ModelConfiguration` has `resource_fields` (read by the
  column model, so it stays), `resource_class` and `get_resource_class()`, and `COMPONENTS` holds the
  `resource` component with `ResourceFactory`. `docs/developers/how-to/import-and-export-locations.md`
  and `reference/model-configuration.md` document `resource_class`.
- **The app label is `fairdm_import_export`.** The third-party `import_export` app owns the plain
  label, so the new models live in `fairdm.contrib.import_export` under the label already set, and
  the migration is `fairdm_import_export/0001_initial`.
- **Scheduled work.** `fairdm/backups/signals.py` and `fairdm/contrib/contributors/receivers.py`
  create a `django_celery_beat` `PeriodicTask` on `post_migrate`. The 30-day discard is
  registered the same way. Celery settings are in `fairdm/conf/settings/celery.py`, the cache is
  Redis through `CACHES` (`fairdm/conf/settings/cache.py`).
- **Permissions.** Importing is `dataset.import_data` (the edit level). Deleting a sample or
  measurement by hand is `delete_<model>`, which needs the manage level. The portal holds no rule
  about a dataset's published state that blocks a change, so D8's "as the portal refuses by hand"
  has only the permission to read (D20).
- **Link to a record.** A record's permalink is its portal ID at the root (ADR 0042), so a stored
  portal ID is enough to link a row's record.

### What already exists

One line per piece of new code, the first place the search stopped.

- File reading (CSV with a sniffed delimiter, TSV, Excel, OpenDocument): tablib reads CSV, TSV
  and Excel (`tablib.Dataset().load` with `openpyxl`) and `csv.Sniffer` reads the delimiter.
  tablib's OpenDocument reader ignores repeated rows and cells and raises on a workbook with more
  than one table, so OpenDocument is read with `odfpy` directly (first table only, repeats
  expanded and capped).
  New code: the size and row limits, the first-sheet rule and the heading row, which are this
  feature's rules and not a package's.
- Dry run, row results, diffs, row-level errors: `django-import-export` `Resource.import_data`
  (a maintained package). New code: the dataset-bound resource's lookup, modes and empty-cell rule.
- Background run: Celery, already a dependency and run by the portal's worker.
- Progress polling and a page that refreshes itself: HTMX, loaded from a CDN in `base.html`
  (`hx-get` with `hx-trigger="every 1s"`, and the `HX-Refresh` response header). New code: a few
  lines in a status view. No polling script of our own.
- Progress storage: the Redis cache the portal already runs. A database column cannot carry it,
  because the check's writes to the import record happen outside the dry run's rolled-back
  transaction only at the end.
- The dialog: `c-mvp.modal` from django-mvp 0.36.1.
- The option cards: `CardSelect` from django-mvp-forms 0.11.0.
- The Excel template and the problems workbook: `TableExport.workbook()` and openpyxl.
- Scheduled discard: `django_celery_beat` `PeriodicTask`, created as the portal's other scheduled
  tasks are.
- Row outcomes, undo data, change detection: a table of rows (new), a digest of each touched
  record's stored values (new, `hashlib` from the standard library).

### Timing of a 50,000-row import

One file of 50,000 new records of ICP-MS measurements, the demo portal's widest type at 18 columns, every row naming one existing sample, on the shared test PostGIS in a development worktree (one process, no other load):

- The check (a dry run that saves and rolls back every record) took 668 seconds.
- The import took 768 seconds, including the second run of the resource, the comparison with the check's rows, and reading every written record back in chunks of 500 for its digest.

The tasks' soft limit is 2,400 seconds (a little over three times the longer run) and the hard limit is 2,700 seconds, so a slower worker or a busier database still finishes, and a file that is stuck is stopped within 45 minutes. The same file made only of rows that fail checking (50,000 problems) took 201 seconds to check.
