# Records import

A file of one registered sample or measurement type is imported into a dataset by a job that is read, checked and written in the background, and can be undone.

The entries below give what the job stores, each limit on a file, how a row finds its record, what each outcome means and the pages and tasks that run it. The columns of a file come from the type's [table schema](table-schema.md), and its location columns are defined in [Location](location.md#columns-in-a-file). A job keeps a row for each row of the file, and undo compares a digest of each touched record.

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def parse_file
:end-before: def job_properties
:caption: reference/records_import.py
```

The headings are `name` and `core_number`, and the one row is `Core 14` and `C-14`.

## ImportJob

{py:class}`~fairdm.contrib.import_export.models.ImportJob` is one file uploaded into one dataset, from upload to outcome. A dataset lists its jobs as `dataset.import_jobs`, newest first.

| Field | Type | What it holds |
|---|---|---|
| `dataset` | `ForeignKey` to `Dataset` | The dataset the file is imported into |
| `definition_name` | `CharField` | The name of the [import definition](table-schema.md#import-definitions) of the type |
| `created_by` | `ForeignKey` to the user model | Who uploaded the file |
| `created` | `DateTimeField` | When the job was made |
| `file` | `FileField`, stored under `imports/` | The uploaded file, until the job ends |
| `filename` | `CharField` | What the person called the file |
| `file_format` | `CharField` | `csv`, `tsv`, `xlsx` or `ods` |
| `file_size` | `PositiveIntegerField` | The size in bytes |
| `mode` | `CharField`, default `both` | What the file may do, a value of `ImportJob.Mode` |
| `empty_cells` | `CharField`, default `keep` | What an empty cell means, a value of `ImportJob.Empty` |
| `status` | `CharField`, default `matching` | Where the job stands, a value of `ImportJob.Status` |
| `headers` | `JSONField` | The headings of the file, in order |
| `samples` | `JSONField` | The values shown beside each heading on the matching page. Cleared with the file |
| `column_map` | `JSONField` | The column each heading means |
| `row_count` | `PositiveIntegerField` | The rows of the file |
| `summary` | `JSONField` | The count of each outcome |
| `file_problems` | `JSONField` | What stopped the file from being read |
| `error` | `TextField` | Why a job failed, was refused or was sent back |
| `checked_at`, `imported_at`, `undone_at` | `DateTimeField` | When each happened |
| `imported_by`, `undone_by` | `ForeignKey` to the user model | Who did |

| Choice | Values |
|---|---|
| `Mode` | `both` (add new records and update existing ones), `add` (only add), `update` (only update) |
| `Empty` | `keep` (keep the stored value), `clear` (clear it) |
| `Status` | `matching`, `checking`, `checked` (ready to import), `nothing` (nothing to change), `problems` (needs changes), `importing`, `imported`, `undoing`, `failed` (could not be read), `undone`, `discarded` |

The stored file is deleted when the job ends as `imported`, `undone`, `discarded` or `failed`, and deleting a job deletes it too. `import_file_path(instance, filename)` names it: `imports/` and a random 32-character key with the extension in lower case, so a stored name never holds what the person called the file.

### `get_absolute_url`

- **Signature**: `get_absolute_url()`
- **Returns**: The address of the job's page, `imports-job` on the dataset

### `definition`

- **Returns**: The job's `ImportDefinition`

### `model`

- **Returns**: The registered model of the definition

### `type_name`

- **Returns**: The model's plural verbose name

### `is_running`

- **Returns**: `True` while the job is `checking`, `importing` or `undoing`

### `is_finished`

- **Returns**: `True` once the job is `imported`, `undone`, `discarded` or `failed`

### `writes`

- **Returns**: The rows added plus the rows updated, from `summary`

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def job_properties
:end-before: def options_form
:caption: reference/records_import.py
```

## ImportRow

{py:class}`~fairdm.contrib.import_export.models.ImportRow` is the outcome of one row of the file. A job lists its rows as `job.rows`, in file order. A row keeps no cell of the file. While the file is stored, the job's page reads it again to name a problem row by its name cell and to list the values of a row that adds a record.

