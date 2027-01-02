### Added

- An organization that has a ROR ID now follows ROR for its city, country and map point only until a manager corrects one of them. Saving a changed place on the editing page stops the weekly refresh touching the organization, so the correction stays, and `Organization.ror_sync` holds the setting. The managers see a small symbol beside the place that says whether it follows ROR, and **Sync with ROR** in the **Manage** menu puts ROR's place back and returns the organization to the weekly refresh. It replaces the **Update from ROR** entry that was shown as not available.
