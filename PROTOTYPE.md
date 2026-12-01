# Prototype: joining a portal and setting up a profile

Branch `prototype-onboarding`, served at http://devserver:8000. The issue that records it:
https://github.com/FAIR-DM/fairdm/issues/779

This branch is never merged. It is the reference the specifications and plans read.

## What it is for

A FairDM portal publishes data under DOIs, and every DOI carries the names, ORCID iDs and
organisations of the people credited. So the portal needs four things from a person who joins,
and nothing else to start:

1. **A name in parts.** Given and family names, because a citation is "Family, G.", and DataCite
   metadata has `givenName` and `familyName`. A single-name option, because some people have one.
2. **One profile per person.** People are often credited before they join. Joining has to find
   those profiles (by ORCID iD, then by a confirmed email, then by name) and join them to the
   new account, so the portal never has two of anyone.
3. **Where they work, with a ROR ID.** Organisations go into credits as `affiliation` with a ROR
   identifier. An affiliation is confirmed by an email at the organisation's domain or by its
   managers.
4. **Persistent identifiers.** ORCID iD first, proved by signing in to ORCID. ResearcherID and
   ISNI are optional.

Only the name is required. Every other step can be skipped and finished from the home page.

## The build

Agreed with Sam on 2026-12-01. The numbered features below are the prototype's own split. They
are built as five new features and two pieces of work on existing ones, in this order:

| Order | Work | Issue | Prototype feature |
|---|---|---|---|
| 1 | FS-044: Set up a profile in six steps after joining | https://github.com/FAIR-DM/fairdm/issues/784 | 2 |
| 2 | FS-045: Add, end and remove the organisations you work at, with ROR | https://github.com/FAIR-DM/fairdm/issues/785 | 4 |
| 3 | FS-046: Link ORCID and add other personal identifiers | https://github.com/FAIR-DM/fairdm/issues/786 | 5 |
| 4 | Joining through allauth, with https://github.com/FAIR-DM/fairdm/issues/634 | https://github.com/FAIR-DM/fairdm/issues/789 | 1 |
| 5 | FS-047: Take control of an organisation's page and manage its people | https://github.com/FAIR-DM/fairdm/issues/787 | 7 |
| 6 | "Is this you?" and invitations, with https://github.com/FAIR-DM/fairdm/issues/747 | https://github.com/FAIR-DM/fairdm/issues/790, https://github.com/FAIR-DM/fairdm/issues/791 | 3, 6 |
| 7 | FS-048: Review profile claims, organisation requests and invitation answers | https://github.com/FAIR-DM/fairdm/issues/788 | 8 |

Joining and "Is this you?" with invitations change ways that already exist (sign-up, and the
profile-claiming specification FS-010), so they are not new specifications: each is one pull
request that edits FS-010. FS-044 builds the shared rows, crispy forms, the image widget and the
formset rows. FS-045 builds the organisation picker, which FS-047 reuses. Row 6 builds the
credits-by-kind component, which FS-048 reuses.

No other repository changes in this build. daisy-cotton and django-mvp-forms stay as they are,
and the two changes the prototype wanted from them are filed for Sam to decide later.

## Seeded accounts

Run `python manage.py seed_onboarding_prototype`. It is safe to run again and removes accounts
made by signing up. Every password is `password`. It turns on the portal's `allow_signup`
switch, names the site so allauth's emails say "FairDM Demo", and emails Chloé Martin's
invitation. Every email goes to Mailpit at http://devmail.jennings.top:8025

| Account | State |
|---|---|
| `regular.user@example.com` | Amara Okafor. Set up, ORCID and institution linked, owns GFZ's page. Jan Becker waits to be listed as a GFZ member and Mira Schulz asks to manage it. |
| `regular.user2@example.com` | Has only confirmed an email. Signing in goes straight to the name step. Name "Jonas Weber" finds a profile by name, and linking the Jonas Weber ORCID record makes it a strong match. |
| `community-manager.user@example.com` | Has a name-only claim, an organisation request and two invitation answers to review. Sofia Rossi-Bianchi's claim shows her confirmed ethz.ch address, since the profile is credited at ETH Zurich. |

