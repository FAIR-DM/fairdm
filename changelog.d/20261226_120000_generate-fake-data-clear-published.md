### Fixed

- `generate_fake_data --clear` works in a database that holds a published dataset. It unpublishes every dataset in the same transaction before deleting, where it used to fail with `PublishedDatasetProtect` and roll back the whole clear.