| Field | Type | What it holds |
|---|---|---|
| `job` | `ForeignKey` to `ImportJob` | The job |
| `number` | `PositiveIntegerField` | The row's number, from 1 in file order |
| `line` | `PositiveIntegerField` | The line of the file the row starts on |
| `outcome` | `CharField` | A value of `ImportRow.Outcome` |
| `label` | `CharField` | What names the row's record |
| `portal_id` | `CharField` | The portal ID of the record, once known |
| `record_pk` | `PositiveBigIntegerField` | The key of the record the row wrote |
| `changes` | `JSONField` | The cells an update changes, old and new, kept while the import is checked or stands |
| `problems` | `JSONField` | Each column that has a problem, with its message |
| `note` | `TextField` | Why a row was left out |
| `before` | `JSONField` | The stored values an update replaced, which undo restores |
| `digest` | `CharField` | The digest of the record's stored values after the import |

| Outcome | Value | Meaning |
|---|---|---|
| New | `new` | The row adds a record |
| Update | `update` | The row changes a stored record |
| Unchanged | `unchanged` | The row matches a stored record and changes nothing |
| Left out | `skipped` | The mode does not ask for the row, or it names a record of another dataset. `note` says why |
| Problem | `problem` | A cell or the lookup is wrong |

A job with any problem row ends as `problems` and writes nothing. A job whose rows are all unchanged or left out ends as `nothing`. Any other job ends as `checked`.

## Options

Two forms collect what an import needs from the person.

### {py:class}`~fairdm.contrib.import_export.forms.ImportOptionsForm`

- **Signature**: `ImportOptionsForm(brief=False)`
- **What it does**: Asks `mode` and `empty` with a card for each choice. `brief=True` leaves each card's explanation out. `chosen(mode, empty)` returns the two choices the form holds, or the two it is given when the form is unbound or a choice is missing

### {py:class}`~fairdm.contrib.import_export.forms.UploadForm`

- **What it does**: Holds the `file` field and refuses a file over `FileReader.MAX_BYTES` or of a format the import does not read

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def options_form
:end-before: def reader_methods
:caption: reference/records_import.py
```

## FileReader

{py:class}`~fairdm.contrib.import_export.reader.FileReader` turns the bytes of a file into headings and rows. Every method is a class method.

| Attribute | Value | Limit on |
|---|---|---|
| `FORMATS` | `csv`, `tsv`, `xlsx`, `ods` | Formats read. JSON and `.txt` are refused |
| `MAX_BYTES` | 20 MB | The size of a file |
| `MAX_ROWS` | 50,000 | Rows of data |
| `MAX_COLUMNS` | 1,024 | Cells kept of a row. A row is cut to it while it is read, and its empty cells at the end are dropped |
| `MAX_UNCOMPRESSED` | 200 MB | A workbook once every part is unpacked |
| `MAX_UNCOMPRESSED_ODS` | 24 MB | An OpenDocument spreadsheet once unpacked, since odfpy builds the whole document in memory |
| `MAX_REPEAT` | 1,024 | Empty cells one repeated cell of an OpenDocument row expands to |
| `ENCODINGS` | `utf-8-sig`, `cp1252`, `latin-1` | The text encodings tried in order |

### `file_format`

- **Signature**: `file_format(name)`
- **Returns**: The format of a file name by its extension in any case

### `parse`

- **Signature**: `parse(raw, fmt)`
- **Returns**: `(headings, rows, lines)`. Headings are trimmed text with empty ones at the end dropped. Each row is cut or filled with `None` to the number of headings, rows with no value are left out, and `lines` gives the file line each row came from. The first row with a value holds the headings

### `read_grid`

- **Signature**: `read_grid(raw, fmt)`
- **Returns**: Every row as a list of cells, stopping one row past `MAX_ROWS`

### `read_csv`, `read_xlsx`, `read_ods`

- **Signature**: `read_csv(raw, fmt)`, `read_xlsx(raw)`, `read_ods(raw)`
- **Returns**: The grid of one format. A comma-separated file's delimiter is sniffed between a comma and a semicolon, and a tab is never its delimiter. Excel is read read-only and OpenDocument with odfpy, and both read the first sheet only

### `ods_rows`, `ods_cells`

- **Signature**: `ods_rows(table_rows)`, `ods_cells(table_row)`
- **Returns**: An OpenDocument row or cell repeated as often as the file repeats it. A cell is text, a number, a date as text, a truth value or `None`

### `check_unpacked`

- **Signature**: `check_unpacked(raw, fmt)`
- **Returns**: Refuses an archive over its unpacked limit, from the sizes in its index

### `decode`

- **Signature**: `decode(raw)`
- **Returns**: A text file's characters, in `ENCODINGS`

### `blank`

- **Signature**: `blank(cell)`
- **Returns**: Whether a cell holds nothing

### `trimmed`

- **Signature**: `trimmed(row)`
- **Returns**: A row cut to `MAX_COLUMNS`

### `limited`

- **Signature**: `limited(rows)`
- **Returns**: The iterator that stops a read at the row limit. A file whose rows go on past twice that limit, blank rows counted, is refused as `too_many_rows`

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def reader_methods
:end-before: def matcher_methods
:caption: reference/records_import.py
```

