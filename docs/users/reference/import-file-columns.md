---
myst:
  html_meta:
    "description lang=en": "The file formats, size limits and columns a FairDM import file takes for samples and measurements, with an example row"
    "keywords": "FairDM, import, CSV, Excel, columns, samples, measurements"
---

# Import file columns

Get your spreadsheet's headings right before you upload, and you won't have to match a single column.

An import file holds the samples or measurements of one type, one record to a row. Every type shares the columns on this page, and each type adds its own fields between them. You'll find the full list for a type in the **The columns of a … file** panel on its [import page](../guides/importing-records.md#start-an-import), with a template to start from.

## The file

- **Formats**: CSV (`.csv`), tab-separated text (`.tsv`), Excel (`.xlsx`) and OpenDocument (`.ods`). The file's extension decides how it's read.
- **Size**: Up to 20 MB and 50,000 rows. Split a larger file into several.
- **Layout**: Headings in the first row, then one record on each row. An Excel or OpenDocument file is read from its first sheet only.
- **Text**: A CSV or TSV file is read as UTF-8, with or without a byte order mark, then as Windows-1252.
- **Headings**: Columns may come in any order, and you may leave out any column a new record doesn't need. Two columns can't share a heading. A heading matches a column whatever its case, spaces, hyphens or underscores, so "Local ID", "local_id" and "LOCAL-ID" are the same.

For example, `lake-aurelia-cores.csv` saved from a spreadsheet, with five headings and four rows, is well within the limits.

## How cells are written

Each column's kind decides how you write its cells. The panel on the import page gives each column's kind in these words.

| Kind | Write it as | Example |
|---|---|---|
| Text | Any text, up to the length the panel gives | `C-14` |
| Whole number | A number without decimals | `12` |
| Number | A number, with a full stop for decimals | `0.35` |
| Number with a unit | A number in the unit the panel names | `0.35` for 0.35 m |
| Yes or no | yes, no, true, false, 1 or 0 | `yes` |
| Date | Year, month and day | `2024-06-14` |
| Date, as precise as known | A year, a year and month, or a full date | `2024-06` |
| One of a list | One of the values the panel lists | `Silt` |
| Decimal degrees | A number in degrees, south and west negative | `48.9165` |

## Shared columns

Every sample type and every measurement type has these columns, in this order.

### Portal ID

- **Kind**: The identifier the portal gave a record.
- **Required**: No. Leave it empty for a new record.
- **What it does**: A row with a portal ID updates the record it names, which must be in this dataset and of this type. Keep the column when you edit a file you exported.
- **Also recognised as**: "uuid", "id", "record id".

Example: `s8T2as4Lg6UQKuW25tbFmfE`

### Local ID

- **Kind**: Text, up to 255 characters.
- **Required**: No.
- **What it does**: Your own identifier for the record within the dataset, such as a field number. A row with no portal ID updates the record in this dataset that has this Local ID. Give every row one if you'll import the same file more than once, or the second import adds every row again.
- **Also recognised as**: "field id", "lab id".

Example: `C-14-30`

### Name

- **Kind**: Text, up to 300 characters.
- **Required**: Yes, for a new record.
- **What it does**: The name the record is listed and linked under. A name never finds an existing record, because two records may share one.

Example: `Core 14 at 30 cm`

## Measurement columns

A measurement type has two more columns after **Name**.

### Sample

- **Kind**: A sample.
- **Required**: Yes, for a new record.
- **What it does**: Names the sample the measurement was made on, by its portal ID, or by its Local ID when the sample is in this dataset. A sample in another dataset is named by its portal ID.
- **Also recognised as**: "sample id", "sample portal id".

Example: `C-14-30`

### Sample name

- **Kind**: Text.
- **Required**: No.
- **What it does**: Nothing on import. An export writes the sample's name here to help you read the file, and an import ignores it.

Example: `Core 14 at 30 cm`

## The type's own columns

After the columns above come the fields of the type itself, in the order your portal defines them. They differ from portal to portal, so the import page's panel is the place to read them, with what each holds, whether a new record needs it and an example. For the sediment sample type in these examples, they're **Core number** (required), **Depth** in metres, **Collected on** and **Texture**.

## Sample status

A sample type then has a **Status** column, of the kind One of a list, for the custody status of the physical specimen. It isn't required. A new sample without one gets an unknown status. Measurements have no status.

Example: `Stored`. The usual values are Available, In Use, Stored, Destroyed and Unknown, and your portal's import page lists the ones it takes.

## Location columns

Last come four location columns, for where a sample was taken or a measurement made. Some types offer fewer, and the panel says which.

| Column | Kind | What it holds | Example |
|---|---|---|---|
| Latitude | Decimal degrees | North of the equator, from -90 to 90 | `48.9165` |
| Longitude | Decimal degrees | East of Greenwich, from -180 to 180 | `7.8436` |
| Elevation | Number, in metres | Above mean sea level, negative below it | `112.5` |
| Location uncertainty | Number, in metres | The distance within which the true place lies, 0 or more | `25` |

A location needs both **Latitude** and **Longitude**. **Elevation** and **Location uncertainty** need them too. The columns are also recognised as "lat", "lon", "lng", "altitude" and "accuracy".

## Example rows

Four new sediment samples, cut from one Lake Aurelia core:

```text
Name,Local ID,Core number,Depth,Collected on,Latitude,Longitude
Core 14 at 30 cm,C-14-30,C-14,0.30,2024-06-14,48.9165,7.8436
Core 14 at 60 cm,C-14-60,C-14,0.60,2024-06-14,48.9165,7.8436
Core 14 at 90 cm,C-14-90,C-14,0.90,2024-06-14,48.9165,7.8436
Core 14 at 120 cm,C-14-120,C-14,1.20,2024-06,48.9165,7.8436
```

Two grain size measurements on those samples, naming each sample by its Local ID:

```text
Name,Sample,Method,Value
Grain size C-14-30,C-14-30,Laser diffraction,42.50
Grain size C-14-60,C-14-60,Laser diffraction,38.10
```
