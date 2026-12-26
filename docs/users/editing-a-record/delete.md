# Delete

The Delete screen shows what a deletion would take with it and asks you to type the record's name before it removes anything.

Projects, datasets, samples and measurements all have it. The screen is the same on all four, and what it lists and what stops a deletion differ.

## Where to find it

Open the record's page and choose **Delete this** followed by the record's kind, the last line of the **Details** panel, drawn in red. The address is the record's own address followed by `delete/`, such as `/datasets/<portal ID>/delete/`. The same pattern holds for `/projects/`, `/samples/` and `/measurements/`.

The line appears when you may delete the record, which needs the **Can manage** level. Someone who can only edit the record sees the other **Edit** controls and no **Delete** line.

## The warning

The screen opens with "You are about to permanently delete this record. This action cannot be undone."

## What goes with the record

A list headed "The following related records will also be permanently deleted:" says what is deleted along with the record. It is left out when nothing goes with it.

- A project or a dataset lists counts under the headings **Datasets**, **Samples** and **Measurements**, each line giving a type's plural name and its count in brackets.
- A sample or a measurement lists the rows themselves: its descriptions, dates and identifiers and, for a sample, its links to other samples.

Rows you may not see are counted in a line reading "One more row you do not have access to also goes with this record."

## Confirming

"To confirm, type" followed by the name and "below:" sits above a field headed "Type the name to confirm". A measurement with no name is confirmed by its portal ID, which the screen shows. The **Delete** button stays off until what you type matches exactly. **Back** abandons the deletion and returns you to the record's page.

## When it is refused

The screen shows "This record cannot be deleted." with a list of what stands in the way. It has no field and no **Delete** button, only **Back**.

| Record | The screen says |
|---|---|
| Project with public datasets | "It holds the following public datasets, which must be removed or made private first:" |
| Project with published datasets | "It holds the following published datasets, which cannot be deleted:" |
| Project with measurements elsewhere on its samples | "It is referenced by the following measurements, which must be removed or updated first:" |
| Published dataset | "A published dataset cannot be deleted, because other people may cite it and reuse its data." |
| Dataset with samples that measurements elsewhere sit on | "It is referenced by the following measurements, which must be removed or updated first:" |
| Sample with measurements | "It is referenced by the following measurements, which must be removed or updated first:" |

Ones you may not see are counted, as in "One more measurement you do not have access to also stops this deletion." or "One more published dataset you do not have access to also stops this deletion, and cannot be deleted."

## After deletion

A message reads "Deleted" followed by the record's name, or its portal ID for a measurement with no name. A project leads to the projects list and a dataset to the datasets list. A sample or measurement leads to its dataset's page, or to the datasets list if you may not open it.

## What you can do here

- [Delete the record](editing-a-record.md#deleting-a-record).
- Go back to the record without deleting it, with **Back**.
