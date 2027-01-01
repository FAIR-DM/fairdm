### Fixed

- The **Part of** field of an organization's profile form searches only the organizations its editor may place the organization under: those they keep the record of as an owner or an administrator, or every organization for a community manager. The field also refuses any other organization on save. Before, the search listed every organization, and inside a request the field accepted any of them.
- A record field shows a stored public record by name, even where the field would not offer it to the person editing.

### Added

- `OrganizationChoiceField` and `OrganizationMultipleChoiceField` take the `edit` scope, served at `autocomplete:organization-edit`.
