# Feature Specification: Link ORCID and add other personal identifiers

**Feature Branch**: `046-personal-identifiers`

**Created**: 2026-12-01

**Status**: Draft

**Goals**: G15: external identifiers for people, organisations and samples are carried through the
record. G14: dataset metadata is complete enough for a formal-publication addon to submit it
unaided. G6: core records can be created and edited by hand through the portal.

**Roadmap**: none. No roadmap item covers a person giving their own identifiers.

**Input**: https://github.com/FAIR-DM/fairdm/issues/786. A person can link their ORCID iD and add
other identifiers, during setting up and afterwards on a "Your identity" page in the Account
Center. ORCID is linked by signing in to ORCID, never typed. Other identifiers are rows of a type
and a value, with an add button. The types are ResearcherID and ISNI, so there are never more than
two rows. Each value is checked for its type's format and refused when another profile holds it.
ISNI joins the person identifier types. Your identity also lists the ways to sign in and the email
addresses, through allauth's own connections and email pages.

## What exists, and what this specification changes

On `main`:

- A person can connect an ORCID account on allauth's Connected accounts page in the Account Center.
  Connecting it there does not put the ORCID iD on their profile, so it reaches none of their
  credits. Only signing up with ORCID writes the iD to the profile (`SocialAccountAdapter.save_user`).
- `SocialAccountAdapter.pre_social_login` claims an unclaimed profile that holds the ORCID iD on
  every ORCID sign-in, without checking whether a signed-in person is connecting ORCID to their own
  account. A person who connects an iD that an unclaimed profile holds would have that profile
  claimed and the ORCID account connected to it instead of to them.
- A person has no page where they can give their own identifiers. `UserIdentifierForm` in
  `fairdm/contrib/contributors/forms/forms.py` offers the person identifier types but no view uses
  it.
- A contributor holds at most one identifier of each type, and an identifier's value is unique
  across every identifier table, so no two profiles can hold the same one.
- The person identifier types are the published vocabulary's person collection: ORCID iD and
  ResearcherID. ISNI is an identifier type of the vocabulary, but only in its organization and
  contributor collections.
- The ORCID sign-in addresses answer 404 while no ORCID application is configured.
- The Account Center lists Email, Password, Connected accounts and the other pages allauth and
  django-mvp-accounts provide. It has no page that brings a person's identity together.

After this feature:

- The "Personal identifiers" step of setting up a profile (specification 044) shows the person's
  ORCID iD, linked by signing in to ORCID, and their other identifiers as rows of a type and a
  value, ResearcherID and ISNI.
- A new "Your identity" page in the Account Center shows the same ORCID iD and identifier rows,
  plus the person's ways to sign in and their email addresses, each changed on allauth's own pages.
- Linking ORCID from either place puts the iD on the person's profile, and unlinking it takes it
  off. Linking never claims another profile.
- ISNI is offered as a person identifier type alongside ResearcherID.
- The confirm step shows the ORCID iD and the other identifiers, and the home page's list of what
  is left includes linking an ORCID iD.

## Boundary

