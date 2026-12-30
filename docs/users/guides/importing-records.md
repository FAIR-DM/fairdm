---
myst:
  html_meta:
    "description lang=en": "Bring a spreadsheet of samples or measurements into a FairDM dataset, check every row before it's saved, correct a file the portal refuses, and undo an import"
    "keywords": "FairDM, import, spreadsheet, CSV, Excel, samples, measurements, undo, portal user"
---

# Importing records

Bring your samples and measurements in from a spreadsheet, and see what every row would do before anything is saved.

A field campaign or a lab run produces dozens or hundreds of records at once, and typing them in one at a time invites mistakes. You don't add a single sample or measurement through a form. You import a file instead, with one type of sample or measurement in it, into one dataset. You see what every row would add and change, and nothing is written until you say so. If something turns out wrong afterwards, you can undo the whole import, as long as nobody has touched its records since.

## Before you start

You need the **Can edit** level on the dataset, or on its project. With **Can view** you won't see the **Import** button, so ask a manager of the dataset to [give you **Can edit**](access.md#let-a-colleague-in). A [published](publication.md#once-its-published) dataset has no **Import** button for anyone.

Put your records in a CSV, tab-separated, Excel or OpenDocument file of up to 20 MB and 50,000 rows. The headings go in the first row and each row after it is one record. Each type takes its own [columns](../reference/import-file-columns.md), with rules for writing dates, numbers and locations, and the import page lists them for the type you choose, with an example of each.

The quickest way to get the headings right is to start from a template. Download the **Excel template, with the column guide** or the **CSV template** from the **Start from** panel on the import page. When your dataset already holds records of that type, you can download them as a file there too. Correct it and import it back to change many records at once.

When you import measurements, each row has to name the sample it was made on, in the **Sample** column. Import the samples first, so that their Local IDs are there to name.

## Start an import

1. Open your dataset and select its **Samples** or **Measurements** tab.
2. Select **Import**. When your dataset holds no records of that kind yet, the button reads **Import samples** or **Import measurements**. On the page of a dataset that holds nothing at all, select **Import data**.
3. In the window that opens, choose the type your file holds. Each type says which columns a new record needs and how many records of it your dataset already holds.
4. Under **Your file**, select **Choose a file** and pick your file, or drop it on the box.
5. Leave **What the file may do** and **An empty cell** as they are, unless you're updating records you already have.
6. Select **Upload and check**.

If every heading in your file is recognised, you go straight to the check. Otherwise you [match the columns](#match-the-columns) first.

## Update records you have

Every row either adds a new record or changes one your dataset already holds. Each row is matched like this, in order:

1. A row with a **Portal ID** changes the record it names. That record has to be in this dataset and of this type.
2. A row without a portal ID but with a **Local ID** changes the record in this dataset that has that Local ID.
3. A row with neither adds a new record.

A name never finds a record, because two records can share a name. So if you'll import the same file more than once, give every row a Local ID, or keep the **Portal ID** column of a file you exported. Otherwise the second import adds every row again. Rows are only ever added to, or change records in, the dataset you're importing into.

Two choices on the first page let you narrow what a file may do:

- **What the file may do** offers "Add new records and update existing ones", "Only add new records" and "Only update existing records". Choose one of the narrower two when you want to be sure an import can't change what's stored, or can't add anything. A row the choice rules out is left out quietly.
- **An empty cell** says what a blank cell means. "Keeps the stored value" suits a file that leaves things out. "Clears the stored value" suits an export you've edited, where emptying a cell means you want the value gone. A value a record can't do without is never cleared, and the row is flagged instead.

## Match the columns

When a heading matches none of the type's columns, you match it yourself in a table of **Your column**, **First values** and **Fills**. Each heading is tagged **Recognised**, **Your choice** once you've changed it, or **Left out** when it couldn't be placed.

1. For each column marked **Left out**, choose the field it should fill, or **Leave this column out** if you don't need it.
2. Check **Fields no column fills**, below the table, for the fields that stay as they are and the ones a new record still needs.
3. Select **Check the file**.

Headings match whatever their case, spaces, hyphens or underscores, so renaming a heading in your spreadsheet saves you matching it next time. Two columns can't fill the same field. A file that adds records needs a column for each field a new record requires, and a file that updates records needs a **Portal ID** or **Local ID** column.

## Read the check

Under **Row by row**, you see what would happen to every row, with a tile and a count for each outcome. Select a tile to show only those rows. Each row gives its line number in your file:

- **New** rows add a record.
- **Updated** rows change a record, and list each value that would change, old beside new.
- **Unchanged** rows match their record already.
- **Left out** rows are skipped, because your choices exclude them or the record they name belongs to another dataset.
- **Needs changes** rows have a problem, such as a missing required value, a date that isn't a date, a portal ID that names no record, or two rows about the same record. Each problem names its column.

Read the **Updated** rows with care. They're the ones that change records you, or a colleague, already have.

## Fix a refused file

A file goes in whole or not at all, so one bad row stops the import. A half-imported file would leave you hunting for which rows made it in. When any row needs changes, you're told how many, and you can't import until they're fixed.

1. Select **Download the file with its problems marked**. You get your own spreadsheet back with each problem written beside its row.
2. Correct the rows in your spreadsheet program.
3. Select **Upload a corrected file** and pick the corrected file.

If a match was wrong, select **Change column matches** to go back. If your file can't be read at all, you're told why: a format it doesn't read, a file over 20 MB or 50,000 rows, an empty file, or headings with no rows under them. Save the file in another format, or split it, and start again.

## Run the import

When every row is fine, you see **Ready to import** and a button that says how many rows it will write, such as **Import 4 rows**.

1. Select the import button.
2. Wait for the page to say the file was imported, or leave it and come back later. The import carries on without you.

You then see a line such as **Added 4 sediment samples**, who imported the file and when, and a button that opens the new records. Select **Don't import** instead if you change your mind, and nothing is written. If someone changes your dataset between your check and your import, nothing is imported and your file is checked again, so you can see what's different.

Your file itself isn't kept once the import has run, but each row's outcome and the values it changed are, so you can always see what an import did.

## Undo an import

Undo takes an import back as a whole. The records it added are deleted, and the records it changed get their old values back.

1. Open the import, from **Past imports** or straight after it runs.
2. Select **Undo this import**.
3. Read what will happen, and select **Undo the import**.

The import stays in the list, marked as undone.

```{admonition} Undo only works until someone touches the records
:class: warning

You can't undo an import once any of its records has changed since. That includes a record edited, even saved without a change, a record deleted, or a sample the import added that now has measurements on it. Undoing then would throw away someone's later work. You'll see **This import can no longer be undone**, with the records in the way. Look over your records straight after an import, and undo then if something is wrong.

A dataset that has been published can't take back an import either. **Undo this import** isn't offered, and an undo asked for is refused with **The dataset has been published, so this import can no longer be undone.**
```

## Past imports

Open **Past imports** to see every file imported into your dataset and what became of it, so you can tell later who brought in which records and when. Reach it with **See all** under **Recent imports** on an import page, or with **Past imports** on an import's own page. Anyone who can import into the dataset can open its past imports and undo one.

A script can change records without a file, through the portal's [API](using-the-api.md).
