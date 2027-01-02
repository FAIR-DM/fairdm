### Fixed

- The rules on record data hold however a record is saved, through the API, an import or a script as well as a form. An identifier is normalised, and refused when any project, dataset, sample or measurement already holds it, on every save. A description, date or identifier of a project, dataset or sample is refused on save when its type is outside its collection, as a measurement's already was. `bulk_create` on samples and measurements refuses a bare base row that no page could show, and accepts a base row typed as a registered type. The message for a reverse sample relationship is translatable.

### Changed

- The dataset and project querysets and managers live in each app's `managers.py`, and the receivers of the dataset, sample and measurement apps are connected in each app's `ready()`, with the dataset's in `fairdm/core/dataset/receivers.py`. `fairdm.core.dataset.models` and `fairdm.core.project.models` still export the querysets and managers.
