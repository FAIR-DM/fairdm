# Add a transform for another format

A transform converts a contributor to and from an external format, and FairDM ships transforms for DataCite, Schema.org, CSL-JSON, ORCID and ROR. A portal that exchanges people and organizations with a system that uses another format adds a transform of its own.

You write one here, import a person with it and test the round trip. It builds on [Import and export](../guides/import-and-export.md#formats-for-a-record), which covers how a record is written for programs, and on [Contributors and credit](../guides/contributors-and-credit.md), which explains the people and organizations a transform converts. The example is the staff directory of the institute that runs the sediment cores portal, which lists a title and a list of websites for each entry, and an ORCID iD for the people who have one.

## Write the transform

1. Subclass `BaseTransform` and write `export`. It takes a contributor and returns a `dict` in your format:

   ```{literalinclude} ../example/cores/transforms.py
   :language: python
   :caption: cores/transforms.py
   ```

2. Write `import_data` in the same class. It takes the external data, an optional `instance` to update and a `save` flag, and returns the contributor, saved only when `save` is true. A person made here gets an unusable password, because the import gives them no account. `self.dictget(data, path, default)` reads a nested value by a list of keys and indexes, and gives `default` when the path doesn't exist.

3. Override `validate` to check data before you import it. The base method only checks that the data is a `dict`, and the one above also asks for a title.

4. Record the identifiers the format carries after the contributor is saved, as the end of `import_data` does for the ORCID iD. A value is unique across every identifier in the portal, and a contributor holds one identifier of each type.

5. When the data is a record fetched from a registry that you keep, call `instance.record_fetch(data)` before you save. It stores the record in `synced_data`, dates `last_synced` today and marks the fetch as succeeded.

## Use it

1. Call the transform from your own code. FairDM wires a transform into no page or command:

   ```pycon
   >>> from cores.transforms import DirectoryTransform
   >>> transform = DirectoryTransform()
   >>> person = transform.import_data(
   ...     {"kind": "person", "title": "Ada Lovelace", "websites": ["https://example.org"]}
   ... )
   >>> transform.export(person)
   {'kind': 'person', 'title': 'Ada Lovelace', 'websites': ['https://example.org']}
   ```

2. Test the round trip:

   ```{literalinclude} ../example/tests/test_directory_transform.py
   :language: python
   :caption: tests/test_directory_transform.py
   ```

3. Run it:

   ```bash
   docker compose exec django pytest tests/test_directory_transform.py
   ```

## The result

`DirectoryTransform().export(contributor)` returns your format for a person or an organization, and `import_data` makes or updates a contributor from it. The shipped transforms and their helper functions are in the [transforms reference](../reference/transforms.md).
