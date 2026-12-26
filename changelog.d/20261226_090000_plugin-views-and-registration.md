### Fixed

- A plugin whose view names a model of its own now finds its object through that model instead of the record type it is mounted on.
- Registering two plugins with the same name on one record type now names both plugins and the record type in the error.
