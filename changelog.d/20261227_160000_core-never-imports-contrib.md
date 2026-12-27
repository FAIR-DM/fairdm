### Changed

- `portal_id_prefix()` and `CORE_MAPPING` moved from `fairdm.contrib` to `fairdm.core.portal_ids`. Change `from fairdm.contrib import portal_id_prefix` to `from fairdm.core.portal_ids import portal_id_prefix`, and the same for `CORE_MAPPING`.
- The Code Quality check runs import-linter. Its contract stops `fairdm.core` from gaining an import of a `fairdm.contrib` app; the imports it already has are listed and are removed app by app.
