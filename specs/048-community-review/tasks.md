# Tasks: Review profile claims, organisation requests and invitation answers

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new public
name, translatable strings, a `verbose_name` and `help_text` on every model field.

**Format**: `[ID] [Story] Description`.

## Phase 1: Foundational

### Group 1

- [x] T001 Tests: `ProfileClaimFactory` and `InvitationFactory` with their fixtures, and the three
  `waiting()` manager methods (a request that goes to the managers not listed for the community, an
  answer that set up an account not listed, a decided row not listed); access to the page for a holder
  of the role, a superuser in no group, a holder of another role, an inactive holder and a visitor;
  a POST from a person without the role refused with nothing changed, and a posted pk that is not a
  number or an unknown action answered with a 404; the Community menu entry shown to a holder alone;
  the three parts, their counts and the empty message. They fail because none of it exists.
- [x] T002 The two factories, the three `waiting()` manager methods, `ReviewRequestsView` at
  `review/requests/` with its `post` skeleton, its menu entry, the page template with its three parts
  and counts, and the stylesheet rules the page needs.

## Phase 2: User Story 1 — A community manager decides a profile claimed by name only (P1)

### Group 2

- [x] T003 [US1] Tests in `test_reviewing.py` for `claim_sides` (both sides' ORCID iDs, organizations
  and emails, credits, the evidence from a verified email at an organization the profile is
  affiliated with or credited at, none from an unverified one or another domain), `approve_claim`
  (credits, identifiers, affiliations and emails moved, the profile gone, approved with who and when,
  the email, a profile claimed since, a profile that has signed in since, a profile gone, a refused
  join leaving its failure entry in the claiming log and the claim waiting, a second decision),
  `decline_claim` (with and without a reason, the profile unchanged, the email carries the reason, a
  second decision), and a mail backend that raises leaving the claim decided.
- [x] T004 [US1] `fairdm/contrib/onboarding/reviewing.py` with `Reviewing` (claims methods) and
  `ReviewRefused`, the email templates, and the `last_login` refusal in `join_profile`.

### Group 3

- [x] T005 [US1] Tests in `test_review_views.py`: the claim's sides and evidence alert on the page, a
  credit on a record that is not public not named, approve and decline through the page, the second
  decision shown as already decided, and the claim admin offering no action and refusing add, change
  and delete. The three tests of the removed admin actions are deleted by name.
- [x] T006 [US1] The claims part of the page and its components, `DeclineForm`, the `post` actions
  `approve-claim` and `decline-claim`, the removal of the claim admin's actions and its read-only
  permissions.

## Phase 3: User Story 2 — A community manager decides who manages an organization nobody manages (P2)

### Group 4

- [x] T007 [US2] Tests in `test_managing.py` for the decider: a community request approved as owner
  and as administrator, declined, a request waiting for the managers refused when decided as the
  community and the reverse; in `test_reviewing.py` for `decide_request`.
- [x] T008 [US2] `Managing.approve_request` and `decline_request` with a decider, and
  `Reviewing.decide_request`.

### Group 5

- [x] T009 [US2] Tests in `test_review_views.py`: the request's person, organization, position, note
  and "no email at its domains", approve and decline through the page, a request that goes to the
  managers not listed, a second decision.
- [x] T010 [US2] The requests part of the page drawn with `c-onboarding.person-row`, and the `post`
  actions `approve-request` and `decline-request`.

## Phase 4: User Story 3 — A community manager acts on a person's answer to an invitation (P2)

### Group 6

- [x] T011 [US3] Tests in `test_withholding.py`: the details moved and restored, restore refused when
  an identifier's value is held by another profile, the credit kept, withholding refused for a
  profile somebody can sign in to and one already withheld, a withheld profile refused by
  `join_profile` and `merge_persons` with its details kept, left out of duplicate detection, a sync
  that loaded the contributor before the withholding not writing it back, and the name, other names,
  biography, links and identifiers absent from the record page, the profile page, the people list and
  search, the citation and its downloads, the API and the DataCite and CSL transforms.
- [x] T012 [US3] `WithheldProfile` with migration `0032`, `Withholding`, the refusals in
  `join_profile` and `merge_persons`, the duplicate detection and sync task changes, and the
  read-only admin. `makemigrations --check` is clean.

### Group 7

- [x] T013 [US3] Tests in `test_reviewing.py` for `withhold`, `keep`, `deal_with` and each refusal;
  in `test_review_views.py` for the answers part and each action, and the invitation admin offering no
  action and refusing add, change and delete. The test of the removed admin action is deleted by name.
- [x] T014 [US3] The answers methods of `Reviewing`, the answers part of the page drawn with
  `c-onboarding.person-row`, the `post` actions `withhold-name`, `keep-profile` and `deal-with`, and
  the removal of the invitation admin's action.

## Phase 5: Polish

### Group 8

- [x] T015 Development data: the command `seed_review_requests` with its test, built through the
  factories, so the page opens with every state (the claimant's domain address a verified
  `EmailAddress`).
- [x] T016 Documentation: the users' guide section, the developers' reference page, and the line in
  `onboarding-steps.md` that tells readers to decide a claim in the admin.

## Phase 6: Review fixes

### Group 9

- [x] T018 [US3] A sign-up never takes over a withheld profile, with a test that fails without the filter.
- [x] T019 Documentation fixes: the `decline_claim` argument name, the users' guide's rule for which
  requests reach the page, the join refusals listed for a profile that has signed in, and a stage
  code removed from `plan.md`.
- [x] T020 The review page shows a translated refusal sentence, the tests of refusals assert the
  message level and the unchanged state instead of the wording, and the inactive-holder test fails
  when the role check ignores `is_active`.
- [x] T021 [US3] The sync task takes the lock before it checks the identifier and the withheld state,
  `WithheldProfile` keeps one creation timestamp, and the decisions record that a claim keeps the
  name it was made against.

### Group 10

- [ ] T022 [US1] The review page keeps the prototype's content width at desktop width.
- [ ] T023 [US3] The answers part uses the prototype's button labels, row labels, objection labels and
  date format.
