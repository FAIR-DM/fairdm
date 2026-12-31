### Changed

- Projects, datasets, samples and measurements build their querysets on one base, and samples and measurements share their manager base, so every kind loads its descriptions, dates and identifiers through the same `with_metadata()`. Samples and measurements, and the registered types built on them, count records by type with `get_type_counts()`, which maps each model class to its count as before, and `get_content_type_counts()`, which maps each type's content type to its count, most numerous first, in one query. The home page, the overview pages and the dataset page read their type figures from it.
- `bulk_create()` on a sample or measurement queryset refuses a bare base record, as saving one does, so no row reaches the database without a registered type.
- `get_ancestors()` and `get_descendants()` on the sample queryset share one traversal and return what they returned before.

### Removed

- **Breaking for portal code: `fairdm.core.managers.PolymorphicManager` is removed.** Use `fairdm.db.models.PrefetchPolymorphicManager` where a custom manager for a sample or measurement type needs the same base.
