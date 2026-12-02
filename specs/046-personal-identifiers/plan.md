# Implementation Plan: Link ORCID and add other personal identifiers

**Input**: [spec.md](spec.md), [research.md](research.md), [decisions.md](decisions.md),
[planning-notes.md](planning-notes.md)

## Summary

The "Personal identifiers" step is added to the setting-up steps after "Where you work", and a
"Your identity" page is added to the Account Center. Both draw one ORCID panel, one set of
identifier rows (ResearcherID and ISNI) and read one service, `Identifying`, which says whether a
person's ORCID iD is linked, puts it on the profile when allauth connects the account, takes it off
when allauth removes the account, and saves the rows. ORCID is linked through allauth's `orcid`
provider and its connect process, never typed. A guard in `SocialAccountAdapter` stops a signed-in
person's connect from claiming another profile. Nothing is stored that was not already: there is no
migration.

## Technical Context

- Django 6, allauth (`orcid` provider, `social_account_added`, `social_account_removed`,
  `EmailAddress`), django-mvp's formset component, crispy forms with the form pack, Cotton.
- No other repository changes. No dependency is added.
- The prototype's `AccountsStep`, `IdentityView`, `identity_context`, `IdentifierForm`,
  `IdentifierFormSet` and `save_identifiers` are read as the design. Its faked ORCID records,
  `orcid_provider_id` switch and `ob-row` markup are not carried over.

## Constitution Check

- **Established code over custom code.** allauth does the linking, unlinking, refusals and email
  list. django-mvp's formset draws the rows. `Organization.domains()` and the host rule from
  specification 045 are reused.
- **Ways to sign in and emails** are drawn in `identity/identity.html` with `c-list` and
  `c-list.row` directly (D12).
- **Cotton components, never `{% include %}`.** The prototype's `partials/identity.html` becomes
  components.
- **No custom authentication.** Linking is allauth's connect. The only change to allauth's flow is
  a guard in the adapter, which is where `main` already decides what an ORCID sign-in claims.
- **No migration**, so nothing to squash.

## What already exists

See `research.md`, "What already exists". New code is the service, the guard, two receivers, the
rows' form, the step view, the identity view, the ORCID panel and the row components.

## Modules

### `fairdm/core/vocabularies.py`

Adds `RESEARCHER_ID = f"{IDENTIFIER_TYPES}/researcher-id"` and
`PERSON_IDENTIFIER_TYPES = (RESEARCHER_ID, ISNI)` with a comment that the published person collection
lacks ISNI (D1). Only this module names the types a person is offered.

### `fairdm/contrib/contributors/services/identifying.py`

`Identifying(person)`, shaped like `Affiliating`. Its public methods:

- `orcid_account()`: the person's allauth `SocialAccount` of provider `orcid`, or None.
- `orcid()`: the ORCID iD when the person has that account and their profile holds an ORCID
  identifier with the account's `uid`, else None (FR-008).
- `link_orcid(account)`: puts the account's iD on the profile. Held by the person already: nothing.
  Held by another unclaimed profile: nothing (D2, D15). Held by no one: the person's own ORCID
  identifier is changed to the new value, or one is created (FR-004, D4).
- `unlink_orcid(account)`: deletes the person's ORCID identifier whose value is the account's
  `uid` (FR-007, D5). The account is gone when it runs, so `uid` is read from the object allauth
  sends.
- `other_identifiers()`: the person's identifiers of the offered types.
- `save_other_identifiers(rows)`: given `(type, value)` pairs, updates or creates one identifier
  per type given and deletes the offered types not given, in one transaction, touching no other
  type (FR-014, D7).
