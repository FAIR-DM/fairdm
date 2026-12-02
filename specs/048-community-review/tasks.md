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

- [ ] T001 Tests: access to the page for a holder of the role, a superuser in no group, a holder of
  another role, an inactive holder and a visitor; the Community menu entry shown to a holder alone;
  the three parts and their counts and the empty message. They fail because the page does not exist.
- [ ] T002 `ReviewRequestsView` at `review/requests/`, its menu entry, the page template with its
  three parts and counts, and the stylesheet rules the page needs.

## Phase 2: User Story 1 — A community manager decides a profile claimed by name only (P1)

### Group 2

- [ ] T003 [US1] Tests in `test_reviewing.py` for `waiting_claims`, `claim_sides` (both sides' ORCID
  iDs, organizations and emails, credits, the evidence from a confirmed email at an organization the
  profile is affiliated with or credited at, none from an unconfirmed one or another domain),
  `approve_claim` (credits, identifiers, affiliations and emails moved, the profile gone, approved
  with who and when, the email, a profile claimed since, a profile gone, a second decision),
  `decline_claim` (with and without a reason, the profile unchanged, the email carries the reason,
  a second decision).
- [ ] T004 [US1] `fairdm/contrib/onboarding/reviewing.py` claims functions, `ReviewRefused` and the
  email templates.

### Group 3

- [ ] T005 [US1] Tests in `test_review_views.py`: the claim's sides and evidence alert on the page, a
  credit on a record that is not public not named, approve and decline through the page, the second
  decision shown as already decided, and the admin no longer offering the two actions.
- [ ] T006 [US1] The claims part of the page and its components, `DeclineForm`, the `post` actions
  `approve-claim` and `decline-claim`, and the removal of the claim admin's actions.

## Phase 3: User Story 2 — A community manager decides who manages an organization nobody manages (P2)

### Group 4

- [ ] T007 [US2] Tests in `test_managing.py` for the decider: a community request approved as owner
  and as administrator, declined, a request waiting for the managers refused when decided as the
  community and the reverse; in `test_reviewing.py` for `waiting_requests` and `decide_request`.
- [ ] T008 [US2] `Managing.approve_request` and `decline_request` with a decider, `waiting_requests`
  and `decide_request`.

### Group 5

- [ ] T009 [US2] Tests in `test_review_views.py`: the request's person, organization, position, note
  and "no email at its domains", approve and decline through the page, a request that goes to the
  managers not listed, a second decision.
- [ ] T010 [US2] The requests part of the page, its row component and the `post` actions
  `approve-request` and `decline-request`.

## Phase 4: User Story 3 — A community manager acts on a person's answer to an invitation (P2)

### Group 6

- [ ] T011 [US3] Tests in `test_withholding.py`: the details moved and restored, the credit kept, the
  refusal for a profile somebody can sign in to, and the name, other names, biography, links and
  identifiers absent from the record page, the profile page, the people list and search, the
  citation and its downloads, the API and the DataCite and CSL transforms.
- [ ] T012 [US3] `WithheldProfile` with migration `0032`, `withhold_name`, `restore_name` and the
  read-only admin. `makemigrations --check` is clean.

### Group 7

- [ ] T013 [US3] Tests in `test_reviewing.py` for `waiting_answers` (a joined answer not listed),
  `withhold`, `keep`, `deal_with` and each refusal; in `test_review_views.py` for the answers part
  and each action, and the invitation admin no longer offering "mark as dealt with".
- [ ] T014 [US3] The answers functions, the answers part of the page with its row component, the
  `post` actions `withhold-name`, `keep-profile` and `deal-with`, and the removal of the invitation
  admin's action.

## Phase 5: Polish

### Group 8

- [ ] T015 Development data: the command `seed_review_requests` with its test, so the page opens
  with every state.
- [ ] T016 Documentation: the users' guide section and the developers' reference page.
