# Tasks: Take control of an organisation's page and manage its people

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

- [x] T001 Tests: the request's constraint in `test_models.py`, `confirmed_email_at` and the extended `create_organization` (parent, description) in `test_affiliating.py`. They fail because the code does not
  exist.
- [x] T002 `OrganizationRequest` with its migration `0031`, its factory, and the extended
  `Affiliating` (`confirmed_email_at`, `create_organization` with a parent, a website and a
  description). `makemigrations --check` is clean.

## Phase 2: User Story 1 — A person takes control of an organization's page (P1)

### Group 2

- [x] T003 [US1] Tests: `test_managing.py` for `route_for`, `take_control` (every route, the existing affiliation raised with its end date cleared so `is_managed_by()` is true afterwards, a second waiting request, a person who already manages it, an ended
  manager) and `people_waiting`.
- [x] T004 [US1] `fairdm/contrib/contributors/services/managing.py` with `ManagingRefused`, `Managing`,
  `route_for`, `take_control` and `people_waiting`.

## Phase 3: User Story 2 — An organization's managers look after its people (P1)

### Group 4

- [ ] T007 [US2] Tests in `test_managing.py`: one refusal test per precondition of each method (plan.md "services/managing.py"), another organization's rows, the owner's row, the acting person's own row, a profile made with `create_unclaimed`, and for `list_as_member`, `decline`, `approve_request`
  (owner or administrator, an existing affiliation raised), `decline_request`, `make_manager`,
  `make_member`, `remove`, `hand_over` and every refusal.
- [ ] T008 [US2] The same methods of `Managing`.

### Group 5

- [ ] T009 [US2] Tests: a posted affiliation and a posted request of another organization are a 404 with nothing changed; access to the people page (manager, community manager, member, visitor),
  each action through the page, the groups listed, and the overview's Manage menu link.
- [ ] T010 [US2] `OrganizationPeopleView`, the ported `people.html` with its components and the
  overview's "Manage members" link.

### Group 3

- [ ] T005 [US1] Tests: a visitor test per route (redirect to sign in, nothing created), a pick without the htmx header, a malformed ID; `OrganizationPicker` in `test_picker.py`; the manage page, the pick
  redirect (a registry row adds the organization, a registry that does not answer) and the take
  control page in `test_organization_views.py`; `TakeControlForm`.
- [ ] T006 [US1] `OrganizationPicker`, `ManageOrganizationsView`, `OrganizationPickView`,
  `TakeControlView`, `TakeControlForm`, their addresses, the Community menu entry and the ported
  `manage.html` and `take_control.html` with their components and stylesheet rules.

## Phase 4: User Story 3 — A person adds an organization the registry does not list (P2)

### Group 6

- [ ] T011 [US3] Tests: `NewOrganizationForm` (no name, an invalid website, no kind, a tampered parent), `NewOrganizationView` (the name filled in from the search, a portal parent,
  a registry parent added in the same save, a registry that does not answer, the owner and the
  landing page), and the picker's parent mode.
- [ ] T012 [US3] `NewOrganizationForm`, `NewOrganizationView`, the chosen-parent fragment, the
  ported `new.html`, and the removal of `OrganizationCreateView` and `OrganizationCreateForm`.

## Phase 5: Development data and documents

### Group 7

- [ ] T013 The seed command and its test, the users' guide, the developers' reference and the
  glossary entry.