{py:class}`~fairdm.contrib.import_export.reader.FileProblem` `(message, code)` is raised for a file that cannot be imported, and its `code` is one of these. Any error a parser raises while it reads rows is refused as `unreadable`.

| Code | The file |
|---|---|
| `format` | Is not one of `FORMATS` |
| `too_large` | Is over `MAX_BYTES` |
| `too_large_unpacked` | Is over its unpacked limit |
| `unreadable` | Cannot be read |
| `empty` | Is empty |
| `no_rows` | Has headings and no rows |
| `too_many_rows` | Has more than `MAX_ROWS` rows |

## HeadingMatcher

{py:class}`~fairdm.contrib.import_export.matching.HeadingMatcher` `(schema)` finds the column each heading of a file means, for one [table schema](table-schema.md), and changes nothing in it. It has `schema` and `keys`, the column each normalised heading means.

### `normalise`

- **Signature**: `normalise(heading)`
- **Returns**: The heading's lower-case letters and digits, so `Rock type`, `rock_type` and `ROCK-TYPE` are the same

### `match`

- **Signature**: `match(heading)`
- **Returns**: The `Column` a heading means by its name, its label, its label without a unit in brackets at the end, or an alias, or `None`. A column written on export only is never matched. Where two columns claim the same words, the first in the schema keeps them

### `match_columns`

- **Signature**: `match_columns(headings)`
- **Returns**: A dict of each heading to its column name. A second heading for a column, or a heading that means no column, maps to an empty string

### `problems`

- **Signature**: `problems(job)`
- **Returns**: What stops the check: no column matched, two headings on one column, a column a new record needs left unmatched unless the job only updates, and a job that only updates with neither the portal ID nor the Local ID matched

### `warnings`

- **Signature**: `warnings(job)`
- **Returns**: What does not stop it: a job that adds and updates with no identifier column, and a latitude matched without a longitude or the reverse

### `needs_matching`

- **Signature**: `needs_matching(job)`
- **Returns**: `True` when a heading is matched to no column or `problems` is not empty

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def matcher_methods
:end-before: def resource_methods
:caption: reference/records_import.py
```

## RecordResource

{py:class}`~fairdm.contrib.import_export.resources.RecordResource` is the django-import-export `ModelResource` that reads each cell through its column's widget. `ImportDefinition.resource(dataset, **options)` builds it with {py:func}`~fairdm.contrib.import_export.resources.build_resource` `(schema, dataset, mode="both", empty="keep", user=None, columns=None)`, which reads only the columns named in `columns` and builds new widgets on every call.

| Attribute | Holds |
|---|---|
| `schema`, `dataset`, `mode`, `empty` | What it was built from |
| `base_model` | `Sample` or `Measurement`, the model a portal ID is looked up in |
| `row_number` | The row being imported, from 1 |
| `notes` | Why each left-out row was left out |
| `changes` | The cells each updated row changes |
| `record_pks` | The key of the stored record each row matched. A row that adds a record has none |
| `on_row` | A function called with `rows_done` after each row |
| `located` | The record a portal ID named |

### `get_instance`

- **Signature**: `get_instance(instance_loader, row)`
- **What it does**: Finds the row's record. A portal ID is looked up first among all samples or all measurements whatever their type. Without one the Local ID is looked up within the dataset. A name never finds a record

### `leave_out_other_dataset`

- **Signature**: `leave_out_other_dataset()`
- **What it does**: Leaves a row out, with a note, when its portal ID names a record of another dataset. A measurement's note says it may name another dataset's sample in the sample column

### `init_instance`

- **Signature**: `init_instance(row=None)`
- **What it does**: Starts a new record in the dataset

### `import_instance`

- **Signature**: `import_instance(instance, row, **kwargs)`
- **What it does**: Settles empty cells, then reads the others. Every refused column is reported together as one `ValidationError` for the row

### `settle_empty_cells`

- **Signature**: `settle_empty_cells(instance, row)`
- **What it does**: Drops the empty cells of a new record so the model's defaults stand, keeps a stored value unless `empty` is `clear`, and returns an empty cell a new record needs, or one that would clear a column the record needs, as a problem of that column

### `skip_row`

- **Signature**: `skip_row(instance, original, row, import_validation_errors=None)`
- **What it does**: Leaves out a row the mode does not ask for, with a note, and a stored record's row that changes nothing, without one

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def resource_methods
:end-before: def run_members
:caption: reference/records_import.py
```