Profiles credited before their people joined: Lena M. Hoffmann (Lena's ORCID iD, GFZ, two
datasets), L. Hoffmann (TU Berlin, one dataset), Jonas Weber, Sofia Rossi, Chloé Martin
(invited, unanswered), Ingrid Lund (asked not to be listed) and Heinrich Albrecht (said it isn't
him).

## The features

Each is one new way for a person to do something. Build order is top to bottom: each depends on
the ones above it.

### 1. Join with an email or ORCID

Joining is allauth's, with nothing custom on the authentication side. A visitor signs up on
allauth's sign-up page with an email and password, or with ORCID through allauth's social
sign-in. allauth confirms the email with a code (`ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED`)
before the account can be used. ORCID never shares an email, so allauth's social sign-up form
asks for one, and it is confirmed with the same code.

What FairDM adds, all through allauth's hooks:

- `AccountAdapter.get_signup_redirect_url` sends a new account to the onboarding steps.
- `AccountAdapter.new_user` and the sign-up form's `validate_unique_email` let someone sign up
  with an email a profile was credited under: the sign-up becomes that profile, and allauth's
  code plus FairDM's existing `claim_via_email` mark it claimed once the email is confirmed.
- The existing `SocialAccountAdapter` adopts a profile that already holds the ORCID iD, and
  `populate_user` fills the name from the ORCID record.
- `user_signed_up` and `social_account_added` receivers record how the person joined, put a
  linked ORCID iD on the profile, and keep the record of a profile taken over at sign-up.

- Screens: http://devserver:8000/account-center/signup/ · the ORCID button on it · allauth's
  code page after signing up.
- Settings: in `config/settings.py` under "Signing-up prototype".
- Depends on: allauth's `EmailAddress`, `SocialAccount`, the `orcid` provider.

### 2. Onboarding in six steps

After joining, a person is taken through: your name, where you work, personal identifiers, is
this you, about you, and confirm. Where you work and the ORCID iD come before "Is this you?", so
it has more to match on. Only the name is required. "Finish later" goes home, and the home page
shows what's left. "Change" on the confirm page edits one part and comes straight back. Confirm
goes straight to the dashboard.

The frame is full screen: the logo top left on the page's own background, no header bar. The
run of steps stays on the background, and everything of the step, from "Step n of 6" to its
buttons, sits in one card. The step's parts are sections split by a rule, never cards inside the
card. Back has a back arrow and Continue a forward arrow on every step. Messages are
django-mvp's (`c-mvp.messages`), which hide themselves and can be dismissed.

The confirm page shows only what everyone will see: name, other names, organisations by name,
ORCID iD ("Not linked" when there is none), other identifiers and about you. The records credited
on are not listed: there can be dozens and none of them can be changed here. An empty value is an
em dash, never "None" or "Nothing yet". Emails and ways to sign in are on Your identity, not here.

The name step asks for the name in parts, with "Why we ask" as an info alert, "What should we
call you?" for how others on the portal see the person, and other names published under as
given and family name rows with an "Add a name" button.

- Screens: http://devserver:8000/welcome/name/ (as regular.user2) through
  http://devserver:8000/welcome/confirm/.
- The home page's "Finish onboarding" panel: http://devserver:8000/ as regular.user2 after
  entering a name and choosing Finish later. It sits at the top of the sidebar (at the top of the
  page on a phone) with the progress bar, and lists only what's left. A profile waiting for a
  community manager is a separate "Your profile is in review" note, not a task.
- Models: `Onboarding` (route, done and skipped steps, completed).
- Middleware: `OnboardingMiddleware` holds an account at the name step until it has a name.
- Template tag: `onboarding_tasks` for the home page panel.

### 3. Find and join the profiles credited to you

