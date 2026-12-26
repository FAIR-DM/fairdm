### Fixed

- A measurement type built on `BaseMeasurementConfiguration` can supply its own `table_class`, `form_class` or `filterset_class` without resetting the base's field list to `None`; the other components still carry the fields every measurement has.
- A type's display name and description default to its model's verbose name. A measurement type is no longer named "Measurement", and the description no longer reads "Configuration for <Model>".
- `fairdm.E501` also reports `regular.user2@example.com`, which the demo's seed data creates with the published password.
