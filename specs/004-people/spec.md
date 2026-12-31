# FS-004: People

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup), G12 (Private and public data sit side by side, controlled per object), G15 (External identifiers for people, organisations and samples are carried through the record)

Everyone credited on a portal is a contributor, and a person is the first kind of contributor. A person is both the credit record and the portal's account: the row a dataset credits is the row that signs in, so a researcher can be credited long before they ever sign in and their credit and their identity never have to be reconciled. A person carries a name, a photo, a biography, links, languages and the identifiers the scholarly world knows them by. Their ORCID iD is linked by signing in to ORCID, never typed, and their ORCID record is fetched in the background. Each person has a public page, edits their own profile from it, and sees how they sign in and which email addresses the portal holds on a Your identity page in the Account Center. Community managers keep the profiles nobody else can, and the administration interface keeps the rest.

## User stories

### US-1 — A developer credits people and organisations through one contributor record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

`Contributor` is a polymorphic base with two concrete types, `Person` and `Organization`. Both carry the attribution data citation needs, so a developer credits either kind without branching on which it is.

**Acceptance scenarios**

1. **Given** a person and an organisation, **When** contributors are queried, **Then** both come back, each as its own type.
2. **Given** a contributor of either kind, **When** it is saved, **Then** it receives a public identifier prefixed `c` that cannot afterwards be changed.
3. **Given** a contributor, **When** it is read, **Then** it carries a preferred name, and may carry other names, a description, an image, links and languages, with when it was created and last changed.
4. **Given** a language that is not an ISO 639-1 code, **When** the contributor is validated, **Then** it is refused with a message naming the value.
5. **Given** any field a contributor carries, **When** its label or help text is read, **Then** both are translatable.

### US-2 — A developer uses the person as the portal's account — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a portal, **When** its account model is read, **Then** it is `contributors.Person`, and there is no separate account record.
2. **Given** a person added for attribution alone, **When** they are saved, **Then** they have no email address and no usable password, cannot sign in, and stay eligible for an invitation.
3. **Given** a person with an email address, **When** another person is created with the same address in any case, **Then** the second is refused.
4. **Given** a person who has claimed their account, **When** they try to remove their email address, **Then** the change is refused.
5. **Given** a person nobody has claimed, who has no usable password and has never signed in, **When** a password reset is asked for their address, **Then** it does not reach them: claiming is the only way in.

### US-3 — A developer finds people by account state — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person, **When** their account state is read, **Then** it is exactly one of inactive (deactivated, whatever else holds), claimed, invited (an email address, not claimed) or ghost (no email address).
2. **Given** people in every state, **When** each state's filter is run, **Then** it returns exactly the people in that state, and the four together return everyone once.
3. **Given** superusers and the anonymous placeholder, **When** real contributors are asked for, **Then** they are left out.

### US-4 — A Portal Administrator maintains people in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person's screen, **When** it opens, **Then** account and profile fields are on it together, with their email addresses, affiliations and identifiers as inline lists.
2. **Given** the people list, **When** it is filtered by claim status, **Then** the result agrees with each person's account state, and each row shows that state.
3. **Given** a person's screen, **When** it opens, **Then** the outcome of the last ORCID fetch is shown read-only.
4. **Given** an administrator who is not a superuser, **When** they open a person, **Then** the password, staff and superuser fields are not offered, and the roles field only with the right to view roles.
5. **Given** a Community Manager or Portal Administrator and a superuser or another holder of a shipped role, **When** they open the person or post a change, **Then** a superuser's page is read-only and a post is refused, and on another role holder's page only the roles can be changed, by a Portal Administrator. **Given** their own account, **Then** the page is read-only and a post is refused. **Given** an ordinary member, including one who signs in, **Then** they may change the email address and deactivate the account, and each is written to the activity history, and the old sign-in address is removed and the new one is primary and unverified. **Given** other staff and a person somebody can sign in to (a superuser or staff member, a claimed account, a person who has signed in, has a password or has a connected sign-in, active or not), **Then** the email address and the email address list are read-only and a posted address is ignored. A superuser may change them, and a profile nobody can sign in to keeps an editable address.

### US-5 — A user reads a person's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A visitor follows a credit to the person behind it and learns who they are, where they work, whether their ORCID iD is authenticated, what they are credited on in this portal and who they work with.

**Acceptance scenarios**

