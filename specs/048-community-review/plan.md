# Implementation Plan: Review profile claims, organisation requests and invitation answers

**Input**: [spec.md](spec.md), [research.md](research.md), [decisions.md](decisions.md),
[planning-notes.md](planning-notes.md)

## Summary

A community manager gets one page, "Requests to review", for the decisions only a person can make.
It lists name-only profile claims, requests to manage an organization that go to the community, and
invitation answers that ask not to be listed or say the profile is not theirs. The page and its
three parts are ported from the accepted prototype. A new module of services in the onboarding app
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
  `PortalRoles.is_held_by`, `c-list` and crispy are reused. New: one model, one service module of
  withholding, one service module of review decisions, one view with its form and one email.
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

- `WITHHELD_NAME`: the placeholder, "Name withheld", translatable.
- `withhold_name(person, by)`: in one transaction, lock the person, refuse one somebody can sign in
  to (`person.can_sign_in()`) or already withheld, write `details` (name, first and last names, other
  names, biography, links, image name, synced registry data, and each personal identifier's type and
  value), delete the person's `ContributorIdentifier` rows, clear those fields on the person (the
  image file stays on disk, only the reference goes), set the name to the placeholder and save.
  Raises `WithholdingRefused` with a sentence.
- `restore_name(person)`: copy the details back, recreate the identifiers and delete the
  `WithheldProfile` row. Used by the tests that prove the decision can be undone, and by the later
  screen.
- Nothing else changes: contributions, `in_citation`, affiliations and the email stay. Every reader
  of the profile now finds the placeholder, which covers pages, lists, search, citations and
  downloads, the API, `contributor_to_datacite`, the CSL and every metadata export (D14).

### `fairdm/contrib/contributors/services/managing.py`

