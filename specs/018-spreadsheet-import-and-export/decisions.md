# FS-018 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/039-table-columns/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/039-table-columns/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/040-records-export/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/040-records-export/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/041-records-import/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/041-records-import/spec.md (Clarifications, every question)

Each section below keeps its own N-numbers and D-numbers. A D-number refers to the decisions section of the same topic in [decisions.md](decisions.md), an N-number to the planning notes of the same topic in [planning-notes.md](planning-notes.md), and an FR, US or SC number to the old specification of that topic, linked in the header. The old specifications are named by their numbers: 039 (the columns of a sample or measurement type, https://github.com/FAIR-DM/fairdm/issues/695), 040 (export from any records table, https://github.com/FAIR-DM/fairdm/issues/696) and 041 (import into a dataset, https://github.com/FAIR-DM/fairdm/issues/697), all three now FS-018. The prototype's hand-over numbers them differently: its feature 1 is 040, its feature 2 is 039 and its feature 3 is 041.

## A type's columns and its Table Schema

From 039. Rationale too long for the specification, and every ambiguity resolved while it was written. The
feature was agreed from the prototype the maintainer has seen and accepted
(https://github.com/FAIR-DM/fairdm/issues/692) and from #695. Each reading below was chosen without
putting it to him again, and each is open to his veto at the specification's review.

### Clarifications (039, session 2026-11-23)

The feature was agreed from the prototype the maintainer has seen and accepted (#692) and from #695,
and each question was answered from them without putting it to him again. The longer reasoning is in
the sections below.

Questions taken from the old specification's clarifications. FR, US, SC and D numbers in them refer to the old 039 files linked above.

- Q: Which columns does a type have, and in what order? → A: The portal ID, the Local ID, the name,
  and for a measurement the sample it was made on and the sample's name. Then the type's own fields
  in the order the model declares them. Then, for a sample, its status, and for both kinds the four
  location columns: latitude, longitude, elevation and location uncertainty.
- Q: What does `resource_fields` change? → A: A type with no `resource_fields` gets every field a
  person can type into a spreadsheet. A type with `resource_fields` gets those, plus the identifiers
  and every field a new record cannot be saved without. Status and the location columns are kept
  only when `resource_fields` names them.
- Q: Is the column's heading its label? → A: No. The heading is the field's name, so a file keeps the
  same headings when the portal's labels are translated or reworded. The label, the label without its
  unit and a column's listed alternatives are the other headings it is recognised by.
- Q: Who may download a type's Table Schema, and where? → A: Anyone, from an address that depends on
  the type alone. It describes the type, holds no record of anyone's, and a person preparing a file
  may not yet have a dataset.
- Q: Where does a column's example come from? → A: From the column's type and constraints, never from
  a stored record. The prototype took examples from the first stored record of the type, which would
  show a private record's values to anyone reading the schema or the guide.
- Q: Does the Table Schema list every allowed value of a long list? → A: Yes. The guide may show part
  of a long list, but the Table Schema lists every value a cell of the column may hold as an export
  writes it, so a machine can check a file against it.
- Q: What does a cell naming a sample the person may not see get? → A: The same refusal as a sample
  that does not exist, so a cell tells nobody that a private sample exists.
- Q: The prototype's guide draws its tables with table roles on plain elements. Is that kept? → A: The
  guide must be read by assistive technology as one table per group of columns, with its column
  headers. Whether it is drawn as a native table or keeps the roles is decided when it is built,
  checked with an accessibility audit, and it keeps the prototype's look either way.

### The agreed reading

Every registered sample and measurement type says what a spreadsheet of its records holds. A
developer asks the type's configuration for its table schema with `get_table_schema()` and gets the
columns in order, each knowing its heading, label, other recognised headings, kind, unit, range,
allowed values, whether a new record needs it and an example, and each with a widget that reads and
writes its cells. Every type has an import definition named after it, found by name, and a project
can register its own. Anyone can download a type's columns as a Frictionless Table Schema. The
column guide is a component that lays the columns out for a person. Exporting rows is #696,
importing a file (including placing the guide and the schema link on the import page) is #697, and
the empty overview's Import data button is #698.

### D1. Two stories, one for the developer and one for the person downloading

The issue names two people: a developer who asks a type for its columns, and a person who downloads
the Table Schema. The import definition lookup, registering a project's own definition, the widgets
and the column guide are all things the same developer does with a type's columns, so they are
scenarios of the first story rather than stories of their own. The column guide is read by a site
user only once #697 places it on the import page, so the person reading it has no story here.

**ADR:** none, local to this feature.

### D2. The sample's name is a column of the schema, written on export only

#696 says measurements add a `sample_name` column that import ignores. The prototype declares that
column in the type's columns, marked as written on export and not read on import, and the Table
Schema describes it. This feature keeps it there, so the Table Schema describes the file an export
writes, column for column. #696 fills the cells and #697 skips the column.

**ADR:** none, local to this feature.

### D3. The Table Schema is served for the type, to anyone

The prototype serves it beneath a dataset's import page, which only someone who may change that
dataset can open. #695 says "a person can download it for any type". A type's columns describe the
type and hold nobody's records: the allowed values come from the portal's vocabularies and choices,
which are public, and examples come from no stored record (D4). A researcher preparing a file may
not yet have a dataset to import into. So the address depends on the type alone and is open to
anyone. #697's import page links to it, and nothing a person sees on that page changes.

**ADR:** none, local to this feature.

### D4. Examples never come from stored records

The prototype fills a column's example from the first stored record of the type, in whichever
dataset it sits. That record can be private, and the guide and the Table Schema are read by people
who may not see it, so its values would be shown to them. Examples are made from the column's kind
and constraints instead. This is a change to how the prototype works, not to anything it shows: the
guide still gives an example for every column. Constitution Article V.

**ADR:** none, local to this feature.

### D5. The Table Schema lists every allowed value

The prototype cuts a concept list at 40 values in both the guide and the Table Schema, and drops the
list from the Table Schema altogether when it is cut. A machine checking a file then accepts any
value in that column. The guide may still show part of a long list. The Table Schema lists every
value as an export writes it (a concept's preferred label), which is what a re-imported export holds.
A concept's other labels, codes and web addresses are still read on import, and the column's
description says so, but a strict validator would refuse them. That is the expected trade: a file
exported from the portal validates, and a hand-made file using another label may be flagged by a
validator and still import.

**ADR:** none, local to this feature.

### D6. A sample the person may not see is refused as if it did not exist

The prototype's sample widget tells a person "you may not see the sample", which confirms that a
private sample with that portal ID exists. The refusal is the same as for a portal ID nobody holds,
in line with how the permalink (FS-007) and the citation addresses (FS-019)
answer for private records. Constitution Article V.

**ADR:** none, local to this feature.

### D7. The guide is read as a table by assistive technology

PROTOTYPE.md, "Faked or skipped", says the guide uses table roles on plain elements and that the
rebuild should check that or replace it with real tables, in this feature. The requirement is the
outcome (each group is read as a table with its headers, checked with an accessibility audit), and
the means is left to planning, which must keep the prototype's look: at narrow widths the guide
stacks each column's cells, and a native table restyled that way can lose its table meaning in some
browsers. Planning tests both and records which.

**ADR:** none, local to this feature.

### D8. Status is a sample's column only

#695 lists "the status" among the columns. Only `Sample` has a status field. A measurement has none,
so its table schema carries none, as in the prototype.

**ADR:** none, local to this feature.

### D9. `get_table_schema()` can be overridden

The configuration's other components (`get_table_class()`, `get_filterset_class()`,
`get_resource_class()`) can be overridden by a portal's developer. `get_table_schema()` sits beside
them and follows the same rule, so a portal with an unusual type can adjust its columns without
changing FairDM. The import definition reads its columns through it.

**ADR:** none, local to this feature.

### D10. The registry's generated resource stays until the import replaces it

PROTOTYPE.md says the dataset-bound resource replaces `BaseFairDMResource` and the registry's
`ResourceFactory`, in the import feature (#697). This feature adds the columns and widgets that
resource will be built from, and leaves `get_resource_class()` as it is, so nothing that reads it
changes before its replacement exists.

**ADR:** none, local to this feature.

### D11. A name in `exclude` is never a column, unless the record cannot be saved without it

Every generated component drops the names in a configuration's `exclude`, so a field a developer
excluded everywhere does not reach a form, a table or the API. The column model follows, so an
export never writes it. A required field stays a column because a file of new records must stay
saveable (FR-003). No demo type sets `exclude`.

**ADR:** none, local to this feature.

### D12. A type's own foreign key to another model is not a column yet

The specification lists thirteen kinds of column and a reference to a record of another model is
not one of them. Such a field has no kind and is left out. No registered demo type has one. A
portal type with a required one cannot have it filled from a file until a later feature adds the
kind.

**ADR:** none, local to this feature.

### D13. A concept column's value is its preferred label, not the label in the active language

`str(record)` is the label in the language of the request, so using it would change the allowed
list, the Table Schema's `enum` and the cell an export writes with the portal's language, and a
file exported in one language would fail the Table Schema fetched in another (US2 scenario 8
changes only titles and descriptions). The preferred label is the same in every language.
**ADR:** none, local to this feature.

### D14. Dates and times are written with seconds, the datetime in UTC

A stored time with seconds must read back to the same value (SC-002). A cell is a datetime as
ISO 8601 in UTC with seconds (`2024-05-01T10:15:42Z`), a time as `HH:MM:SS` and a date as
`YYYY-MM-DD`, which is also the default form of the Frictionless types, so the Table Schema needs
no custom format. Cells with minutes only are still read.

**ADR:** none, local to this feature.

### D15. The sample widget always filters by what the person may see

One queryset, `Sample.objects.visible_to(user)`, serves the portal ID, the Local ID and the name
lookups, and `None` means a visitor, as everywhere else in the portal. There is no mode that
reads every sample.

**ADR:** none, local to this feature.

### D16. Import formats come from `IMPORT_FORMATS`

A definition is offered in the formats a portal reads, which leaves out the export-only LaTeX.
**ADR:** none, local to this feature.

### D17. The portal ID is unique, not the primary key

A ruling made on the maintainer's behalf when the build's specification was approved. A primary key
makes the portal ID required, and a file of new records has it empty, so the standard validator
rejected every row and FR-018 failed for the file US2 exists to check (checked with frictionless 5).
US2 scenario 5 and FR-017 now give the portal ID a `unique` constraint and no primary key. A test
keeps that a file with duplicate portal IDs fails validation.

**ADR:** none, local to this feature.

### D18. The first two tasks were done directly

The first two tasks are a dependency line and a constant with no design content, so they were done
directly rather than built as a separate step.

**ADR:** none, local to this feature.

### D19. The guide is read as a table at both widths (D7 checked)

The guide rendered for `soilsample` was read in Chrome's accessibility tree at 390 and 1400
wide. At both, each of the three groups is one `table` with a caption, a row of four
`columnheader` cells (Heading, What it holds, How to write it, Example) and rows whose first cell
is a `rowheader`, the rest `cell`. Below 1024px the header row is clipped, not hidden, so the
column headers stay in the tree. Native table elements with explicit roles are kept.
**ADR:** none, local to this feature.

### D20. The import and export views module loses a dead import

`fairdm/contrib/import_export/views.py` imported `FairDMModelFormMixin` from `fairdm.views`, a name
that no longer exists, and nothing loaded the module until the Table Schema route did.
`DatasetPublishConfirm`, which used it and is referenced nowhere, now extends `FormView` alone so
the module loads. The rest of the module is untouched.

**ADR:** none, local to this feature.

### D21. The import definitions are one class with one instance

The review found the registry written as module functions over a module dict, which a portal could
only patch. `ImportDefinitions` now holds the added definitions and the lookups, and the module
has one instance. `register` and `get_definition` stay importable from the module as that
instance's bound methods, so the documented import path does not change.

**ADR:** none, local to this feature.

## Exporting a records table

From 040. Every reading below was made while the specification was written, from the issue, the prototype
and its recorded decisions. Each is open to veto at the specification review.

### Clarifications (040, session 2026-11-23)

Questions taken from the old specification's clarifications. FR, US, SC and D numbers in them refer to the old 040 files linked above.

- Q: Does "the rows the current search and filters show" mean the page on screen, or every row
  that matches? → A: Every row that matches, across all pages. Paging is a way to read the table,
  not a choice of rows. The page number is dropped from the export's address.
- Q: Are rows written in the order the table is sorted in? → A: No. Rows are written in a stable
  record order that does not depend on how the viewer sorted the table, so two downloads of the
  same data compare line by line. Sorting is a reading aid. This follows the prototype.
- Q: Who sees the Export menu? → A: Anyone who can see the table, signed in or not. The table's
  existing visibility decides which rows are in it, and an export never holds a row the table
  would not list for that viewer, in either choice of rows.
- Q: What happens on a table with no rows? → A: The table shows its empty state and no Export menu.
  An export asked for by address on a table that lists no type, or in a format the type is not
  offered in, answers "not found".
- Q: Does a large table export in the background? → A: No. The file is written while the request
  waits, as in the prototype, reading the records in batches. A background export with progress
  is not part of this feature (decisions.md, D4).

### D1. The feature is one story

Choosing a format, choosing the rows, the Excel guide and lists, the file name and the keyboard
behaviour are all part of one thing a person sets out to do: download a table's rows. They are
scenarios under one story. No developer story was written: a portal gets Export on its tables by
registering its types, which it already does, so no developer gains a new thing to do. Adding a
project's own import definition is specification 039's, and nothing uses it yet.

**ADR:** none — local to this feature, nothing downstream inherits it

### D2. "The rows the filters show" is every matching row, not the page on screen

The prototype drops the page number from the export address, and a person who has searched a
table wants what the search found. Exporting one page of 25 would be a surprise.

**ADR:** none — local to this feature, nothing downstream inherits it

### D3. Rows are in a stable record order, not the table's sort

The prototype writes rows in the order the records were created. A stable order lets two exports
be compared line by line and keeps the file the same when only the viewer's sort changed. The cost
is that a person who sorted the table sees a different order in the file. Sorting the file is one
click in any spreadsheet.

**ADR:** none — local to this feature, nothing downstream inherits it

### D4. The export is written while the request waits

The prototype writes files in the request, reading records in batches of 500, and the hand-over
does not list that among what was faked. R21's background work is for imports. A background export
with progress would add a job model, a queue and a status page to a feature that owns no models.
If large tables prove slow, that is a later change to how the file is written, not to what it holds.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5. Anyone who can see the table can export it

The issue says "anyone who can see a records table". An export holds no more than the table
already shows that viewer, so it reveals nothing new. Signing in is not required.

**ADR:** none — local to this feature, nothing downstream inherits it

### D6. "Every row" means every row this table lists for this viewer

Not every record of that type in the portal. On a dataset's tab it is the dataset's records; on a
portal-wide listing it is what that listing lists. The prototype uses the table's own query.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7. The column naming a measurement's sample holds the sample's name

The issue names it `sample_name`. Its heading and position come from specification 039's columns,
where it is marked as written on export and not read on import. This specification requires only
that it is present and filled.

**ADR:** none — local to this feature, nothing downstream inherits it

### D8. Count on the shown rows, none on every row

With a search active the menu says how many rows the shown choice holds, as the prototype does,
because that number is what tells the two choices apart. The wording is not specified.

**ADR:** none — local to this feature, nothing downstream inherits it

### D9. Export is part of the records table view, so a portal's own table gets it

The prototype adds the mixin to `DataTableView`, which every records tab and listing uses. A
portal that builds a table on it gets Export without configuration (G2). A table for a type with no
import definition offers no Export menu.

**ADR:** none — local to this feature, nothing downstream inherits it

### D10. No export from a table that lists no rows

The empty state is where the Import button will go (specification 041 and the fix in
https://github.com/FAIR-DM/fairdm/issues/698). An empty file has nothing for anyone; the empty
template download is specification 041's.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11. A measurement's sample name is written only where the viewer may open the sample

The table of a tab holds a measurement whose sample the viewer may not open and draws a dash for
the sample. The specification's edge case says such a measurement is not in the table, which the
code does not do. SC-004 and FR-005 decide it: an export holds nothing the viewer may not see, so
the `sample_name` cell is empty for such a row. The cell is read from the `sample_open` annotation
every records tab already puts on its rows. The portal-wide listing does not, so the export adds the
same annotation, and a row that has none gets an empty cell. This does not change the specification:
the column is "filled with the sample's name" wherever the viewer may see that name.

**ADR:** none — local to this feature, nothing downstream inherits it

### D12. No cell of an exported file runs as a formula

openpyxl turns a string that starts with `=` into a formula, and a spreadsheet opens a CSV or TSV
cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return as one. A name typed by a
contributor and downloaded by someone else would then run in their spreadsheet. The workbook writer
stores every string as text. The CSV and TSV writers put a single quote in front of such a cell, and
a CSV or TSV import takes exactly one quote off a cell that is a quote followed by one of those
characters (or by more quotes and then one), so a file the portal wrote reads back unchanged (FR-008).

**ADR:** none — local to this feature, nothing downstream inherits it

### D13. No menu while the table lists no rows, including a search that matches nothing

The specification says a table that lists no rows shows no Export menu (FR-014). A search or
filter that matches nothing leaves such a table, so it shows none either, and the clear-search
control the table already has is the way back to the rows.

**ADR:** none — local to this feature, nothing downstream inherits it

### D14. The five formats are this feature's own list

The import definition's `formats` is the list of formats an import reads and has no JSON. Export
offers CSV, Excel, OpenDocument, TSV and JSON from a list in the export module, in that order.

**ADR:** none — local to this feature, nothing downstream inherits it

### D15. The menu's markup is wrapped by the page, not by the component

The component draws only the menu. The title row's block wraps it in an element of its own, so the
Import button of specification 041 sits inside the same wrapper without the component changing.

**ADR:** none — local to this feature, nothing downstream inherits it

### D16. A hidden sample's portal ID is blanked as well as its name

The design review found that the `sample` column writes the sample's portal ID, which tells a viewer who may not open the sample which measurements share it. Both the `sample` and `sample_name` cells are empty for such a row (D11).

**ADR:** none — local to this feature, nothing downstream inherits it

### D17. The writer is one class, `TableExport`

The writing functions all take the table schema first, so they are one class that specification 041's template download also calls.

**ADR:** none — local to this feature, nothing downstream inherits it

## Importing a file into a dataset

From 041. Each decision below was made without putting it to the maintainer, from the request, the
prototype he has seen and accepted, and his decisions on
https://github.com/FAIR-DM/fairdm/issues/692. Each can be overturned before the build starts.

### Clarifications (041, session 2026-11-23)

Each question was answered from the request, the prototype the maintainer has seen and accepted,
and his decisions on https://github.com/FAIR-DM/fairdm/issues/692. The reasoning is in the
sections below.

Questions taken from the old specification's clarifications. FR, US, SC and D numbers in them refer to the old 041 files linked above.

- Q: Who may import a file into a dataset, and who may undo an import? → A person with the edit
  level on the dataset, or above, through the dataset's existing import permission. Undo needs the
  same level and is not limited to whoever ran the import (FR-001, FR-025).
- Q: What if the dataset changes between the check and the import? → The import works through the
  file again inside its transaction. If any row would now do something other than the check
  showed, nothing is saved and the import goes back to the check, showing the new outcomes
  (FR-019).
- Q: How large a file is accepted, and which sheet of a workbook is read? → Up to 20 MB and 50,000
  rows. The first sheet of an Excel or OpenDocument workbook is read, which is where the template
  and the export put the data (FR-005, FR-006).

### D1 — What the feature is, as read from the request

A person with the edit level on a dataset imports a file of one registered sample or measurement
type into it: they choose the type, upload the file, match its columns where needed, see what
every row would do, import it whole, look back over the dataset's imports and undo one. The
screens and rules are the prototype's, which the maintainer has seen and accepted, and this
specification describes what they do rather than reopening them.

**ADR:** none — a reading of the request, nothing downstream inherits it.

### D2 — Who may import and undo

The edit level on the dataset, through the existing `dataset.import_data` permission, which the
record-level backend already grants at edit. Undo needs the same level and is not limited to the
person who ran the import: the dataset's team shares its data, and an import left by someone who
has since left the team must still be undoable.

**ADR:** none — superseded by D20 and local to this feature.

### D3 — Two stories

Importing a file and looking back over imports to undo one are the two things a person sets out
to do. Choosing the type, the options, matching, the check, the problems download and the
progress are all parts of importing a file, so they are scenarios under the first story. Past
imports and undo go together because a person opens past imports to find the import they want to
take back. There is no developer story: a portal's own types import with nothing written, which
is a scenario of the first story, and the lookup a portal could register its own definitions with
belongs to https://github.com/FAIR-DM/fairdm/issues/695.

**ADR:** none — how the work is split, not a structure of the code.

### D6 — The import re-checks, and goes back to the check when the outcome differs

The request promises that a person sees what the file would do before anything is saved. If the
dataset changes between the check and the import (another import, an edit by hand, a deleted
record), writing the file anyway would save something the person never saw. So the import works
through the file again inside its transaction, and if any row's outcome differs from the check it
saves nothing and shows the new outcomes. Imports of one dataset write one at a time, so two
started together cannot interleave.

**ADR:** none — local to this feature's runner.

### D9 — File limits and the sheet read

20 MB and 50,000 rows, as the prototype set them, and the first sheet of a workbook, which is
where the template and the export write the data, ahead of the guide and the allowed values. A
semicolon-separated CSV is read as well as a comma-separated one, because spreadsheet programs in
many European locales write one.

**ADR:** none — limits of this feature, recorded in the reference page.

### D10 — Row outcomes are browsed a page at a time

The prototype keeps every row's outcome on the import record and shows them by outcome a page at
a time. A 50,000-row file makes that record large, and the prototype names how to store them as
this feature's to settle. The specification fixes what a person sees (every row's outcome, by
outcome, a page at a time) and leaves the storage to the plan.

**ADR:** none — a page's behaviour, local to this feature.

### D11 — Progress is shown without reloading

The prototype keeps progress in the cache and polls every second, which it names as this
feature's to settle. The specification asks only that the page show how far a check or import has
got and move on by itself when it ends. How progress is kept and fetched is for the plan.

**ADR:** none — carried by D17.

### D12 — What leaves `fairdm/contrib/import_export/`

The import views, forms and templates, `BaseFairDMResource` and its sample and measurement
resources, and the registry's `ResourceFactory`. The dataset publish confirmation stays, because
https://github.com/FAIR-DM/fairdm/issues/347 decides it. Export views and templates there are
https://github.com/FAIR-DM/fairdm/issues/696's to keep or remove.

**ADR:** none — a removal list, recorded in the changelog.

### D13 — The fix to `LocatedResourceMixin.import_instance` ships here

The mixin returns early when a row has no location columns, dropping every problem found in the
row's other fields. The import relies on every problem being reported, so the fix is part of this
feature rather than a separate change, as the prototype hand-over assigns it.

**ADR:** none — a bug fix, recorded in the changelog and its tests.

### D14 — Glossary terms

The build adds to `CONTEXT.md`: **Import** (one file uploaded into one dataset, from upload to
outcome), **Import definition** if https://github.com/FAIR-DM/fairdm/issues/695 has not already
added it, and **Local ID** (the creator's own identifier for a sample or measurement within its
dataset), which the request uses and the glossary does not yet define.

**ADR:** none — glossary entries live in CONTEXT.md.

### D15 — The heading matcher is its own module, not a method of the schema

The prototype's column model had `match(heading)`. On `main` the column model is 039's, and the
import's rules (which column a heading means, which matches stop an import) belong to the import.
`matching.py` takes a `TableSchema` and reads its columns' name, label, label without unit and
aliases. Nothing in `schema.py` changes.

**ADR:** none — local to this feature, nothing downstream
inherits it.

### D16 — Row outcomes are a table of rows

`ImportRow` holds one row of a check each, with an index on the outcome. A 50,000-row file kept as
one JSON value would be read whole by every page and every progress poll. The page reads one page
of one outcome with a filter and a slice. The rows are replaced when a file is checked again. The
cost is a second table and one `bulk_create` in chunks.

**ADR:** docs/adr/0046-an-import-keeps-one-row-per-file-row-with-its-outcome.md

### D17 — Progress stays in the cache and is fetched by HTMX

The check's progress is written while the dry run's transaction is open, and a database column
written on the same connection is rolled back with it. The Redis cache the portal already runs
holds it. The page asks for it with `hx-trigger="every 1s"` and the status view answers
`HX-Refresh: true` when the run is over, so the person never reloads and the portal carries no
polling script of its own.

**ADR:** none — local to this feature.

### D19 — The registry's resource component is removed with its factory

FR-023 replaces `ResourceFactory` with the dataset-bound resource. The `resource` component, the
`resource_class` configuration option and `ModelConfiguration.get_resource_class()` go with it,
since nothing would call them and the specification gives a portal no way to define its own import
resource. `resource_fields` stays because the column model reads it. A portal that set
`resource_class` has a configuration key the registry no longer reads, which the changelog states
under "Removed".

**ADR:** none — a removal, recorded in the changelog.

### D21 — The stored rows keep no cell of the file

`ImportRow` holds the outcome, changes, problems, the record and its digest, and no copy of the
file's cells. The problems workbook is built by reading the stored file again, which exists while
an import can still have problems. The review page reads the stored file the same way to name a
row that needs changes and to list the values of a row that adds a record. When the file is
deleted, the values shown on column matching and on the rows are cleared with it, so no cell
outlives the file (D4).

**ADR:** none — local to this feature.

### D22 — The new modules are one class each

The constitution asks for classes, so the file reader is `FileReader`, the heading matcher is
`HeadingMatcher(schema)`, the check and the import are `ImportRun(job)` and the undo is
`ImportUndo(job)`. No base class.

**ADR:** none — a code layout choice local to this feature.

### Watch items from the design review

Each is folded into the plan or a task. The tasks carry the ones that bind code.

- Job pages look the job up through the dataset and POST actions move the status with one
  conditional update (plan, "Pages").
- `Dataset.all_objects` takes the lock, since the default manager hides private datasets.
- The digest and `before` come from a fresh read after the writes, in `value_to_string` form.
- Celery limits on both tasks, caught `SoftTimeLimitExceeded`, a timed 50,000-row run.
- Duplicates are found by the resolved record, and an empty required cell is a row problem.
- The problems workbook goes through `TableExport.write_text`.
- Reading stops at 50,001 rows and refuses an oversized uncompressed sheet.
- A `post_delete` receiver deletes the stored file.
- The upload is parsed before the job is created.
- Undo conflicts are computed on the undo POST, and `plugins.py` is edited by two groups of tasks in
  sequence, never together.

### D23 — Job status names stay on `ImportJob.Status`, and the job address waits for its route

**Decision:** `ImportJob.Status.choices` is the one mapping from a status to its title, so no
separate `STATUS_LABELS` dictionary exists. `ImportJob.get_absolute_url` is added in the group
that adds the job route, because the address it reverses does not exist yet and a property that
cannot be called is untestable. `UploadForm` holds the 20 MB limit and the four extensions until
`FileReader` exists.

**Why:** A `TextChoices` label is already one name per state, which is what the plan's
`STATUS_LABELS` is for. A second dictionary would be a second copy.

**Revisit if:** the badge and the page title need different words for one status, or
`FileReader` lands with its own limit (the form should then read it, not repeat it).

**ADR:** none — a naming choice inside one module.

### D24 — `build_resource` returns the resource, and a row's note, changes and record are three maps

**Decision:** `build_resource(schema, dataset, ...)` and `ImportDefinition.resource(dataset, ...)`
return a `RecordResource` instance, not a class. The resource keeps `notes` (why a row was left
out), `changes` (the cells of an updated row, from `changed_cells`) and `record_pks` (the stored
record each row matched), each by row number. The prototype held notes and changes in one map of
mixed values.

**Why:** The call already takes the dataset and the options, which only an instance holds, and one
instance per file is what gives each file its own sample cache. Three maps of one kind each need
no `isinstance` at the reader, and `record_pks` is what the runner needs to find two rows that
mean one record.

**Revisit if:** a caller needs the class itself, for instance to subclass it for a project's
type.

**ADR:** none — local to this feature's resource module.

### D25 — an import refuses a file with problem rows, and a run is its own class

**Decision:** `ImportRun.confirm` raises `DatasetChanged` when any row the import's own run read is a problem, as well as when a row's outcome or changes differ from the check's. `check_job` does nothing unless the job is `checking`. The undone and discarded states delete the file through `ImportRun.delete_file`, which the undo and the discard call.

**Why:** a job in `importing` with problem rows would otherwise match the check's own problem rows and end as `imported` with nothing written. A queued check that arrives after the job moved on would replace the rows of an imported job.

**Revisit if:** the pages stop being the only way a job reaches `importing`.

**ADR:** none — local to this feature's runner.

## Past imports, undo and retention

From 041. The opening of 041's decisions is under "Importing a file into a dataset" above.

### Clarifications (041, session 2026-11-23)

Each question was answered from the request, the prototype the maintainer has seen and accepted,
and his decisions on https://github.com/FAIR-DM/fairdm/issues/692. The reasoning is in the
sections below.

Questions taken from the old specification's clarifications. FR, US, SC and D numbers in them refer to the old 041 files linked above.

- Q: What happens to the uploaded file once the import is over? → It is deleted when the import
  finishes: imported, undone, discarded or unreadable. An import left unfinished for 30 days is
  discarded and its file deleted. The record of the import, with its counts and row outcomes,
  stays (FR-027, FR-028).
- Q: When is undo refused? → When any record the import added or changed has been changed or
  deleted since, by any means, or a sample it added has gained measurements. Undo is all or
  nothing (FR-025, FR-026).

### D4 — The stored file is deleted when the import finishes

The prototype never deletes the uploaded file and names a retention rule as this feature's to
settle. Undo restores from what the import kept, not from the file, and the problems download is
only offered before an import finishes. So the file has no use once the import is imported,
undone, discarded or unreadable, and it is deleted then. Research files are often unpublished
data, so keeping copies nobody needs is a risk, not a convenience. The import's record, counts and
row outcomes stay, so past imports still says what happened.

**ADR:** none — a retention rule of this feature, recorded in the reference page.

### D5 — An import left unfinished for 30 days is discarded

Without this, an import abandoned at the check keeps its file for ever. Thirty days is long enough
for a person to come back to a file they are correcting, and a scheduled task does it, as the
portal's other scheduled work is done. It is a fixed period rather than a setting: no portal has
asked for another, and a setting can be added when one does.

**ADR:** none — a retention rule of this feature, recorded in the reference page.

### D7 — Undo is refused on any change since, not only an edit

The prototype checks the records' modification times only, which it names as this feature's to
settle. A modification time misses a change made without saving the record (a bulk update) and a
record deleted since. Undo is refused when any record the import added or changed has been changed
or deleted since by any means, or a sample it added has measurements, and it is all or nothing:
a partial undo leaves a dataset in a state nobody chose. How a change is detected is for the plan.

**ADR:** none — carried by the ADR for D18.

### D8 — Undo follows the portal's own rules for deleting and changing

Undo deletes records and changes values, so it is refused wherever the portal would refuse the
same deletion or change by hand, for instance on a published dataset. The feature adds no rule of
its own about publication.

**ADR:** none — superseded by D20.

### D18 — Undo compares a digest of each touched record's stored values

A record's `modified` is not enough (D7): a bulk update skips it and a deletion leaves nothing to
compare. The import stores, for each record it adds or changes, a digest of every concrete field's
stored value taken inside its transaction after the save. Undo recomputes it, and a missing record
or a different digest stops the undo. Any save, even one that changes no value, moves `modified`
and so counts as a change since.

**ADR:** docs/adr/0047-undo-compares-a-digest-of-each-touched-record.md

### D20 — Undo asks for the change permission, not the delete permission

Q1 of the specification lets anyone with the edit level undo, and FR-026 refuses where the portal
would refuse the change by hand. The portal holds a record's deletion at the manage level and its
change at the edit level. Reading "by hand" as a deletion would make an import that added records
impossible to undo for the people the specification names. The import itself added those records
at the edit level. So undo asks `change_<model>` of each record it touches, which an edit-level
person holds, and refuses a record the person may not change. The portal has no rule about a
dataset's published state that blocks a change, so there is nothing more to read. Ruled on the maintainer's behalf
(2026-11-24): undo needs only the dataset's import permission. It takes back only what
that import did and is refused once any of those records has been changed since, so it never
deletes a record that existed before the import and gives nobody a delete they did not already
have. The per-record permission check is dropped.

**ADR:** none — local to this feature.

### D26 — undo runs in the request, claimed under the dataset lock

**Decision:** the `undo` action calls `ImportUndo.undo` in the request. The job has no `undoing` status, so the claim is made inside the undo: the dataset row is locked, the job is read again, and the status moves from `imported` to `undone` with one conditional update after the records are changed, in the same transaction. A second post finds the job undone and changes nothing.

**Why:** an `undoing` state needs a change to the `status` choices and so to `models.py` and a migration, outside this group. Undo also refuses before it writes, so there is no state worth showing while it runs.

**Revisit if:** an undo of a 50,000-row import is measured at the check in a browser to outlast a request, which would make it a task with an `undoing` status.

**ADR:** none — local to this feature, revisit if the measured time says otherwise.

*Section end: superseded by D29.*

### D27 — undo is confirmed in a dialog, as the prototype draws it

**Decision:** the Undo button on an imported job opens a dialog that says what the undo deletes and restores, with "Keep it" and "Undo the import". The post of the `undo` action is unchanged and sits in the dialog's form.

**Why:** the look comparison with the prototype found undo posting at once, on the one action that deletes records. The prototype asks first, and the plan carries the prototype's look into `main`.

**Revisit if:** the pages stop carrying a destructive action behind a button of this kind.

**ADR:** none — local to this feature.

### D28 — measured at the check in a browser: the undo of 50,000 rows outlasts a request

**Decision:** nothing is redesigned here. On the branch's server a 50,000-row import of the simplest sample type was checked in 226 s and imported in 274 s by the worker. The job page of the imported job took 11.3 to 12.3 s to load (it scans every row to decide whether Undo shows) and the undo post took 43.4 s.

**Why:** D26 named this measurement as the trigger to revisit. The undo is over the 15 s the check in a browser allows, so it is reported as a finding, not fixed in that check.

**Revisit if:** now. A task with an `undoing` status, and a job page that decides whether Undo shows without reading every row, are the two changes the numbers point at.

**ADR:** none — the revisit decides whether one is needed.

### D29 — undo is a task with an undoing status (supersedes D26)

**Decision:** `ImportJob.Status` gains `undoing`. The `undo` action claims an `imported` job on the dataset with one conditional update to `undoing` and queues `undo_job(job_pk, user_pk)`, so a double post starts one task. The task runs `ImportUndo.undo`, which keeps its transaction, its dataset lock and its all-or-nothing refusal, and moves the job from `undoing` to `undone` in that transaction. A refusal returns the job to `imported` with the records in the way written to its `error`, one line each with a last line counting the rest, and an unexpected error or a time limit returns it to `imported` with a plain message. The job page shows the Undo button on every imported job without reading any record and shows the refusal after the task. Progress is the cache count that checks and imports use. The stale-job discard leaves undoing jobs alone, and the branch's one migration is regenerated.

**Why:** D26's revisit condition was met at the check in a browser: on a 50,000-row import the job page took 11 to 12 s to load, because it scanned every added or changed row to decide whether the Undo button shows, and the undo post took 43 s inside the request, which a web server's request timeout cuts off.

**Revisit if:** a stuck `undoing` job needs a way back that does not wait for a person to look at the database.

**ADR:** none — local to this feature.

## Rulings during the review of this specification

### A published dataset offers no import, and its imports cannot be undone

**Ruled by the maintainer on 2026-12-16:** "published records can't be modified during import. Import should not even be offered for published datasets." On a published dataset the import action is not shown or offered anywhere, so an import can neither add to nor change a published dataset, and undoing an import cannot touch it either. Export stays available. US-13 states it; the code change is https://github.com/FAIR-DM/fairdm/issues/913.

**His reasoning.** A published dataset's samples and measurements are what others cite and reuse, so no route may alter them, and a file is the quickest way to alter many at once. Not offering import at all, rather than offering it and refusing what it would change, leaves nothing for a team to try and be turned away from.

**What it settles.** The question had been recorded as open in the publishing specification (FS-016) the same day, between 041's D8 ("it is refused wherever the portal would refuse the same deletion or change by hand, for instance on a published dataset") and D20 ("undo needs only the dataset's import permission … The per-record permission check is dropped"). D20 still holds for an unpublished dataset: undo needs the import permission and no per-record check. On a published dataset neither import nor undo is offered.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### A type's columns and its Table Schema

- **`get_resource_class()` and the registry's generated resource are gone** (D9: "The configuration's other components (`get_table_class()`, `get_filterset_class()`, `get_resource_class()`)"; D10: "The registry's generated resource stays until the import replaces it"; research "Assumptions checked": "`ModelConfiguration.get_resource_class()` exists and answers for every registered type" and "`get_table_schema()` sits beside it"; N2: "a `ModelConfiguration.get_table_schema()` next to `get_resource_class()`"). The import replaced them, as D10 foresaw: `ResourceFactory`, the `resource` component, `resource_class` and `get_resource_class()` were removed (041 D19), so a configuration has five components (FS-015) and `get_table_schema()` sits beside their accessors in `fairdm/registry/config.py`. `resource_fields` stays and is read by the column model alone.
- **The definitions are one class, and a definition builds the import's resource** (research "What the prototype provides": "without `resource()`, `export_rows()` and `definition_for_model()` (#697 and #696 add what they use)"; research "What already exists": "A registry of import definitions | New code, a module-level dict and three functions"). `ImportDefinitions` holds the definitions and its one instance `import_definitions` offers `all`, `get` and `register` (D21). `ImportDefinition.resource(dataset, **options)` was added by the import (041 D24). Neither `export_rows()` nor `definition_for_model()` exists: the export applies its own stable order (040 research, "Re-read against specification 039, as merged").
- **A project's own import definition is offered for import** (N2: "`register` lets a project add its own; nothing uses that yet"; 040 D1: "Adding a project's own import definition is specification 039's, and nothing uses it yet"). The import pages read every definition: `import_chooser` lists `import_definitions.all(kind)`, built-in and added alike, and `ImportStart` finds its definition by name, so a registered definition has an import page and a place in the dialog of types. The Export menu still writes only a table type's built-in definition (`RecordExportMixin.export_definition`).
- **The column guide is on the import page** (N4: "Until #697 places the guide on the import page, the comparison is the guide component rendered for `soilsample` on a page of the same width"). `import_export/import_start.html` places `<c-import.guide>` beneath the upload, with a link to the type's Table Schema.
- **The columns follow `resource_fields` alone, as the clarification on `resource_fields` says, and two developer pages say otherwise.** `build_table_schema` reads only `config.resource_fields`; a type with none gets every field a person can type into a spreadsheet, whatever its `fields` lists. `docs/framework/guides/locations.md` ("The resource takes its fields from `resource_fields` and, when that is not set, from `fields`") and `docs/framework/reference/location.md` ("A type whose `fields`, or whose `resource_fields`, list `location` gets four columns") describe the generated resource this feature replaced; `docs/framework/reference/table-schema.md` describes the code.
- **The views module still holds the publish confirmation, unrouted** (D20: "`DatasetPublishConfirm`, which used it and is referenced nowhere, now extends `FormView` alone so the module loads"). It does, and it is still referenced nowhere; whether it stays is https://github.com/FAIR-DM/fairdm/issues/347, publishing's (FS-016).

### Exporting a records table

- **A measurement whose sample the viewer may not open is in the file, with its sample cells empty** (research "What the checks found": "such rows are in the table, contrary to the "Edge Cases" paragraph of the specification"; D11). The specification's edge case was amended to say so, and D16 blanks the `sample` cell too: `TableExport.rows` writes empty `sample` and `sample_name` cells where the row's `sample_open` annotation is false or absent, and `RecordExportMixin.export_queryset` adds the annotation on every table that lacks it.
- **The export formats are the module's own list, and the settings reference says otherwise** (D14: "Export offers CSV, Excel, OpenDocument, TSV and JSON from a list in the export module"). `EXPORT_FORMATS` in `fairdm/contrib/import_export/exports.py` is that list. `docs/framework/reference/settings-and-deployment/settings.md` describes `EXPORT_FORMATS` and `IMPORT_EXPORT_FORMATS` settings as deciding the formats FairDM offers for export, which the export does not read. Only the import reads a setting, `IMPORT_FORMATS` (039 D16).
- **Old export code is still in the module, unrouted** (planning notes "What it replaces": "The unrouted export views in `fairdm/contrib/import_export/` are replaced by feature 3, which removes that module's views, forms and templates together"; 041 research: "`utils.build_export_for_datatype` still builds its resource from `ModelConfiguration.get_resource_class()`, so removing the registry's resource component means rewriting it to write through `TableExport`"). The import removed `DataExportView` and the export forms and templates, and `build_export_for_datatype` now writes through `TableExport`. `DatasetPackageDownloadView` (`views.py`) and `DataPackage` (`utils.py`), the beginnings of R21's one-archive download of a dataset, remain and no address reaches them. If routed as they are, they would read the dataset's records with no visibility filter and blank every measurement's sample cells, because they add no `sample_open` annotation.

### Importing a file into a dataset

- **A dataset's tab always shows a type, so its Import button leads straight to that type's import page** (the planning notes, "The look is ported, never redrawn", list `record_lists/records.html` with "the Import button in the actions block, the empty-state button"; the old FR-003: "the Samples and Measurements tabs before a type is chosen, their empty states and past imports … MUST open one dialog of types"). Since https://github.com/FAIR-DM/fairdm/pull/843 every registered type has a tab of its own, with a count of 0 where the dataset holds none, so a tab chooses a type whenever any of its kind is registered and `RecordsTab.import_context` offers that type's import page. The kind's dialog is drawn only on a tab whose kind has no registered type. The dialog of both kinds opens from past imports and from the dataset's empty-data panel, which https://github.com/FAIR-DM/fairdm/issues/698 made open it.
- **The old import module's publish confirmation is kept but unreachable** (D12: "The dataset publish confirmation stays, because https://github.com/FAIR-DM/fairdm/issues/347 decides it"). `DatasetPublishConfirm` is in `views.py`, and no address or plugin registers it. `MetadataDownloadView` beside it would fail if routed, because it names no record to read. https://github.com/FAIR-DM/fairdm/issues/347 still describes the module as unable to load, which is no longer true, and https://github.com/FAIR-DM/fairdm/issues/616's link to an import help page went with the old import view.
- **The dialog of types is drawn on django-mvp's `<c-modal>`** (research "Assumptions checked" and "What already exists": "`c-mvp.modal` is available for the dialog of types", "The dialog: `c-mvp.modal` from django-mvp 0.36.1"; the planning notes, "The look is ported, never redrawn": "on `c-mvp.modal`"). `fairdm/templates/cotton/import/import_menu.html` uses `<c-modal>`, django-mvp's `cotton/modal.html`.

### Past imports, undo and retention

- **An import has an undoing state** (the old specification's Key Entities list ten states). `ImportJob.Status` has eleven: `undoing` was added by D29.
- **Undo asks for the dataset's import permission and nothing else** (D2: "Undo needs the same level"; D8: "it is refused wherever the portal would refuse the same deletion or change by hand, for instance on a published dataset"; the old FR-026: "or when the portal would refuse the person that deletion or change by hand"; D20's first paragraph: "undo asks `change_<model>` of each record it touches"). D20's ruling is what the code does: `ImportUndo` checks no permission of its own and reads no rule about a dataset's publication. The import pages need `dataset.import_data`. On 2026-12-16 the maintainer ruled that a published dataset offers no import and no undo ("Rulings during the review of this specification", below); the code does not yet read `published` (https://github.com/FAIR-DM/fairdm/issues/913).
- **The import's page works out whether undo can succeed before it shows Undo** (D29: "The job page shows the Undo button on every imported job without reading any record and shows the refusal after the task"). https://github.com/FAIR-DM/fairdm/pull/710 (https://github.com/FAIR-DM/fairdm/issues/709) reversed this: `JobDetail.undo_blocked` calls `ImportUndo.conflicts` with no lock when the page is drawn, reading the touched records 500 at a time, and shows a note naming up to three records in the way and counting the rest, in place of the Undo button and its dialog. The undo task still checks again under the dataset's lock. The old specification's FR-026 was amended to say so.
- **A row that adds a record lists the file's values, and a problem row is named by its name cell, while the file is stored** (D21: "The review page reads the stored file the same way to name a row that needs changes and to list the values of a row that adds a record"). Added by https://github.com/FAIR-DM/fairdm/pull/710, as D21 describes; once the file is deleted the rows list no value and a problem row falls back to its row number.