1. **Given** a person credited on public and private projects and datasets, **When** anyone opens their page, the person and a member of a private project included, **Then** the figures and record cards count and list the public ones only, and each figure equals the entries in the tab it links to.
2. **Given** a person who signed in with ORCID and one whose iD was only typed in, **When** each page opens, **Then** the first links to the ORCID record as authenticated and the second as unauthenticated.
3. **Given** a profile nobody has claimed, **When** anyone opens it, **Then** a notice says it exists so the person can be credited, and the account figure says there is no account. **Given** an inactive account, **Then** a notice says so and the credited work is still shown.
4. **Given** a primary affiliation, other current ones and past ones, **When** the page opens, **Then** the header names the primary organisation and its location, and the affiliations card lists the current ones, primary first, then the past ones, most recently ended first, each date as precise as recorded. **Given** a pending affiliation, **Then** that organisation is nowhere on the page.
5. **Given** a person credited in several roles and with many collaborators, **When** the page opens, **Then** each role is listed with its count, most frequent first, and the collaborators card shows the most frequent eighteen, ties by name, and counts the rest.
6. **Given** a person with nothing recorded but a name, **When** a visitor opens the page, **Then** every card is still shown and says what is missing.
7. **Given** any person, **When** the page renders, **Then** its schema.org description is in the page head, and neither carries the email address.
8. **Given** any person, **When** the page opens, **Then** its first tab is the overview, there is no Statistics, Network or Members tab, and the Members address answers "not found". A Statistics tab is US-14.
9. **Given** a person on their own page, **When** it opens, **Then** Edit profile is offered and Contact is not. **Given** anyone else, a superuser included, **Then** Contact is shown as not available yet.

### US-6 — A user sees what their own profile is missing — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a signed-in person on their own page, **When** it opens, **Then** a checklist lists a photo, an ORCID iD connected by signing in, a biography, a primary affiliation and links, which are in place and how many, and says only they can see it.
2. **Given** anyone else, signed in or not, **When** they open that page, **Then** no checklist is shown.
3. **Given** a person whose ORCID iD was typed in, or whose primary affiliation is pending, **When** they open their own page, **Then** that item is not in place.
4. **Given** a missing photo, biography or links, **When** the person follows that item, **Then** they arrive at the field that fixes it. **Given** a missing ORCID iD, **Then** the item leads to the page where an account is connected.

### US-7 — A user edits their own profile — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person on their own page, **When** they follow Edit profile, **Then** they can change their photo, given and family name, the name they are known by, other names, biography, links and languages, and nothing else.
2. **Given** a valid change, **When** they save, **Then** they return to their page, are told it was saved, and every credit, list and citation that names them shows the change. **When** they leave without saving, **Then** nothing changes.
3. **Given** a cleared name, a link that is not an `https://` address, more than three links, an unknown language or a file that is not an image within the size limit, **When** they save, **Then** nothing is saved, the field says what is wrong and the rest of the form is kept.
4. **Given** a removed photo, **When** they save, **Then** their initials show wherever the photo did.
5. **Given** the editing page, **When** it opens, **Then** it offers no way to change the email address, password, connected sign-ins, ORCID iD, affiliations, roles or account status, and says where those are managed.
6. **Given** a signed-in person with no portal role, **When** they open or post to someone else's editing page, **Then** no edit action was offered, they are refused and nothing changes. **Given** a visitor, **Then** they are sent to sign in first.

### US-8 — A Community Manager keeps the profiles of ordinary members — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a community manager on the page of an ordinary member, whether they sign in or not, **When** it opens, **Then** they are offered the same Edit profile action and page the person would get, and no checklist.
2. **Given** a community manager's save, **When** the profile is read, **Then** it shows the new values, is no more claimed or active than it was, and nothing marks the edit as theirs.
3. **Given** a superuser, another holder of a shipped role or the community manager's own profile, **When** a community manager opens or posts to its editing page, **Then** no edit action was offered, they are refused and nothing changes.
4. **Given** an editing page a community manager has open, **When** the person becomes a superuser or takes a shipped role before the save, **Then** the save is refused.
5. **Given** a Data Curator, a Developer, a superuser or a former community manager, **When** they ask for someone else's editing page, **Then** they are refused.