- Class members, not module functions (Article X): `FORMATS` (for each offered type its label,
  pattern and an example, patterns written with `[0-9]` and `[A-Z]` and applied with `fullmatch`
  after upper-casing and removing spaces, so non-ASCII digits and a trailing newline fail),
  `normalise(type, value)` (upper case, an ISNI without spaces, None when the format does not
  match, FR-013) and `holder_of(type, value, exclude=None)` (the identifier any identifier model
  holds with that value, an ISNI compared with its spaces removed on both sides, SC-004). The
  guard and `link_orcid` read the ORCID holder through `holder_of`.
- Writes run in a savepoint. An `IntegrityError` from two saves of one value at once is read as
  held by another: the row is refused, and `link_orcid` leaves the profile as it is.

### `fairdm/contrib/contributors/adapters.py`

`SocialAccountAdapter.pre_social_login` leaves the claim path when the login is a connect for a
signed-in person (`request.user.is_authenticated` and the login's `state["process"]` is
`connect`). In that case: an iD held by a claimed profile that is not the person's refuses the
connect with a dismissible error message and a redirect to where the person started (FR-006, D3).
When the account already belongs to the signed-in person (a person who connected ORCID before
this feature and signs in again), `Identifying(person).link_orcid(account)` runs there, because
allauth sends no `social_account_added` for an existing account. A person who already has an ORCID
account of a different iD is refused with a message (D16). Refusals redirect to
`sociallogin.get_redirect_url(request)`, falling back to the connect redirect, never to a `next`
read from the callback. Anything else falls through to allauth, which links the account to the
signed-in person and refuses an account linked elsewhere itself (FR-005). Sign-up and sign-in stay as on `main`.

### `fairdm/contrib/contributors/signals.py` and `apps.py`

Two receivers, `link_orcid_on_connect` for `social_account_added` and
`unlink_orcid_on_disconnect` for `social_account_removed`, each acting only for provider `orcid`
and calling `Identifying` on `sociallogin.user` and `socialaccount.user`, never `request.user`:
`request` is None when an ORCID sign-in claims an unclaimed profile. Connected in `ready()`.

### `fairdm/contrib/contributors/models.py` and `services/affiliating.py`

`Organization.has_email_at(address)` holds the host rule; `Affiliating.has_confirmed_email_at`
calls it (D13).

### `fairdm/contrib/onboarding/forms.py`

`IdentifierForm` (a `type` choice of the offered types, a `value` text field),
`BaseIdentifierFormSet` and `IdentifierFormSet` (`max_num=2`, `validate_max`, `can_delete`,
`extra=0`) and `identifier_formset(person, data=None)` starting with one empty row when the person
has none (FR-011). The form refuses what FR-012 lists, with messages on the row and what was typed
kept. A row with neither a type nor a value is ignored. A second row of a type is refused on the
second row. The formset's `rows()` returns the pairs for `save_other_identifiers`. The helper
draws the fields with crispy and the label hidden at small widths, as the links' rows do.

### `fairdm/contrib/onboarding/steps.py`, `models.py`, `views.py`, `urls.py`

- A `Step` with key `identifiers`, label "Personal identifiers", `url_name="onboarding:identifiers"`,
  `citable=True`, skippable, placed after `affiliations`. Step numbers move up by one after it.
- `Onboarding.status_for` lists the step, with the label "Link your ORCID iD", for as long as the
  person has no linked ORCID iD, whether or not they continued past it (FR-016, D9).
- `IdentifiersStepView(StepView)` at `welcome/personal-identifiers/`, `needs_name=True`. GET shows
  the panel and the rows. POST `skip` marks the step skipped and saves nothing; POST otherwise
  validates the rows, saves them, marks the step done and goes to `next_url()` (FR-001, D14). A
  refused form is shown again with what was entered.
- Each organization's `domains()` is read once per request and every address is matched against
  them (D13). `IdentityView` at `account-center/identity/` (name `onboarding:identity`) is a
  `LoginRequiredMixin` page in the Account Center's layout. GET shows the panel, the ways to sign in,
  the emails and the rows. POST saves the rows, adds the portal's success message and returns to the
  rows' anchor. It acts only on `request.user` (FR-019).