The "Is this you?" step lists unclaimed profiles that match as selectable cards
(django-mvp-forms `CardSelectMultiple`), strongest evidence first and, within that, profiles
credited at one of the person's organisations first. Each card holds the contributor row the
portal uses everywhere (`c-contributor.item`: avatar, name, the organisation underneath), with
badges beneath it for how it matched: "Exact match" or "Loose match" for a name, "ORCID iD match"
or "Email match", and "Same organisation" when it is credited at one of the person's. The
organisation is the profile's main one, or the one it is most often credited at. Credits are not
listed. The person selects every one that is them.

A profile matched by ORCID iD or by a confirmed email joins at once. One matched by name goes to a
community manager. The intro says so ("We found some unclaimed profiles in the portal that might
be you…") with a Learn more link to the FairDM docs page "How a profile is claimed"
(https://docs.fairdm.org/latest/explanation/how-a-profile-is-claimed.html). Without a linked ORCID
iD, an info alert with a title says linking it skips the check. Under the cards, one comment
("How can a community manager tell these are you?") whose help text says why: no one can claim a
profile without showing it is theirs, which stops fraud and abuse. Profiles not selected record
nothing and are offered again later.

Names match when they are the same after folding accents and case, or when the family names are
within one letter of each other (Hoffman and Hoffmann) and the given names agree: the same first
name, or one side only an initial. Two different written-out first names never match. A profile
found at sign-up itself (by the ORCID iD signed in with,
or the email signed up with) is already the account by the time this step shows: the step then
offers what's left, such as a name match.

- Screens: http://devserver:8000/welcome/is-this-you/ (sign up as "Lena Hoffman", one n: both
  Hoffmann profiles are offered as name matches. Or sign up with Lena's ORCID record: her
  credited profile becomes the account, and "L. Hoffmann" is offered. Or sign in as
  regular.user2, enter Jonas Weber, then link his ORCID record).
- Models: `ProfileClaim` (evidence, status, note, the profile's name and credits kept for the
  record after the join).
- Depends on: `merge_persons` in `fairdm/contrib/contributors/services/merge.py`.

### 4. Add where you work, with ROR

The contributors tab's affiliation picker, as a page section: the search kept at the top and the
portal's organisations listed under it from the start, so nothing moves when the person types.
Portal organisations end in a plus, what ROR finds that the portal doesn't hold is listed with a
New badge, and a name neither knows can be added by name. Picking a row swaps in a short details
step with the tab's own foot. It is a Django form (`AffiliationDetailsForm`) rendered with
crispy: department, Since and Until, and "Make it my main organisation", plus kind and city for a
new organisation. Since and Until are partial dates (django-mvp-forms `PartialDateField` with
`PartialDateInput`: a typed year, then month and day selects), because ORCID records employment
the same way: a year, a year and month, or a full date, with no end date meaning it continues.
Neither date may be in the future, and Until can't be before Since. A form with an error swaps
back in place with what was entered. They are two fields side by side rather than one range: a
range of two three-part dates would be six controls in one join, too wide for a phone, and
django-mvp-forms has no partial-date range. The person's organisations are listed
above as contributor rows, with a menu to make one main, mark one as ended or remove it.
Organisations on the person's ORCID record are listed first under "From your ORCID record". An affiliation is listed
at once if the person has a confirmed email at the organisation's domain or the organisation has
no managers, and waits for its managers otherwise.

- Screens: http://devserver:8000/welcome/where-you-work/
- Uses the real ROR API v2.

### 5. Personal identifiers

The onboarding step shows ORCID on top, linked by signing in to ORCID, never typed. Under it,
other identifiers are rows of a type dropdown and a value, with "Add an identifier", each checked
for its type's format and refused if another profile holds it. There are at most as many rows as
types, so Add stops at two. The types are ResearcherID, which
the portal's vocabulary lists among person identifiers, and ISNI (ISO 27729, which DataCite takes
as a creator's name identifier). Wikidata is not offered: an item about a person is not an
identifier publishers put in metadata. The "Your identity" page in the Account Center has the
same ORCID panel and identifier rows, plus ways to sign in and email addresses, so all of it can
be changed after onboarding.

- Screens: http://devserver:8000/welcome/personal-identifiers/ ·
  http://devserver:8000/account-center/identity/
- Linking ORCID is allauth's connect process (`provider_login_url ... process="connect"`).
  Unlinking is on allauth's connections page, adding and confirming emails on its email page.
  Institution sign-in and GitHub are allauth providers a portal turns on in settings: they then
  show in the list. The panel itself only saves the other identifiers.
- The vocabulary's person identifier collection holds ORCID and ResearcherID only. ISNI is in
  the identifier types but not in that collection; the collection should gain it, and Scopus
  Author ID if portals ask for it.
- Models: allauth's `SocialAccount` and `EmailAddress`, `ContributorIdentifier` (existing).

### 6. Answer an invitation to a profile

A person credited by someone else gets an email with what they were credited on. The page it
opens lets them set up an account on that profile, say it isn't them, or ask not to be listed
(with a reason). Their answer goes to a community manager.

- Screens: Chloé Martin's invitation email in Mailpit → the page its link opens. "Set up an
  account" opens allauth's sign-up with her email filled in and already confirmed (allauth's
  `account_verified_email`), since the invitation reached it.
