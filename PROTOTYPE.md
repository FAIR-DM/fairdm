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
4. **Persistent identifiers.** ORCID iD first. ISNI and Wikidata are optional.

Only the name is required. Every other step can be skipped and finished from the home page.

## Seeded accounts

Run `python manage.py seed_onboarding_prototype`. It is safe to run again and removes accounts
made through the join pages. Every password is `password`.

| Account | State |
|---|---|
| `regular.user@example.com` | Amara Okafor. Set up, ORCID and institution linked, owns GFZ's page. Jan Becker waits to be listed as a GFZ member and Mira Schulz asks to manage it. |
| `regular.user2@example.com` | Has only confirmed an email. Signing in goes straight to the name step. Name "Jonas Weber" finds a profile by name, and linking the Jonas Weber ORCID record makes it a strong match. |
| `community-manager.user@example.com` | Has two name-only claims, two organisation requests and two invitation answers to review. |

Profiles credited before their people joined: Lena M. Hoffmann (Lena's ORCID iD, GFZ, two
datasets), L. Hoffmann (TU Berlin, one dataset), Jonas Weber, Sofia Rossi, Chloé Martin
(invited, unanswered), Ingrid Lund (asked not to be listed) and Heinrich Albrecht (said it isn't
him).

## The features

Each is one new way for a person to do something. Build order is top to bottom: each depends on
the ones above it.

### 1. Join with an email or ORCID

A visitor joins with ORCID (recommended) or with an email and password, and confirms the email
with a six-digit code before the account exists. ORCID fills the name and suggests organisations.
ORCID never shares an email, so the portal asks for one after ORCID.

- Screens: http://devserver:8000/join/ · http://devserver:8000/join/orcid/ (the stand-in for
  orcid.org) · the code page after "Send me a code".
- `account-center/signup/` redirects to `/join/`.
- Models: `EmailCode` (code, purpose, expiry after 30 minutes), `LinkedAccount` (provider, uid).
- Depends on: allauth's `EmailAddress`.

### 2. Set up a profile in six steps

After joining, a person is taken through: your name, is this you, where you work, link your
accounts, about you, and check your profile. Only the name is required. "Finish later" goes home,
and the home page shows what's left. "Change" on the check page edits one part and comes straight
back.

- Screens: http://devserver:8000/welcome/name/ (as regular.user2) through
  http://devserver:8000/welcome/check/ and `/welcome/done/`.
- The home page's "Finish setting up" panel: http://devserver:8000/ as regular.user2 after
  entering a name and choosing Finish later.
- Models: `Onboarding` (route, done and skipped steps, completed).
- Middleware: `OnboardingMiddleware` holds an account at the name step until it has a name.
- Template tag: `onboarding_tasks` for the home page panel.

### 3. Find and join the profiles credited to you

The "Is this you?" step lists unclaimed profiles that match, strongest first: an ORCID iD on
both joins at once, a confirmed email the profile was credited under joins at once, a name match
goes to a community manager with a note from the person. "Not me" records the answer so the
profile isn't offered again.

- Screens: http://devserver:8000/welcome/is-this-you/ (join with Lena's ORCID record to see a
  strong and a name-only match).
- Models: `ProfileClaim` (evidence, status, note, the profile's name and credits kept for the
  record after the join).
- Depends on: `merge_persons` in `fairdm/contrib/contributors/services/merge.py`.

### 4. Add where you work, with ROR

Search the portal and the Research Organization Registry together, add the department and dates,
pick a main one, mark one as ended. Organisations on the person's ORCID record are offered with
one button. A research group not in ROR can be added under its parent. An affiliation is listed
at once if the person has a confirmed email at the organisation's domain or the organisation has
no managers, and waits for its managers otherwise.

- Screens: http://devserver:8000/welcome/where-you-work/
- Uses the real ROR API v2.

### 5. Link accounts and identifiers

ORCID, an institution's sign-in, GitHub and extra emails, each confirmed. ISNI and Wikidata as
optional identifiers, checked for shape. The same panel is the "Your identity" page in the
Account Center, so it can be changed after setting up.

- Screens: http://devserver:8000/welcome/accounts/ ·
  http://devserver:8000/account-center/identity/
- Models: `LinkedAccount`, `ContributorIdentifier` (existing).

### 6. Answer an invitation to a profile

A person credited by someone else gets an email with what they were credited on. The page it
opens lets them set up an account on that profile, say it isn't them, or ask not to be listed
(with a reason). Their answer goes to a community manager.

