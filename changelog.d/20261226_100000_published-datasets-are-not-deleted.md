### Fixed

- A published dataset can no longer be deleted, public or private. Its delete page says why and offers no way to confirm, the REST API answers `409` with the reason, and the administration interface offers no delete for it. A project that holds a published dataset cannot be deleted either, and its delete page names the published datasets. An unpublished dataset is deleted as before. The refusal is the `fairdm.core.dataset.models.PublishedDatasetProtect` exception, raised before any dataset is deleted, however the deletion is reached.
