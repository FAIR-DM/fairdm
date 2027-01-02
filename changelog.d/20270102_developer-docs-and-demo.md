### Fixed

- The page configuration templates read is copied whole on each request, so adding the portal's name and logos no longer writes into the shared `PAGE_CONFIG` setting.
- The docstrings of the base views and of `OverviewPlugin` describe the django-mvp layout and registering a tab with `plugins.register`, and `OverviewPlugin` no longer declares an unused `menu`.
- The registering guide says in what order FairDM imports `config` modules, and the settings reference says the export pages offer a fixed set of formats.