- Screens: http://devserver:8000/join/mailbox/ (every email the prototype "sent") → "The page it
  opens" for Chloé Martin.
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
manages, and invitation answers (withhold the name or keep it).

- Screens: http://devserver:8000/review/requests/ as community-manager.

### Smaller changes (no new way for anyone)

- Menu entries: "Manage an organisation" and "Requests to review" in the Community group
  (`fairdm/menus.py`), "Your identity" in the Account Center menu (`onboarding/menus.py`).
- The home page's getting-started block (`fairdm/templates/fairdm/dashboard.html`).
- The sign-up redirect in `fairdm/conf/urls.py`.

## The shared pieces

| Pattern | Where | Becomes |
|---|---|---|
| A row: mark or avatar, name, meta line, actions at the end | `ob-row` in `partials/identity.html:38,45,60,81`, `organizations/manage.html:11,28`, `organizations/managers.html:13,26,47,72`, `join/mailbox.html:13,21`, `review/requests.html:51,74`, `welcome/about.html:14`, `welcome/profiles.html:17`, `welcome/affiliations.html:18,64` | daisyUI list rows through daisy-cotton's list component. Check it before writing CSS. Built by feature 2, reused by all. |
| "Why we ask" line under a field | `ob-why` in `partials/identity.html:25,78,126`, `organizations/new.html:17`, `organizations/manage.html:48`, `organizations/take_control.html:31`, `welcome/name.html:53,67,73`, `welcome/profiles.html:47`, `welcome/affiliations.html:88,121` | The form field's help text with a "Why we ask" prefix, through the crispy daisyUI field template. Feature 2. |
| Organisation search (portal plus ROR, htmx) | `OrganizationSearch` view, `partials/org_results.html`, used in `organizations/new.html:15`, `organizations/manage.html:47`, `welcome/affiliations.html:87` | One Cotton component with a `mode` attribute. Feature 4 builds it, 7 reuses it. |
| Email code confirmation | `c-form.otp` in `partials/identity.html:106`, `join/code.html:13`; `EmailCode` | allauth's own email verification by code (`ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED`). Feature 1. |
| A record's credits listed by kind | `ob-credit-list` in `emails/invitation.html:18`, `join/invitation.html:12`, `review/requests.html:25`, `welcome/profiles.html:29,77,81`; `services.credits_of` | A Cotton component taking a contributor. Feature 3 builds it, 6 and 8 reuse it. |
| Organisation initials mark | `ob-org-mark` in `partials/org_results.html:25,40`, `organizations/manage.html:12`, `welcome/affiliations.html:19,65` | The existing contributor avatar for organisations. Feature 4. |
| Matching profiles to a person | `services.candidates_for`, `name_match`, `names_of` | Extend `fairdm/contrib/contributors/services/matching.py`, which already scores duplicates. Feature 3. |
| Joining a profile | `services.join_profile` | `fairdm/contrib/contributors/services/claiming.py`, which has `claim_via_orcid`, `claim_via_email` and `claim_via_token`. Feature 3. |
| ORCID and ROR records | `services.ORCID_RECORDS` (faked), `ror_search`, `ror_record`, `shape_ror` | allauth's ORCID provider and `fairdm/contrib/contributors/tasks.py` (`apply_orcid_record`, `apply_ror_record`). Features 1 and 4. |

## Duplication to remove

- `handle_identity_post` (`views.py:787`) serves both the accounts step and the identity page
  through one partial. Keep it as one view the step embeds.
- `AffiliationsStep.post` and `NewOrganization.post` both create an organisation and make its
  owner. One service.
- Inline `style=` attributes across the templates stand in for spacing utilities.
- `OrganizationSearch` renders three modes from one template with branches. One component.

## The look

Port these, never redraw them from `main`'s components.