- Models: `Invitation` (token, profile, email, invited by, answer, objection, note, reviewed).

### 7. Manage an organisation's page

A person who works at an organisation can take control of its page. The route depends on the
evidence: an email at its domain makes them a manager at once when nobody manages it; otherwise
its managers decide; with no managers and no matching email, a community manager decides.
Managers list members, approve people who say they work there, make managers, and the owner hands
ownership on. A new organisation can be added, under a parent.

- Screens: http://devserver:8000/manage/organizations/ (as regular.user) → GFZ → people ·
  search "Potsdam" there to see the request route · "Add an organisation".
- Models: `OrganizationRequest` (evidence, goes to, position, note, status). Membership levels
  use the existing `Affiliation.type` (pending, member, admin, owner).

### 8. Review requests as a community manager

One page for the decisions only a person can make: name-only profile claims (with both sides'
ORCID, affiliations, emails and credits side by side), requests to manage an organisation nobody
manages, and invitation answers (withhold the name or keep it). When the claimant has a confirmed
email at the domain of an organisation the profile is credited at, the claim shows it as a titled
success alert. It doesn't decide the claim: it is evidence the community manager weighs.

- Screens: http://devserver:8000/review/requests/ as community-manager.

### Smaller changes (no new way for anyone)

- Menu entries: "Manage an organisation" and "Requests to review" in the Community group
  (`fairdm/menus.py`), "Your identity" in the Account Center menu (`onboarding/menus.py`).
- The home page's getting-started block (`fairdm/templates/fairdm/dashboard.html`).
- The demo project's allauth settings in `config/settings.py`.

## The shared pieces

