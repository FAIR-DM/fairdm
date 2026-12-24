### Fixed

- Crediting a contributor with `Contribution.add_to`, `Contributor.add_to` or `add_contributor` now applies the same rules as the Contributors tab. A superuser, the account that stands for visitors and a role the record's type does not offer are refused, and nothing is saved.
- Saving a new credit for a superuser, or moving a credit to one, is refused outside debug mode. The check compared the wrong value and never ran. A person made a superuser after being credited keeps their credits, and they can still be edited.
- A contributor who holds credits can no longer be deleted. Delete or move their credits first, or merge the profile into another. An organization people are credited from is deleted once they are credited from another organization or none and it is removed from the record. Before, deleting them left credits that named nobody. Upgrading deletes any credits that already name no contributor.
- The help text of a contributor's configuration and of a person's claimed flag now describes what the field holds.
