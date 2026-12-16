# FS-018 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/039-table-columns/planning-notes.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/040-records-export/planning-notes.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/041-records-import/planning-notes.md (all of it)

Notes for research and planning, as they were written for each of the three old features, grouped by the feature they were written for. Quoted passages are from the prototype's hand-over and from the maintainer's decisions recorded on https://github.com/FAIR-DM/fairdm/issues/692. Each note was answered by name when its feature was planned; the answers are in [research.md](research.md).

Each section below keeps its own N-numbers and D-numbers. A D-number refers to the decisions section of the same topic in [decisions.md](decisions.md), an N-number to the planning notes of the same topic in [planning-notes.md](planning-notes.md), and an FR, US or SC number to the old specification of that topic, linked in the header of [decisions.md](decisions.md). The old specifications are named by their numbers: 039 (the columns of a sample or measurement type, https://github.com/FAIR-DM/fairdm/issues/695), 040 (export from any records table, https://github.com/FAIR-DM/fairdm/issues/696) and 041 (import into a dataset, https://github.com/FAIR-DM/fairdm/issues/697), all three now FS-018. The prototype's hand-over numbers them differently: its feature 1 is 040, its feature 2 is 039 and its feature 3 is 041.

## A type's columns and its Table Schema

From 039. Notes for whoever plans and builds this feature. Each one is answered by name when the build is
researched.

### N1. The prototype this feature was specified from

The agreed design is the prototype on the `prototype-import-export` branch, described in
`PROTOTYPE.md` at that branch's root. This feature is its feature 2, "The column model and guide of a
type (the shared foundation)". The prototype's export is #696 and its import #697. Its screens, and
the maintainer's decisions recorded on https://github.com/FAIR-DM/fairdm/issues/692, are already
agreed. The branch is read, never merged and never branched from. Build order: this feature, then
#696, then #697.

### N2. The shared pieces this feature builds

From PROTOTYPE.md, "The shared pieces", in the hand-over's words. This feature is the first to need
each of them, so it builds them. #696 and #697 reuse them and their plans cite them.

| Piece | Where in the prototype | What it becomes |
|---|---|---|
| Import definition lookup (`ImportDefinition`, `get_definition`, `register`) | `fairdm/contrib/tabular/definitions.py` | The one place every import page, the export menu and the import record find a file's columns, resource, formats and export rows, by name. FairDM builds one per registered type, named after it. `register` lets a project add its own; nothing uses that yet. Built by feature 2, before anything else reads columns |
| Column model (`Column`, `TableSchema`, `schema_for`) | `fairdm/contrib/tabular/schema.py` | Part of the registry: a `ModelConfiguration.get_table_schema()` next to `get_resource_class()`, built by feature 2 |
| Cell widgets (number, date, boolean, concept, sample, quantity, choice) | `resources.py` top half | import-export widgets in `fairdm/contrib/import_export/widgets.py`, feature 2 |
| Column guide | `partials/guide.html` | Cotton component, feature 2 |

The prototype's `ImportDefinition.resource()` builds the dataset-bound resource, which is #697's.
This feature's definition carries the name, model, kind, formats and columns. #697 adds the resource,
and #696 uses the export rows.

`render_cell` (the cell an export writes for one column of one record) sits beside the widgets in
the prototype's `resources.py` and is part of what this feature builds: FR-007's round trip is
`render_cell` and the widget's `clean` meeting.

### N3. The shared pieces this feature does not build

None of these is built here. Each is named so nobody reaches for it in this feature:

- Import options form, dataset-bound resource, step bar and panels: #697.
- Export menu and `?export=` handling, Excel workbook writer: #696. The workbook writes the guide
  into the Excel file from this feature's columns.

### N4. The look this feature ports

From PROTOTYPE.md, "The look". Ported, never redrawn.

| Prototype file | Lands in `main` as |
|---|---|
| `fairdm/contrib/tabular/templates/tabular/partials/guide.html` | A Cotton component under `fairdm/templates/cotton/` (for example `cotton/import/guide.html`, beside the components #697 adds under `cotton/import/`), taking a table schema |
| `fairdm/contrib/tabular/static/tabular/tabular.css`, the column guide section (`.tx-guide*`, `.tx-allowed*`) and the small pieces the guide uses (`.tx-tag`, `.tx-tag--required`, `.tx-tag--key`, `.tx-code`, `.tx-code--example`, `.tx-alias`, `.tx-dim`, and the `--tx-*` colour variables they read) | `fairdm/static/css/fairdm.css`, with `tx-` renamed to the stylesheet's house prefix for this area (the overview pages use `ov-`). #696 and #697 port their own parts of `tabular.css` and reuse these |

`tabular.js` is not used by the guide and is ported by #696 and #697.

The guide's screen to compare, at 390 and 1400 wide: "Import page and guide",
`/datasets/<seeded>/import/soilsample/` on the prototype, seeded with
`DJANGO_ENV=development python manage.py seed_import_export_prototype` and signed in as
`regular.user@example.com`. Until #697 places the guide on the import page, the comparison is the
guide component rendered for `soilsample` on a page of the same width.

### N5. Carried from "Faked or skipped"

- The guide and match tables use ARIA table roles on divs, "which the rebuild should check or replace
  with real tables. Features 2 and 3." This feature's part is the guide: FR-014, SC-005, and
  decisions D7. The match table is #697's.

### N6. Duplication to remove

PROTOTYPE.md: "`engine.py` and `resources.py` both know the location column names." The four
location columns are declared once, in the column model, and everything else reads them from it.
`fairdm/utils/location/` on `main` already holds the location input and the import columns
(CONTEXT.md, Location): research whether the column model's location columns should be built from
there rather than written again.

### N7. Departures from the prototype the specification makes

- Examples never come from a stored record (decisions D4).
- The Table Schema lists every allowed value (D5).
- A sample the person may not see is refused as one that does not exist (D6).
- The Table Schema's address depends on the type alone and is open to anyone (D3). The prototype's
  `ImportSchema` view sits under the dataset's import page.

## Exporting a records table

From 040. Notes for research and planning. The plan answers each one by name.

### The prototype this feature comes from

Branch `prototype-import-export`, its hand-over document `PROTOTYPE.md` at the branch's root, and
this feature's part of it: "1. Export from any records table". The prototype's record is
https://github.com/FAIR-DM/fairdm/issues/692, and its "Decisions" bind this feature. The branch is
read, never merged and never branched from.

The hand-over numbers the features differently from the tracker. Its feature 2 (the column model
and guide) is specification 039, https://github.com/FAIR-DM/fairdm/issues/695. Its feature 1 (this
one) is specification 040. Its feature 3 (import) is specification 041,
https://github.com/FAIR-DM/fairdm/issues/697. They are built in the order 039, 040, 041.

The prototype's export code is `fairdm/contrib/tabular/mixins.py` (`RecordTransferMixin`),
`fairdm/contrib/tabular/exports.py` (`export_response`, `rows_for`, `workbook`, `guide_rows`) and
`fairdm/contrib/tabular/templates/tabular/partials/table_actions.html`.

### The shared pieces this feature builds or reuses

Copied from the hand-over's table "The shared pieces", in its words. The first feature to need a
piece builds it; later ones reuse it and their plans cite it.

| Piece | Where in the prototype | What it becomes | Here |
|---|---|---|---|
| Import definition lookup (`ImportDefinition`, `get_definition`, `register`) | `fairdm/contrib/tabular/definitions.py` | The one place every import page, the export menu and the import record find a file's columns, resource, formats and export rows, by name. FairDM builds one per registered type, named after it. `register` lets a project add its own; nothing uses that yet. Built by feature 2, before anything else reads columns | Reused. The export finds a table's definition through it, and takes its columns, formats and export rows from it |
| Column model (`Column`, `TableSchema`, `schema_for`) | `fairdm/contrib/tabular/schema.py` | Part of the registry: a `ModelConfiguration.get_table_schema()` next to `get_resource_class()`, built by feature 2 | Reused. Headings, the guide rows and the allowed lists are read from it |
| Cell widgets (number, date, boolean, concept, sample, quantity, choice) | `resources.py` top half | import-export widgets in `fairdm/contrib/import_export/widgets.py`, feature 2 | Reused. Every cell is written by the widget import reads it with (the prototype's `render_cell`) |
| Export menu and `?export=` handling | `mixins.py` `RecordTransferMixin`, `partials/table_actions.html` | A mixin on `DataTableView`, feature 1; the menu a Cotton component | Built here |
| Excel workbook writer (data, guide, allowed lists) | `exports.py` `workbook` | Feature 1, reused by the template download in feature 3 | Built here, able to write the workbook with no rows (the prototype's `example=True`) for feature 3 |

The prototype's mixin also puts the Import button and its dialog into the same context
(`import_url`, `import_chooser`, `imports_url`). That part is feature 3's. This feature builds the
mixin and the menu so feature 3 can add the Import button beside the menu without changing either.

### The look is ported, never redrawn

From the hand-over's "The look", the files this feature ports and where each lands on `main`:

| Prototype file | Lands on `main` as |
|---|---|
| `fairdm/contrib/tabular/templates/tabular/partials/table_actions.html`, its Export menu | A Cotton component under `fairdm/templates/cotton/` placed in the records table title row. Feature 3 adds the Import button beside it |
| `fairdm/contrib/tabular/static/tabular/tabular.css`, the export menu's rules (`.tx-tools`, `.tx-menu`, `.tx-menu__panel`, `__title`, `__formats`, `__fmt`, `__hint`, `__foot`, `.tx-caret`) | FairDM's stylesheet `fairdm/static/css/fairdm.css`, with `tx-` replaced by a class name for the component in the stylesheet's own style (it names classes after the thing they draw, as `record-card` and `ov-` do) |
| `fairdm/contrib/tabular/static/tabular/tabular.js`, the menu's closing (a click outside, choosing a file, Escape returning focus) | FairDM's scripts under `fairdm/static/js/`, linked from `base.html`. The drop zone and one-submit parts are feature 3's |
| `fairdm/templates/record_lists/records.html`, its `page.actions` block | The same file on `main`: the block places the component when the table lists rows |
| `fairdm/contrib/collections/templates/collections/listing.html`, its `page.actions` block | The same file on `main` |

The plan names each of these. The screens to compare, at 390 and 1400 wide, are the hand-over's
"Samples tab with Export and Import" (`/datasets/<seeded>/samples/soilsample/`) and "Export menu
open, with a search active" (the same, `?q=peat`), and a portal-wide listing
(`/collections/samples/<type>/`). The Import button on those screens is feature 3's and is absent
until it lands.

### Sam's decisions that bind this feature

From the hand-over's "Decisions":

- "The export's first column is `portal_id`, and import matches by it, then by Local ID within the
  dataset. A name never matches."
- "Headings are the field names, and labels work as headings too, so exports stay stable when
  labels are translated."
- "A type with no `resource_fields` gets every editable field. A type with `resource_fields` gets
  those, plus the identifiers and whatever a new record needs." (Worked out by feature 2; the
  export writes what it gives.)
- "Measurements name their sample by portal ID, Local ID or a name unique in the dataset. The
  export adds a `sample_name` column for readers, ignored on import."
- "Every page goes through one lookup for what a file holds. The import pages, the Export menu and
  the import record all ask for an import definition by name."
- "The prototype runs on django-mvp 0.36 and django-mvp-forms 0.11, the versions `main` moved to in
  https://github.com/FAIR-DM/fairdm/pull/693, so what is built from it starts on the same versions."

### Faked or skipped

The hand-over's "Faked or skipped" marks no item for feature 1. The export runs in the request in
the prototype and the hand-over does not list that as faked; this specification keeps it
(decisions.md, D4).

### What it replaces

The unrouted export views in `fairdm/contrib/import_export/` are replaced by feature 3, which
removes that module's views, forms and templates together. This feature adds nothing to them and
does not depend on them.

## Importing into a dataset

From 041. Notes for research and planning. The plan answers each one by name.

### The prototype this feature comes from

Branch `prototype-import-export`, its hand-over document `PROTOTYPE.md` at the branch's root, and
this feature's part of it: feature 3, "Import a file into a dataset". The prototype's record is
https://github.com/FAIR-DM/fairdm/issues/692, and its decisions bind this feature. The branch is
read, never merged and never branched from. The hand-over numbers the features differently:
its feature 2 is https://github.com/FAIR-DM/fairdm/issues/695, its feature 1 is
https://github.com/FAIR-DM/fairdm/issues/696, and this one is built after both.

### The shared pieces this feature builds or reuses

From the hand-over's "The shared pieces", in its words:

| Piece | Where in the prototype | What it becomes |
|---|---|---|
| Import definition lookup (`ImportDefinition`, `get_definition`, `register`) | `fairdm/contrib/tabular/definitions.py` | The one place every import page, the export menu and the import record find a file's columns, resource, formats and export rows, by name. FairDM builds one per registered type, named after it. `register` lets a project add its own; nothing uses that yet. Built by feature 2, before anything else reads columns |
| Column model (`Column`, `TableSchema`, `schema_for`) | `fairdm/contrib/tabular/schema.py` | Part of the registry: a `ModelConfiguration.get_table_schema()` next to `get_resource_class()`, built by feature 2 |
| Cell widgets (number, date, boolean, concept, sample, quantity, choice) | `resources.py` top half | import-export widgets in `fairdm/contrib/import_export/widgets.py`, feature 2 |
| Import options form (what the file may do, what an empty cell means) | `forms.py` `ImportOptionsForm`, drawn with django-mvp-forms' `CardSelect`: with each choice's explanation on the import page, labels alone on column matching | The form behind the options on both pages, feature 3 |
| Dataset-bound resource (matching, modes, empty cells, change list) | `resources.py` `FairDMRecordResource`, `build_resource` | Replaces `BaseFairDMResource` and the registry's `ResourceFactory`, feature 3 |
| Step bar, panels, tags, badges, job list | `templates/tabular/partials/*.html`, `tabular.css` | Cotton components under `cotton/import/`, feature 3 |
| Column guide | `partials/guide.html` | Cotton component, feature 2 |
| Excel workbook writer (data, guide, allowed lists) | `exports.py` `workbook` | Feature 1, reused by the template download in feature 3 |

This feature builds the import options form, the dataset-bound resource and the step bar, panels,
tags, badges and job list. It reuses the import definition lookup, the column model, the cell
widgets and the column guide from https://github.com/FAIR-DM/fairdm/issues/695, and the Excel
workbook writer from https://github.com/FAIR-DM/fairdm/issues/696. The plan cites where each
reused piece landed on `main`.

### The look is ported, never redrawn

From the hand-over's "The look", the files this feature ports and where each lands on `main`.
Class names change from the prototype's `tx-` to the house prefix the two earlier features
settle, so the three use one prefix.

| Prototype file | Lands on `main` as |
|---|---|
| `fairdm/contrib/tabular/templates/cotton/tabular/import_menu.html` (the Import button and its dialog of types, on `c-mvp.modal`) | A Cotton component for the Import button and its dialog |
| `templates/tabular/start.html` | The import page of a type |
| `templates/tabular/columns.html` | The column matching page |
| `templates/tabular/job.html` | The page of one import: check, import, undo |
| `templates/tabular/history.html` | Past imports |
| `templates/tabular/partials/steps.html` | Cotton component under `cotton/import/` (the step bar) |
| `templates/tabular/partials/job_list.html` | Cotton component under `cotton/import/` (the list of imports) |
| `templates/tabular/partials/progress.html` | Cotton component under `cotton/import/` (progress of a running check or import) |
| `fairdm/contrib/tabular/static/tabular/tabular.css` (the import part) | FairDM's stylesheet |
| `static/tabular/tabular.js` (the import part) | FairDM's scripts |
| `fairdm/templates/record_lists/records.html` (the Import button in the actions block, the empty-state button) | The same file on `main` |
| `collections/listing.html` (the Import part, if any) | The same file on `main` |

The plan names each of these. The panels, tags and badges that `job.html` and `columns.html` draw
inline become Cotton components under `cotton/import/` with them. The screens to compare, at 390
and 1400 wide, are the hand-over's list under "The look", from the dialog of types onwards.

### The prototype's skipped parts this feature settles

From the hand-over's "Faked or skipped", the parts marked for feature 3:

- **The stored file is never deleted.** Settled in `decisions.md` D4 and D5: deleted when the
  import finishes, and an unfinished import is discarded after 30 days.
- **Row outcomes are stored as JSON on the job.** "A 50,000-row file makes a large row; the
  rebuild may want a row table or a file." The specification fixes what a person sees
  (`decisions.md` D10). The plan chooses the storage and says why.
- **Progress is kept in the cache and polled every second.** The plan chooses how progress is
  kept and fetched (`decisions.md` D11), and checks what django-mvp or HTMX already offer before
  writing its own.
- **ARIA table roles on divs** in the match table: "the rebuild should check or replace with real
  tables." The column matching page and the rows of a check use real tables where they are
  tables.
- **Undo checks `modified` timestamps only.** Settled in `decisions.md` D7. The plan chooses how a
  change since the import is detected, including a change made without saving the record and a
  deleted record.
- **Another dataset's samples are left out.** "Feature 3 builds the leaving out."
- **`LocatedResourceMixin.import_instance` drops every field's error when a row has no location
  columns.** "The prototype works around it. Feature 3 fixes it on `main`."

### The hand-over's duplication to remove

"`engine.py` and `resources.py` both know the location column names." "Status-to-title maps in
`plugins.py` and status labels in `models.py`." "Tile labels in `plugins.py` and badge labels in
`job.html`." Each has one home on `main`.

### What already exists

"django-import-export gives dry runs, row results and diffs, and is what the import is built on.
tablib reads ODS. openpyxl writes the workbooks." The check and the import queue their work only
once the upload is saved, as the prototype's decision says.

### Removing the old import module's pieces

`BaseImportExportView` in `fairdm/contrib/import_export/views.py` is shared by the import view and
the export view. The plan checks what https://github.com/FAIR-DM/fairdm/issues/696 left there
before removing it, and keeps `DatasetPublishConfirm`.
