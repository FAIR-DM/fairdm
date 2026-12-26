### Fixed

- A plugin whose view names a model of its own now finds its object through that model instead of the record type it is mounted on.
- Registering two plugins with the same name on one record type now names both plugins and the record type in the error.

### Added

- A plugin registered against any model is served beneath that model's records, such as `/stations/<uuid>/`, with no URL configuration written. When the portal starts, `manage.py check` and `runserver` list where every plugin attached and name any registration that attached nowhere.