`approve_request(request, decider=OrganizationRequest.GoesTo.MANAGERS)` and `decline_request(request,
note="", decider=OrganizationRequest.GoesTo.MANAGERS)`. `awaits_managers` becomes `awaits(request,
decider)`: pending and `goes_to` equal to `decider`. Every other rule is unchanged (owner or
administrator, an existing affiliation raised, the second decision refused with "That request is
decided.") (D16).

### `fairdm/contrib/onboarding/reviewing.py`

A module of functions, one per decision, each in `transaction.atomic()` with
`select_for_update()` on its row and a refusal as `ReviewRefused` (a sentence) when the row is
already decided:

- `waiting_claims()`, `waiting_requests()`, `waiting_answers()`: the three querysets, oldest first,
  with `select_related`.
- `claim_sides(claim)`: for the page, each side's ORCID iD (`Identifying`), organizations and
  confirmed emails, the profile's credits (`credits_of`), and `evidence(claim)`, the claimant's
  confirmed emails at the domains of every organization the profile is affiliated with or credited
  at (`Affiliating.confirmed_email_at`).
- `approve_claim(claim, by)`: refuses a claim with no profile left, joins through `join_profile`
  with `ClaimMethod.ADMIN_MERGE` and `initiated_by=by` (a `ClaimingError` becomes a `ReviewRefused`
  and the claim stays waiting), then records approved, `decided_by` and `decided`, and emails.
- `decline_claim(claim, by, reason="")`: records declined, `decided_by`, `decided`,
  `decision_note`, and emails with the reason when one was given.
- `outcome_email(claim)`: sends `onboarding/email/claim_decided_subject.txt` and
  `claim_decided.txt` to the claimant's primary email, after the transaction commits.
- `decide_request(request, by, approve, note="")`: `Managing(request.organization, by).approve_request`
  or `decline_request` with `decider=COMMUNITY`, turning `ManagingRefused` into `ReviewRefused`.
- `withhold(invitation, by)`: only an `OBJECTED` answer not yet reviewed. Withholds the profile's
  name (`withhold_name`) and records `reviewed`, `reviewed_by`, in one transaction.
- `keep(invitation, by)`: only an `OBJECTED` answer. `deal_with(invitation, by)`: only a `NOT_ME`
  answer. Both record reviewed and who, and change nothing else.

### `fairdm/contrib/onboarding/review_views.py`, `review_forms.py`, `urls.py`

- `ReviewRequestsView` (`review/requests/`, name `review-requests`): `LoginRequiredMixin` and
  `UserPassesTestMixin`, allowing a holder of `PortalRoles.COMMUNITY_MANAGER`. Context: the three
  lists with their counts, the claims' sides and evidence, one `DeclineForm` per claim. One `post`
  method maps each posted action name to one function of `reviewing.py`, fetching the row with
  `get_object_or_404` and no other filter, so a decided row reaches the service and gets "already
  decided". The service's sentence is shown through django-mvp's messages, then the page redirects to
  itself.
- `DeclineForm`: one optional field `reason` (a text area), a label and help text saying the
  claimant is emailed it, rendered with crispy. For the organization request the same form is used;
  its reason is stored as the request's note. Actions: `approve-claim`, `decline-claim`,
  `approve-request`, `decline-request`, `withhold-name`, `keep-profile`, `deal-with`.
- Community menu entry "Requests to review" in `fairdm/menus.py`, with `check=` the role.

### Templates and styles

Ported from the prototype to `fairdm/contrib/onboarding/templates/onboarding/review/requests.html`
and components under `cotton/onboarding/`: the claim (two sides, evidence alert, comment, actions)
with the decline form revealed by Alpine as the prototype does, the request row and the answer row
as `c-list` with `c-contributor.row` and its actions slot, the count badge in each card's header.
`ob-grid-2`, `ob-eyebrow` and `ob-stack` rules go into the existing stylesheet only where no
utility or component covers them. The reader sees an em dash for an empty value and "Nothing
waiting" for an empty part.

### Emails

`onboarding/email/claim_decided_subject.txt` and `claim_decided.txt`, one template with a branch
for approved and declined, as `invitation.txt` is written.

### Admin

`ProfileClaimAdmin.approve`, `decline` and `get_actions`, and `InvitationAdmin.mark_reviewed`, are
removed (D15). The `WithheldProfile` admin is read-only.

### Development data

`demo/seed/review_requests.py` and the command `seed_review_requests`: for
`community-manager.user@example.com` a name-only claim with a confirmed email at the profile's
organization and one without, a request to manage an organization nobody manages and no email at its
domains, and two invitation answers (one asking not to be listed, one saying it isn't them), as the
prototype's seed does.

## Tests

Tests are written first and mirror the source tree.

- `tests/test_contrib/test_contributors/test_services/test_withholding.py`: the details moved,
  restored, refused for a profile somebody can sign in to, credits kept, and the name absent from the
  record page, the profile page, the people list and search, the citation and its downloads, the API
  record and person, `contributor_to_datacite` and the CSL transform.
- `tests/test_contrib/test_contributors/test_services/test_managing.py`: the decider.
- `tests/test_contrib/test_onboarding/test_reviewing.py`: every function, every refusal, the second
  decision, the email.
- `tests/test_contrib/test_onboarding/test_review_views.py`: access (holder, superuser alone, other
  role, inactive holder, visitor), the three parts and their counts, every action through the page.
- A mutation check on every template test, at S5.

Wording and design preferences are not tested. The browser check at S5 covers the page at 390 and
1280 pixels.

## Documentation

The users' guide gains "Reviewing requests as a community manager". The developers' reference
describes `reviewing`, `withhold_name` and `WithheldProfile`.

## Risks

- The profile page, the people list and the metadata exports read `Person.name`. A reader that
  caches the name (a stored citation text, a search index) would keep it: the withholding tests
  read each surface after the decision, and the story names any cache they find.
- `Person.save()` fills a blank name from the first and last names. The service sets both to empty
  and the name to the placeholder, so `save()` leaves the placeholder alone.