| File | What it makes | Feature that ports it |
|---|---|---|
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` | The setting-up frame, steps, fields, rows, the summary grid, the faked ORCID page | 2 (frame, fields, rows), 1 (ORCID page is not ported), 4 (results) |
| `templates/onboarding/welcome/base.html` | The setting-up frame: logo bar, Finish later, steps that link, progress on a phone | 2 |
| `templates/onboarding/welcome/name.html` | Name in parts with a live citation preview | 2 |
| `templates/onboarding/welcome/profiles.html` | "Is this you?" cards | 3 |
| `templates/onboarding/welcome/affiliations.html`, `partials/org_results.html` | Organisation rows with a Change menu, search, the new-organisation dialog | 4 |
| `templates/onboarding/partials/identity.html`, `identity/identity.html`, `welcome/accounts.html` | Linked accounts, emails, identifiers | 5 |
| `templates/onboarding/welcome/about.html`, `check.html`, `done.html` | About you, the check page, the finish | 2 |
| `templates/onboarding/join/*.html`, `emails/invitation.html` | Join, code, invitation pages | 1 and 6 |
| `templates/onboarding/organizations/*.html` | Manage, take control, new organisation, people | 7 |
| `templates/onboarding/review/requests.html` | The review page | 8 |
| `fairdm/templates/fairdm/dashboard.html` (getting-started block) | "Finish setting up" panel | 2 |

Screens for the parity checks, at 390 and 1280 pixels wide, on a fresh seed:

| Screen | Address | Signed in as |
|---|---|---|
| Join | /join/ | nobody |
| Code | /join/code/ after "Send me a code" | nobody |
| Name | /welcome/name/ | regular.user2 |
| Is this you? | /welcome/is-this-you/ | regular.user2 after the name Jonas Weber |
| Where you work | /welcome/where-you-work/ | regular.user |
| Link your accounts | /welcome/accounts/ | regular.user |
| About you | /welcome/about-you/ | regular.user |
| Check your profile | /welcome/check/ | regular.user |
| Home with setting up left | / | regular.user2 after Finish later |
| Invitation | /join/mailbox/ → Chloé Martin's page | nobody |
| Your identity | /account-center/identity/ | regular.user |
| Manage an organisation | /manage/organizations/ | regular.user |
| GFZ people | /manage/organizations/ → GFZ | regular.user |
| Take control | /manage/organizations/ → search Potsdam | regular.user |
| Requests to review | /review/requests/ | community-manager.user |

## The data model

| Model | Owns | Feature |
|---|---|---|
| `Onboarding` | One per person: route, done and skipped steps, completed | 2 |
| `EmailCode` | Codes for joining and for confirming another email | 1 (replaced by allauth's codes) |
| `LinkedAccount` | ORCID, institution and GitHub links | 1 and 5 (allauth's `SocialAccount` in the rebuild) |
| `ProfileClaim` | A name-only claim waiting for review, and the record of every join | 3 |
| `OrganizationRequest` | A request to manage an organisation | 7 |
| `Invitation` | An invitation to a credited profile and its answer | 6 |

Existing models used as they are: `Person`, `Organization`, `Affiliation` (its `type` holds
pending, member, admin and owner), `ContributorIdentifier`, `Contribution`, allauth's
`EmailAddress`.

## Decisions and design rules

From the issue, made on my own while building:

- Only the name is required. A portal that publishes DOIs can't credit a person without one, and
  everything else improves the record but doesn't block it.
- ORCID is the recommended way in, never the only one. Not every contributor has an iD.
- The email is confirmed before the account exists, so a profile credited to that email can be
  joined safely.
- A strong match (ORCID iD or a confirmed email) joins at once. A name match always goes to a
  person, with the claimant's note.
- An affiliation is confirmed by an email at the organisation's domain, from ROR's domain list.
- Taking control of an organisation goes to its managers if it has any, and to a community
  manager if not, unless the person's email is at its domain.
- Every optional field says why it is asked.

## Faked or skipped

| What | How the prototype fakes it | Feature that does it properly |
|---|---|---|
| ORCID sign-in | A stand-in authorise page with four made-up records | 1 (allauth's ORCID provider, which the repo already configures) |
| Institution sign-in | A dialog that picks one of three institutions | 5 (SAML through eduGAIN, or left out) |
| GitHub sign-in | A dialog that takes a username | 5 (allauth's GitHub provider) |
| Sending email | Every email is listed at /join/mailbox/ and codes show on the page | 1 and 6 |
| Telling a claimant the outcome | Not sent | 3 and 8 |
| Withholding a name in published DOIs | Only the portal's pages change | 8 |

## What it replaces

- The allauth sign-up page at `account-center/signup/`, which asks for an email and password
  only. Nothing is dropped.
- The token claim pages in `fairdm/contrib/contributors/views/claiming.py`. An invitation
  replaces the claim token. The views and their templates go; the service stays and gains the
  name-match path.
- `find_duplicate_candidates` in `services/matching.py` is extended rather than replaced.
