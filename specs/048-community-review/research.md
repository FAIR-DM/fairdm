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

## Planning notes answered

- **The prototype's review page and its `ReviewRequests` view. Adopted.** The page's three parts, the
  titled success alert for a confirmed email at an organization the profile is credited at, and the
  actions are ported. Its `is_community_manager`, its inline decisions and its overwrite of a
  withheld person's name are not.
- **No change to another repository. Adopted.** Nothing in daisy-cotton or django-mvp-forms
  changes.
- **Reuse the portal's components. Adopted.** `c-list` with `c-contributor.row`, the credit list
  component `c-onboarding.credit-list`, django-mvp's messages and cards.
- **Required fields marked, no "(optional)", crispy forms. Adopted.** The decline reason is a form
  field with help text. It is not required, so it has no asterisk.
- **An empty value shows an em dash, one card per part. Adopted.**
- **The alert with a title is kept as the prototype draws it. Adopted.** `c-alert` holding the title
  and text, as `welcome/profiles.html` draws it.
- **`is_community_manager` in the prototype. Not adopted.** `PortalRoles.is_held_by` is the one
  answer (D1).
- **`verified_emails`, `domain_email` and `orcid_of`. Replaced by what is on `main`.**
  `Affiliating.confirmed_email_at()` answers "is there a confirmed address at this organization",
  and `Identifying.orcid` answers the ORCID iD.
- **`merge_persons` does not check the discarded profile. Settled differently.** The join goes
  through `join_profile`, which checks (D10).
- **Withholding must reach every place the portal names a person. Adopted, by one change at
  the source** (D14): the name and everything that names the person are moved out of the profile
  into a record kept for the person, so every reader of the profile, today's and later ones,
  finds the placeholder. No reader needs its own check.

## What already exists

| Piece the plan needs | First place the search stopped |
|---|---|
| Deciding who may open the page | `PortalRoles.is_held_by` (`fairdm/portal_roles.py`) |
| Joining a claimed profile to an account | `join_profile` (`contributors/services/claiming.py`) |
| The claim, the invitation answer and their decision fields | `ProfileClaim` and `Invitation` (`onboarding/models.py`), no new field |
| The request to manage, its approval and decline | `OrganizationRequest` and `Managing.approve_request`, `decline_request`, extended to decide a request that goes to the community |
| Listing a profile's credits by kind | `credits_of()` and `c-onboarding.credit-list`. It lists what a visitor may open, which is what a profile page names |
| A confirmed email at an organization's domain | `Affiliating.confirmed_email_at()` |
| A claimant's ORCID iD | `Identifying.orcid` |
| Emailing | `send_mail` with templates under `onboarding/email/`, as the invitation does |
| The page's rows, avatar, cards, alert, messages | `c-list`, `c-contributor.row`, `c-contributor.avatar`, `c-card`, `c-alert`, django-mvp's messages |
| A form with a label, help text and an optional reason | Django forms with crispy, as `TakeControlForm` |
| Role check on a menu entry | `check=` on a `MenuItem` in `fairdm/menus.py` |
| Naming a withheld person nowhere | new code: `WithheldProfile` and `withhold_name`, since nothing on `main` stores a profile's details apart from the profile |
| Restoring a withheld profile | new code in the same service, used by tests and a later screen |
| Seed data for the review page | `demo/seed/organization_management.py` is the pattern; a new `review_requests.py` is new code |