{py:class}`~fairdm.contrib.import_export.resources.RowProblem` `(column, message)` is what a row's lookup raises, for a portal ID that names no record or a record of another type, or a Local ID that several records hold. {py:func}`~fairdm.contrib.import_export.resources.changed_cells` `(schema, original, instance, row)` lists a dict of `column`, `label`, `old` and `new` for each cell a row changes, comparing the columns the row has as an export would write them. {py:class}`~fairdm.contrib.import_export.widgets.SampleCellWidget` keeps `found`, the sample or refusal of each cell text read so far, and `look_up(text)` fills it, so a file reads each distinct text once.

## ImportRun

{py:class}`~fairdm.contrib.import_export.runner.ImportRun` `(job)` runs the check or the import of one job.

### `run`

- **Signature**: `run(dry_run, user)`
- **What it does**: Reads the file once, keeps the columns the job's `column_map` names, runs the resource and returns the unsaved `ImportRow` of every row, with the key and stored state before the import of every row written

### `check`

- **Signature**: `check()`
- **What it does**: Runs a dry run and replaces the job's rows. Ends the job as `problems`, `checked` or `nothing`. A row whose record another row also names, by portal ID or Local ID or one of each, is a problem. A file that cannot be read ends the job as `failed` with the reason in `error` and its file is deleted

### `perform`

- **Signature**: `perform(user)`
- **What it does**: Writes the checked rows in one transaction. Locks the dataset row so one dataset imports at a time, does nothing unless the job is `importing`, and compares each row with the check's. Where any differs it writes nothing, replaces the rows and sends the job back with an `error` that says the dataset changed since the check. Otherwise it reads every written record back in chunks of `FRESH_CHUNK`, keeps its key, portal ID and digest on the row, and for an update the replaced values in `before`. The job ends as `imported` and its file is deleted

### `confirm`

- **Signature**: `confirm(rows)`
- **What it does**: Raises `DatasetChanged` when the import's rows differ from the check's. Its `rows` holds the import's own

### `progress`

- **Signature**: `progress()`
- **What it does**: The rows the running phase has finished, as of the last ten, or `None`

### `progress_key`, `write_progress`

- **Signature**: `write_progress(done)`
- **What it does**: The cache key of that count, and a write to it

### `delete_file`

- **Signature**: `delete_file()`
- **What it does**: Deletes the stored file and clears the job's `samples`

### `clear_changes`

- **Signature**: `clear_changes()`
- **What it does**: Clears the changed cells of the job's rows. Runs when the job is discarded or undone

### `fail`

- **Signature**: `fail(message)`
- **What it does**: Ends the job as `failed`

### `stop`

