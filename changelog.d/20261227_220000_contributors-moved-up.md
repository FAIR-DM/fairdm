### Changed

- The contributors app moved from `fairdm.contrib.contributors` to `fairdm.contributors`, because every record is credited through it and its levels decide who may change a record. Change imports such as `from fairdm.contrib.contributors.models import Person` to `from fairdm.contributors.models import Person`, and a portal that lists the app in `INSTALLED_APPS` itself lists `fairdm.contributors`. The app label `contributors`, its migrations, database tables, URL names and templates are unchanged.
- A migration points stored schedules of the contributors app's tasks, such as the weekly refresh from ORCID and ROR, at the new module path. A task already queued under the old path when you upgrade is not run; the weekly refresh runs again at its next slot.
