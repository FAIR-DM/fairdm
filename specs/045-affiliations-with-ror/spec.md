# Feature Specification: Add, end and remove the organisations you work at, with ROR

**Feature Branch**: `045-affiliations-with-ror`

**Created**: 2026-12-01

**Status**: Draft

**Goals**: G15: external identifiers for people, organisations and samples are carried through the
record. G14: dataset metadata is complete enough for a formal-publication addon to submit it
unaided. G6: core records can be created and edited by hand through the portal.

**Roadmap**: none. No roadmap item covers how a person records where they work.

**Input**: https://github.com/FAIR-DM/fairdm/issues/785. A person can say where they work, during
setting up and afterwards. The organization picker from the Contributors tab is open on the page:
the portal's organizations from the start, what ROR finds that the portal does not hold marked as
new, and a name neither knows added by name. Picking one asks for a department, the dates the
person started and stopped there as partial dates, and whether it is their primary affiliation.
The person's organizations are listed as contributor rows, with a menu to make one primary, mark
it ended or remove it. Organizations on their ORCID record are offered first. An affiliation is
confirmed at once when the person has a confirmed email at the organization's domain or the
organization has no managers, and otherwise waits for its managers.

## What exists, and what this specification changes

On `main` a person has no way to say where they work:

- Their editing page leaves affiliations out on purpose (specification 020, FR-010).
- The Request to join button on an organization's page does nothing yet.
- Affiliations are added by an administrator in the control room, or by a contributor crediting
  someone through the Contributors tab, whose Add a person steps include picking the person's
  affiliation from their ORCID record, the portal's organizations, a ROR search or a new name.

The `Affiliation` record already holds what this feature needs: a type (pending, member,
administrator, owner), a primary flag that only one affiliation per person may carry, and start
and end dates of year, month or day precision. Only a current affiliation of member type or above
counts anywhere a reader sees it, and a primary affiliation that is pending or ended names no
organization.

After this feature:

- The "Where you work" step of setting up a profile (specification 044) lets a person add the
  organizations they work at, through the Contributors tab's picker shown open on the page, with
  the organizations on their ORCID record first and what ROR finds alongside the portal's own.
- Each organization they add asks for a department, Since and Until as partial dates, and whether
  it is their primary affiliation. An organization neither the portal nor ROR knows can be added by
  name, and its kind and city are asked as well. The person becomes its owner.
- The person's organizations are listed above the picker, each with a menu to make it primary,
  mark it ended or remove it.
- A new affiliation counts as membership at once when the person has a confirmed email at one of
  the organization's domains, or when the organization has no managers. Otherwise it is a pending
  request for the managers to decide.
- The step stays open to the person after setting up is finished, and their editing page says
  where their organizations are managed.

## Boundary

