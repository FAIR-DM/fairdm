### Added

- A DOI on a project, dataset, sample or measurement is checked for its form, `10.<registrant>/<suffix>`, as a sample's IGSN already was, and a value in the wrong form is refused with a message that names the form expected. A DOI pasted with `https://doi.org/` or `doi:` in front is stored without it. `fairdm.core.identifiers.validate_identifier()` makes the same check for code that stores an identifier itself.
- When a DOI, or an IGSN in its DOI form, is entered or changed on a record's identifiers page, the portal asks doi.org whether it knows it and shows a warning if it does not. The identifier is still saved, and nothing is said when doi.org cannot be reached.

### Changed

- A DOI or an IGSN in its DOI form links to doi.org with the value encoded, so a value that holds a space, `?` or `#` opens the right page.
