# Add a metadata format

A metadata format is one way to write a record for a reader or a program, such as JSON, DataCite XML or BibTeX. The portal keeps one list of them in `fairdm.contrib.formats`. You add a format to that list when your community uses a standard the shipped formats do not cover.

## Before you start

- Know the kinds of record the format is for. The kinds are `project`, `dataset`, `sample`, `measurement`, `person` and `organization`.
- Know the family the format belongs in: `json`, `xml` or `citation`. A format sits among the formats of its family, in the order the formats were registered.
- Have an app of your portal to register it from. The examples use `myportal`.

## Steps

The example below is a whole `apps.py`. A `MetadataFormat` describes the format, and `formats.register` adds it to the portal's list. It adds a format that gives a dataset as a short JSON summary.

1. Write the writer. It takes the record and the request and returns the text of the format.
2. Register the format in the app's `ready()`, with the writer and the kinds the format is for.

```{literalinclude} examples/dataset_summary_format.py
:language: python
```

3. Start the portal. A key or media type that another format already has stops the portal at start-up with a message that names both formats.

## The result

`formats.get("dataset-summary")` and `formats.by_media_type("application/x-dataset-summary+json")` find the format, and `formats.for_record(dataset)` lists it among the formats of a dataset. A project, a sample and every other kind of record do not list it.

A dataset's API address gives the format when asked for it by key, as `?format=dataset-summary`, or by media type, in an `Accept` header. A project's API address answers 406. A dataset's page sends a program that asks for the format to its address, and lists the format in its `Link` header and in the `<link>` elements of its head.

## The format list

`formats` is the portal's one `FormatList`. It has these methods:

| Method | What it gives |
|---|---|
| `register(format)` | Adds a format, or stops the portal when its key or media type is taken. |
| `get(key)` | The format with the key, or `None`. |
| `by_media_type(media_type)` | The format with the media type, or `None`. |
| `for_kind(kind)` | The formats of a kind of record, in family order. |
| `for_record(record)` | The formats of a record, in family order. |

## The fields of a format

| Field | What it is |
|---|---|
| `key` | The short name used in addresses. No other format has it. |
| `name` | The name shown to readers. |
| `media_type` | The media type the format is served as, without a profile. No other format has it. |
| `extension` | The file extension of a downloaded file, without the dot. |
| `summary` | What the format is for. |
| `family` | `json`, `xml` or `citation`. |
| `kinds` | The kinds of record that have the format. |
| `profile` | The profile the media type needs to be unambiguous. Empty by default. |
| `writer` | Writes a record in the format, as `writer(record, request)`. Empty by default. |
| `spec_url` | Where the format is published. The viewer offers it as an **About the format** link, and hides the link when it is empty. Empty by default. |
