# Implementation Plan: Review profile claims, organisation requests and invitation answers

**Input**: [spec.md](spec.md), [research.md](research.md), [decisions.md](decisions.md),
[planning-notes.md](planning-notes.md)

## Summary

A community manager gets one page, "Requests to review", for the decisions only a person can make.
It lists name-only profile claims, requests to manage an organization that go to the community, and
invitation answers that ask not to be listed or say the profile is not theirs. The page and its
three parts are ported from the accepted prototype. A new service class in the onboarding app
makes every decision under a row lock, so the first decision stands. Joining a claim goes through
`join_profile`, an approval of a request goes through `Managing`, and withholding a name is a new
service in the contributors app that moves the person's details into a `WithheldProfile` record and
leaves a placeholder on the profile, so nothing that reads the profile can name the person.

## Technical Context

- Django, Cotton, crispy forms with the daisyUI pack, allauth `EmailAddress`.
- No other repository changes. The rows are `c-list` with `c-contributor.row`. The page uses
  `FairDMTemplateView` and `page_view.html`, as the sibling pages in
  `fairdm/contrib/onboarding/organization_views.py` do.
- The prototype's template, wording and stylesheet rules are the design. Its code is rebuilt on what
  `main` has: see "What already exists" in research.md.

## Constitution Check

- **Established code over custom code.** `join_profile`, `Managing`, `credits_of`,
  `c-onboarding.credit-list`, `Affiliating.confirmed_email_at`, `Identifying.orcid`,
  `PortalRoles.is_held_by`, `c-list` and crispy are reused. New: one model, one withholding service
  class, one review service class, one view with its form and one email.
- **Cotton components, never `{% include %}`.** Every repeated piece of the page is a component under
  `cotton/onboarding/`.
- **Every model field has `verbose_name` and `help_text`.** `WithheldProfile` follows it.
- **No leading-underscore names, line length 88, no compatibility aliases.**

## Modules

### `fairdm/contrib/contributors/models.py` and migration `0032`

`WithheldProfile`: `person` (one-to-one to `Person`, cascade, `related_name="withheld"`), `details`
(a JSON object holding the withheld values), `withheld_by` (to the account that decided, set null),
`withheld` (when, `auto_now_add`). One migration, `0032_withheldprofile`, numbered after
`0031_organizationrequest`. Registered read-only in the admin: the details name the person, so the
admin shows who withheld and when and never `details`.

### `fairdm/contrib/contributors/services/withholding.py`

`Withholding(person)` is one class, as `Managing`, `Affiliating` and `Identifying` are (Article X),
with `WithholdingRefused` and `WITHHELD_NAME`, the translatable placeholder "Name withheld".

