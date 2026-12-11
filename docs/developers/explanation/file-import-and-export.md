# File import and export

Most research data starts life in a spreadsheet, so a portal reads and writes them.

## Export

Every table of samples or measurements has an Export menu with CSV, Excel, OpenDocument, TSV and
JSON. An Excel file explains itself: a second sheet describes every column and a third lists the
values a column allows, which the cells offer as a dropdown.

## Import

Anyone who may edit a dataset can import a file of samples or measurements into it. The portal
checks the whole file first and shows what each row would do before anything is saved. An import
can be undone. The template to fill in is the same Excel file the export writes, with no rows.

## One description of the columns

The columns of a file come from the type's table schema, built from its model. The portal
publishes each schema as a [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/),
an open standard for describing tabular data, so other tools can check a file before it is sent.
The [table schema reference](../reference/import-and-export/table-schema.md) lists every column kind.