### US-9 — A user links their ORCID iD — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person with no linked iD on Your identity, **When** it opens, **Then** it explains what the iD is for, offers signing in to ORCID and registering for one, and has no field to type an iD.
2. **Given** they sign in to ORCID from Your identity or the connections page, **When** ORCID sends them back, **Then** the account is linked, the iD is on their profile and in every credit that reads it, and they are back where they started.
3. **Given** an unclaimed profile holds that iD, **When** they link it, **Then** the account is linked to them, nothing is claimed, and the iD stays on the unclaimed profile.
4. **Given** a claimed profile of someone else holds the iD, the ORCID account is linked to another account, or another iD is already linked to theirs, **When** they link, **Then** it is refused with a message and nothing changes.
5. **Given** an iD on their profile they never proved, **When** they link the same iD, **Then** it is kept as proved. **When** they link a different one, **Then** it replaces it.
6. **Given** a linked iD, **When** they unlink it on the connections page, **Then** the iD leaves their profile. **Given** it is their only way to sign in, **Then** unlinking is refused.
7. **Given** a portal with no ORCID application, **When** Your identity opens, **Then** it says ORCID cannot be linked here and offers no sign-in.

### US-10 — A user adds their other identifiers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person with none, **When** Your identity opens, **Then** it shows one empty row of a type, ResearcherID or ISNI, and a value, with a way to add a row, never more rows than types.
2. **Given** valid values, **When** they save, **Then** both are on the profile, an ISNI stored without spaces and both in upper case.
3. **Given** a value not in its type's format, a value any other contributor holds in either spelling, a second row of one type, or a row with only a type or only a value, **When** they save, **Then** it is refused on that row and nothing is saved. A row with neither is ignored.
4. **Given** a changed or removed row, **When** they save, **Then** the profile holds the new value or no longer holds it, and identifiers of other types are untouched.

### US-11 — A user sees how they sign in and the emails they hold — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a signed-in person, **When** they open the Account Center, **Then** its menu lists Your identity. **Given** a visitor, **Then** the page sends them to sign in.
2. **Given** a person with or without a password, **When** Your identity opens, **Then** signing in with email and password is listed as set, leading to change it, or as not set, with how they sign in instead and a way to set one.
3. **Given** accounts of other providers, **When** the page opens, **Then** each is listed with its provider, leading to the connections page.
4. **Given** several email addresses, **When** the page opens, **Then** each is listed, primary first, saying whether it is primary and confirmed and, for a confirmed one, which of the person's organisations its domain is at, leading to the email page.

### US-12 — A developer's portal keeps people in step with ORCID — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** an ORCID identifier added to a person or changed, **When** the transaction commits, **Then** a fetch of the ORCID record is queued.
2. **Given** a fetched record, **When** it is applied, **Then** it fills the person's name only when it is blank, and records the fetch's date and success.
3. **Given** a failed fetch, **When** it ends, **Then** the person records that it failed and why. **Given** a 429 that names a wait, **Then** the fetch is retried after it.
4. **Given** a migrated portal, **When** its schedule is read, **Then** a weekly task refreshes people whose record was never fetched or is older than seven days, and a portal's changed or disabled schedule is kept.

### US-13 — A developer adapts a person's page and editing form — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a portal's subclass of `PersonProfileForm` named under `person` in `FAIRDM_PROFILE_FORMS`, **When** anyone edits a person, **Then** that form is used. **Given** no entry, **Then** the shipped form is.
2. **Given** a portal template that extends a person's page, **When** it overrides one of its `overview.` blocks, **Then** that card changes and the rest render as shipped.


### US-14 — A user reads a person's statistics

Issue: https://github.com/FAIR-DM/fairdm/issues/406

A reader wants to see what a person has contributed over time and in which roles, and who they have worked with.

**Acceptance scenarios**

1. **Given** a person, **When** anyone opens their Statistics tab, **Then** it shows what they have contributed over time and in which roles, and who they have worked with.
2. **Given** a person credited on records the viewer may not see, **When** they read the tab, **Then** every figure is taken only over records they may see.
3. **Given** a reader who wants one field plotted against another, or views, downloads or citations, **When** they read the tab, **Then** none is offered: those are left to an addon.
4. **Given** the tab built, **When** a person's page opens, **Then** a Statistics tab is among its tabs, and US-5 scenario 8 no longer holds for it.

## Behaviour

### The records