- `withhold(by)`: in one transaction, lock the person, refuse one somebody can sign in to
  (`person.can_sign_in()`) or one already withheld (the sentence says the name is already withheld),
  write `details` (name, first and last names, other names, biography, links, image name, synced
  registry data, and each personal identifier's type and value), delete the person's
  `ContributorIdentifier` rows, clear those fields on the person (the image file stays on disk, only
  the reference goes), set the name to the placeholder and save.
- `restore()`: copy the details back, recreate the identifiers and delete the `WithheldProfile` row.
  It refuses, and changes nothing, when an identifier's value is now held by another profile (DR-012).
  Used by the tests that prove the decision can be undone, and by the later screen.
- A profile with a `WithheldProfile` cannot be joined or merged: `join_profile`'s locked checks and
  `merge_persons` both refuse it with a sentence (`ClaimingError`), so the review page leaves the
  claim decline-only and the kept details are never deleted with the profile or copied into another
  person's other names. Duplicate detection (`find_duplicate_candidates`, `detect_duplicate_contributors`)
  leaves withheld profiles out, since they all share one name (D14).
- `join_profile` also refuses an unclaimed profile that has signed in (`last_login` set), with the
  same sentence as a claimed one, so "somebody can sign in to" is the rule `Person.can_sign_in()` states
  (D10).
- The ORCID and ROR sync task re-reads the contributor under `select_for_update` before it saves, and
  returns without saving when the identifier it fetched for is gone, so a sync already running cannot
  write a withheld name back (DR-011).
- Nothing else changes: contributions, `in_citation`, affiliations and the email stay. Every reader
  of the profile now finds the placeholder, which covers pages, lists, search, citations and
  downloads, the API, `contributor_to_datacite`, the CSL and every metadata export (D14).

### `fairdm/contrib/contributors/services/managing.py`

`approve_request(request, decider=OrganizationRequest.GoesTo.MANAGERS)` and `decline_request(request,
note="", decider=OrganizationRequest.GoesTo.MANAGERS)`. `awaits_managers` becomes `awaits(request,
decider)`: pending and `goes_to` equal to `decider`. Every other rule is unchanged (owner or
administrator, an existing affiliation raised, the second decision refused with "That request is
decided.") (D16).

### Managers: `waiting()`

`ProfileClaim.objects.waiting()` (pending, with `select_related`), `Invitation.objects.waiting()`
(answered "not me" or "objected", not reviewed) and `OrganizationRequest.objects.waiting_for(decider)`
(pending and going to the decider), each oldest first. Each lives on the model's manager, not in a
function taking a queryset (Article X). They need no migration.

### `fairdm/contrib/onboarding/reviewing.py`

`Reviewing(by)` is one class. Each decision runs in `transaction.atomic()` with `select_for_update()`
on its row and a refusal as `ReviewRefused` (a sentence) when the row is already decided. A refusal is
raised after the atomic block is left, so a log entry written inside it is kept (DR-009).

- `claim_sides(claim)`: for the page, each side's ORCID iD (`Identifying`), organizations and
  confirmed emails, the profile's credits (`credits_of`), and the evidence: the claimant's confirmed
  emails at the domains of every organization the profile is affiliated with or credited at
  (`Affiliating.confirmed_email_at`, which reads verified allauth addresses only).
- `approve_claim(claim)`: refuses a claim with no profile left, joins through `join_profile` with
  `ClaimMethod.ADMIN_MERGE` and `initiated_by=self.by`. A `ClaimingError` leaves the claim waiting and
  becomes a `ReviewRefused` raised outside the block. The decision is saved with
  `update_fields=["status", "decided", "decided_by"]`, because the join has nulled `profile` in the
  database and a full save would write the deleted profile's key back.
- `decline_claim(claim, reason="")`: records declined, `decided_by`, `decided` and `decision_note`.
- The claimant's email goes out through `transaction.on_commit(..., robust=True)`: a mail failure is
  logged and the decision stands (DR-003). It is sent to the claimant's primary email and carries the
  reason of a decline when one was given.
- `decide_request(request, approve)`: `Managing(request.organization, self.by).approve_request` or
  `decline_request` with `decider=COMMUNITY`, turning `ManagingRefused` into `ReviewRefused`.
- `withhold(invitation)`: only an `OBJECTED` answer not yet reviewed. `Withholding(profile).withhold`
  and `reviewed`, `reviewed_by`, in one transaction. `keep(invitation)`: only an `OBJECTED` answer.
  `deal_with(invitation)`: only a `NOT_ME` answer. Both record reviewed and who, and change nothing
  else.

### `fairdm/contrib/onboarding/review_views.py`, `review_forms.py`, `urls.py`

- `ReviewRequestsView` (`review/requests/`, name `review-requests`): `LoginRequiredMixin` and
  `UserPassesTestMixin`, allowing a holder of `PortalRoles.COMMUNITY_MANAGER`. Context: the three
  lists with their counts, the claims' sides and evidence, one `DeclineForm` per claim. One `post`
  method maps each posted action name to one method of `Reviewing`, fetching the row with
  `get_object_or_404` and no other filter, so a decided row reaches the service and gets "already
  decided". The service's sentence is shown through django-mvp's messages, then the page redirects to
  itself.
- `DeclineForm`: one optional field `reason` (a text area), a label and help text saying the
  claimant is emailed it, rendered with crispy, for a claim only. An organization request is
  declined by a plain button, as the prototype draws it (D3: no email, no reason). A posted pk that is
  not a number, and an action name the view does not know, are answered with a 404. Actions: `approve-claim`, `decline-claim`,
  `approve-request`, `decline-request`, `withhold-name`, `keep-profile`, `deal-with`.
- Community menu entry "Requests to review" in `fairdm/menus.py`, with `check=` the role.

### Templates and styles

Ported from the prototype to `fairdm/contrib/onboarding/templates/onboarding/review/requests.html`
and components under `cotton/onboarding/`: the claim (two sides, evidence alert, comment, actions)
with the decline form revealed by Alpine as the prototype does, the request row and the answer row
as `c-list` with `c-onboarding.person-row` (avatar, name, meta, default and actions slots), as
`organizations/people.html` already draws a request, the count badge in each card's header.
`ob-grid-2`, `ob-eyebrow` and `ob-stack` rules go into the existing stylesheet only where no
utility or component covers them. The reader sees an em dash for an empty value and "Nothing
waiting" for an empty part.

### Emails

`onboarding/email/claim_decided_subject.txt` and `claim_decided.txt`, one template with a branch
for approved and declined, as `invitation.txt` is written.

### Admin

`ProfileClaimAdmin.approve`, `decline` and `get_actions`, and `InvitationAdmin.mark_reviewed`, are
removed (D15). The claim, invitation and `WithheldProfile` admins return False from
`has_add_permission`, `has_change_permission` and `has_delete_permission`, so they only list. The
`WithheldProfile` admin never shows `details`.

### Factories

`ProfileClaimFactory` and `InvitationFactory` in `fairdm/factories/`, each with a conftest fixture.
Every test and the seed build claims and invitations through them.

### Development data

`demo/seed/review_requests.py` and the command `seed_review_requests`: for
`community-manager.user@example.com` a name-only claim whose claimant has a verified `EmailAddress` at the profile's
organization's domain and one without, a request to manage an organization nobody manages and no email at its
domains, and two invitation answers (one asking not to be listed, one saying it isn't them), as the
prototype's seed does.

## Tests

Tests are written first and mirror the source tree.

- `tests/test_contrib/test_contributors/test_services/test_withholding.py`: the details moved,
  restored, restore refused when an identifier's value is held by another profile, withholding
  refused for a profile somebody can sign in to and one already withheld, a withheld profile refused
  by `join_profile` and `merge_persons` with its details kept, left out of duplicate detection, a sync
  that loaded the contributor before the withholding not writing it back, credits kept, and the name absent from the
  record page, the profile page, the people list and search, the citation and its downloads, the API
  record and person, `contributor_to_datacite` and the CSL transform.
- `tests/test_contrib/test_contributors/test_services/test_managing.py`: the decider.
- `tests/test_contrib/test_onboarding/test_reviewing.py`: every method, every refusal, the second
  decision, the email.
- `tests/test_contrib/test_onboarding/test_review_views.py`: access (holder, superuser alone, other
  role, inactive holder, visitor), the three parts and their counts, every action through the page.
- A mutation check on every template test, after the code is written.

Wording and design preferences are not tested. The browser check after the code is written covers the page at 390 and
1280 pixels.

## Documentation

The users' guide gains "Reviewing requests as a community manager", with the line that a community manager cannot decide their own request. `docs/developers/reference/onboarding-steps.md` points at the review page where it now tells readers to decide a claim in the admin. The developers' reference
describes `Reviewing`, `Withholding` and `WithheldProfile`.

## Risks

- The profile page, the people list and the metadata exports read `Person.name`. A reader that
  caches the name (a stored citation text, a search index) would keep it: the withholding tests
  read each surface after the decision, and the story names any cache they find.
- `Person.save()` fills a blank name from the first and last names. The service sets both to empty
  and the name to the placeholder, so `save()` leaves the placeholder alone.
