### Changed

- The identity context processor exposes the portal identity as `identity.portal` instead of `identity.dataset`. A portal template that reads `identity.dataset` should read `identity.portal`.
- The dataset form labels its fields "Cover image", "Licence" and "Data publication", and the dataset list introduces itself as every dataset in the portal the visitor can see, rather than the published ones.
- `Contribution` is named "contribution" in the administration interface rather than "contributor".
- The project and dataset lists share their layout through `fairdm.views.mixins.RecordCardListMixin`.

### Fixed

- Claiming a deactivated profile says the profile is deactivated, not banned. Its audit log reason reads "Person is deactivated (is_active=False)."
- The portal identity's logo fields no longer recommend SVG, which the image field refuses.
- Strings in the registry, the measurement configuration, plugin pages, permission names, the home page, the fixture upload page, the claiming messages and the project deletion guard can be translated.
- Superusers and the anonymous account are left out of contributor lists by django-guardian's `ANONYMOUS_USER_NAME`, rather than a fixed `"AnonymousUser"`.
