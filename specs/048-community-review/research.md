# Research: Review profile claims, organisation requests and invitation answers

The full investigation comes with the plan. This file holds what the specification assumes already
works, checked on `main` before the specification was put up for review.

## Assumptions checked

- **Who holds the Community Manager role.** `PortalRoles.is_held_by()` in `fairdm/portal_roles.py`
  answers it from group membership, for active accounts only, and says a superuser in no group holds
  no role. Covered by `tests/test_portal_roles.py`. The page uses it as it is.
- **A community manager already maintains unclaimed profiles.** `Person.is_editable_by()` in
  `fairdm/contrib/contributors/models.py` gives the role, alone among roles, the right to edit a
  profile nobody can sign in to. The page's access follows the same rule.
- **Joining a profile to an account.** `join_profile()` in
  `fairdm/contrib/contributors/services/claiming.py` takes the profile under a lock, refuses one
  that is claimed, deactivated or gone, calls `merge_persons()` (contributions, identifiers,
  affiliations, allauth email addresses and stored permissions in one transaction), keeps the
  profile's names among the account's other names and writes the claiming log. The page joins
  through it.
- **The Community menu.** The `Community` group exists in `fairdm/menus.py`, holding People,
  Organizations and Team. The review page's entry joins it.
- **Credits a viewer may see.** `Contributor.get_visible_contributions(user)` in
  `fairdm/contrib/contributors/models.py` lists only credits on records a profile may name, so the
  review page can follow the portal's visibility rules.
- **Naming in citations and metadata.** `Contribution.in_citation` exists and leaves a person
  listed on the record while taking them out of the citation and the creator lists. It is read in
  `fairdm/core/project/transforms.py`, `fairdm/core/project/plugins.py`,
  `fairdm/core/dataset/plugins.py` and the contributors tabs. `contributor_to_datacite` in
  `fairdm/contrib/contributors/utils/transforms.py` writes the name, given and family names and the
  default identifier. Withholding a name must reach all of these: there is no single place today.
- **DOIs.** Nothing on `main` registers a DOI with a registry. Metadata reaches one only through a
  publication addon reading the portal's metadata, so withholding there covers the next submission.
- **Email.** `main` sends no email of its own outside allauth. The claimant's outcome email is the
  first, sent through Django's mail settings like allauth's.
- **What this feature reads from its dependencies.** `ProfileClaim` and `Invitation`
  (`fairdm/contrib/onboarding/models.py`) and `OrganizationRequest`
  (`fairdm/contrib/contributors/models.py`) are on `main`, built by
  https://github.com/FAIR-DM/fairdm/issues/790, https://github.com/FAIR-DM/fairdm/issues/791 and
  https://github.com/FAIR-DM/fairdm/issues/787. The claim admin decides a claim inline today, and
  `Managing.approve_request` and `decline_request` decide only the requests that go to an
  organization's managers.
