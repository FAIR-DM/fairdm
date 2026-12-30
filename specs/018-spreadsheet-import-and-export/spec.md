# FS-018: Spreadsheet import and export

**Serves**: G2 (Registering a model is enough to get a working portal surface, with configuration needed only where a default is wrong), G6 (Core records can be created and edited by hand through the portal), G10 (Data and metadata are reachable by machines through a documented API), G11 (Round-trip import and export of tabular data), G12 (Private and public data sit side by side, controlled per object)

A research group's data arrives as spreadsheets, and a portal is filled from them and read back into them. Every registered sample and measurement type has a table schema: its columns in order, each saying what it holds and how a cell of it is written, with a widget that reads a cell into the value its field stores and writes that value back as a cell the same widget reads. A developer asks a type for its table schema, reads and writes cells through its columns, looks up the import definition FairDM builds for each type, registers one of their own and places the column guide on a page. Anyone downloads a type's columns as a Frictionless Table Schema. Anyone who can see a records table downloads its rows in five formats, in exactly the columns an import reads, so the file can be edited and brought back. A person who may change a dataset fills it from a file of one type: they match the file's headings to the type's columns, see what every row would do before anything is saved, import the file whole in the background, look back over the dataset's imports, and undo one while nothing it wrote has changed since. A portal's own sample and measurement types get all of this from their registration.

## User stories

### US-1 — A developer asks a type for its columns — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer building on FairDM, or on a portal's own sample and measurement types, needs to know what a file of a type's records holds: to write it, to read it, or to show a person what it should hold.

**Acceptance scenarios**

1. **Given** a registered sample type with no `resource_fields`, **When** a developer asks its configuration for its table schema, **Then** they get, in order, the portal ID, the Local ID, the name, every field of the type's own a person can type into a spreadsheet in the order the model declares them, the status, and latitude, longitude, elevation and location uncertainty.
2. **Given** a registered measurement type, **When** a developer asks for its table schema, **Then** after the name it carries the sample the measurement was made on, followed by a column for the sample's name that is marked as written on export and never read on import, and it carries no status.
3. **Given** a type whose configuration lists `resource_fields`, **When** a developer asks for its table schema, **Then** it holds those fields, the portal ID, the Local ID and every field a new record of the type cannot be saved without, even one the list leaves out. The status and the location columns appear only when the list names them.
4. **Given** a field named in the configuration's `exclude`, **When** the table schema is built, **Then** it is not a column unless a new record cannot be saved without it. **Given** a field only the portal sets (its record ID, its type, when it was added and changed, its dataset, its image, its keywords and tags), **Then** it is never a column, and the stored location is offered as latitude and longitude, never as one value.
5. **Given** any column of a table schema, **When** a developer reads it, **Then** it gives its heading, its label, the other headings it is recognised by, what kind of value it holds, its unit, its range, its allowed values, whether a new record needs it, what it holds in words, an example of a cell, and whether it finds the record (the portal ID and the Local ID), is read on import, or is written on export and never read on import. Where a field's label ends with a unit in brackets, the unit is the column's and the label without it is one of the headings it is recognised by.
6. **Given** a column's heading, **When** the portal's language changes or a label is reworded, **Then** the heading stays the field's name.
7. **Given** a type with records stored in any dataset, private or not, or with none, **When** a developer reads its columns, **Then** they are the same, and no example is a value taken from a stored record.
8. **Given** a portal's own sample or measurement type, **When** it is registered, **Then** it has a table schema, an import definition, a column guide, a Table Schema download, an Export menu on its tables and an import into a dataset, with nothing written for it by the portal's developer.
9. **Given** a portal's developer who overrides `get_table_schema()` on a type's configuration, **When** the type's columns are asked for anywhere, **Then** the override's columns are used.

