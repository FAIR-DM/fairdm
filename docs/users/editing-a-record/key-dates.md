# Key dates

The Key dates screen records the dates that matter in a record's life, such as when a project started or when a sample was collected.

Projects, datasets, samples and measurements all have it. The screen is the same on all four, and only the date types differ.

## Where to find it

Open the record's page and choose **Edit** on the panel that shows its key dates: the timeline row of a project's **Details** panel, or the timeline panel of a dataset, sample or measurement. The address is the record's own address followed by `key-dates/`, such as `/datasets/<portal ID>/key-dates/`. The same pattern holds for `/projects/`, `/samples/` and `/measurements/`.

The control appears when you may change the record.

## The table of dates

The screen is a table with one row for each date the record carries. Each row pairs a **Type** with a **Date**.

- The **Type** menu offers the date types of the record's kind.
- The **Date** takes a year (`2024`), a year and month (`2024-06`) or a full date (`2024-06-01`). The record shows it as precisely as you enter it.
- Each row has a **Remove** control, which marks the row for deletion.

A record can carry each type once, so the table never has more rows than the kind has types. **Add row** adds an empty row, and it is switched off once every type has one.

| Record | Date types, in the order the menu shows them |
|---|---|
| Project | Start Date, End Date |
| Dataset | Date Available, Collection Start Date, Collection End Date, Submission Date, Publication Date, Withdrawal Date |
| Sample | Creation date, Destruction date, Collection date, Return date, Preparation date, Storage date, Restoration date |
| Measurement | Setup date, Tear down date |

### When there are no dates

The table has no rows and shows only **Add row**.

## What the screen refuses

A project and a dataset refuse an end that falls before the start, and nothing is saved.

- On a project the message reads "The project's end date" followed by the end date, "cannot be before its start date" and the start date.
- On a dataset the message reads the same way, with "collection" before each date.

A sample and a measurement have no such pair, so any dates are accepted.

## Where the dates appear

On a sample's page the dates are the steps of **History**. On a measurement's page, **Setup date** and **Tear down date** are the dates of the steps in **How it was measured**. A project's and a dataset's dates appear on their own pages.

## The buttons

The screen ends with **Save & continue** and **Save & continue editing**. Both save and open the record's page, which shows "Saved" followed by the record's name.

## What you can do here

- [Add a date](editing-a-record.md#key-dates), change a date or its type, or remove a date.
- Leave without saving by going back to the record's page.
- Change the record's other details, starting from [Editing a record](editing-a-record.md).