- **The setting-up frame**, the other steps, "Finish later", the home page's panel and the confirm
  step belong to specification 044 (https://github.com/FAIR-DM/fairdm/issues/784). This feature
  fills the "Personal identifiers" step, adds the confirm step's ORCID iD and other identifiers
  rows, and adds linking an ORCID iD to the home page's list of what is left.
- **Signing up with ORCID**, sending a new account to the steps and recording how the person joined
  belong to https://github.com/FAIR-DM/fairdm/issues/789. The existing ORCID sign-up keeps working
  as it does on `main`.
- **"Is this you?"**, and the notice on Your identity that profiles in the portal are credited to
  the person's ORCID iD or one of their emails, belong to
  https://github.com/FAIR-DM/fairdm/issues/790. That notice leads to the "Is this you?" step, which
  does not exist until that work is delivered. A profile that already holds the ORCID iD a person
  links is left where it is for that step to offer.
- **Where the person works** belongs to specification 045
  (https://github.com/FAIR-DM/fairdm/issues/785). Your identity reads its rule for which
  organizations an email's domain shows a person works at.
- **Changing how a person signs in and their email addresses.** Unlinking an account, setting or
  changing a password, and adding, confirming and removing emails stay on allauth's own pages, as
  on `main`. Your identity lists them and leads there.
- **Other ways to sign in.** Institution sign-in, GitHub and the like are allauth providers a portal
  turns on in its settings. This feature ships none of them. Your identity lists any the portal has
  turned on and the person has connected.
- **ISNI in the published person collection.** The person collection is published in the
  vocabularies repository, which this build does not change. The portal offers ISNI to people from
  its own code (D1). Adding ISNI to the published collection is a later decision.
- **Other identifier types.** Wikidata is not offered: an item about a person is not an identifier
  publishers put in metadata. Scopus Author ID is not offered until portals ask for it.
- **A person's identifiers on the editing page or a profile's Contributors tab.** Neither offers
  them on `main`, and this feature adds them to neither.

## Clarifications

### Session 2026-12-01

- Q: Where does the list of identifier types offered to a person come from, since the published
  person collection has no ISNI? → A: From the portal's own code, which names ResearcherID and ISNI
  as the types a person may give beside their ORCID iD. Recorded in `decisions.md` D1.
- Q: What happens when a signed-in person links an ORCID iD that an unclaimed profile already
  holds? → A: The ORCID account is linked to the person's own account and nothing is claimed. The
  iD stays on the unclaimed profile, which "Is this you?" offers once it is delivered. Recorded in
  `decisions.md` D2.
- Q: What happens when the ORCID iD is held by a claimed profile, or the ORCID account is already
  linked to another account? → A: Linking is refused with a message, and nothing changes. Recorded
  in `decisions.md` D3.
- Q: What happens to an ORCID iD already on the person's profile that they never proved, such as
  one an administrator or an import wrote? → A: Linking the same iD proves it. Linking a different
  one replaces it. Until they link, the step shows the iD as not linked. Recorded in
  `decisions.md` D4.
- Q: Does unlinking ORCID take the iD off the profile? → A: Yes. The profile carries an ORCID iD the
  person has proved, and no other. Recorded in `decisions.md` D5.
- Q: How is an ISNI stored, given it is often written in groups of four? → A: Without spaces, as
  the portal's identifier filter already expects. A value typed with spaces is accepted, and an
  ISNI another profile holds is found whichever way either was written. Recorded in
  `decisions.md` D6.
- Q: Does saving the identifier rows touch identifiers of other types the profile holds? → A: No.
  Only ResearcherID and ISNI are changed by the rows. Recorded in `decisions.md` D7.
- Q: What does the step show on a portal with no ORCID application configured? → A: It says ORCID
  cannot be linked on this portal and offers no sign-in, and the other identifiers work as usual.
  Recorded in `decisions.md` D8.
- Q: When does the step count as answered? → A: When the person continues, whether or not they
  linked or added anything. Skipping records it as skipped, as specification 044 sets out. The home
  page's list keeps linking an ORCID iD as left until one is linked. Recorded in `decisions.md` D9.

- Q: What happens when a person who has an ORCID account linked connects a second one with another
  iD? → A: Connecting it is refused with a message, and nothing changes. Recorded in
  `decisions.md` D16.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person links their ORCID iD (Priority: P1)

A signed-in person, while setting up or afterwards on Your identity, signs in to ORCID to prove the
iD is theirs. The iD then goes on their profile, and into every credit that reads it. They can
unlink it again from the connections page.

**Why this priority**: the ORCID iD is the identifier every DOI the portal publishes carries for a
person, and on `main` a person who connects ORCID after joining never gets it on their profile.

**Independent Test**: sign in as a person with no ORCID iD. Link ORCID from the step and from Your
identity, and check the profile's ORCID identifier, the step, the confirm step and the home page's
list. Repeat with an iD an unclaimed profile holds, an iD a claimed profile holds, a profile that
holds an unproved iD, and a portal with no ORCID application. Unlink, and check the identifier is
gone.

**Acceptance Scenarios**:

1. **Given** a person with no linked ORCID iD on the step or on Your identity, **When** the page
   opens, **Then** it explains what the iD is for and offers to sign in to ORCID to link it, with a
   way to register for one, and offers no field to type an iD.
2. **Given** the person signs in to ORCID from the step, **When** ORCID sends them back, **Then**
   the ORCID account is linked to their account, the iD is on their profile, and they are back on
   the step, which shows the iD as linked with its ORCID address.
3. **Given** the person signs in to ORCID from Your identity, **When** ORCID sends them back,
   **Then** the same happens and they are back on Your identity.
4. **Given** an unclaimed profile already holds the iD the person links, **When** ORCID sends them
   back, **Then** the ORCID account is linked to the person's own account, the unclaimed profile is
   not claimed and keeps the iD, and the person is still signed in as themselves.
5. **Given** a claimed profile other than the person's holds the iD, or the ORCID account is
   already linked to another account, **When** ORCID sends them back, **Then** linking is refused
   with a message and nothing changes.
6. **Given** the person's profile holds an ORCID iD they have not proved, **When** they open the
   step, **Then** it is shown as not linked. **And** linking the same iD keeps it, and linking a
   different one replaces it.
7. **Given** a linked ORCID iD, **When** the person opens Your identity, **Then** it shows the iD
   with its ORCID address and when it was linked, and leads to the connections page to unlink it.
8. **Given** a linked ORCID iD, **When** the person unlinks it on the connections page, **Then** the
   iD is taken off their profile, and the step and Your identity offer to link one again.
9. **Given** a portal with no ORCID application configured, **When** the step or Your identity
   opens, **Then** it says ORCID cannot be linked on this portal and offers no sign-in.
10. **Given** a person setting up, **When** they reach the confirm step, **Then** it shows their
    ORCID iD, or that none is linked, with a way to change it that opens the step and returns to
    the confirm step.
11. **Given** a person who has started setting up and has no linked ORCID iD, **When** they open
    the home page, **Then** linking an ORCID iD is listed as left, leading to the step. **And** once
    it is linked it is no longer listed.

### User Story 2 - A person adds their other identifiers (Priority: P2)

A signed-in person, while setting up or afterwards on Your identity, adds their ResearcherID or
ISNI as rows of a type and a value, changes one, or removes one, and saves.

**Why this priority**: other identifiers improve a person's credits beside the ORCID iD, and some
people have one without an ORCID iD, but the portal can credit a person without them.

**Independent Test**: sign in as a person with no identifiers. On the step add a ResearcherID and an
ISNI, then on Your identity change one and remove the other. Try a malformed value, a value another
profile holds, the same type twice, and a row with only a type or only a value. Check the
profile's identifiers after each save, and that an identifier of another type on the profile is
untouched.

**Acceptance Scenarios**:

1. **Given** a person with no other identifiers, **When** the step or Your identity opens, **Then**
   it shows one empty row of a type chosen from ResearcherID and ISNI and a value, and a way to add
   another row.
2. **Given** rows for both types, **When** the person looks for a way to add a row, **Then** none is
   offered: there are never more rows than types.
3. **Given** a ResearcherID and an ISNI in their formats, **When** the person saves, **Then** both
   are on their profile, and the rows show them when the page opens again.
4. **Given** a value not in its type's format, **When** the person saves, **Then** it is refused
   with a message on that row naming the format, nothing is saved, and what they entered is kept.
5. **Given** a value another profile holds, a person's or an organization's, **When** the person
   saves, **Then** it is refused with a message on that row and nothing is saved. **And** an ISNI is
   found held whether either was written with spaces or without.
6. **Given** two rows of the same type, **When** the person saves, **Then** it is refused with a
   message on the second row and nothing is saved.
7. **Given** a row with a type and no value, or a value and no type, **When** the person saves,
   **Then** it is refused with a message on that row. **And** a row with neither is ignored.
8. **Given** a saved identifier, **When** the person changes its value or removes its row and saves,
   **Then** the profile holds the new value, or no longer holds it.
9. **Given** a profile holding an identifier of a type the rows do not offer, **When** the person
   saves the rows, **Then** that identifier is unchanged.
10. **Given** a person setting up, **When** they continue from the step, **Then** the rows are saved
    and setting up moves on. **And** skipping saves nothing from the rows.
11. **Given** a person setting up, **When** they reach the confirm step, **Then** it shows each of
    their other identifiers with its type, or an em dash when there are none, with a way to change
    them that opens the step and returns to the confirm step.

### User Story 3 - A person sees how they sign in and the emails they hold (Priority: P3)

A signed-in person opens Your identity from the Account Center to see, in one place, how they sign
in and which email addresses the portal holds for them, and goes from there to allauth's own pages
to change them.

**Why this priority**: the page is where a person checks their identity after setting up, but each
change it leads to is already possible on allauth's pages on `main`.

**Independent Test**: sign in as a person with a password, a linked ORCID account and two emails,
one confirmed and at the domain of one of their organizations. Open Your identity from the Account
Center menu and check the ways to sign in, the emails and where each link leads. Repeat as a person
with no password.

**Acceptance Scenarios**:

1. **Given** a signed-in person, **When** they open the Account Center, **Then** its menu lists
   Your identity, and it opens the page. **And** a visitor who is not signed in is sent to sign in.
2. **Given** a person with a password, **When** Your identity opens, **Then** signing in with email
   and password is listed as set, leading to the page that changes the password.
3. **Given** a person with no password, **When** Your identity opens, **Then** it says they have no
   password and how they sign in instead, leading to the page that sets one.
4. **Given** a person with accounts of other providers linked, **When** Your identity opens,
   **Then** each is listed with its provider, leading to the connections page to unlink it.
5. **Given** a person's email addresses, **When** Your identity opens, **Then** each is listed,
   primary first, showing whether it is primary and whether it is confirmed, and naming the
   organizations among the person's own whose domain it is at. **And** the list leads to allauth's
   email page to add, confirm or change them.

### Edge Cases

Each one below about what `main` already does was checked against the code on `main` (see
`research.md`, "Assumptions checked").

- **Connecting ORCID on the connections page** rather than from the step or Your identity puts the
  iD on the profile all the same, since linking is the same allauth connect wherever it starts.
- **Signing up with ORCID** keeps working as on `main`: the iD is written to the new profile, or an
  unclaimed profile that holds it is adopted. The guard in D2 applies only to a signed-in person
  connecting ORCID to their account.
- **An identifier's value is unique across every identifier table** on `main`
  (`AbstractIdentifier.clean`), so the refusal in US2 scenario 5 covers an organization's ISNI too.
- **One identifier of each type per contributor** is a database rule on `main`, which is why two
  rows of one type are refused before saving rather than failing on it.
- **A new or changed ORCID identifier queues a fetch of the ORCID record** on `main`
  (`ContributorIdentifier.dispatch_sync_task`), which fills the person's name only when it is blank.
  Linking therefore fills no name the person has given. ResearcherID and ISNI fetch nothing.
- **Allauth refuses to unlink a person's only linked account** when they have no password or no
  confirmed email, so a person who joined with ORCID and set no password cannot be left unable to
  sign in. The ORCID iD then stays linked and on the profile.
- **Allauth refuses to link an account already linked to another account**, with a message of its
  own, before anything reaches the profile (US1 scenario 5).
- **A person's profile readiness list** on their profile page leads to the connections page for the
  ORCID iD on `main`. It keeps working, since linking there now puts the iD on the profile.
- **The ORCID sign-in addresses answer 404** without an ORCID application on `main`
  (`fairdm/contrib/contributors/views/orcid.py`), which is why the step offers no sign-in then (D8).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The "Personal identifiers" step MUST show the person's ORCID iD first and their other
  identifiers under it. It MUST be skippable, and continuing MUST save the identifier rows and
  answer the step. (US1, US2)
- **FR-002**: The Account Center MUST have a Your identity page, listed in its menu and open only
  to a signed-in person, showing the same ORCID iD and identifier rows as the step, plus the
  person's ways to sign in and their email addresses. (US1, US2, US3)
- **FR-003**: The ORCID iD MUST be linked only by signing in to ORCID through allauth's connect,
  which returns the person to the page they started from. No page MAY offer a field to type it.
  (US1)
- **FR-004**: Linking an ORCID account, from any page, MUST put its iD on the person's profile when
  no other profile holds it, and MUST replace an unproved ORCID iD of a different value on their
  profile. (US1)
- **FR-005**: A signed-in person linking an ORCID account MUST never claim, sign in as, or link the
  account to another profile. When an unclaimed profile holds the iD, the account MUST be linked to
  the person and the iD MUST stay on the unclaimed profile. (US1)
- **FR-006**: Linking MUST be refused with a message, changing nothing, when a claimed profile
  other than the person's holds the iD. (US1)
- **FR-007**: Unlinking an ORCID account MUST take its iD off the person's profile. (US1)
- **FR-008**: The ORCID iD MUST be shown as linked only when the person has a linked ORCID account
  and their profile holds its iD, with the iD's ORCID address. On Your identity it MUST also show
  when it was linked and lead to the connections page to unlink it. (US1)
- **FR-009**: When no ORCID application is configured, the step and Your identity MUST say that
  ORCID cannot be linked on the portal and MUST offer no sign-in. (US1)
- **FR-010**: The identifier types a person may give beside their ORCID iD MUST be ResearcherID
  and ISNI, named in the portal's own code. (US2)
- **FR-011**: The other identifiers MUST be rows of a type and a value, added and removed with
  django-mvp's formset rows, starting with one empty row when the person has none, and never more
  rows than there are types. (US2)
- **FR-012**: Saving the rows MUST refuse, with a message on the row and nothing saved: a value
  not in its type's format, a value any other contributor holds, a second row of a type already
  given, and a row with only a type or only a value. A row with neither MUST be ignored. A refused
  form MUST be shown again with what was entered. (US2)
- **FR-013**: A ResearcherID MUST match one to three capital letters, a hyphen, four digits, a
  hyphen and a four-digit year. An ISNI MUST be fifteen digits followed by a digit or X, with or
  without a space between groups of four, and MUST be stored without spaces. Both MUST be accepted
  in lower or upper case and stored in upper case. (US2)
- **FR-014**: Saving the rows MUST leave the profile holding exactly the ResearcherID and ISNI the
  rows give, and MUST NOT change identifiers of any other type. (US2)
- **FR-015**: The confirm step MUST show the ORCID iD, or that none is linked, and the other
  identifiers with their types, or an em dash when there are none. Each MUST have a way to change it
  that opens the step and returns to the confirm step on saving. (US1, US2)
- **FR-016**: The home page's list of what is left in setting up MUST include linking an ORCID iD,
  leading to the step, for as long as the person has none linked. (US1)
- **FR-017**: Your identity MUST list signing in with email and password, set or not, leading to
  the page that changes or sets the password, and each other linked account with its provider,
  leading to the connections page. (US3)
- **FR-018**: Your identity MUST list the person's email addresses, primary first, each showing
  whether it is primary, whether it is confirmed, and which of the person's organizations its
  domain shows they work at, by specification 045's domain rule. It MUST lead to allauth's email
  page. (US3)
- **FR-019**: Every action on the step and on Your identity MUST act only on the signed-in person's
  own profile. (US1, US2)
- **FR-020**: Forms MUST mark required fields as required, explain the others in help text, and
  never label a field as optional. Messages MUST be the portal's own dismissible messages. (US1,
  US2)
- **FR-021**: The step and Your identity MUST be usable with the keyboard alone and meet WCAG 2.2
  AA, each error announced with its row. The ORCID iD's address MUST open ORCID's page. (US1, US2,
  US3)
- **FR-022**: The user documentation MUST describe linking an ORCID iD, adding other identifiers,
  and the Your identity page. The developer documentation MUST say which identifier types a person
  is offered and how other ways to sign in appear on Your identity. (US1, US2, US3)

### Key Entities

- **Contributor identifier** (existing): one of a profile's identifiers, with its type and value.
  A person's ORCID iD, ResearcherID and ISNI are each one.
- **Social account** (allauth's, existing): a linked ORCID account, or an account of another
  provider the portal has turned on. Proves the ORCID iD.
- **Email address** (allauth's, existing): read to list a person's emails and whether each is
  confirmed.
- **Person identifier types** (new, in code): ResearcherID and ISNI, the types offered beside the
  ORCID iD.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person who links ORCID from any page has the iD on their profile, and in every
  credit that reads it, with no step but signing in to ORCID.
- **SC-002**: No ORCID iD reaches a person's profile without the person having signed in to ORCID
  with it, through any page this feature adds.
- **SC-003**: No linking of an ORCID account by a signed-in person claims, or moves them onto,
  another profile.
- **SC-004**: No two profiles ever hold the same ResearcherID or ISNI through these pages, however
  the value is typed.
- **SC-005**: A person reaches every part of their identity (ORCID iD, other identifiers, ways to
  sign in and email addresses) from one page in the Account Center.
- **SC-006**: The "Personal identifiers" step and Your identity on `main` match the prototype's
  screens at 390 and 1280 pixels wide, for `regular.user@example.com` on a fresh seed.

## Assumptions

- The prototype on the `prototype-onboarding` branch is the agreed look. Its templates and styles
  for this step and page are ported, not redrawn, with one ORCID panel shared by both
  (`planning-notes.md`).
- Specification 044 builds the setting-up frame this step sits in and is built first.
  Specification 045 builds the domain rule Your identity reads, and is built before this one.
- An ORCID application with credentials is configured on a portal that offers linking, as it
  already must be for signing in with ORCID on `main`.
