### Fixed

- Withholding a name now deletes the person's photo file and moves their affiliations out of the profile, so neither stays public. Restoring brings the affiliations back but not the photo.
- The person picker names each person by their public `uuid`, never by database key, and tells only people who look after accounts which profiles nobody has signed in to. `PersonChoiceField`, `PersonMultipleChoiceField` and the merge page's `merge_into` address take a `uuid` too.
- `Contributor.to_schema_org()`, `contributor_to_schema_org()` and `SchemaOrgTransform.export()` leave out a person's email address unless called with `include_email=True`.
- The page that thanks a person for answering an invitation shows only a masked address, and closes once the invitation is no longer open.
- The home page ranks people and organisations by credits on records anyone may see, and leaves out deactivated accounts and profiles whose name is withheld. The People list and the API's list of people leave out deactivated accounts.

### Added

- `Withholding.erase()` and an admin action on withheld profiles delete the kept details and the email address for good, for a person who asks to be forgotten.
