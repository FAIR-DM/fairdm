# FS-004 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/planning-notes.md (one-to-one; the setting-up step is also FS-006)

Notes for the build. Each one must be answered by name.

## The prototype

This feature comes from the prototype on the `prototype-onboarding` branch. Its hand-over is
`PROTOTYPE.md` at the branch root, and this feature is its "5. Personal identifiers". Its record of
decisions is https://github.com/FAIR-DM/fairdm/issues/779 and the hand-over's "Decisions and design
rules". The step is `AccountsStep` in `fairdm/contrib/onboarding/views.py`, Your identity is
`IdentityView` with `identity_context` and `handle_identity_post` in the same file, the rows are
`IdentifierForm`, `BaseIdentifierFormSet`, `IdentifierFormSet`, `identifier_formset` and
`save_identifiers` in `forms.py`, the types and their formats are `IDENTIFIER_FIELDS` and
`clean_identifier` in `services.py`, and linking is the `orcid_linked` receiver in `signals.py`
with `orcid_social_account`, `orcid_of` and `add_orcid_identifier` in `services.py`. The menu
entry is in `menus.py`. The prototype is served on the project's development server; the screens are
`/welcome/personal-identifiers/` and
`/account-center/identity/` as `regular.user@example.com` after
`python manage.py seed_onboarding_prototype`.

Build order (hand-over, "The build"): FS-006, then FS-005, then this feature. FS-006 builds the
setting-up frame and the confirm step, and FS-021 the home page's list, that this feature adds to. FS-005 builds the
domain rule Your identity reads for emails.

The prototype's ORCID sign-in is allauth's test provider (`dummy`) styled as ORCID's page, and
`orcid_provider_id` switches to it on the dev server. The build uses allauth's `orcid` provider,
which `main` already configures, and does not port the faked page or the switch. Because the
adapter only treats `orcid` as ORCID, the prototype never exercised the claim on connect that D2
guards against: the build must test it with the `orcid` provider.

## The look this feature ports

Ported, never redrawn. Each lands in `main` where FS-006 puts the setting-up app, and the plan
names each file:

- `fairdm/contrib/onboarding/templates/onboarding/welcome/accounts.html`: the "Personal
  identifiers" step, with the ORCID section and the identifier rows.
- `fairdm/contrib/onboarding/templates/onboarding/identity/identity.html`: Your identity in the
  Account Center's layout.
- `fairdm/contrib/onboarding/templates/onboarding/partials/identity.html`: Your identity's ORCID
  panel, ways to sign in, email addresses and identifier rows. The "profiles credited to your ORCID
  iD" notice at its top is left out: it comes with "Is this you?".
- The confirm step's ORCID iD and other identifiers rows from
  `fairdm/contrib/onboarding/templates/onboarding/welcome/check.html`, added to the confirm step
  FS-006 ports.
- The "Link your ORCID iD" entry of `onboarding_tasks` in
  `fairdm/contrib/onboarding/templatetags/onboarding.py`, added to the list FS-021 ports.
- From `fairdm/contrib/onboarding/static/onboarding/onboarding.css`, the rules these screens use
  that FS-006 and FS-005 do not already port (`.ob-orcid`, `.ob-mono`, `.ob-why--plain`,
  `.ob-actions--end` and any others the two templates use).

**One ORCID panel, not two** (hand-over, "Duplication to remove"): "The accounts step and the
identity page draw the ORCID panel twice (`welcome/accounts.html` and `partials/identity.html`).
One component." The build makes it one Cotton component used by the step and by Your identity, and
the step's section and Your identity's card both come from it. No card goes inside the step's card
(FS-006's frame rule).

The hand-over's "Inline `style=` attributes across the templates stand in for spacing utilities"
applies to `partials/identity.html`'s lists, which carry them.

Screens to compare, at 390 and 1280 pixels wide, on a fresh seed:

| Screen | Address | Signed in as |
|---|---|---|
| Personal identifiers | /welcome/personal-identifiers/ | regular.user |
| Your identity | /account-center/identity/ | regular.user |

Also compare the step for a person with no linked ORCID iD (regular.user2 after the name step).

## The shared pieces this feature builds or reuses

In the hand-over's words, from "The shared pieces":

- **Repeatable rows with an add button.** "`c-mvp.form.formset layout="tabular"` for other names
  (`OtherNameFormSet`), links (`LinkFormSet`, at most 3) and identifiers (`IdentifierFormSet`)"
  becomes "django-mvp's formset component as it is. Features 2 and 5." This feature reuses it for
  the identifier rows, at most one row per type.
- **A row: mark or avatar, name, meta line, actions at the end.** "`ob-row` in
  `partials/identity.html:38,46,65`, ..." becomes "`c-list` with `c-contributor.row` and its
  actions slot, as `welcome/affiliations.html` already does. Built by feature 2, reused by all."
  Your identity's ways to sign in and email rows are drawn with it, not with `ob-row`.
- **"Why we ask".** "`c-alert variant="info" icon="info"` in `welcome/name.html`; plain help lines
  `ob-why` elsewhere" becomes "daisy-cotton's alert as it is, and the form field's help text.
  Feature 2." The explanations on the step and Your identity use these.
- **Fields with a label, an asterisk when required and help text.** Becomes "Django forms rendered
  with crispy everywhere." The identifier rows' type and value fields follow it.
- **ORCID and ROR records.** "`services.ORCID_RECORDS` (faked, read through allauth's test
  provider), ..." becomes "allauth's ORCID provider and `fairdm/contrib/contributors/tasks.py`
  (`apply_orcid_record`, `apply_ror_record`). Features 1 and 4." Linking reaches the ORCID record
  through the existing fetch a new ORCID identifier queues, and through nothing faked.

## Where the code goes

- ResearcherID and ISNI, as the types offered beside the ORCID iD, are named in
  `fairdm/core/vocabularies.py` beside the other constants (D1). The constant `RESEARCHER_ID` does
  not exist there yet and is added.
- The guard on connect (D2, D3) belongs in `SocialAccountAdapter` in
  `fairdm/contrib/contributors/adapters.py`, which already decides what an ORCID sign-in claims.
  Sign-up behaviour on `main` must not change.
- Linking and unlinking put the iD on and take it off the profile through allauth's
  `social_account_added` and `social_account_removed` signals. On `main` nothing receives either.
