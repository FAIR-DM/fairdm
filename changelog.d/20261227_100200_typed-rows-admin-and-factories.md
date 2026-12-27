### Changed

- The admin inlines for the descriptions, dates and identifiers of projects, datasets, samples and measurements are all built on `OneRowPerTypeInline`, which you can import from `fairdm.core.inlines` together with `ContributionInline` and `DatasetListFilter`. Each allows one row per type its vocabulary offers. The project inlines for dates and identifiers are stacked like the others, not tabular.
- Adding a second description of a type to a project or a dataset is refused by the database constraint and reported as a form error, as the date and identifier rows already were. The project and dataset description and date models lose their duplicate `clean()` check and their separate index on `type`, which the unique constraint already provides.
- `ProjectFactory`, `DatasetFactory`, and the sample and measurement factories create descriptions and dates from one shared implementation. `descriptions=2` and `dates__types=[...]` work as before.
- `Sample.get_inheritance_chain()` and `Measurement.get_inheritance_chain()` come from `PolymorphicMixin`, as for contributors, and portal-ID letters are declared once in `fairdm.contrib.CORE_MAPPING`, which the model `uuid` prefixes and the permalink routes read.

### Fixed

- A loop of three or more samples, such as A as a child of B, B of C and C of A, is refused when the last link is saved. Only a direct loop between two samples was refused before.