- **The setting-up frame**, the other steps, "Finish later", the home page's list of what is left
  and the confirm page belong to specification 044 (https://github.com/FAIR-DM/fairdm/issues/784).
  This feature fills the "Where you work" step and decides when that step counts as answered.
- **Linking an ORCID iD** is https://github.com/FAIR-DM/fairdm/issues/786. This feature reads the
  ORCID iD a person already has and offers what its record lists.
- **Approving a pending request, managing members, handing ownership on and adding an organization
  under a parent** belong to https://github.com/FAIR-DM/fairdm/issues/787, which reuses this
  feature's picker and its way of adding an organization and making its owner.
- **Matching unclaimed profiles to the person** ("Is this you?") is
  https://github.com/FAIR-DM/fairdm/issues/790. It reads the organizations this feature records.
- **A permanent entry for the step in a menu.** Neither the prototype nor `main` has one. After
  setting up, the person reaches the step from their editing page and from the confirm page.
- **Telling the person when managers decide their request.** No message is sent in the prototype
  or on `main`.
- **The affiliation on a record's credit.** A contribution keeps the organization chosen when the
  person was credited. A change made here does not rewrite past credits.

## Clarifications

### Session 2026-12-01

- Q: Who counts as an organization's managers? → A: Its owner and administrators whose
  affiliation has not ended, other than the person adding the affiliation. Recorded in
  `decisions.md` D2.
- Q: Which domains does a confirmed email have to match? → A: The domains ROR lists for the
  organization, matched exactly or as a subdomain. An organization with no ROR ID has none of its
  own and takes those of the organization it is part of, if any. Recorded in `decisions.md` D3.
- Q: Does a pending affiliation appear in the person's own list? → A: Yes. The person sees every
  affiliation they have added, so they can end or remove it. Everywhere else it is absent until a
  manager confirms it, as on `main`. Recorded in `decisions.md` D4.
- Q: May the owner of an organization end or remove their own affiliation to it? → A: No. On
  `main` an ended owner affiliation confers no ownership, so either would leave the page with
  nobody to hand it on. The person is told to hand the organization on first. Recorded in
  `decisions.md` D5.
- Q: What happens to the primary affiliation when the person ends it? → A: It stops being primary,
  and no other is made primary in its place. The person chooses a new one from the menu. Recorded
  in `decisions.md` D6.
- Q: Marking an affiliation ended asks for no date. What is recorded? → A: The current year as
  Until, which the person can make more precise by adding the organization again. Recorded in
  `decisions.md` D7.
- Q: Where is the department kept? → A: With the affiliation, for that person and organization
  only. It is not an organization in the portal. Recorded in `decisions.md` D8.
- Q: How does a person reach the step after setting up? → A: Their editing page says where their
  organizations are managed and links to the step, as it already does for email and sign-ins. This
  changes the last sentence of specification 020's FR-010. Recorded in `decisions.md` D9.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person adds an organization they work at (Priority: P1)

A signed-in person, while setting up or afterwards, finds the organization they work at in the
portal, in ROR, on their ORCID record or by typing its name, says when they started and stopped
there, and adds it. It is then their affiliation, confirmed or waiting for the organization's
managers.

**Why this priority**: an organization goes into a person's credits, with its ROR ID, only once
the person has it as an affiliation, and today they cannot add one themselves.

**Independent Test**: sign in as a person with a linked ORCID iD whose record lists an employment,
and as one without. On the "Where you work" step, add an organization from the ORCID group, one
from the portal, one only ROR finds, and one by name. Check each affiliation's dates, primary flag
and type, the organizations created, and the refusals.

**Acceptance Scenarios**:

1. **Given** a signed-in person on the step, **When** it opens, **Then** the search sits above the
   portal's organizations, listed from the start, and the organizations the person already has are
   not offered.
2. **Given** a person whose profile holds an ORCID iD whose record lists organizations they do not
   have yet, **When** the step opens, **Then** those organizations are listed first, in a group of
   their own.
3. **Given** a person typing a name, **When** the search runs, **Then** the portal's organizations
   are narrowed to those whose name or other names match, and the organizations ROR finds that the
   portal does not hold are listed after them, each marked as new.
4. **Given** a typed name that no listed organization carries, **When** the search runs, **Then**
   the name is offered as a new organization to add by name.
5. **Given** the person picks an organization, **When** the details open in place of the picker,
   **Then** they ask for a department, Since and Until, each a year, a year and month or a full
   date, and whether it is the primary affiliation. **And** an organization picked from the ORCID
   group starts with the dates and department its record holds.
6. **Given** a person with no current affiliation, **When** they add one that has not ended,
   **Then** it becomes their primary affiliation without being asked.
7. **Given** a person who chooses to make the new affiliation primary, **When** they add it,
   **Then** it is primary and their previous primary affiliation is not.
8. **Given** a Since or Until in the future, or an Until before Since, **When** the person adds the
   organization, **Then** it is refused, the error is shown in place and what they entered is kept.
   **And** an Until in the same year as a Since given to the month is accepted.
9. **Given** an organization only ROR finds, **When** the person adds it, **Then** the portal gains
   that organization with its ROR ID and the details ROR gives, and the person's affiliation to it.
   **And** the person does not become its owner.
10. **Given** a name neither the portal nor ROR knows, **When** the person adds it, **Then** they
    are also asked its kind and city, the portal gains that organization, and the person becomes
    its owner.
11. **Given** the person has a confirmed email at one of the organization's domains, or the
    organization has no managers, **When** they add it, **Then** they are a member of it at once.
12. **Given** the organization has managers and the person has no confirmed email at its domains,
    **When** they add it, **Then** the affiliation is a pending request, listed in their own
    organizations and absent from the organization's people and from the person's credits until a
    manager confirms it.
13. **Given** ROR cannot be reached, **When** the person searches, **Then** the portal's
    organizations and the add-by-name choice are still offered. **And** picking an organization
    only ROR held tells the person to try again.
14. **Given** a person setting up who works at no organization, **When** they say so, **Then** the
    step counts as answered and setting up moves on. **And** continuing with no organization and
    without saying so is refused with a message.
15. **Given** a person who has finished setting up, **When** they open their editing page, **Then**
    it says where their organizations are managed and leads to the step, which works as it does
    while setting up. **And** finishing the step returns them to the editing page.

### User Story 2 - A person keeps their organizations up to date (Priority: P2)

A signed-in person looks at the organizations they have, makes a different one their primary
affiliation, marks one they have left as ended, or removes one added by mistake.

**Why this priority**: an affiliation that is wrong or out of date goes into every new credit, and
the person is the one who knows when they move.

**Independent Test**: sign in as a person with three affiliations, one primary, one ended and one
owned. On the step, make another one primary, end one, remove one, and try to end and remove the
owned one. Check the list and the records after each action.

**Acceptance Scenarios**:

1. **Given** a person with affiliations, **When** they open the step, **Then** each organization is
   listed as the portal's contributor row, the primary one marked as such, primary first and then
   current before ended.
2. **Given** a current affiliation that is not primary, **When** the person makes it primary,
   **Then** it is primary and no other is.
3. **Given** a current affiliation, **When** the person marks it ended, **Then** its Until is the
   current year, it is no longer primary, and no other affiliation becomes primary in its place.
4. **Given** an ended affiliation, **When** the person opens its menu, **Then** it offers neither
   making it primary nor ending it, only removing it.
5. **Given** an affiliation, **When** the person removes it, **Then** the affiliation is gone and
   the organization stays in the portal.
6. **Given** an affiliation of owner type, **When** the person tries to end or remove it, **Then**
   it is refused, and the person is told to hand the organization on first.
7. **Given** a request made by one person, **When** another person sends an action for it, **Then**
   nothing changes: a person can only change their own affiliations.

### Edge Cases

Each one below about what `main` already does was checked against the code on `main` (see
`research.md`, "Assumptions checked").

- **A second affiliation to the same organization** is refused on `main` by a unique rule on
  person and organization. The picker never offers an organization the person already has, and an
  ORCID or ROR entry whose ROR ID one of their organizations holds is left out of the list.
- **A ROR organization the portal already holds** under its ROR ID is listed as the portal's own,
  never as new, so picking it never creates a second copy.
- **Only one primary affiliation per person** is enforced on `main` by a database rule, and saving
  a primary affiliation already clears the previous one in the same transaction.
- **A primary affiliation that is still pending** names no organization anywhere a reader sees on
  `main` (`Person.primary_affiliation`), so a new person's pending primary affiliation shows in no
  credit until a manager confirms it.
- **An ended owner affiliation confers no ownership** on `main` (`AffiliationQuerySet.owners`),
  which is why ending one is refused (D5).
- **Ending an affiliation** changes none of the person's existing credits: a contribution keeps
  the organization chosen when it was made.
- **Removing an organization the person added by name** leaves it in the portal, because its owner
  cannot remove their affiliation to it (D5).
- **An organization with no ROR ID** that is part of one with ROR domains takes its parent's
  domains for the email check (D3).
- **A person with no ORCID iD on their profile** gets no ORCID group.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The "Where you work" step MUST show the Contributors tab's organization picker open
  on the page: a search above a list of the portal's organizations shown from the start, leaving out
  the organizations the person already has. (US1)
- **FR-002**: When the person's profile holds an ORCID iD, the picker MUST list first the
  organizations on its ORCID record that the person does not have yet, as a group of their own.
  (US1)
- **FR-003**: A search MUST narrow the portal's organizations by name and other names, list after
  them the active organizations ROR finds that the portal does not hold under their ROR ID, each
  marked as new, and offer a typed name no listed organization carries as a new organization to
  add by name. (US1)
- **FR-004**: When ROR cannot be reached, the picker MUST still list the portal's organizations and
  offer adding by name, and picking an organization only ROR held MUST tell the person to try
  again without adding anything. (US1)
- **FR-005**: Picking an organization MUST show, in place of the picker, a form asking for a
  department, Since and Until as partial dates (a year, a year and month, or a full date), and
  whether it is the primary affiliation. An organization added by name MUST also be asked its kind
  and city. A pick from the ORCID group MUST start with the dates and department its record holds.
  (US1)
- **FR-006**: Neither Since nor Until may be in the future, and Until MUST NOT end before Since
  starts, compared at the precision each was given. A refused form MUST be shown again in place
  with what was entered. (US1)
- **FR-007**: Adding an organization only ROR finds MUST create it in the portal with its ROR ID and
  ROR's details. Adding one by name MUST create it with its name, kind and city, and make the
  person its owner. Both MUST go through one service that FS-047 reuses for adding an organization
  and making its owner. (US1)
- **FR-008**: A new affiliation MUST be of member type when the person has a confirmed email at one
  of the organization's domains or the organization has no managers, and pending otherwise. (US1)
- **FR-009**: A person adding a current affiliation while having no current one MUST get it as
  their primary affiliation. Choosing to make a new affiliation primary MUST make it the only
  primary one. An ended affiliation MUST never be primary. (US1, US2)
- **FR-010**: The department MUST be kept with the affiliation. (US1)
- **FR-011**: While setting up, the person MUST be able to say they work at no organization, which
  answers the step. Continuing with no organization and without saying so MUST be refused with a
  message. Adding an organization later clears the answer. (US1)
- **FR-012**: The person's affiliations MUST be listed above the picker as contributor rows, primary
  first, then current before ended, the primary one marked, each pending and confirmed one alike.
  (US2)
- **FR-013**: Each row's menu MUST offer making a current, non-primary affiliation primary, marking
  a current one ended, and removing any. Marking one ended MUST record the current year as Until
  and clear primary without making another one primary. Removing MUST delete the affiliation and
  leave the organization. (US2)
- **FR-014**: Ending or removing an affiliation of owner type MUST be refused with a message telling
  the person to hand the organization on first. (US2)
- **FR-015**: Every action on the step MUST act only on the signed-in person's own affiliations.
  (US1, US2)
- **FR-016**: The step MUST stay open to the person after setting up is finished. Their editing page
  MUST say where their organizations are managed and link to the step, and the step reached from
  there MUST return them to the editing page when they finish. Affiliations stay off the editing
  page's form, as specification 020 FR-010 requires. (US1, US2)
- **FR-017**: The user documentation MUST describe how a person adds, ends and removes where they
  work, and when an affiliation waits for an organization's managers. (US1, US2)

### Key Entities

- **Affiliation** (existing): a person's membership of an organization, with its type, primary
  flag, Since and Until. Gains the department.
- **Organization** (existing): gains new rows from ROR and by name. Its ROR ID is a contributor
  identifier, as on `main`.
- **Confirmed email** (allauth's, existing): read to decide whether a new affiliation is confirmed
  at once.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person adds an organization ROR lists to their profile, ROR ID included, without
  typing more than part of its name and a year.
- **SC-002**: No search or pick on the step creates a second portal organization for a ROR ID the
  portal already holds.
- **SC-003**: A person with a confirmed email at an organization's domain is its member the moment
  they add it, with no manager involved.
- **SC-004**: No person can change, end or remove another person's affiliation from the step.
- **SC-005**: The "Where you work" step on `main` matches the prototype's screen at 390 and 1280
  pixels wide, for `regular.user@example.com`, with the picker open, the details step for a portal
  organization, and the details step for a new organization.

## Assumptions

- The prototype on the `prototype-onboarding` branch is the agreed look. Its templates and styles
  for this step are ported, not redrawn (`planning-notes.md`).
- Specification 044 builds the setting-up frame this step sits in, and is built first.
- ROR's public API is reachable from the portal in production, as it already is for the
  Contributors tab's ROR search on `main`.
