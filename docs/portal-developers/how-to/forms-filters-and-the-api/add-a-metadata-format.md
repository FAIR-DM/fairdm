# Add a metadata format

A metadata format is one way to write a record for a reader or a program, such as JSON, DataCite XML or BibTeX. The portal keeps one list of them in `fairdm.contrib.formats`. You add a format to that list when your community uses a standard the shipped formats do not cover.

## Before you start

- Know the kinds of record the format is for. The kinds are `project`, `dataset`, `sample`, `measurement`, `person` and `organization`.
- Know the family the format belongs in: `json`, `xml` or `citation`. A format sits among the formats of its family, in the order the formats were registered.
- Have an app of your portal to register it from. The examples use `myportal`.

## Steps

1. Open the app's `apps.py` and import the list and the class that describes a format.

   ```python
   from django.apps import AppConfig

   from fairdm.contrib.formats.registry import MetadataFormat, formats
   ```

2. Register the format in the app's `ready()`.

   ```python
   class MyPortalConfig(AppConfig):
       name = "myportal"

       def ready(self):
           formats.register(
               MetadataFormat(
                   key="darwin-core",
                   name="Darwin Core",
                   media_type="application/x-darwin-core+json",
                   extension="json",
                   summary="The record as Darwin Core terms, for biodiversity portals.",
                   family="json",
                   kinds=("sample",),
               )
           )
   ```

3. Start the portal. A key or media type that another format already has stops the portal at start-up with a message that names both formats.

## The result

`formats.get("darwin-core")` and `formats.by_media_type("application/x-darwin-core+json")` find the format, and `formats.for_record(sample)` lists it among the formats of a sample, after the formats of the families before it. A project, a dataset and every other kind of record do not list it.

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
