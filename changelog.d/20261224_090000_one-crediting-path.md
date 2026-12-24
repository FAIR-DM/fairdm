### Fixed

- Crediting a contributor with `Contribution.add_to`, `Contributor.add_to` or `add_contributor` now applies the same rules as the Contributors tab. A superuser, the account that stands for visitors and a role the record's type does not offer are refused, and nothing is saved.
- Saving a credit for a superuser is refused outside debug mode. The check compared the wrong value and never ran.
- A contributor who holds credits can no longer be deleted. Delete or move their credits first, or merge the profile into another. Before, deleting them left credits that named nobody. Upgrading deletes any credits that already name no contributor.
- The help text of a contributor's configuration and of a person's claimed flag now describes what the field holds.
