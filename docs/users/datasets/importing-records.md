# Importing records

You add samples and measurements to a dataset by importing a file, and the portal shows you what each row would do before it writes anything.

A field campaign or a lab run produces many records at once, and typing them one by one invites mistakes. The portal has no form that adds a single sample or measurement, so a spreadsheet is the way in. An import is one file of one sample or measurement type, uploaded into one dataset. It goes through four steps, shown as a bar at the top of each page: **Choose a file**, **Match columns**, **Check** and **Import**. Nothing is written until the last one, and a finished import can be undone for as long as nobody has touched its records.

## Who may import

You need the [**Can edit** level](access.md#access-levels) on the dataset, or on the project above it. Someone with only **Can view** doesn't see the **Import** button, and the import pages answer them as if they did not exist. Anyone who may import into a dataset may also open its past imports and undo an import.

## Start an import

1. Open the dataset and choose its **Samples** or **Measurements** tab.
2. Select **Import**. When the dataset holds no records of that kind yet, the button reads **Import samples** or **Import measurements**. On the page of a dataset that holds nothing at all, it reads **Import data**.
3. In the window that opens, choose the type your file holds. Each type lists how many columns it has, which columns a new record needs, and how many records of it the dataset already holds. On a tab that shows one type, **Import** goes straight to that type's page.
4. Under **Your file**, select **Choose a file** and pick it, or drop it on the box. Leave **What the file may do** and **An empty cell** as they are unless you need to change them, as the sections below describe.
5. Select **Upload and check**.

If every heading in your file is recognised, the portal goes straight to the check. Otherwise it first shows the column matching page.

## What a file looks like

A file is a CSV, TSV, Excel or OpenDocument spreadsheet of up to 20 MB and 50,000 rows. Put the headings in the first row and one record on each row after it. Columns may come in any order, and you may leave out any column that a new record doesn't need. Two columns can't share a heading. For an Excel or OpenDocument file the portal reads the first sheet.

Each type has its own columns, and the page for a type lists them in the **The columns of a … file** panel, with what each holds, how to write it and an example. The **Start from** panel offers an **Excel template, with the column guide** and a **CSV template** to fill in. Where the dataset already holds records of the type, it also offers them as an Excel or CSV file to edit and import back. A software tool can read **the columns as a Table Schema**.

Every sample and measurement type starts with the same columns:

- **Portal ID** is the identifier the portal gave the record. Leave it empty for a new record.
- **Local ID** is your own identifier within the dataset, such as a field number.
- **Name** is the record's name.

A measurement also has a **Sample** column, which is required. It names the sample the measurement was made on, by the sample's portal ID or by its Local ID in this dataset. A **Sample name** column is written when you export and ignored when you import. After these come the fields of the type itself, then the location columns **Latitude**, **Longitude**, **Elevation** and **Location uncertainty**. A location needs both latitude and longitude, in decimal degrees.

A column marked **Required for new records** must have a value on every row that adds a record. A heading matches a column when the words agree, whatever the case, spaces or underscores. "Rock type", "rock_type" and "ROCK-TYPE" are the same heading. Dates are written as `2024-06-30`, and a date that is only as precise as you know takes `2024`, `2024-06` or `2024-06-30`. Yes or no columns take yes, no, true, false, 1 or 0.

## How rows find their record

Each row either adds a record or changes one that exists. The portal decides in this order:

1. A row with a **Portal ID** changes the record it names. That record must be in this dataset and of this type.
2. A row with no portal ID but a **Local ID** changes the record in this dataset with that Local ID.
3. A row with neither adds a new record.

A name never finds a record, because two records may share one. If you plan to import the same file twice, keep the portal ID or give every row a Local ID. Otherwise the second import adds every row again, and the matching page warns you of that. A Local ID held by several records finds none of them, and the row becomes a problem that asks for the portal ID.

Two options on the first page narrow what a file may do. **What the file may do** has three choices: add new records and update existing ones, only add new records, or only update existing ones. A row the choice rules out is left out, not treated as a problem. **An empty cell** says what a blank cell means: it keeps the stored value, which suits a file that leaves things out, or it clears the stored value, which suits an export you edited where an emptied cell means remove it. A cell that a record can't do without is never cleared and is reported instead.

Only records of this dataset are added or changed. A row whose portal ID names a record in another dataset is left out. A measurement is the exception in one respect: it may name a sample from another dataset in its sample column.

## Match the columns

When a heading matches no column, or something stops the check, the **Match the columns of …** page opens. Its table lists **Your column**, **First values** and **Fills**. A recognised heading is tagged **Recognised**, one you changed **Your choice** and one with no match **Left out**. Pick another field from the list, or **Leave this column out**. Below it, **Fields no column fills** shows what stays as it is and which fields a new record still needs. Two columns can't fill the same field, an update needs a portal ID or Local ID column, and a file that adds records needs a column for each required field.

Select **Check the file** to go on. You can return here from the check with **Change column matches**.

## Read the check

The portal reads every row and shows the result under **Row by row**, with a tile for each outcome and a count. Select a tile to show only those rows, a hundred at a time. Each row names its line in your file and its outcome:

- **New** is a row that adds a record. It reads **Added** once the import has run.
- **Updated** is a row that changes a record. It lists each changed value, old beside new.
- **Unchanged** is a row whose record already holds these values.
- **Left out** is a row your options exclude, or whose record belongs to another dataset, with a line saying which.
- **Need changes** is a row with something unreadable, such as a missing required value, a date that isn't one, a portal ID that names no record, or a row that is about the same record as another row. Each problem names its column.

A panel at the top says where the file stands. **Ready to import** shows what the import adds and changes, and a button such as **Import 4 rows**. **Don't import** sets the file aside and writes nothing. **Check again** reads the file again.

A file goes in whole or not at all. If any row needs changes, the panel says how many rows need changes and nothing can be imported. Select **Download the file with its problems marked** to get your spreadsheet with each problem written beside its row, correct it, and select **Upload a corrected file**. A file whose records already match is headed "matches what is stored".

The portal also stops a file it can't read, with the reason: a format it doesn't read, a file over 20 MB or 50,000 rows, an empty file, or one with headings and no rows. Choose another file to start again. If someone changes the dataset between your check and your import, nothing is imported and the portal checks the file again so you can review it.

## Import and undo

Select the button on a ready file, such as **Import 4 rows**. The import runs in the background. You can leave the page, and the import is listed under **Past imports**. When it is done the heading reads "was imported" with a line such as **Added 4 sediment samples**, who imported it and when, and a button to open the records.

The row list stays, now with **Added** and **Updated** rows. Your uploaded file isn't kept once the import has run, and no cell of it is stored. What the portal keeps is each row's outcome and its changed values.

To take an import back, select **Undo this import**. The window says what will happen. The records it added are deleted, and the records it changed get back the values they had. Select **Undo the import** to confirm. The import stays in the list, marked as undone.

An undo is refused, and changes nothing, when any record the import touched no longer matches what the import left. That means a record was edited, even saved with no change, or was deleted, or a sample the import added now has measurements. The page then says **This import can no longer be undone** and names up to twenty records in the way, each with its reason. The check works from a stored fingerprint of each record's values, in [ADR 0047](../../adr/0047-undo-compares-a-digest-of-each-touched-record.md), so a refusal never costs you work done after the import.

```{admonition} Undo early
:class: warning

Undo works only until someone touches a record the import added or changed. Open the records and look over them straight after an import, and undo then if something is wrong.
```

## Past imports

**Past imports** lists every file imported into the dataset, with its status, and links to each one's page. Reach it with **See all** under **Recent imports** on an import page, or **Past imports** on an import's own page. Each import keeps its row list as described in [ADR 0046](../../adr/0046-an-import-keeps-one-row-per-file-row-with-its-outcome.md). Until the dataset has an import, it says "Nothing has been imported into this dataset yet."

Programs can change records without a file, through [the API](../api/changing-records.md).
