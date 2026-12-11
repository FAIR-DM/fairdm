# File import and export

Most research data starts life in a spreadsheet, so a portal reads and writes them.

Researchers keep their data in files and move it between tools by file, so a portal that offered only forms would leave most of it outside. Export and import share one description of a type's columns, which means a file the portal writes is laid out the way the portal expects to read it.

## Export

Every table of samples or measurements that has rows has an Export menu with CSV, Excel, OpenDocument, TSV and
JSON. An Excel file explains itself: a second sheet describes every column and a third lists the
values a column allows, which the cells offer as a dropdown.

## Import

Anyone with edit rights on a dataset can import a file of samples or measurements into it. The portal
checks the whole file first and shows what each row would do before anything is saved. An import
can be undone, as long as nothing it wrote has been changed or removed since. The template to fill in
is the Excel file the export writes with no rows, or a CSV with only the column names.

## One description of the columns

The columns of a file come from the type's table schema, built from its model. The portal
publishes each schema as a [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/),
an open standard for describing tabular data, so other tools can check a file before it is sent.
Each column has a [kind](../reference/import-and-export/table-schema.md) that decides how its cells are written and read back.