- **Signature**: `stop(message)`
- **What it does**: Returns an import that ran out of time to `checked`

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def run_members
:end-before: def undo_methods
:caption: reference/records_import.py
```

`CHUNK` is 1,000, `FRESH_CHUNK` 500, `PROGRESS_EVERY` 10 and `PROGRESS_SECONDS` 3,600. A changed row's values before the import include `modified`, so an undo puts the time back too. The count is written to the cache every tenth row, so a cleared cache loses the count and nothing else.

## ImportUndo

{py:class}`~fairdm.contrib.import_export.undo.ImportUndo` `(job)` undoes an imported job. `CHUNK` is 500 and `LIMIT` is 20, and `REASONS` names `deleted`, `measurements` and `changed`.

### `digest`

- **Signature**: `digest(record)`
- **What it does**: The SHA-256 of the canonical JSON of every concrete field of a record, each written with `field.value_to_string`. `modified` counts, so a save that changes nothing still changes the digest. Read the record from the database first

### `conflicts`

- **Signature**: `conflicts(limit=20, lock=True)`
- **What it does**: The records in the way of an undo: a record that no longer exists (`deleted`), one whose digest differs (`changed`), a sample the import added that now has measurements (`measurements`) and a record the import added that has rows in a related table (`changed`). Returns `entries`, up to `limit` dicts of `pk`, `label` and `reason`, and `more`, the count beyond. With `lock=True` it reads with `select_for_update(of=("self",))`, so call it in a transaction. `lock=False` is for drawing a page

### `undo`

- **Signature**: `undo(user)`
- **What it does**: What `undo_job` runs. Locks the dataset row and does nothing, returning `None`, unless the job is `undoing`. When nothing is in the way it deletes the records the import added, in chunks through the type's manager so signals and polymorphic children fire, restores each changed record's stored values, moves the job to `undone` with one conditional update, records `undone_at` and `undone_by` and deletes any file left. It returns the result of `conflicts`

### `describe`

- **Signature**: `describe(found)`
- **What it does**: The records in the way as one line each, with a last line that counts the rest

### `release`

- **Signature**: `release(message)`
- **What it does**: Returns an `undoing` job to `imported` with the text in `error`. Does nothing to any other job

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def undo_methods
:end-before: def task_functions
:caption: reference/records_import.py
```

No record is changed when anything is in the way. Undo reads no permission on the records, and whoever holds the dataset's `import_data` permission may undo.

## Tasks

The tasks in {py:mod}`fairdm.contrib.import_export.tasks` run on the portal's Celery worker.

### `check_job`

- **Signature**: `check_job(job_pk)`
- **What it does**: Runs the check of a job that is `checking`
- **On failure**: The job ends as `failed`

### `import_job`

- **Signature**: `import_job(job_pk, user_pk)`
- **What it does**: Runs the import of a checked job
- **On failure**: Nothing is written and the job returns to `checked`

### `undo_job`

- **Signature**: `undo_job(job_pk, user_pk)`
- **What it does**: Runs the undo of a job that is `undoing`
- **On failure**: Nothing is changed and the job returns to `imported` with the reason in `error`

### `discard_stale_jobs`

