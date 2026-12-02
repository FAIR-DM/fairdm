# Feature Specification: Review profile claims, organisation requests and invitation answers

**Feature Branch**: `048-community-review`

**Created**: 2026-12-01

**Status**: Draft

**Goals**: G4: contributions can be recorded and revised against any object in the core model.
G8: portal roles and their permissions ship with the framework, so running a portal is a standard
job rather than a bespoke setup. G21: a portal supports the research community around it, not only
its data.

**Roadmap**: none. No roadmap item covers what a community manager decides.

**Input**: A community manager has one page for the decisions only a person can make: name-only
profile claims, with both sides' ORCID iD, organizations, emails and credits side by side;
requests to manage an organization nobody manages; and answers to invitations, where the name is
withheld or kept. A confirmed email at the domain of an organization the profile is credited at is
shown as evidence, never as a decision. The screens and decisions come from an accepted prototype
(https://github.com/FAIR-DM/fairdm/issues/779).

## Clarifications

### Session 2026-12-01

- Q: Who may open the page and decide what is on it? → A: A person holding the Community Manager
  portal role, as the portal already decides who holds a role: an active member of the role's
  group. A superuser or a holder of another portal role gets no right from that alone, the same
  rule that already decides who may edit a profile nobody can sign in to.
- Q: What does a claimant learn, and how? → A: They are emailed once the claim is decided. An
  approval tells them the profile is now part of theirs. A decline tells them so, with the
  community manager's reason when one was given. The reason is not required.
- Q: What does a person who asked to manage an organization learn? → A: The outcome shows where
  they manage organizations, as "Take control of an organisation's page and manage its people"
  (https://github.com/FAIR-DM/fairdm/issues/787) already lists it. They are not emailed: that
  feature leaves emailing the outcome out, and this one follows it.
- Q: What does withholding a name do? → A: The profile keeps every credit, but no page of the
  portal and no metadata it produces names the person: not their name, other names, biography,
  links or personal identifiers. That covers record pages, the profile's own page, lists and
  search, the record's citation and citation downloads, the API, and the metadata a publication
  addon submits to register a DOI. The name is kept in the portal's own data, so the decision can
  be undone later.
- Q: What about a DOI registered before the name was withheld? → A: The portal does not register
  DOIs itself. Metadata it produces from then on leaves the name out, so the next update a
  publication addon sends carries that. Changing metadata already held by the DOI registry is
  outside the portal and outside this feature.
- Q: What does "Dealt with" do for a person who said the profile isn't them? → A: It records that a
  community manager has seen the answer and takes it off the page. The profile and its credits are
  not changed: correcting who is credited is done on the record, by the people who manage it.
- Q: Which of the profile's credits does the community manager see? → A: The ones the portal's
  visibility rules already let them see, as a profile page lists them. A credit on a record they
  may not open is not named.
- Q: What happens when two community managers decide the same request? → A: The first decision
  stands. The second is told it was already decided, and nothing changes.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A community manager decides a profile claimed by name only (Priority: P1)

A person setting up their account said that an unclaimed profile matching their name is theirs.
Nothing but the name links them, so a community manager decides. The community manager opens
"Requests to review" from the Community menu. Each claim waiting shows the claimant and the
profile side by side: each side's ORCID iD, organizations and emails, the records the profile is
credited on listed by kind, and the comment the claimant left. When the claimant has a confirmed
email at the domain of an organization the profile is credited at, the claim shows it as evidence
in its own titled alert. The community manager joins the profile to the claimant's, or declines the
claim with a reason for the claimant. Either way the claimant is emailed the outcome.

**Why this priority**: Every name-only claim waits on this decision. Until somebody makes it, the
person has two profiles and their earlier work is credited to a profile they cannot use.

**Independent Test**: Load the development data. Sign in as the community manager and open the
page. Join one claim and check the claimant's profile now holds the other profile's credits,
identifiers and affiliations and the other profile is gone. Decline another with a reason and check
the claimant receives an email that carries it.

**Acceptance Scenarios**:

1. **Given** a name-only claim waiting for review, **When** a community manager opens the page,
   **Then** the claim shows the claimant and the profile side by side, each with its ORCID iD,
   organizations and emails, the profile's credits listed by kind, and the claimant's comment.
2. **Given** a claimant with a confirmed email at the domain of an organization the profile is
   credited at, **When** the claim is shown, **Then** that email and organization are shown as
   evidence, and the claim still waits for the community manager's decision.
3. **Given** a claimant whose confirmed emails match no organization the profile is credited at,
   **When** the claim is shown, **Then** no such alert is shown.
4. **Given** a waiting claim, **When** the community manager joins it, **Then** the profile's
   credits, identifiers, affiliations and emails move to the claimant's profile, the claimed
   profile is removed, the claim is recorded as approved with who decided it and when, and the
   claim leaves the page.
5. **Given** a waiting claim, **When** the community manager declines it with or without a reason,
   **Then** the claim is recorded as declined with who decided it, when and the reason, the profile
   is left as it was, and the claim leaves the page.
6. **Given** a claim just decided, **When** the decision is saved, **Then** the claimant is emailed
   the outcome, and a decline carries the reason when one was given.
7. **Given** a claim on a profile that somebody can now sign in to, because it was claimed another
   way since, **When** the community manager tries to join it, **Then** nothing is joined, the
   community manager is told why, and the claim can only be declined.
8. **Given** a claim whose profile has been removed since it was made, **When** it is shown,
   **Then** it shows the profile's name as it was when claimed, and it can only be declined.
9. **Given** a profile credited on a record the community manager may not open, **When** its
   credits are listed, **Then** that record is not named.
10. **Given** nothing of a kind is waiting, **When** the page is opened, **Then** that part of the
    page says nothing is waiting, and each part shows how many it holds.

---

### User Story 2 - A community manager decides who manages an organization nobody manages (Priority: P2)

A person asked to manage an organization's page that has no managers, and none of their confirmed
emails is at its domains, so the request came to a community manager. On the same page the
community manager sees the person, the organization, the position they gave and their note, and
approves or declines it.

**Why this priority**: An organization with no managers has nobody else who can decide, so its
requests wait here until a community manager does. It follows the claims because fewer people
meet it.

**Independent Test**: Load the development data. Make a request to manage an organization with no
managers as a person with no email at its domains. Sign in as the community manager, approve it,
and check the person now manages the organization and their request reads as approved where they
manage organizations.

**Acceptance Scenarios**:

1. **Given** a request to manage an organization that is waiting for a community manager, **When**
   the community manager opens the page, **Then** it shows the person, the organization, their
   position, their note and that no email of theirs is at its domains.
2. **Given** a waiting request, **When** the community manager approves it, **Then** the person
   becomes the organization's owner when it has no owner and an administrator otherwise, the
   request is recorded as approved with who decided it and when, and it leaves the page.
3. **Given** a waiting request, **When** the community manager declines it, **Then** the request
   is recorded as declined with who decided it and when, the person gains nothing, and it leaves
   the page.
4. **Given** a request waiting for the organization's own managers, **When** the community manager
   opens the page, **Then** it is not listed.
5. **Given** a request for an organization that gained a manager after it was made, **When** the
   community manager approves it, **Then** the person is made an administrator, never a second
   owner.

---

### User Story 3 - A community manager acts on a person's answer to an invitation (Priority: P2)

A person credited before they joined answered their invitation by saying the profile isn't them,
or by asking not to be listed, with a reason and a note. The community manager sees each answer
with who credited the profile, when it was answered, the reason and the note. For a person who asked
not to be listed, the community manager withholds their name or keeps the profile as it is. For a
person who said it isn't them, the community manager marks the answer as dealt with.

**Why this priority**: A person who asked not to be named is waiting on the portal to stop naming
them. It shares P2 with organization requests because the answers are fewer than the claims.

**Independent Test**: Load the development data. Sign in as the community manager and withhold
the name of the person who asked not to be listed. Then check, as a visitor, that the record they
are credited on, their profile page, the record's citation and its metadata export no longer name
them, and that the credit is still there.

**Acceptance Scenarios**:

1. **Given** an invitation answered and not yet reviewed, **When** the community manager opens the
   page, **Then** the answer shows the profile, what was answered, who credited the profile, when
   it was answered, the reason given and the note.
2. **Given** a person who asked not to be listed, **When** the community manager withholds their
   name, **Then** no page of the portal and no metadata it produces names them, their other names,
   biography, links or personal identifiers, their credits remain on every record, the answer is
   recorded as reviewed with who reviewed it, and it leaves the page.
3. **Given** a withheld name, **When** a record the person is credited on is cited, downloaded as a
   citation, read through the API or exported as metadata for a DOI, **Then** the credit is there
   without the name.
4. **Given** a withheld name, **When** the people list or the portal's search is used with that
   name, **Then** the profile is not found by it.
5. **Given** a person who asked not to be listed, **When** the community manager keeps the profile
   as it is, **Then** nothing about the profile changes, the answer is recorded as reviewed with who
   reviewed it, and it leaves the page.
6. **Given** a person who said the profile isn't them, **When** the community manager marks it as
   dealt with, **Then** the answer is recorded as reviewed with who reviewed it, the profile is not
   changed, and it leaves the page.
7. **Given** a withheld name, **When** the portal's own data is read, **Then** the name and the rest
   of the profile are still held, so the decision can be undone.
8. **Given** an invitation that was answered by setting up an account, **When** the page is opened,
   **Then** it is not listed.

### Edge Cases

- A person without the Community Manager role, a superuser in no group or a holder of another
  portal role, opens the page's address: they are refused, and the Community menu does not offer
  the page to them. An inactive account holding the role is refused too, as the portal already
  treats every role.
- A visitor who is not signed in opens the page's address: they are sent to sign in first.
- Two community managers decide the same item: the first decision stands, the second is told it is
  already decided, and nothing changes.
- Joining a claim is refused when the profile has been claimed another way, deactivated or removed
  since the claim was made: the join service checks this under a lock at the moment of joining, so a
  profile somebody can sign in to is never folded into another account.
- An empty value on the page (no ORCID iD, no organizations, no comment, no position) shows an em
  dash or is left out, never "None".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The portal MUST offer holders of the Community Manager role a "Requests to review"
  page, reached from the Community menu, and MUST refuse it to everyone else. (US1, US2, US3)
- **FR-002**: The page MUST list every name-only profile claim waiting for review, every request to
  manage an organization waiting for a community manager, and every invitation answered by "it isn't
  me" or "don't list me" and not yet reviewed, each kind in its own part with a count. (US1, US2,
  US3)
- **FR-003**: Each claim MUST show the claimant and the profile side by side with their ORCID iDs,
  organizations and emails, the profile's credits listed by kind with the credits-by-kind component
  built for "Is this you?", and the claimant's comment. (US1)
- **FR-004**: Each claim MUST show, as evidence and never as a decision, every confirmed email of
  the claimant's at the domain of an organization the profile is credited at. (US1)
- **FR-005**: Joining a claim MUST move the profile into the claimant's through the service that
  already joins a credited profile to an account, which refuses when somebody can sign in to the
  profile, when it is deactivated or when it no longer exists, and records the join in the claiming
  log. (US1)
- **FR-006**: Declining a claim MUST record the decline with an optional reason and leave the
  profile unchanged. (US1)
- **FR-007**: Every decided claim MUST record who decided it and when, and the claimant MUST be
  emailed the outcome, with the reason for a decline when one was given. (US1)
- **FR-008**: Approving an organization request MUST give the person the standing "Take control of
  an organisation's page and manage its people" gives an approved request: owner when the
  organization has no owner, administrator otherwise. (US2)
- **FR-009**: Declining an organization request MUST record the decline, who made it and when, and
  give the person nothing. (US2)
- **FR-010**: Withholding a name MUST keep every credit while stopping every page of the portal and
  every piece of metadata it produces from naming the person or showing their other names,
  biography, links or personal identifiers. (US3)
- **FR-011**: Withholding a name MUST keep the person's details in the portal's own data. (US3)
- **FR-012**: Keeping a profile as it is, and marking a "not me" answer dealt with, MUST record the
  answer as reviewed with who reviewed it and change nothing else. (US3)
- **FR-013**: A decision on an item already decided MUST change nothing and tell the community
  manager so. (US1, US2, US3)
- **FR-014**: The page MUST be ported from the accepted prototype's review screen, with its rows
  drawn by the portal's shared row component. (US1, US2, US3)

### Key Entities

- **Profile claim** (from "Is this you?", https://github.com/FAIR-DM/fairdm/issues/790): a
  person's claim that an unclaimed profile is theirs. This feature reads the name-only ones waiting
  for review and records the decision, who made it, when and the reason.
- **Organization request** (from https://github.com/FAIR-DM/fairdm/issues/787): a request to manage
  an organization's page. This feature decides the ones that go to a community manager, which the
  organization's own managers cannot decide.
- **Invitation** (from https://github.com/FAIR-DM/fairdm/issues/791): an invitation to a credited
  profile and its answer. This feature records that an answer was reviewed and by whom.
- **Person** (existing): gains a way to say its name is withheld at the person's request.
- **Contribution** (existing): unchanged. Its credits stay when a name is withheld.

## Boundary

- Making a profile claim, and the "Your profile is in review" note on the claimant's home page,
  belong to "Is this you?" (https://github.com/FAIR-DM/fairdm/issues/790) and "Set up a profile in
  six steps after joining" (https://github.com/FAIR-DM/fairdm/issues/784). Whether a declined
  profile is offered to the claimant again is decided there.
- Making an organization request, and listing its outcome to the person who made it, belong to
  "Take control of an organisation's page and manage its people"
  (https://github.com/FAIR-DM/fairdm/issues/787). Requests that go to an organization's own
  managers are decided there.
- Sending an invitation and answering it belong to "Answer an invitation to a credited profile"
  (https://github.com/FAIR-DM/fairdm/issues/791).
- Showing a withheld name again needs a screen neither the prototype nor `main` has. It is outside
  this feature: the name is kept so it can be added later.
- Correcting who is credited on a record, after a person says a credit isn't them, is done on the
  record by the people who manage it, and is unchanged.
- Changing metadata already held by a DOI registry is outside the portal.
- Emailing a person the outcome of an organization request is not part of this feature.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every decision only a person can make about claims, organizations nobody manages and
  invitation answers is reachable from one page, with no use of the Django admin.
- **SC-002**: A community manager can decide a name-only claim from what the page shows, without
  opening another page.
- **SC-003**: Every decided claim reaches its claimant by email, and none is decided twice.
- **SC-004**: Once a name is withheld, no page, citation, API response or metadata export of the
  portal carries it, and no credit is lost.
- **SC-005**: Nobody without the Community Manager role can see the page or decide anything on it.
- **SC-006**: The page matches its prototype screen at phone and desktop width.

## Assumptions

- A confirmed email is one allauth has verified, or the account's own email, as the prototype reads
  it. An organization's domains are the ones "Take control of an organisation's page and manage its
  people" already reads.
- The claimant's outcome email goes to their primary email, through the portal's own mail server.
- The development data gives the community manager a name-only claim with a domain email, an
  organization request and two invitation answers, as the prototype's seed does.
