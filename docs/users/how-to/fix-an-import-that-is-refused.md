# Fix an import that is refused

An import that won't go in has written nothing yet, so you can correct the file and try again without cleaning anything up.

Every row of your file is checked before any of it is saved, and a file goes in whole or not at all. These fixes build on [importing records](../guides/importing-records.md), and on the [columns](../reference/import-file-columns.md) each type takes. Find what you see below, and the fix follows.

## There's no Import button

You hold only **Can view** on the dataset, and importing needs **Can edit** on the dataset or on its project.

Ask someone who manages the dataset to raise you to **Can edit**. Its **Contributors** tab shows who manages it.

## The file isn't accepted

Only CSV, tab-separated text, Excel and OpenDocument files can be imported, and any other kind gets a message such as **Upload a CSV, TSV, Excel or OpenDocument file.**

Save the file from your spreadsheet program as `.csv`, `.xlsx` or `.ods`, and choose it again. An older Excel file ending in `.xls` needs saving as `.xlsx` first.

## The file is too large

A file can hold up to 20 MB and 50,000 rows, and a larger one gets **The file is larger than 20 MB.** or **The file has more than 50000 rows. Split it into smaller files.**

Split the rows across several files, each with the same headings in the first row, and import them one after another.

## The file is empty

You see **The file is empty.** or **The file has headings but no rows.** because nothing was found below the first row.

Check that your records start on the second row, under the headings. In an Excel or OpenDocument file, move the records to the first sheet, because only that one is read.

## Rows need changes

At least one row has a problem, such as a required value left out, a date that isn't one, or a portal ID that names no record, and nothing can be imported until every row reads cleanly.

[Download the file with its problems marked](../guides/importing-records.md#fix-a-refused-file), correct each row beside its problem, and upload the corrected file.

## A column is left out

A heading wasn't recognised, so the column-matching page marks it **Left out** and its values won't be imported.

[Match it to the field it holds](../guides/importing-records.md#match-the-columns), or leave it out on purpose. Change the heading in your file to the column's name on the import page, and the next import matches it without asking.

## Every row added again

You're importing a file you imported before, and its rows have neither a **Portal ID** nor a **Local ID**, so nothing tells them apart from new rows.

Select **Don't import**. Then export the dataset's records from the import page's **Start from** panel, which carries each portal ID, edit that file and import it. For files you import repeatedly, give every row a **Local ID**.

## Rows are left out

The check marks rows **Left out** when **What the file may do** rules them out, or when their portal ID names a record in another dataset.

To add new rows and update existing ones in one go, upload the file again and choose **Add new records and update existing ones**. An import changes only the dataset you started it from, so import rows for another dataset's records from that dataset's page.

## The dataset has been published

A file checked or imported after its dataset was published is refused, and the import ends as failed with **The dataset has been published, so no file can be imported into it.** A published dataset can't take new records, because other people may cite it. A mistake in its records is recorded in the dataset's [withdrawal date](../guides/editing-and-deleting.md#record-key-dates) instead.

## The undo is refused

An undo on a published dataset's import is refused with **The dataset has been published, so this import can no longer be undone.** For any other dataset:


You see **This import can no longer be undone:** with up to twenty records in the way. Someone edited, deleted or added measurements to a record after the import, and undoing would throw that work away.

Correct the records by hand, or import a corrected file that updates them. Undo works only until someone touches a record the import added or changed, so look the records over straight after each import.