### US-2 — A developer reads and writes cells through a column's widget — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a column of each kind (text, whole number, number, yes or no, date, date and time, time, a date as precise as known, one of a fixed set of choices, a concept from a vocabulary, a sample, a number with a unit, latitude and longitude), **When** a developer reads a well-formed cell through the column's widget, **Then** they get the value the field stores, and writing that value back gives a cell the same widget reads to the same value.
2. **Given** a cell that does not fit its column (text where a number belongs, a value outside the column's range, more decimal places than the field holds, a value not in the allowed list, a date in another form), **When** it is read through the column's widget, **Then** it is refused with a reason a person can act on. **Given** a number written with a decimal comma, **Then** it is refused, never guessed at, and the reason gives the same number written with a point.
3. **Given** a cell with spaces around its value, **When** it is read, **Then** it reads as the value without them. **Given** an empty cell, **Then** it reads as no value. **Given** a date written as a spreadsheet's own date, **Then** it reads the same as one written as text.
4. **Given** a concept column, **When** a cell holds the concept's label in any language the vocabulary gives, its code or its web address, **Then** it reads as that concept. **When** it is written, **Then** the cell holds the concept's preferred label, the same in every language. **Given** a concept column whose vocabulary is empty, **Then** it allows no value and every cell is refused with a reason.
5. **Given** a date and time, **When** it is written, **Then** the cell is ISO 8601 in UTC with seconds. A time is written with seconds and a date as year, month and day. A cell with minutes only is still read.
6. **Given** a sample column read for a dataset and a person, **When** a cell holds the portal ID of a sample the person may see, **Then** it reads as that sample, whichever dataset holds it. **When** it holds the Local ID or a name unique within that dataset, **Then** it reads as that dataset's sample. **When** it names a sample the person may not see, or one that does not exist, **Then** the refusal is the same for both. **When** a Local ID or name is shared by more than one sample in the dataset, **Then** it is refused with a reason that asks for the portal ID.
7. **Given** a number-with-a-unit column, **When** a cell holds a bare number, **Then** it reads in the column's unit. **When** it holds a number and a compatible unit, **Then** it reads as that quantity in the column's unit. **When** the unit is not compatible, **Then** it is refused.

### US-3 — A developer looks up and registers an import definition — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

An import definition names a kind of file and says what it holds. Every page that reads or writes a file of a type finds its columns through it, by name.

**Acceptance scenarios**

1. **Given** the registered types of a portal, **When** a developer looks up an import definition by the name of a type, **Then** they get the definition FairDM built for it, which gives that type's table schema, the kind of record it fills and the file formats it is offered in. **When** they look up a name nobody registered, **Then** they get nothing, not an error.
2. **Given** the definitions, **When** a developer asks for every one of one kind, **Then** they get only the sample types' or only the measurement types'.
3. **Given** a developer's own import definition, **When** they register it under a new name, **Then** looking that name up gives it. **When** they register it under a name already known, **Then** the registration is refused with a reason.
4. **Given** a built-in definition, **When** its formats are read, **Then** they are the formats the portal reads on import, read from the portal's settings each time.

### US-4 — A developer places the column guide on a page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a type's table schema, **When** a developer places the column guide component for it on a page, **Then** the guide lays out every column in three groups (identifying the record, the type's own fields, the fields every sample or measurement has), each column with its heading, its label, whether a new record needs it or whether it finds the record, what it holds, the other headings it is recognised by, how a cell is written, its range, its allowed values and its example.
2. **Given** the guide at a phone's width and at a desktop's, **When** it is read by assistive technology, **Then** each group is one table with a caption and its column headers.
3. **Given** a concept column with a long list of allowed values, **When** the guide shows it, **Then** it may show part of the list.

### US-5 — A user downloads a type's Table Schema — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A researcher preparing a spreadsheet for a portal, a data manager checking files before sending them, or a script they wrote, wants the columns of a type in a form a machine reads, so a standard tool can check a file before it is uploaded anywhere.

**Acceptance scenarios**

1. **Given** a registered type, **When** anyone opens the address of its Table Schema, signed in or not, **Then** the answer is the type's table schema as a valid Frictionless Table Schema, marked as JSON, and a browser saves it as a file named after the type.
2. **Given** that Table Schema, **When** it is read, **Then** it holds every column of the type's table schema in the same order, each with its heading as the field's name, its label as the field's title, what it holds as its description, its type, its unit, and its constraints: whether a new record needs it, its length, its range and its allowed values.
3. **Given** a column with a list of allowed values, **When** the Table Schema is read, **Then** it lists every value a cell of the column may hold as an export writes it, however long the list.
4. **Given** the column written on export and never read on import, **When** the Table Schema is read, **Then** it carries that column and says it is not read on import.
5. **Given** the Table Schema, **When** it is read, **Then** the portal ID carries a unique constraint and is not a primary key, so no two rows may share one and a file of new records with empty portal IDs is valid, and an empty cell is its missing value.
6. **Given** a file of records written in the columns' own cell form, **When** it is checked against the type's Table Schema with a standard Frictionless validator, **Then** it is valid. **Given** a file with a cell outside its column's range, not in its allowed list, or a portal ID twice, **Then** the validator reports it.
7. **Given** the address of a type that is not registered, **When** anyone opens it, **Then** they get the portal's not-found answer.
8. **Given** a portal in a language other than English, **When** its Table Schema is read, **Then** the titles and descriptions are in the portal's language and the field names are the same as in English.
9. **Given** a type with no stored records, **When** its Table Schema is read, **Then** it is the same as for a type with many.

### US-6 — A user downloads the rows of a records table — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A person looking at a records table (a dataset's, project's, person's or organisation's Samples or Measurements tab, or a portal-wide listing) opens the Export menu in the table's title row, picks a format and, when a search or filter is active, whether they want the rows it shows or every row. The file downloads at once, in the columns an import of that type reads, so they can edit it and bring it back.

**Acceptance scenarios**

1. **Given** a records table that lists rows of one type, **When** the person opens its Export menu, **Then** it offers CSV, Excel, OpenDocument, TSV and JSON, signed in or not.
2. **Given** no search or filter is active, **When** the person picks a format, **Then** the file holds every row the table lists for them, across all its pages.
3. **Given** a search or filter is active, **When** the person opens the Export menu, **Then** it offers both the rows the search and filters show, saying how many there are, and every row of the table.
4. **Given** a search or filter is active and the table runs to several pages, **When** the person downloads the rows it shows, **Then** the file holds every matching row from every page and no other row, matched by the same search and filters the table read.
5. **Given** a search or filter is active, **When** the person downloads every row, **Then** the file holds every row the table would list for them with no search or filter.
6. **Given** a table of a sample type, **When** a file of any format is downloaded, **Then** its headings are the type's columns, in their order, with the portal ID first, and nothing else.
7. **Given** a table of a measurement type, **When** a file is downloaded, **Then** its headings are the type's columns in their order, including the column naming each measurement's sample for readers, and that column holds the sample's name.
8. **Given** a record in the file, **When** its row is read, **Then** the portal ID cell holds the record's portal ID and every other cell holds the record's value written the way an import of that type reads it. A record with no location of its own, or an empty optional value, has those cells empty.
9. **Given** the table holds records the viewer may not see (the samples of another person's private dataset on a portal-wide listing, for example), **When** they download either choice of rows, **Then** the file holds none of those records.
10. **Given** a measurement whose sample the viewer may not open, **When** its row is written, **Then** its `sample` and `sample_name` cells are empty.
11. **Given** the same records and the same choice, **When** the file is downloaded twice, **Then** the rows are in the same order both times, whatever order the table was sorted in.
12. **Given** the person picks Excel, **When** the workbook opens, **Then** its first sheet holds the rows, a second sheet holds the guide to every column, and a third holds the allowed values of each column that has a fixed list. **When** they edit a cell in a column that takes one of a fixed list of values, or yes or no, **Then** the spreadsheet offers the allowed values. **When** they look at a column heading, **Then** a note on it gives the column's label, type, unit where it has one, how to write it, and whether a new record needs it.
13. **Given** an Excel export of a value that begins as a spreadsheet formula would, **When** the workbook opens, **Then** the cell holds the text and runs nothing.
14. **Given** the person picks JSON, **When** the file is read, **Then** it is a list with one object per row, keyed by the column headings. **Given** CSV or TSV, **Then** the file is UTF-8 and a value holding the delimiter, a quote or a line break still reads as one cell.
15. **Given** a downloaded file, **When** it is saved, **Then** its name identifies the record whose tab it came from where there is one, the type and the date of the download, and ends in the format's usual extension.
16. **Given** a person using the keyboard, **When** they open the Export menu, **Then** they can reach every choice, download a file with the keyboard, and close the menu with Escape, which returns them to the menu's button. Choosing a file, or clicking outside the menu, also closes it.
17. **Given** a table that lists no rows, including one whose search matches nothing, **When** the person looks at it, **Then** there is no Export menu.
18. **Given** an export asked for by address in a format that is not offered, or on a table that lists no type, **When** the request arrives, **Then** it answers "not found" and sends no file.

### US-7 — A user on a dataset's team starts an import — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A person who may change a dataset presses Import on one type's table in it, or picks a type from the dialog of types, and lands on that type's import page. There they read the guide to the type's columns, download a template if they want one, choose what the file may do and what an empty cell means, and upload a file.

**Acceptance scenarios**

1. **Given** a dataset's Samples or Measurements tab showing one type, **When** a person who may import into the dataset presses Import, **Then** they go straight to that type's import page. A published dataset offers no import (US-13).
2. **Given** a dataset that holds no samples or measurements, or its past imports, **When** a person who may import into it chooses to import, **Then** one dialog opens listing the portal's registered sample types and measurement types, each with how many records of it the dataset holds, the columns a new record needs, and a link to its import page.
3. **Given** a person who may view the dataset but not change it, or a signed-out visitor, **When** they open a records table or an import address of the dataset, **Then** they see no Import button and every import address answers "not found".
4. **Given** a type's import page, **When** the person opens it, **Then** it shows the guide to the type's columns, the formats it reads, a template in Excel (with the guide and the allowed values) and in CSV, a link to the type's Table Schema, downloads of the dataset's current records of that type when it holds any, and the dataset's recent imports of that type.
5. **Given** the import options, **When** the person leaves them alone, **Then** the file may add and update records and an empty cell keeps the stored value. They may instead choose only add or only update, and that an empty cell clears the stored value. Each choice is drawn as a card with its explanation.
6. **Given** a CSV (comma- or semicolon-separated), TSV, Excel or OpenDocument file of up to 20 MB and 50,000 rows, **When** it is uploaded, **Then** it is read, the first sheet of a workbook alone.
7. **Given** a file that is not one of those four formats, is over 20 MB, has more than 50,000 rows, has no headings or has no rows, **When** it is uploaded, **Then** it is refused with the reason and no import is recorded.
8. **Given** a file uploaded on a type's import page, **When** it is read, **Then** it is read as that type alone: one file holds one type.

### US-8 — A user on a dataset's team matches a file's columns — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a file whose every heading is recognised by field name, label, label without its unit or a listed alternative, ignoring case, spaces and punctuation, and which needs nothing else, **When** it is uploaded, **Then** the matching step is skipped and the check starts. The matching stays reachable from the check.
2. **Given** a file with a heading that matches no column, **When** it is uploaded, **Then** the person matches each heading to a column or chooses to ignore it, seeing a few of the file's values under it.
3. **Given** matching that leaves a column a new record needs unmatched (unless only updating), matches two headings to one column, or, when only updating, leaves neither the portal ID nor the Local ID matched, **When** the person goes on, **Then** they cannot go on to the check, and each reason is shown.
4. **Given** a file with neither a portal ID nor a Local ID column, while adding and updating, **When** its columns are matched, **Then** the person is warned that every row will add a new record and that importing it again would add them again. **Given** only one of latitude and longitude matched, **Then** the person is warned.
5. **Given** a column the person chose to ignore, **When** the file is imported, **Then** the rest of the file is imported.

### US-9 — A user on a dataset's team reads what each row of a file would do — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a file uploaded and matched, **When** the check runs, in the background, **Then** nothing is written to the dataset, and each row finds its record by portal ID, then by Local ID within the dataset, and never by name. A row with neither is new.
2. **Given** a checked file, **When** its rows are read, **Then** each is shown as new, changed (each value, before and after), unchanged, left out (with the reason) or needing changes (each problem, with its column), by outcome, a page at a time. A row is named by the record it adds or changes, or by the file's name cell for a row that needs changes, and a new row lists the values the file gives it while the file is stored.
3. **Given** a row whose portal ID belongs to a record in another dataset, whoever owns it, **When** the file is checked, **Then** the row is left out with the reason and the rest of the file can still be imported. No import adds a copy of it, changes it, or suggests clearing the portal ID to add one. For a measurement, the reason says that a measurement's `sample` column may name any sample the person can see.
4. **Given** a row whose portal ID belongs to a record of another type, **When** the file is checked, **Then** the row needs changes.
5. **Given** two rows that point at the same record, **When** the file is checked, **Then** both need changes.
6. **Given** only add, **When** a row finds an existing record, **Then** it is left out with the reason. **Given** only update, **When** a row finds no record, **Then** it is left out with the reason.
7. **Given** a measurement row, **When** its `sample` column names a sample by portal ID, Local ID or a name unique in the dataset, **Then** that sample is used. A portal ID may name any sample the person can view, in any dataset; a Local ID or a name is looked up in this dataset alone. A sample that cannot be found, or a name that is not unique, needs changes. A `sample_name` column is ignored.
8. **Given** a number written with a decimal comma, **When** the row is checked, **Then** it needs changes and the problem offers the corrected value rather than guessing.
9. **Given** a row with problems in its fields and no location columns, **When** it is checked, **Then** every one of those problems is reported and the row is not saved. **Given** a latitude without a longitude, **Then** the row needs changes.
10. **Given** an empty cell in a column a new record needs, on a row that adds a record, **When** it is checked, **Then** the row needs changes, with its other problems. **Given** the same on a row that updates a record, **Then** the stored value is kept when empty cells keep it, and the row needs changes when empty cells clear it.
11. **Given** a file with any row needing changes, **When** the check finishes, **Then** it cannot be imported, and the person can download it back as a workbook with the problems written beside each row and the cells at fault marked, or upload a corrected file.
12. **Given** a file exported from a records table and imported back unchanged into the same dataset, **When** it is checked, **Then** every row is unchanged.

### US-10 — A user on a dataset's team imports a checked file — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a checked file with no problems and something to write, **When** the person imports it, **Then** it is imported in the background in one transaction, the page shows its progress and the outcome when it ends without the person reloading, and the dataset holds what the check showed. **Given** a file that would change nothing, **Then** it cannot be imported.
2. **Given** a file being checked or imported, **When** the person leaves the page and comes back, **Then** the work has carried on and the page shows where it stands.
3. **Given** the dataset changes between the check and the import (another import, an edit by hand, a deleted record), **When** the import works through the file again, **Then** if any row would now do something other than the check showed, nothing is saved and the import goes back to the check, showing the new outcomes.
4. **Given** two imports of one dataset started together, **When** they run, **Then** they write one after the other, and the second is checked against what the first wrote.
5. **Given** a checked file, **When** the person chooses not to import it, **Then** nothing is saved and the import is recorded as discarded. They may instead change the column matches or options, or check it again.
6. **Given** a file that mixes this dataset's records with another dataset's, **When** it is imported, **Then** this dataset's rows are imported and the others are left out. Records missing from a file are left as they are: an import never deletes.
7. **Given** an import that has ended, imported, discarded or unreadable, **When** it ends, **Then** the uploaded file is deleted and the record of the import, with its counts and row outcomes, stays.

### US-11 — A user on a dataset's team looks back over its imports — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a dataset with imports, **When** a person who may import into it opens past imports, **Then** every import of the dataset is listed, newest first, with its file, type, who ran it, when, its state and its counts, each leading to that import.
2. **Given** a dataset with no imports, **When** past imports is opened, **Then** it says there are none and offers to import a file.
3. **Given** an import that has finished, **When** its file has been deleted, **Then** the import is still listed with its counts and row outcomes, its rows list no values from the file, and undo still works.
4. **Given** an import left unfinished for 30 days, **When** that time passes, **Then** it is recorded as discarded and its file deleted, by a scheduled task.
5. **Given** an import whose dataset is deleted, **When** the dataset goes, **Then** the import goes with it.

### US-12 — A user on a dataset's team undoes an import — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A person opens an import that went wrong and undoes it: what it added is deleted and what it changed gets back the values it had. When the dataset has moved on since, undo is refused and they are told which records stand in the way.

**Acceptance scenarios**

1. **Given** an imported file whose records nobody has changed since, **When** a person who may import into the dataset opens it, **Then** it offers Undo, which asks first in a dialog saying what the undo deletes and restores. An import of a published dataset is US-13.
2. **Given** the undo confirmed, **When** it runs, in the background, **Then** every record the import added is deleted and every record it changed gets back the values it had before, in one transaction, and the import is recorded as undone, with who undid it and when. Asking twice starts one undo. It is open to anyone who may import into the dataset, not only to whoever ran the import.
3. **Given** an imported file, **When** any record it added or changed has been changed or deleted since, by any means, or a sample it added has measurements, **Then** its page shows, in place of Undo, a note naming the first records in the way and counting the rest.
4. **Given** an undo asked for, **When** a record changes between the page and the undo, **Then** the undo is refused, nothing is changed, and the import's page names the records in the way.
5. **Given** an undone import, **When** the dataset's samples and measurements are read, **Then** they hold the same values as before the import.

### US-13 — A user on a published dataset's team finds no import offered — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1067

Issue: https://github.com/FAIR-DM/fairdm/issues/913

Once a dataset is published, others may cite its samples and measurements, so nothing a file does may add to them or change them. Its team can still download them.

**Acceptance scenarios**

1. **Given** a published dataset, **When** someone who may import into it opens its Samples or Measurements tab, its empty-data panel or its past imports, **Then** no Import button and no dialog of types is shown, and every import address of the dataset answers as for someone who may not import.
2. **Given** an import started before the dataset was published, **When** it reaches its check or its import after publication, **Then** it is refused with the reason, and nothing is added or changed.
3. **Given** a published dataset's past imports, **When** someone who may import into it opens one, **Then** no Undo is offered. **When** an undo is asked for directly, **Then** it is refused, and nothing is deleted or restored.
4. **Given** a published dataset, **When** anyone who may see its records downloads them, a type's template or its Table Schema, **Then** the download works as for any dataset.
5. **Given** a dataset that is not published, **When** someone who may import into it imports or undoes an import, **Then** it works as US-7 to US-12 describe.

## Behaviour

### A type's columns

- `ModelConfiguration.get_table_schema()` (`fairdm/registry/config.py`) returns the type's `TableSchema`, built by `build_table_schema` (`fairdm/contrib/import_export/schema.py`) each time it is asked for, never stored. A portal's developer may override it, as the configuration's five components can be (FS-015). Every page that reads a type's columns goes through it.
- The columns, in order: the portal ID (`portal_id`, written from the record's `uuid`), the Local ID (`local_id`), the name; for a measurement the sample and `sample_name`; the type's own concrete fields that `FieldInspector.should_exclude_field` does not leave out and that have a kind, in the order the model declares them; for a sample its `status`; then `latitude`, `longitude`, `location_elevation` and `location_uncertainty` (`location_columns`, from `LOCATION_COLUMNS` in `fairdm/location/resources.py`; what a location cell holds is FS-017's).
- `build_table_schema` reads `resource_fields` alone. With none, the type gets every field it can; with a list, it gets the listed fields, the identifiers and every required field, and the status and location columns only when the list names them. A name in `exclude` is never a column unless the field is required. A type's own foreign key to another model has no kind and is not a column. Nothing is read from the type's own records, so a stored record never changes the result; only a concept column queries its vocabulary.
- A `Column` holds `name` (the heading, the field's name, never translated), `label`, `kind`, `role` (`key` for the portal ID, `match` for the Local ID, `field`, or `export` for `sample_name`), `required`, `description`, `unit`, `allowed`, `max_length`, `decimals`, `minimum`, `maximum`, `example`, `aliases` and `group` (`ids`, `own` or `shared`). A unit in brackets at the end of a field's label becomes the column's unit. `example_for` makes each example from the column's kind and constraints. `KIND_LABELS` names the kinds.

### Reading and writing cells

- `fairdm/contrib/import_export/widgets.py` gives each kind a `CellWidget` (a django-import-export widget): `TextCellWidget`, `NumberCellWidget`, `BooleanCellWidget`, `DateCellWidget`, `PartialDateCellWidget`, `ChoiceCellWidget`, `ConceptCellWidget`, `SampleCellWidget` and `QuantityCellWidget`, chosen by `widget_for(column, dataset, user)`. `render_cell(column, instance)` writes the cell an export holds; reading it back with the column's widget gives the stored value.
- A concept cell is written as the concept's preferred label and read by any label, code or web address the vocabulary gives. A datetime is written as ISO 8601 in UTC with seconds, a time with seconds, a date as `YYYY-MM-DD`.
- `SampleCellWidget` reads only `Sample.objects.visible_to(user)` (FS-008), so a sample the person may not see is refused in the words used for one that does not exist. A portal ID finds any visible sample; a Local ID or name is looked up in the dataset the file is read for. Each distinct cell is looked up once per file.

### Import definitions

- `ImportDefinition` (`fairdm/contrib/import_export/definitions.py`) carries `name`, `model`, `formats`, `kind`, `table_schema()` and `resource(dataset, **options)`. `ImportDefinitions` builds one per registered sample and measurement type, named after the type's model name, and holds those a project adds; its one instance, `import_definitions`, offers `all(kind)`, `get(name)` and `register(definition)`, and `get_definition` and `register` are importable from the module. `register` refuses a name already known and a model that is not registered (`ValueError`). A built-in definition's `formats` are the names in the portal's `IMPORT_FORMATS` setting, read each time. An import records the name of the definition it was read with. A definition a project registers is listed in the dialog of types and has an import page of its own, like a built-in one; the Export menu uses the built-in definition of the table's type.

### The column guide and the Table Schema

- The column guide is the Cotton component `<c-import.guide>` (`fairdm/templates/cotton/import/guide.html`), taking a table schema. Each group is a native table with a caption, `th` column headers and a row header for each column; its styles are the `ie-` section of `fairdm/static/css/fairdm.css`.
- `TableSchemaView` (`fairdm/contrib/import_export/views.py`) serves `TableSchema.as_frictionless()` at `table-schemas/<name>/` (route `table_schema`, from `fairdm/contrib/import_export/urls.py`, included at the root) to anyone, as JSON saved as `<name>-table-schema.json`. A name with no definition answers 404. The portal ID has a `unique` constraint and no primary key, and the empty string is its missing value. Every allowed value is listed. `frictionless` is a development dependency only, used by the tests.

### Exporting a records table

- `RecordExportMixin` (`fairdm/contrib/import_export/mixins.py`) is the first base of `DataTableView` (`fairdm/contrib/collections/views.py`), so every portal-wide listing and every Samples and Measurements tab of a dataset, project and contributor (`RecordsTab`, FS-013, FS-014), and any table a portal builds on it, offers Export. A request with `?export=<key>` answers with the file; `scope=all` asks for every row the table lists for the viewer, and without it the rows the request's search and filters leave, across every page (the page number is dropped). A table that lists no type, a type with no definition of its own, or a format not in `EXPORT_FORMATS` answers 404.
- `export_menu` builds the menu only when the table lists rows. The menu is the Cotton component `<c-import.export-menu>`, placed by `record_lists/records.html` and `collections/listing.html` in a wrapper of their own beside the Import button. `fairdm/static/js/export-menu.js` closes it on Escape (returning focus to its button), a click outside or a chosen file.
- `TableExport(schema)` (`fairdm/contrib/import_export/exports.py`) writes the rows through `render_cell`, in `pk` order, reading the records in batches of 500. A CSV file starts with a byte order mark, so a spreadsheet reads its text in any script. `workbook(rows=())` writes the Excel workbook (data, guide and allowed values, with list validation and a note on each heading) and is also the import's Excel template; `write_text` stores every string as text. Sheet names are cut to a spreadsheet's limit. `EXPORT_FORMATS` is the module's own list: CSV, Excel, OpenDocument, TSV and JSON. CSV, TSV, JSON and OpenDocument are written with tablib, the workbook with openpyxl. Every word the menu shows and every word of the workbook's guide and notes is translatable; the headings are not.
- `export_queryset` annotates measurement rows with `sample_open`, whether the viewer may open the sample, and `TableExport` writes empty `sample` and `sample_name` cells where it is false or absent. A measurement's location cells hold its own `location`, never the sample's it may borrow on screen (FS-017).
- `export_stem` names the file from the record whose tab it is, the type's plural name and the date, slugified.

### Starting an import

- The import pages are plugins registered on `Dataset` with `menu=False` (FS-022) in `fairdm/contrib/import_export/plugins.py`: `ImportStart` at `import/<type>/` (`import`), with `ImportTemplate` (`template.xlsx`, `template.csv`) beneath it, and `DatasetImports` at `imports/` (`imports`), with `JobDetail` (`<job>/`), `JobColumns` (`<job>/columns/`), `JobStatus` (`<job>/status/`) and `JobProblems` (`<job>/problems.xlsx`) beneath it. Every one checks `can_import`, which needs `dataset.import_data` (the edit level, FS-008), and answers anyone else with a 404 (`PrivateRecordNotFoundMixin`). A published dataset offers no import and no undo to anyone (US-13); today `can_import` reads only the permission and no `published` flag (https://github.com/FAIR-DM/fairdm/issues/913). The REST API offers no import.
- `RecordsTab.import_context` gives a dataset's tab the import page of the type it shows (`import_url`), for a person who may import. `import_chooser` builds the dialog of types, drawn by `<c-import.import-menu>` on django-mvp's `<c-modal>`; the dataset's empty-data panel (FS-012) and past imports open it with both kinds.
- `ImportOptionsForm` (`fairdm/contrib/import_export/forms.py`) offers `mode` (`ImportJob.Mode`: both, add, update) and `empty` (`ImportJob.Empty`: keep, clear) with django-mvp-forms' `CardSelect`, each choice explained on the import page and labelled alone on column matching. `UploadForm` and `FileReader` (`fairdm/contrib/import_export/reader.py`) refuse a file over `MAX_BYTES` (20 MB) or `MAX_ROWS` (50,000), of another format, with no headings or no rows, or whose parts together unpack larger than `MAX_UNCOMPRESSED` (200 MB; `MAX_UNCOMPRESSED_ODS`, 24 MB, for OpenDocument), read from the archive's index, before any `ImportJob` is created. CSV's delimiter is sniffed; OpenDocument is read with odfpy, first table only.

### Matching columns

- `HeadingMatcher(schema)` (`fairdm/contrib/import_export/matching.py`) matches a heading by a column's name, label, label without its unit or aliases, normalised for case, spaces and punctuation. `problems(job)` stops the check on an unmatched required column (unless only updating), two headings on one column, or no identifier while only updating; `warnings(job)` warns on no identifier while adding and updating and on only one of latitude and longitude; `needs_matching(job)` decides whether the step is shown.

### The check

- Saving the upload queues `check_job` (`fairdm/contrib/import_export/tasks.py`), a Celery task the portal's worker runs (FS-023). `ImportRun(job).check()` (`fairdm/contrib/import_export/runner.py`) runs the dataset-bound `RecordResource` (`fairdm/contrib/import_export/resources.py`, from `build_resource`) as a django-import-export dry run and stores one `ImportRow` per file row: its outcome, the changed cells, the problems, the record it matched and no cell of the file. The rows are replaced when the file is checked again.
- `RecordResource` finds a record by portal ID, then Local ID in the dataset, leaves out a row of another dataset, refuses a record of another type, applies the mode and the empty-cell rule, and reports every problem in a row whether or not it has location columns (`LocatedResourceMixin.import_instance` raises them all). A file carrying only some of the four location columns changes only those (FS-017). `ImportRun.mark_duplicates` makes two rows that find one record both problems.
- `JobDetail` shows the rows by outcome, `per_page` at a time, and reads the stored file again to name a problem row by its name cell and to list a new row's values. `JobProblems` writes the file back as a workbook with the problems beside each row and the cells at fault marked.

### The import

- `import_job` runs `ImportRun.perform`, which locks the dataset (`Dataset.all_objects.select_for_update()`, so a private dataset is found), runs the resource again for real inside one transaction, and saves nothing if any row's outcome or changes differ from the check, or any row is a problem (`DatasetChanged`), sending the job back to the check with the new rows. It keeps, for each record it adds or changes, a digest of its stored values and the values it replaced. It never deletes.
- Progress is kept in the cache. `<c-import.progress>` asks `JobStatus` for it every second with HTMX, and the answer carries `HX-Refresh` once the run is over. The check, the import and the undo tasks have a soft limit of 2,400 seconds and a hard limit of 2,700.
- `ImportJob.Status` names every state once: matching columns, checking, ready to import, nothing to change, needs changes, importing, imported, undoing, could not be read, undone and discarded. `JobDetail` moves the status for each action with one conditional update.
- The uploaded file is deleted when the job is imported, undone, discarded or could not be read (`ImportRun.delete_file`), and a `post_delete` receiver deletes it with the job.

### Past imports, undo and retention

- `DatasetImports` lists the dataset's `ImportJob`s, newest first, through `<c-import.job-list>`. An `ImportJob` belongs to its dataset (`on_delete=models.CASCADE`).
- `JobDetail` works out, when it is drawn, whether undo can succeed (`ImportUndo.conflicts`), and shows the Undo button and its confirmation dialog, or a note naming up to `blocked_shown` records in the way and counting the rest. The undo action moves an imported job to undoing with one conditional update and queues `undo_job`; `ImportUndo(job).undo` locks the dataset, checks again, and deletes what was added and restores what was changed in one transaction, or returns the job to imported with the records in the way in its `error`.
- A record is in the way when it is missing, its digest differs (any save counts, even one that changes no value), or a sample the import added has measurements. Undo needs the dataset's import permission and is not offered on a published dataset (US-13); today `ImportUndo` reads no `published` flag (https://github.com/FAIR-DM/fairdm/issues/913).
- `discard_stale_jobs` discards an unfinished job left for `STALE_DAYS` (30) days and deletes its file, leaving undoing jobs alone. `seed_discard_task` (`fairdm/contrib/import_export/apps.py`) creates its `django_celery_beat` `PeriodicTask` on `post_migrate`.

### What the import module replaced

- The registry's resource component is gone: there is no `ResourceFactory`, `resource_class`, `get_resource_class()` or `BaseFairDMResource`, and the unrouted import and export views, forms and templates were removed. `resource_fields` stays, read by the column model. `DatasetPublishConfirm`, `DatasetPackageDownloadView` and `MetadataDownloadView` remain in `fairdm/contrib/import_export/views.py`, unrouted.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **One column model for every file.** A type's table schema is the one place its columns are worked out; the export, the import, the guide and the Table Schema read it, so a file one writes the other reads.
- **Headings are field names**, never labels, so a file keeps its headings when labels are translated or reworded; labels and listed alternatives are still recognised.
- **Nothing about a stored record leaks through a file's description.** Examples are made from a column's kind, a sample the person may not see is refused as one that does not exist, and an export blanks a sample the viewer may not open.
- **The Table Schema is open to anyone and lists every allowed value**, because it describes the type and holds nobody's records, and a machine checking a file needs the whole list.
- **Export is part of the records table view**, so every table, a portal's own included, offers it, to anyone who can see the table, holding nothing the table would not list for them.
- **An export is written while the request waits**, in a stable record order that does not follow the table's sort.
- **A file is checked before anything is saved, and imported whole or not at all.** A file with any problem saves nothing; the import works through the file again and goes back to the check if the dataset changed.
- **An import never deletes, never touches another dataset's records, and a row never finds a record by name.**
- **Importing and undoing need the edit level on the dataset**, and undo is not limited to whoever ran the import.
- **A published dataset offers no import and no undo** (ruled 2026-12-16): its released records may not be added to or changed by a file. Export stays.
- **Undo is all or nothing, refused on any change since**, detected by a digest of each record the import touched (ADR 0047).
- **The uploaded file is deleted when the import finishes**, and an import left unfinished is discarded after 30 days; the record of what happened stays.
- **Row outcomes are a table of rows** (ADR 0046), read a page at a time.

## Out of scope

- What a sample and a measurement carry, the Local ID and the portal ID: FS-007, FS-013, FS-014. A type's registration, its `fields`, `exclude` and `resource_fields`, and its other components: FS-015.
- Who holds the edit level on a dataset, and which records a viewer may see: FS-008. A dataset's page, its empty-data panel and its delete rules: FS-012. The records tabs and listings themselves, their search, sort and filters: FS-010, FS-013, FS-014.
- What a location cell holds and how a location is checked: FS-017.
- Publishing a dataset, what release means for its samples and measurements, and the publish confirmation in `fairdm/contrib/import_export/` (#347): FS-016.
- A dataset's DataCite metadata and its other formats: FS-019. Samples and measurements through the API: FS-020. Scheduled tasks and the worker a portal runs: FS-023. Development data: FS-024.
- A dataset exported as one archive covering its samples, measurements and metadata, and several types in one file: later work of R21. Using another dataset's samples in one's own dataset (#212). Importing keywords, tags, descriptions, dates, identifiers other than the portal ID and the Local ID, and contributors. A type's own foreign key to another model as a column. A background export.

## Code

- `fairdm/contrib/import_export/schema.py` (`Column`, `TableSchema`, `build_table_schema`, `KIND_LABELS`, `example_for`), `widgets.py` (`CellWidget` and its subclasses, `widget_for`, `render_cell`), `definitions.py` (`ImportDefinition`, `ImportDefinitions`, `import_definitions`, `get_definition`, `register`); `ModelConfiguration.get_table_schema()` in `fairdm/registry/config.py`; `LOCATION_COLUMNS` in `fairdm/location/resources.py`
- `fairdm/contrib/import_export/views.py` (`TableSchemaView`), `urls.py`; `fairdm/templates/cotton/import/guide.html`
- `fairdm/contrib/import_export/mixins.py` (`RecordExportMixin`), `exports.py` (`TableExport`, `EXPORT_FORMATS`, `format_for`); `fairdm/contrib/collections/views.py` (`DataTableView`); `fairdm/templates/cotton/import/export_menu.html`, `fairdm/static/js/export-menu.js`, `fairdm/templates/record_lists/records.html`, `fairdm/contrib/collections/templates/collections/listing.html`
- `fairdm/contrib/import_export/plugins.py` (`ImportStart`, `ImportTemplate`, `DatasetImports`, `JobDetail`, `JobColumns`, `JobStatus`, `JobProblems`, `can_import`, `import_chooser`), `forms.py` (`ImportOptionsForm`, `UploadForm`), `reader.py` (`FileReader`), `matching.py` (`HeadingMatcher`), `resources.py` (`RecordResource`, `build_resource`), `runner.py` (`ImportRun`, `DatasetChanged`), `undo.py` (`ImportUndo`), `models.py` (`ImportJob`, `ImportRow`), `tasks.py` (`check_job`, `import_job`, `undo_job`, `discard_stale_jobs`), `apps.py` (`seed_discard_task`); `fairdm/contrib/import_export/templates/import_export/`, `fairdm/templates/cotton/import/`, `fairdm/static/js/import.js`; `RecordsTab.import_context` in `fairdm/contrib/collections/plugins.py`
- Docs: `docs/framework/reference/import-and-export/` (`table-schema.md`, `records-export.md`, `records-import.md`), `docs/framework/guides/import-and-export.md`, `docs/framework/guides/import-and-export.md`, and `docs/adr/0046-an-import-keeps-one-row-per-file-row-with-its-outcome.md`, `0047-undo-compares-a-digest-of-each-touched-record.md`
