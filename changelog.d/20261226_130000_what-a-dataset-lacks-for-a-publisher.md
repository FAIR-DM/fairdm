### Added

- `fairdm.contrib.formats.publication.what_is_missing()` tells a publication addon which elements a publisher requires that a dataset lacks, read from the DataCite JSON the portal serves. It reports each missing element against the dataset and reports nothing when none is missing. The DataCite schema ships with FairDM, and an addon registers a `PublisherSchema` of its own for another publisher.
- The portal developer documentation has a Publication addons guide. It says which formats an addon reads, what is reported missing and where a DOI the publisher returns is recorded.

### Changed

- The "Ready to publish?" checklist reads its creator, abstract, methods, contact, licence and collection period items from the same requirements an addon is told about. A dataset whose only creators are left out of its citation now shows as missing a creator.