- `ConfirmStepView` adds `orcid` and `identifiers` to its context.
- Context shared by both views comes from one mixin, `IdentityContext`: `orcid`, `orcid_account`,
  `orcid_available` (allauth's `list_apps` is not empty, FR-009), `identifiers`.

### Templates, components and styles

All under `fairdm/contrib/onboarding/`, ported from the prototype:

- `templates/cotton/onboarding/orcid_panel.html`: the ORCID panel. A prop `card` chooses the
  bordered card Your identity draws or the plain section the step draws. Linked: the iD with its
  ORCID address and `c-icons.orcid`, and in the card the date it was linked and an Unlink link to the
  connections page. Not linked: the explanation, the sign-in as a POST form with the CSRF token to
  `provider_login_url "orcid"` carrying `process="connect"` and `next` the page's own address, and the register link. No ORCID application:
  the sentence that it cannot be linked and no button (FR-009).
- `templates/onboarding/welcome/identifiers.html`: the step.
- `templates/onboarding/identity/identity.html`: Your identity, with the cards for ORCID iD, ways
  to sign in, email addresses and other identifiers.
- `templates/onboarding/welcome/confirm.html`: the ORCID iD and other identifiers rows.
- `static/onboarding/onboarding.css`: `.ob-orcid`, `.ob-why--plain`, `.ob-actions--end` and any rule
  the new templates use that main lacks. `.ob-mono` is already there. Inline `style=` attributes
  become utilities.
- `menus.py`: the Account Center entry "Your identity" (FR-002).
- `fairdm/templates/cotton/dashboard/setting_up.html`: the home list's line on why for the new
  part.

### Documentation

`docs/users/set-up-your-profile.md`, a new `docs/users/your-identity.md`,
`docs/developers/reference/onboarding-steps.md` (the new step in `STEPS`, the identifier types, how
other sign-in providers appear), a developer reference page for `Identifying`, and `CHANGELOG.md`
(FR-022).

## Tests

Tests are written before the code and fail for the right reason first. They check behaviour, never
wording or layout.

- `tests/test_contrib/test_contributors/test_services/test_identifying.py`: `normalise` for each
  format in both cases and with ISNI spaces; `holder_of` finding an ISNI held in either spelling by
  a person and an organization; `link_orcid` for a person with no iD, with the same iD, with a
  different unproved iD, with an iD an unclaimed profile holds, with an iD a claimed profile holds;
  `unlink_orcid`; `orcid()` for each of linked, account without identifier, identifier without
  account; `save_other_identifiers` creating, changing, removing and leaving a type it does not
  offer alone.
- `tests/test_contrib/test_contributors/test_adapters.py`: with the `orcid` provider, a signed-in
  connect never claims an unclaimed profile and links the account to the person; a claimed holder
  refuses with a message and changes nothing; sign-up and sign-in claim as before.
- `tests/test_contrib/test_contributors/test_signals.py`: the receivers put the iD on and take it
  off, and ignore another provider.
- `tests/test_contrib/test_onboarding/test_forms.py`: every refusal in FR-012 and the acceptance in
  FR-013, the starting empty row, the add limit.
- `tests/test_contrib/test_onboarding/test_models.py` and `test_views.py`: the step opens, skips,
  saves, refuses and returns; the numbering after the new step; the home list; Your identity's
  login requirement, content, post and acting only on the signed-in person; the confirm step's
  rows; the menu entry; the no-ORCID-application state.
- `tests/test_contrib/test_onboarding/test_templates.py`: the panel component for each of its states,
  checked by the elements a state has and does not have, never by text.
- One browser test, `tests/test_browser/test_onboarding.py`, goes through the new step.

## Dispatch groups

Nine existing tests from specification 044 change because a citable step is added after
`affiliations` and D9 lists it while no ORCID iD is linked; `tasks.md` T006 names each. Six groups, in order, each leaving the tree green (see `tasks.md`).
