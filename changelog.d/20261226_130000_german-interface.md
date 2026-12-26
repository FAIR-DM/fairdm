### Added

- FairDM ships a German message catalogue, so a visitor who chooses German reads FairDM's own menus, buttons, headings and messages in German without the portal translating them. A portal's own `project/locale/` still overrides any string. The German text is machine-drafted and awaits a native speaker's review. A guide for portal developers and a contributor page explain how the catalogues work and how to add a language.

### Changed

- A contributor card's counts of credits ("3 datasets") no longer mark their count and noun as one translatable string, which gettext could not extract.