- **Signature**: `discard_stale_jobs()`
- **What it does**: Discards every job left for 30 days in `matching`, `checking`, `checked`, `nothing` or `problems`, and deletes its file. Its rows stay, without their changed cells

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def task_functions
:end-before: def page_addresses
:caption: reference/records_import.py
```

`CHECK_LIMITS`, `IMPORT_LIMITS` and `UNDO_LIMITS` each set `soft_time_limit` to 2,400 seconds and `time_limit` to 2,700. `STALE_DAYS` is 30 and `STALE_STATUSES` lists the five statuses. `start(task, *args)` queues a task when the current transaction commits, queues nothing when it rolls back and never runs it in place. The app creates the daily 02:30 `PeriodicTask` for `discard_stale_jobs` after `django_celery_beat` migrates, and never touches one that exists, so a portal may change its schedule or switch it off.

## The pages

`fairdm.contrib.import_export.plugins` registers these pages on `Dataset`, with `menu=False`. Every page answers a person without the dataset's `import_data` permission with 404, and reads a job only through the dataset's own `import_jobs`, so another dataset's job is 404 too. The URL names are in the `dataset` namespace.

### `ImportStart`

- **URL name**: `import`
- **Address**: `datasets/<uuid>/import/<type>/`
- **What it does**: Takes the options and the file. Reads the file with `FileReader.parse` before it saves a job, so a refused file shows its problem on the same page and leaves no job. A job whose headings all match goes to `checking` and any other to `matching`

### `ImportTemplate`

- **URL name**: `import-template`
- **Address**: `datasets/<uuid>/import/<type>/template.<fmt>/`
- **What it does**: Serves the type's template as Excel, or as CSV with only the headings

### `DatasetImports`

- **URL name**: `imports`
- **Address**: `datasets/<uuid>/imports/`
- **What it does**: Lists the dataset's jobs, newest first, with the Import dialog

### `JobColumns`

- **URL name**: `imports-columns`
- **Address**: `datasets/<uuid>/imports/<job>/columns/`
- **What it does**: Matches headings to columns by hand

### `JobDetail`

- **URL name**: `imports-job`
- **Address**: `datasets/<uuid>/imports/<job>/`
- **What it does**: Shows one job and lists its rows by outcome, 100 to a page, with `?show=` for the outcome and `?page=` for the page

### `JobStatus`

- **URL name**: `imports-status`
- **Address**: `datasets/<uuid>/imports/<job>/status/`
- **What it does**: Answers the progress component's poll, with an `HX-Refresh` header once the run is over

### `JobProblems`

- **URL name**: `imports-problems`
- **Address**: `datasets/<uuid>/imports/<job>/problems.xlsx/`
- **What it does**: Gives the file's own rows with a column of their problems, for a job that ended as `problems`. It reads the stored file again and writes every cell as text

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def page_addresses
:end-before: def page_functions
:caption: reference/records_import.py
```

`ImportPage` is the base of the pages, `JobPage` the base of those of one job and `DefinitionMixin` finds the `ImportDefinition` an address names. `JobDetail` runs the actions the status allows, `import`, `recheck`, `discard` and `undo`, each with one conditional update of the status, and queues the task only when that update changed a row, so a second post does nothing. `discard` is offered from `matching`, `checked`, `problems` and `nothing`. `undo` moves an `imported` job to `undoing`, clears its `error`, queues `undo_job` and redirects to the job. The page offers Undo for every imported job without reading a record, and when an undo was refused it shows `error` as a list of up to 20 records in the way and a count of the rest.

### `can_import`

- **Signature**: `can_import(request, dataset)`
- **Returns**: Whether the person holds `import_data` on the dataset and the dataset is not published, the check the start page and the column-matching page use. A published dataset offers no **Import** button or dialog, and a file checked or imported after publication is refused: the job ends as failed with "The dataset has been published, so no file can be imported into it.", and an undo asked for is refused with "The dataset has been published, so this import can no longer be undone."

### `can_see_imports`

- **Signature**: `can_see_imports(request, dataset)`
- **Returns**: Whether the person holds `import_data` on the dataset, the check for past imports, job pages and the template download. A published dataset keeps these readable, and the type templates and Table Schema can still be downloaded

### `records_url`

- **Signature**: `records_url(dataset, definition)`
- **Returns**: The address of the dataset's records tab for a type

### `import_chooser`

- **Signature**: `import_chooser(dataset, kind=None)`
- **Returns**: The data of the dialog that lists the types a person can import: `id`, `title` and `groups` of entries, each with the type's `name`, row `count`, `url`, whether it is `required` and its number of `columns`. `kind` limits it to samples or measurements

```{literalinclude} ../example/reference/records_import.py
:language: python
:start-at: def page_functions
:caption: reference/records_import.py
```

The dataset overview page reaches the dialog through the [`import_chooser`](template-tags.md#import-chooser-tag) tag of `import_tags`, which gives `None` to a person who may not import. `RecordsTab.import_context()` builds `import_url` and `import_chooser` for a records tab, and both are `None` on a project's or a contributor's tab and for a person who may not import. The components are in `fairdm/templates/cotton/import/`: `c-import.steps`, `c-import.progress`, `c-import.panel`, `c-import.tag`, `c-import.outcome-badge`, `c-import.job-list`, `c-import.alert`, `c-import.choice`, `c-import.downloads`, `c-import.import-menu` and `c-import.guide`. Each file lists its props and slots. `c-import.import-menu` takes a `chooser` and a `label`, and draws the Import button and a `c-modal` whose id is the chooser's `id`.
