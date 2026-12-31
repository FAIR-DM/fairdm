### Fixed

- Withholding a name now deletes the person's photo file and its thumbnails and moves their affiliations out of the profile, so neither stays public. Restoring brings the affiliations back but not the photo.
- The person picker names each person by their public `uuid`, never by database key, and tells only people who look after accounts which profiles nobody has signed in to. `PersonChoiceField`, `PersonMultipleChoiceField`, the merge page's `merge_into` address and the project list's `contributor` filter take a `uuid` too, so a saved link with a numeric `contributor` stops working.
- `Contributor.to_schema_org()`, `contributor_to_schema_org()` and `SchemaOrgTransform.export()` leave out a person's email address unless called with `include_email=True`.
- The page that thanks a person for answering an invitation shows only a masked address, and closes once the invitation is no longer open.
- The home page ranks people and organisations by credits on records anyone may see, and leaves out deactivated accounts and profiles whose name is withheld. The People list and the API's list of people leave out deactivated accounts, which can still be read by `uuid`. `FairDMHomeView.get_people()` and `get_organizations()` return lists, not querysets.

### Added

- `Withholding.erase()` and an admin action on withheld profiles delete the kept details and every email address held for the person for good, for a person who asks to be forgotten. A Community Manager, a Portal Administrator or a superuser runs it after a confirmation page, under the rules for looking after accounts: never for a superuser, another role holder or oneself, and every erase is recorded in the activity history. The Community Manager and Portal Administrator roles can open the list of withheld profiles.