| Pattern | Where | Becomes |
|---|---|---|
| A row: mark or avatar, name, meta line, actions at the end | `ob-row` in `partials/identity.html:38,46,65`, `organizations/manage.html:11,28`, `organizations/managers.html:13,26,47,72`, `review/requests.html:59,82` | `c-list` with `c-contributor.row` and its actions slot, as `welcome/affiliations.html` already does. Built by feature 2, reused by all. |
| "Why we ask" | `c-alert variant="info" icon="info"` in `welcome/name.html`; plain help lines `ob-why` elsewhere | daisy-cotton's alert as it is, and the form field's help text. Feature 2. |
| An alert with a title | `c-alert ... class="items-start"` holding daisyUI's title and text pattern (`h2.text-sm.font-semibold` then `p.text-sm`) in `welcome/profiles.html` and `review/requests.html` | Kept in fairdm as the prototype draws it: daisy-cotton is not changed in this build. A `title` prop on daisy-cotton's alert is filed as https://github.com/django-mvp/daisy-cotton/issues/181 and waits for Sam. "Is this you?" and the review page. |
| Fields with a label, an asterisk when required and help text | `AffiliationDetailsForm` rendered with `as_crispy_field`. Hand-built fields remain in `welcome/name.html` ("What should we call you?"), `organizations/new.html`, `take_control.html` and `join/invitation.html`, marked the same way by hand | Django forms rendered with crispy everywhere. Features 2, 6 and 7. |
| A partial date | django-mvp-forms `PartialDateField` and `PartialDateInput`, the script loaded once with the affiliations page | As it is. Feature 4. |
| Organisation picker (portal plus ROR, htmx) | `partials/affiliation_search.html` (the contributors tab's `affiliation_search` markup), `c-contributor.tab.affiliation-results` with new `orcid_label`, `pick_icon` and `ror` context, `c-contributor.tab.pick` with a new `icon` prop, `c-contributor.tab.foot`; `AffiliationsStep.results` and `details` | The contributors tab's own picker, given the onboarding wording and the ROR group. Feature 4. `organizations/new.html` and `manage.html` still use the older `OrganizationSearch` and `partials/org_results.html`, which feature 7 replaces with the same picker. |
| Repeatable rows with an add button | `c-mvp.form.formset layout="tabular"` for other names (`OtherNameFormSet`), links (`LinkFormSet`, at most 3) and identifiers (`IdentifierFormSet`) | django-mvp's formset component as it is. Features 2 and 5. |
| Selectable cards | django-mvp-forms `CardSelectMultiple(columns=1, mark="start")` in `ProfilesForm`, with `partials/candidate_card.html` (the contributor row and the match badges) as each card's description and an empty label | As it is. The widget always draws a name line, so `onboarding.css` hides it when empty. django-mvp-forms is not changed in this build: letting the description stand alone is filed as https://github.com/django-mvp/django-mvp-forms/issues/284 and waits for Sam. "Is this you?". |
| A web address with https:// joined in front | `HttpsInput` and `HttpsField` in `onboarding/forms.py`, `onboarding/widgets/https_input.html` | No widget of its own: a plain `URLField` laid out with crispy's `PrependedText(field, "https://")`, which django-mvp-forms' daisyui template pack already draws (`daisyui/layout/prepended_appended_text.html`). `HttpsInput` and its template go. Setting up (About you). |
| Profile image | django-mvp-forms `ImageInput(aspect_ratio=1, show_input=False, height=9, mask="circle")`, as `PersonProfileForm` uses it | As it is. Feature 2. |
| A record's credits listed by kind | `ob-credit-list` in `join/invitation.html:12` and `review/requests.html:25`; `services.credits_of`. `welcome/profiles.html:47,51` uses the same list for the names of joined and waiting profiles | A Cotton component taking a contributor. Feature 3 builds it, 6 and 8 reuse it. |
| Organisation initials mark | `ob-org-mark` in `partials/org_results.html:25,40`, `organizations/manage.html:12` | The existing contributor avatar for organisations. Feature 7. |
| Matching profiles to a person | `services.candidates_for`, `name_match`, `names_of` | Extend `fairdm/contrib/contributors/services/matching.py`, which already scores duplicates. Feature 3. |
| Joining a profile | `services.join_profile` | `fairdm/contrib/contributors/services/claiming.py`, which has `claim_via_orcid`, `claim_via_email` and `claim_via_token`. Feature 3. |
| ORCID and ROR records | `services.ORCID_RECORDS` (faked, read through allauth's test provider), `ror_search`, `ror_record`, `shape_ror` | allauth's ORCID provider and `fairdm/contrib/contributors/tasks.py` (`apply_orcid_record`, `apply_ror_record`). Features 1 and 4. |

## Duplication to remove

- The accounts step and the identity page draw the ORCID panel twice (`welcome/accounts.html`
  and `partials/identity.html`). One component.
- The home page draws the onboarding panels twice (`partials/dashboard_setup.html`, once for the
  sidebar and once for the top of a phone's page). One copy once the dashboard can order its
  sidebar above the main column on a phone.
- `AffiliationsStep.post` and `NewOrganization.post` both create an organisation and make its
  owner. One service.
- Inline `style=` attributes across the templates stand in for spacing utilities.
- `OrganizationSearch` renders three modes from one template with branches. One component.

## The look

Port these, never redraw them from `main`'s components.

| File | What it makes | Feature that ports it |
|---|---|---|
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` | The onboarding frame, steps, fields, the summary grid, the faked ORCID page | 2 (frame, fields), 1 (ORCID page is not ported) |
| allauth's own sign-up, sign-in and code pages as django-mvp-accounts styles them | Joining | 1 (unchanged) |
| `templates/onboarding/welcome/base.html` | The onboarding frame: logo on the page background, Finish later, steps that link, progress on a phone, django-mvp's messages | 2 |
| `templates/onboarding/welcome/name.html` | Name in parts with a live citation preview, "Why we ask" alert, other names as rows | 2 |
| `templates/onboarding/welcome/profiles.html`, `partials/candidate_card.html` | "Is this you?" selectable cards and one comment | 3 |
| `templates/onboarding/welcome/affiliations.html`, `partials/affiliation_search.html`, `partials/affiliation_details.html` | Your organisations as contributor rows with a menu, the contributors picker open on the page, the details step | 4 |
| `templates/onboarding/partials/identity.html`, `identity/identity.html`, `welcome/accounts.html` | ORCID and identifiers in onboarding; plus ways to sign in and emails on Your identity | 5 |
| `templates/onboarding/welcome/about.html`, `check.html` | About you (profile image, bio, links), the confirm page | 2 |
| `templates/onboarding/join/invitation*.html` | The invitation pages | 6 |
| `templates/onboarding/organizations/*.html` | Manage, take control, new organisation, people | 7 |
| `templates/onboarding/review/requests.html` | The review page | 8 |
| `fairdm/templates/fairdm/dashboard.html` (getting-started blocks), `partials/dashboard_setup.html` | "Finish onboarding" and "Your profile is in review" at the top of the sidebar | 2 |

Screens for the parity checks, at 390 and 1280 pixels wide, on a fresh seed:

| Screen | Address | Signed in as |
|---|---|---|
| Sign up | /account-center/signup/ | nobody |
| Name | /welcome/name/ | regular.user2 |
| Is this you? | /welcome/is-this-you/ | a new sign-up as Lena Hoffman |
| Where you work | /welcome/where-you-work/ | regular.user |
| Personal identifiers | /welcome/personal-identifiers/ | regular.user |
| About you | /welcome/about-you/ | regular.user |
| Confirm | /welcome/confirm/ | regular.user |
| Home with setting up left | / | regular.user2 after Finish later |
| Invitation | Chloé Martin's email in Mailpit → its link | nobody |
| Your identity | /account-center/identity/ | regular.user |
| Manage an organisation | /manage/organizations/ | regular.user |
| GFZ people | /manage/organizations/ → GFZ | regular.user |
| Take control | /manage/organizations/ → search Potsdam | regular.user |
| Requests to review | /review/requests/ | community-manager.user |

## The data model

| Model | Owns | Feature |
|---|---|---|
| `Onboarding` | One per person: route, done and skipped steps, completed | 2 |
| `ProfileClaim` | A name-only claim waiting for review, and the record of every join | 3 |
| `OrganizationRequest` | A request to manage an organisation | 7 |
| `Invitation` | An invitation to a credited profile and its answer | 6 |

Existing models used as they are: `Person`, `Organization`, `Affiliation` (its `type` holds
pending, member, admin and owner), `ContributorIdentifier`, `Contribution`, allauth's
`EmailAddress` and `SocialAccount`. Signing in stores nothing outside allauth.

## Decisions and design rules

Sam's decisions, as on the issue:

- 2026-11-30: Signing up and signing in are allauth's alone: its sign-up page, its email code and its social sign-in for ORCID. FairDM changes them only through settings, forms, templates and adapters. The custom join pages, emailed codes and linked-account records were dropped.
- 2026-11-30: Reuse the portal's components before drawing new ones: the contributors tab's organisation picker, django-mvp's messages and formset rows, and the profile image widget.
- 2026-11-30: "Link your accounts" became "Personal identifiers", with ORCID and other identifiers only. "Check your profile" became "Confirm", which goes straight to the dashboard. The frame has no header bar, and Back and Continue carry arrows.
- 2026-12-01: Where you work and Personal identifiers come before "Is this you?", so it has more to match on.
- 2026-12-01: A family name one letter off still matches ("Lena Hoffman" finds the Hoffmann profiles). Two different written-out given names never match.
- 2026-12-01: Matching profiles are selectable cards, with one comment for the community manager. There is no "decide later".
- 2026-12-01: One card holds each step, with no cards inside it. An empty value shows an em dash.
- 2026-12-01: Confirm shows only what everyone will see. It doesn't list the records credited on, since there can be dozens and none can be changed there.
- 2026-12-01: "Finish onboarding" sits at the top of the home page's sidebar, and at the top of the page on a phone.
- 2026-12-01: The years at an organisation are partial dates (a year, a year and month, or a full date), as ORCID records them.
- 2026-12-01: Forms mark required fields with an asterisk and explain the rest in help text. No label says "(optional)".
- 2026-12-01: No more identifier rows than there are identifier types.
- 2026-12-01: Each "Is this you?" card is the contributor row (avatar, name, organisation) with badges for how it matched. The cards don't list credits. The intro links to the documentation on claiming a profile, and the comment explains that showing a profile is yours stops fraud and abuse.
- 2026-12-01: Link examples never suggest an ORCID address.
- 2026-12-01: A confirmed email at an organisation's domain never replaces the community manager's check on a name-only claim. It is shown to the community manager as evidence.
- 2026-12-01: Accepted as the starting point for the full build. Improvements are made as they come up.

Made while building, and not overruled:

- Only the name is required. A portal that publishes DOIs can't credit a person without one, and
  everything else improves the record but doesn't block it.
- ORCID is the recommended way in, never the only one. Not every contributor has an iD.
- The email is confirmed with allauth's code before the account can be used, so a profile
  credited to that email can be taken over safely.
- A strong match (ORCID iD or a confirmed email) joins at once. A name match always goes to a
  person, with the claimant's note.
- An affiliation is confirmed by an email at the organisation's domain, from ROR's domain list.
- Taking control of an organisation goes to its managers if it has any, and to a community
  manager if not, unless the person's email is at its domain.
- The identifier types offered besides ORCID are ResearcherID and ISNI. Wikidata is not offered:
  an item about a person is not an identifier publishers put in metadata.
- Since and Until are two partial-date fields side by side, not one range. A range of two
  three-part dates would be too wide on a phone, and django-mvp-forms has no partial-date range.

## Faked or skipped

| What | How the prototype fakes it | Feature that does it properly |
|---|---|---|
| ORCID sign-in | allauth's test provider (`dummy`), its page styled as ORCID's, signing in as one of four made-up records | 1 (allauth's ORCID provider with credentials, which the repo already configures) |
| Institution sign-in, GitHub | Not shown: they appear in the list once a portal turns the allauth providers on | 5 (allauth's SAML and GitHub providers) |
| Sending email | Sent for real, to Mailpit | 1 and 6 (the portal's own mail server) |
| Telling a claimant the outcome | Not sent | 3 and 8 |
| Withholding a name in published DOIs | Only the portal's pages change | 8 |

## What it replaces

- Nothing in allauth's sign-up: it stays, with the code confirmation turned on and the adapters
  above.
- The token claim pages in `fairdm/contrib/contributors/views/claiming.py`. An invitation
  replaces the claim token. The views and their templates go; the service stays and gains the
  name-match path.
- `find_duplicate_candidates` in `services/matching.py` is extended rather than replaced.