- `Contributor` (`fairdm/contrib/contributors/models.py`): `uuid` (`ShortUUIDField`, prefix `c`, not editable), `image`, `name`, `alternative_names`, `profile`, `links`, `lang` (ISO 639-1, `validate_iso_639_1_language_codes`), `config` (a general store whose contents no spec defines yet), `added`, `modified`, and the fetch fields `last_synced`, `synced_data`, `sync_status` and `sync_error`. A contributor has no location of its own: a person's location is their primary organisation's.
- `Person(PreferencesMixin, AbstractUser, Contributor)` is `AUTH_USER_MODEL`. It has no `username`; it signs in by `email`, which is unique case-insensitively (`unique_person_email_ci`, with the field's own `unique=True` kept for `auth.W004`). `is_claimed` is the only stored claim value. `UserManager.create_unclaimed()` makes a ghost. `can_sign_in()` is active and either claimed or signed in once; `can_reset_password()` lets a reset reach only such an account or one with a password.
- `PersonQuerySet` (composed onto `UserManager` with `from_queryset`): `real()`, `active()`, `ghost()`, `invited()`, `claimed()`, `inactive()`, `unclaimed()` and `for_cards()`. `Person.account_state` returns an `AccountState`; the two follow the same precedence.
- `ContributorIdentifier`: a `type` from the contributor collection of the identifier types vocabulary and a `value`. One per type per contributor, and a value unique across every identifier table. A person's default identifier is ORCID (`get_default_identifier()`).

### The person's page

- `/contributor/<uuid>/`, drawn by the `Overview` plugin with `contributors/overview/person.html`, in the overview page anatomy of FS-009. Open to everyone, including the page of a ghost or an inactive account. Its tabs are Overview, then Projects and Datasets (FS-008) and the record tabs of FS-013 and FS-014.
- Header: photo or initials, the claim badge, the portal roles held (none for an inactive account), the name with the ORCID link marked authenticated when the person has a linked ORCID account, and the primary organisation, its location and the person's languages in the active language. A primary organisation is named only from a verified affiliation that has not ended.
- Actions: share, the person's metadata in other formats (FS-019), the API address (FS-020), Edit profile for whoever `is_editable_by` accepts, and Contact on anyone else's page. Claiming, contacting, publications, the fieldwork map and recent activity are shown as not available yet.
- Figures: public projects and datasets credited, linked to their tabs, and the year the account was claimed or "no account". Content: biography, a projects card and a datasets card (five each, projects in progress first, then most recently updated), the roles card, publications and map. Side: checklist, identifiers (each linked to its resolver where its type has one, and the portal ID to copy), links named by site, affiliations, collaborators, recent activity. Which credits count is FS-008's rule.
- The People page (`/community/people/`, `PersonListView`) lists `Person.objects.real().active()` on the same cards, so a deactivated account is left out, as it is from the API's list of people. A deactivated account keeps its name on the records it is credited on. `PersonFilter` offers the name search and three toolbar dropdowns: City (part of the name of the city of an organisation the person is affiliated with), Country (a country code, drawn with django-mvp-forms' `CountrySelect`) and Affiliation (organisations chosen through the organisation search, carried in the address by their `uuid`, never their database id). It offers no filter on account state, so a visitor cannot list staff or deactivated accounts.

### Editing

