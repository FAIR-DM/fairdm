### Changed

- The permission backends are in one module, `fairdm.backends`, and django-guardian is registered once. A portal that sets `AUTHENTICATION_BACKENDS` itself changes three entries:
  - `fairdm.core.permissions.PolymorphicObjectPermissionBackend` becomes `fairdm.backends.PolymorphicObjectPermissionBackend`, which now also answers `manage_organization` on an organisation. Remove `fairdm.contrib.contributors.permissions.OrganizationPermissionBackend`.
  - `fairdm.contrib.contributors.permissions.RecordLevelBackend` becomes `fairdm.backends.RecordLevelBackend`.
  - `fairdm.permissions.PortalRolePermissionBackend` becomes `fairdm.backends.PortalRolePermissionBackend`.
