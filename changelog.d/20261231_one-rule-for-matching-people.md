### Changed

- A profile can be taken over only by an address that matches it without regard to letter case, and only while the profile is active, unclaimed, has never been signed in to and has not had its name withheld. Signing up, confirming an email address and the list of profiles offered to claim now all follow that one rule, and a confirmation that matches more than one profile no longer fails.
- The possible duplicates shown on a person's administration page follow the rule that offers profiles to claim: a name matches exactly or loosely, and different written-out given names never match. The page shows "Exact match" or "Loose match" in place of a percentage, and `find_duplicate_candidates` no longer takes a `threshold` and returns `match` instead of `score`.
- Importing a contributor from DataCite, Schema.org or CSL-JSON never moves an identifier from the contributor that holds it. A DataCite or Schema.org record whose identifier is already held updates its holder.
- An import that carries an identifier a contributor of the other kind holds, such as an organization record with a person's ORCID iD, leaves that holder alone.
- ORCID iDs and ISNIs are refused when their check digit is wrong, in the model and in forms.
- Someone who edits an organization's profile can place it only under organizations they keep the record of, and under the one it already belongs to; a community manager can choose any.
- An address on a host beneath an organization's domain, such as `me@mail.example.org` at `example.org`, no longer makes the person who holds it the organization's owner at once. The request goes to the community managers, with the address as its evidence. An address at the domain itself still does.
- Starting and stopping acting as another person with the impersonation tool is recorded in the audit log.

- A ROR ID is stored as the bare ID whether it is entered as one or as an address, and the ROR IDs already stored as addresses are rewritten when you migrate. An organization's ROR ID is no longer saved twice in two forms.
- `ContributorIdentifierFactory` makes ORCID iDs with a valid check digit.

### Removed

- The unused `ip_address` column of the claiming audit log, and the `ip_address` argument of `log_claiming_event`.
