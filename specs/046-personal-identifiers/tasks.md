# Tasks: Link ORCID and add other personal identifiers

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**How tests run**: from the worktree's own virtual environment against the shared test PostGIS
(`. ../fairdm-046-env.sh; .venv/bin/python -m pytest tests/test_contrib/test_onboarding -n0`).

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new
public name, no test of text content or design preferences, translatable strings.

**Format**: `[ID] [Story] Description`.

## Phase 1: User Story 1 — A person links their ORCID iD (P1)

### Group 1

- [x] T001 [US1] Tests: `test_identifying.py` for `normalise`, `holder_of`, `orcid`, `link_orcid`
  and `unlink_orcid`, the adapter's connect guard in `test_adapters.py` with the `orcid` provider,
  and the receivers in `test_signals.py`, as plan.md "Tests" lists them. They fail because the code
  does not exist.
  The adapter tests drive allauth's real `complete_login` with a `SocialLogin` of provider `orcid`
  and state `process=connect` on a request with a signed-in person, and assert the account's user,
  the unclaimed holder still unclaimed with its iD, the response's redirect and, for a claimed
  holder, the refusal. More tests: a person whose ORCID account is already connected links again
  and the iD goes on the profile; a second ORCID account of another iD is refused (D16); the
  sign-in of an unclaimed profile still claims it with the receivers connected; `normalise`
  refuses non-ASCII digits and a trailing newline.
- [x] T002 [US1] `RESEARCHER_ID` and `PERSON_IDENTIFIER_TYPES` in
  `fairdm/core/vocabularies.py`, and `fairdm/contrib/contributors/services/identifying.py` with
  `Identifying` with its `FORMATS`, `normalise` and `holder_of` as members.
- [x] T003 [US1] The guard in `SocialAccountAdapter.pre_social_login` and the two receivers in
  `fairdm/contrib/contributors/signals.py`, connected in `ready()`. The tests go green.
- [x] T013 [US1] Documentation: a developer reference page for `Identifying` and the
  `CHANGELOG.md` entry.

### Group 2

- [ ] T004 [US1] Tests: the step in `test_views.py` (opens, needs a name, shows linked and not
  linked and no-application states, skip, continue, return with `?next=`), `STEPS` numbering in
  `test_models.py`, the home list's ORCID part, the confirm step's ORCID row, and the panel in
  `test_templates.py`. They fail because the code does not exist.
  The panel's not-linked sign-in submits to the ORCID login address with `process=connect` and
  `next` the page's own path.
- [ ] T005 [US1] The `identifiers` step in `STEPS`, `Onboarding.status_for`, `IdentityContext`,
  `IdentifiersStepView` with its URL, and the confirm step's context.
- [ ] T006 [US1] The ORCID panel component, `welcome/identifiers.html` with the ORCID section,
  the `.ob-orcid`, `.ob-why--plain` and `.ob-actions--end` rules, the home list's line on why and
  the confirm step's ORCID iD row. The nine existing tests whose step numbers or listed parts change are each edited to the new
  expected value, none loosened: the step-number and total assertions in `test_views.py` and
  `test_models.py`, and the dashboard's counts. The tests go
  green.
- [ ] T014 [US1] Documentation: the new step in `docs/developers/reference/onboarding-steps.md`
  and linking an ORCID iD in `docs/users/set-up-your-profile.md`.

## Phase 2: User Story 2 — A person adds their other identifiers (P2)

### Group 3

- [ ] T007 [US2] Tests: `test_forms.py` for `IdentifierForm` and its formset (every refusal in
  FR-012, formats and case in FR-013, the starting empty row, the add limit) and
  `save_other_identifiers` in `test_identifying.py`. They fail because the code does not exist.
  A row posted with the ORCID iD type is refused and nothing is saved.
- [ ] T008 [US2] `IdentifierForm`, `BaseIdentifierFormSet`, `IdentifierFormSet`,
  `identifier_formset` and `Identifying.save_other_identifiers`. The tests go green.

### Group 4

- [ ] T009 [US2] Tests: the step's rows in `test_views.py` (save, refuse and show again with what
  was typed, skip saves nothing, an identifier of another type untouched, one person acting only on
  themselves) and the confirm step's other identifiers row. They fail because the rows are not on
  the page.
- [ ] T010 [US2] The rows on `welcome/identifiers.html` with django-mvp's formset, the step's
  post, and the confirm step's other identifiers row with em dash for none. The tests go green.
- [ ] T015 [US2] Documentation: adding other identifiers in
  `docs/users/set-up-your-profile.md` and the identifier types in the developer reference.

## Phase 3: User Story 3 — A person sees how they sign in and the emails they hold (P3)

### Group 5

- [ ] T011 [US3] Tests: `IdentityView` (login required, shows the ORCID panel, rows, ways to sign
  in with and without a password, other linked accounts, emails primary first with whether
  confirmed and the organizations the domain shows, post saves the rows, acts only on the signed-in
  person), `Organization.has_email_at`, and the menu entry. They fail because the code does not
  exist.
  Two addresses and one organization read the organization's domains once.
- [ ] T012 [US3] `Organization.has_email_at` with `has_confirmed_email_at` calling it,
  `IdentityView` with its URL, the rows drawn with `c-list.row`, `identity/identity.html`, and
  `menus.py`. The tests go green.

- [ ] T016 [US3] Documentation: `docs/users/your-identity.md` and how other sign-in providers
  appear on Your identity in the developer reference.

### Group 6

- [ ] T017 [US3] The browser test for setting up a profile goes through the new step.
- [ ] T018 [US3] The delivered screens match the prototype's look where a reader sees a
  difference.
