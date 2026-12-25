### Fixed

- A record is found by the same fields in its list, in the field that chooses it and in the header search. A measurement is found by its local ID in the list and the header search, a project by its identifiers in the field that chooses a project, and a person or an organisation by an alternative name in the people and organisations lists. A registered sample or measurement type's own `search_fields` are searched by the field that chooses its records, once narrowed to the type, as well as by its list.

### Changed

- The fields each kind of record is searched by are defined once, in `fairdm.core.searching.SearchFields`. `SEARCH_FIELDS` in `fairdm.core.sample.filters` and `fairdm.core.measurement.filters` is gone: read `SearchFields.sample` and `SearchFields.measurement`.
- `PartialDateFilter` and `PartialDateFilterField` are in `fairdm.core.filters`, not `fairdm.core.measurement.filters`. `SampleFilterMixin` and `MeasurementFilterMixin` share their `dataset`, `description`, `date_after` and `date_before` filters through `fairdm.core.filters.DatasetRecordFilterSet`.
