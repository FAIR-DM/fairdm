### Fixed

- Starting a portal no longer logs "There is no need to pass a queryset to a TomSelectModelField" for each record field built from a model.
- Registering a sample or measurement type whose model is named `Project`, `Dataset`, `Organization` or `People` is refused with a message, because its `<name>-list` address belongs to a page FairDM ships.
- The import summary says "Needs changes", as the rest of the import pages do.