- `Update` (`plugins/update.py`) is an extra view of `Overview` at `/contributor/<uuid>/update/`. Its `check` calls `is_editable_by(user)` on every request, GET and POST. `Person.is_editable_by` is true for the person themselves while their account is active, and for an active holder of the Community Manager role while `can_sign_in()` is false. Nobody else, superusers included, edits a person in the portal (docs/adr/0024-the-right-to-edit-a-profile-is-asked-of-the-record.md).
- `PersonProfileForm` (`forms/profile.py`): `image` (JPEG, PNG or WebP within `MAX_IMAGE_UPLOAD_BYTES`), `first_name`, `last_name`, `name`, `alternative_names` and `links` typed one per line (`LinesField`, blanks and repeats dropped), `profile`, `lang` (a choice over ISO 639-1 named in the reader's language). Links are `https://` only, at most three, and more already stored are kept. A model error on a field the form lacks is shown on the form.
- A save returns to the overview with a success message. Checklist items link to `…/update/#id_<field>`.

### Identifiers and Your identity

- `Identifying` (`services/identifying.py`) is the one place a person's identifiers are read and linked. `FORMATS` names ResearcherID (`[A-Z]{1,3}-[0-9]{4}-[0-9]{4}`) and ISNI (`[0-9]{15}[0-9X]`), from `PERSON_IDENTIFIER_TYPES` in `fairdm/core/vocabularies.py`. `normalise()` upper-cases and removes spaces. `holder_of()` searches every identifier model, an ISNI without its spaces.
- allauth's `social_account_added` and `social_account_removed` call `link_orcid_on_connect` and `unlink_orcid_on_disconnect`. `SocialAccountAdapter.guard_connect` handles a signed-in person's connect; an ORCID sign-up keeps the claim path of FS-006. An iD is shown as linked on Your identity only when the account is linked and the profile holds its iD (`Identifying.orcid()`).
- Your identity: `/account-center/identity/` (`onboarding:identity`, `IdentityView`), signed-in only, listed in `AccountCenterMenu` under Identity. Email, password and connections are allauth's pages under `/account-center/`. FairDM wraps the ORCID login and callback so a portal without an ORCID application answers 404 there. Which organisations a confirmed email is at uses `Organization.has_email_at` (FS-005).

### ORCID records

- `ContributorIdentifier.dispatch_sync_task` queues `sync_contributor_identifier` after a create, or an update of `value` or `type`. `apply_orcid_record` fills a blank name and given and family names. `record_fetch()` and `record_failed_fetch()` are the only writers of the fetch fields. A profile whose name is withheld (FS-006) never receives fetched data.
- `seed_refresh_task` creates "Refresh profiles from ORCID and ROR" (`refresh_all_contributors`, Mondays 03:00 in `TIME_ZONE`, up to 100 identifiers a run) on migrate, only when missing. The ROR half is FS-005's.

### Administration

`UserAdmin` registered for `Person`: account, profile and fetch fields on one screen, inlines for email addresses, affiliations and identifiers, `ClaimedStatusFilter` reading `is_claimed` and `is_active`, the derived account state in the list, import and export of people (`PersonResource` finds a row's person by `uuid`, or by ORCID iD alone when the row has one, and refuses a row whose person is claimed), and the invitation and merge actions and duplicate candidates of FS-006. `get_readonly_fields` adds `email`, and `AccountEmailInline` refuses adding, changing and deleting addresses, for a user who is not a superuser on a person whose `holds_an_account()` is true, because a password reset goes to that address.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A person is the account.** One row means a researcher's credit and identity never need reconciling, and claiming has one row to claim.
- **The account state is derived, never stored.** Three stored fields already decide it; a stored copy would drift. "Banned" became "inactive", which is what the flag means.
- **Privacy settings became a general configuration store**, because nothing enforced them. What it holds is left to a later spec.
- **A profile has one maintainer**: the person while their account is active, the community managers otherwise. Portal Administrators and superusers get no editing right in the portal; the administration interface keeps theirs.
- **The right to edit is a method on the record**, not a Django permission, because it depends on the profile's state.
- **A person's page shows public projects and datasets only, to every viewer**, so it reads the same to the person as to a visitor.
- **An ORCID iD is never typed.** It is linked by signing in to ORCID, a signed-in person's link never claims another profile, and unlinking takes the iD off.
- **ResearcherID and ISNI are named in FairDM's own code**, as the published person collection has no ISNI.
- **ORCID fills only a blank name**, so a person's own edits stand.

## Out of scope

- Organisations, their pages, editing, members, managers and the ROR half of fetching: FS-005.
- Signing up, the setting-up steps (including the identifiers step and its confirm rows), claiming a credited profile, merging, withholding a name and the review page: FS-006.
- Crediting a person on a record, which records count on their page and the Projects and Datasets tabs: FS-008.
- The portal roles themselves: FS-003. The overview page anatomy: FS-009. Metadata formats: FS-019. People in the API: FS-020. Development data: FS-024.
- A person's position or job title at an institution, search by expertise, and a ranking score.

## Code

- `fairdm/contrib/contributors/models.py` (`Contributor`, `Person`, `ContributorIdentifier`), `managers.py`, `choices.py` (`AccountState`, `SyncStatus`, `IdentifierLookup`), `validators.py`, `profiles.py`
- `fairdm/contrib/contributors/plugins/overview.py`, `plugins/update.py`, `plugins/person.py`, `templates/contributors/overview/person.html`, `views/person.py`
- `fairdm/contrib/contributors/forms/profile.py`, `services/identifying.py`, `signals.py`, `adapters.py`, `views/orcid.py`, `tasks.py`, `receivers.py`, `admin.py`
- `fairdm/contrib/onboarding/views.py` (`IdentityView`), `menus.py`, `templates/cotton/onboarding/orcid_panel.html`, `orcid_body.html`
- `fairdm/conf/settings/auth.py` (`AUTH_USER_MODEL`, `FAIRDM_PROFILE_FORMS`), `fairdm/conf/urls.py`, `fairdm/core/vocabularies.py`
- Docs: `docs/users/your-identity.md`, `docs/users/account/`, `docs/framework/reference/people-and-accounts/`, `docs/framework/guides/accounts-and-profiles.md`
