# Data import and export

How data gets into a portal and back out, for people working in spreadsheets and for software.

## Importing a spreadsheet

- A dataset's team imports a file of one sample or measurement type.
- A template workbook to start from, with the allowed values for each column.
- Warnings about columns before anything is stored, and the option to undo an import.

## Exporting a table

- Any sample or measurement table exports as CSV, Excel, OpenDocument, TSV or JSON.
- The file holds what the person exporting may see, and nothing else.

## One description of the columns

- The same column description drives the import, the export and the template, so a file
  exported from a portal imports back into it.

## The REST API

- Every core record and every registered type is reachable through the API, under the same
  access rules as the pages.
- Interactive documentation for every portal.
- Tokens for scripts.

## Metadata exports

- A dataset as DataCite XML, and projects as DataCite JSON.
- What these exports cover today and what they don't. See [Publication](publication.md).

## Available now and planned

- A short summary of the above.
