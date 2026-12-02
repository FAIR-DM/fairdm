# Feature Specification: Take control of an organisation's page and manage its people

**Feature Branch**: `047-organisation-management`

**Created**: 2026-12-01

**Status**: Draft

**Goals**: G8: portal roles and their permissions ship with the framework, so running a portal is a
standard job rather than a bespoke setup. G15: external identifiers for people, organisations and
samples are carried through the record. G21: a portal supports the research community around it,
not only its data.

**Roadmap**: none. No roadmap item covers who looks after an organization's page.

**Input**: A person who works at an organization can take control of its page and manage who
belongs to it. An email at the organization's domain makes the person a manager at once when
nobody manages it. Otherwise its managers decide, or a community manager when it has none.
Managers list the members, approve people who say they work there, and make managers. The owner
hands ownership on. A new organization can be added, under a parent. Adding an organization and
making its owner is one service, shared with the step that adds where you work. The older
organization search is replaced by the Contributors tab's picker. The screens and decisions come
from an accepted prototype (https://github.com/FAIR-DM/fairdm/issues/779).

## Clarifications

### Session 2026-12-01

- Q: What does "manager" mean against the existing vocabulary? → A: A manager of an organization
  is its owner or one of its administrators with a current affiliation, the people
  `Organization.is_managed_by()` already answers for. "Make a manager" makes a member an
  administrator. No new membership type is added.
- Q: Who becomes the owner when a request is approved or a page is taken over by email? → A: The
  person becomes the owner when the organization has no owner, and an administrator otherwise. A
  person who takes control by email always becomes the owner, because that route is open only when
  nobody manages the organization.
- Q: Can a manager make other managers, or only the owner? → A: Any manager can make a member a
  manager and a manager a member, as the issue and the prototype have it. Only the owner hands
  ownership on. Nobody changes their own standing, and the owner is never made a member or
  removed.
- Q: What happens to a person who is declined as a member or removed? → A: Their affiliation to
  the organization is removed, so it no longer appears on their profile. They can add the
  organization again, which waits for the managers once more.
- Q: How does the person who asked learn the answer? → A: Their requests and the outcome of each
  are listed on the page where they manage organizations. Emailing the outcome is outside this
  feature.
- Q: Who decides a request to manage an organization nobody manages? → A: A community manager. The
  request is recorded and waits here. The page where a community manager reviews it belongs to
  "Review profile claims, organisation requests and invitation answers"
  (https://github.com/FAIR-DM/fairdm/issues/788).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person takes control of an organization's page (Priority: P1)

A researcher at GFZ signs in, opens "Manage an organisation" from the Community menu and searches
for their institute with the same picker the Contributors tab uses: the portal's organizations and
what the Research Organization Registry finds that the portal does not hold. They choose it and
are told how control will be decided for them. If nobody manages it and they have confirmed an
email at one of its domains, they manage it straight away. If it has managers, their request goes
to those managers. If it has none and no email of theirs matches, it goes to a community manager.
Their position there, and a note for whoever decides, travel with the request. The same page lists
the organizations they already manage, with how much is waiting for them in each, and the requests
they have made with where each stands.

**Why this priority**: Without a manager an organization's page has nobody to keep it right and
nobody to confirm who works there. Every other part of this feature starts from somebody holding
the page.

**Independent Test**: Load the development data. Sign in as a person with a confirmed email at an
organization's domain, find that organization with nobody managing it and take control. Repeat for
an organization that has managers, and for one with no managers and no matching email, and check
where each request went.

**Acceptance Scenarios**:

1. **Given** a signed-in person on the page for managing organizations, **When** they search,
   **Then** the results come from the Contributors tab's organization picker: the portal's
   organizations and the registry's organizations the portal does not hold.
2. **Given** a person choosing an organization the registry lists but the portal does not hold,
   **When** they choose it, **Then** it is added to the portal with its registry identifier and
   they are shown how they can take control of it.
3. **Given** an organization nobody manages and a person with a confirmed email at one of its
   domains, **When** they take control, **Then** they become its owner at once, the request is
   recorded as decided by their email, and they are taken to its people.
4. **Given** an organization with no registry identifier that is part of another organization, **When** a person's confirmed email is at one of the parent's domains, **Then**
   it counts as an email at the organization's domain.
5. **Given** an organization with managers, **When** a person asks to manage it, **Then** the
   request waits for those managers, who see the person's position, note and any email of theirs
   at the organization's domains. The email does not decide it.
6. **Given** an organization with no managers and no confirmed email of the person's at its
   domains, **When** they ask to manage it, **Then** the request waits for a community manager.
7. **Given** a person with a request already waiting for an organization, **When** they open it
   again, **Then** they are told when they asked and who it is with, and cannot send a second one.
8. **Given** a person who already manages an organization, **When** they open it from the search,
   **Then** they are told so and led to its people, with no request to send.
9. **Given** a person who manages organizations or has made requests, **When** they open the page
   for managing organizations, **Then** it lists each organization they manage with their standing
   and the number of people and requests waiting for them, and each request they made with its
   status and who it is with or when it was decided.
10. **Given** a person whose administrator or owner affiliation has ended, **When** they open the
    organization, **Then** they are treated as not managing it.
11. **Given** a visitor who is not signed in, **When** they open the page for managing
    organizations, **Then** they are sent to sign in.

---

### User Story 2 - An organization's managers look after its people (Priority: P1)

The owner of GFZ's page opens it from "Manage an organisation", or from "Manage members" in the
organization page's Manage menu. Its people page shows who is waiting for them first: people who
say they work there, each with whether their email is at the organization's domain, and people
asking to manage the page, with their position and note. The managers approve or decline each. The
page then lists the managers and the members. A manager makes a member a manager or a manager a
member, and removes a member. The owner hands ownership to another manager. The groups within the
organization are listed and lead to their own pages.

**Why this priority**: People already wait as pending members today with no page where anyone can
approve them, and a request to manage an organization that has managers is only decided here.

**Independent Test**: Load the development data. Sign in as the owner of an organization with a
pending member and a request to manage it. Approve the member, make them a manager, approve the
request, hand ownership to another manager. Then try the page as an ordinary member.

**Acceptance Scenarios**:

1. **Given** an organization's owner or one of its administrators, **When** they open its page,
   **Then** the Manage menu's action for its members, shown today as not available, works and
   leads to its people.
2. **Given** a manager on the people page, **When** a person waits to be listed as a member,
   **Then** the manager sees whether that person has a confirmed email at the organization's
   domains, and can list them as a member or decline them.
3. **Given** a person listed as a member after waiting, **When** their profile and the
   organization's members are shown, **Then** the affiliation counts as current and verified.
4. **Given** a manager who declines a waiting person, **When** it is saved, **Then** the person's
   affiliation to the organization is removed.
5. **Given** a request to manage the organization waiting for its managers, **When** a manager
   approves it, **Then** the person becomes the owner if the organization has none and an
   administrator otherwise, and the request records who decided it and when. **When** a manager
   declines it, **Then** the request is recorded as declined and the person gains nothing.
6. **Given** a member who has joined the portal, **When** a manager makes them a manager, **Then**
   they become an administrator. **Given** a member who has not joined the portal, **Then** they
   cannot be made a manager.
7. **Given** an administrator, **When** another manager makes them a member, **Then** they keep
   their affiliation and lose the right to manage the page.
8. **Given** a manager, **When** they look at their own row or the owner's, **Then** they cannot
   change its standing or remove it. The owner is never removed or made a member.
9. **Given** the owner and another manager, **When** the owner hands ownership to that manager,
   **Then** the other manager becomes the owner and the former owner stays an administrator, in
   one step. A person with an ended affiliation, a pending one, a profile nobody has joined or a
   deactivated account cannot be made owner.
10. **Given** a manager who removes a member, **When** it is saved, **Then** the member's
    affiliation to the organization is removed.
11. **Given** a community manager, **When** they open any organization's people page, **Then**
    they can do what a manager does there, except hand ownership on.
12. **Given** a signed-in person who neither manages the organization nor holds the Community
    Manager role, **When** they open its people page, **Then** they are refused.
13. **Given** an organization with groups within it, **When** its people page is shown, **Then**
    each group is listed and leads to its own page for taking control.

---

### User Story 3 - A person adds an organization the registry does not list (Priority: P2)

A research group leader whose group is not in the Research Organization Registry adds it to the
portal from the organization search, under the institute it belongs to. They give its name and
kind, and can give its city, website and a description. The parent is chosen with the same picker:
an organization already in the portal or one the registry lists. They become the new
organization's owner and land on its people page.

**Why this priority**: Groups and labs are where many people say they work, and the registry lists
few of them. It follows the first two stories because it is the less common way to come to manage
a page.

**Independent Test**: Sign in, search for a name nobody holds, follow the offer to add it, choose
a registry organization as its parent and save. Check the new organization, its parent and its
owner.

**Acceptance Scenarios**:

1. **Given** a person who searched for a name the portal and the registry do not know, **When**
   they choose to add it, **Then** the form opens with that name filled in.
2. **Given** the form, **When** it is shown, **Then** it points to the registry as the place for a
   university, institute or company, so that its identifier can reach published metadata.
3. **Given** a person who submits a name and a kind, **When** it is saved, **Then** the
   organization exists in the portal and the person is its owner.
4. **Given** a parent chosen from the registry that the portal does not hold, **When** the form is
   saved, **Then** the parent is added to the portal with its registry identifier and the new
   organization is part of it.
5. **Given** a form with no name, an invalid website or no kind, **When** it is submitted,
   **Then** nothing is saved and the form returns with what was entered and the error beside the
   field.
6. **Given** a website typed without its scheme, **When** the form is saved, **Then** it is
   stored as a web address starting `https://`.
7. **Given** an organization added in this story and one added while a person says where they
   work, **When** each is saved, **Then** both are made by the same service and both make the
   person who added them the owner.

### Edge Cases

- The registry does not answer: the search shows the portal's organizations only and says why, as
  the Contributors tab's picker already does. Choosing a registry parent when the registry does not
  answer leaves the form with an error rather than an organization without its parent.
- A person who already has a pending or member affiliation to an organization takes control or has
  a request approved: their existing affiliation is raised, never a second one added, because a
  person holds one affiliation per organization.
- A person who manages an organization through an ended affiliation is not a manager: management
  rights end with the affiliation, as on `main` today.
- The last manager makes themself a member or removes themself: neither is possible, because nobody
  changes their own row.
- An empty value on these pages (no registry identifier, no domains, no position) shows an em dash
  or is left out, never "None".
- Signing up and signing in are not changed by this feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The portal MUST offer signed-in people a page for managing organizations, reached
  from the Community menu. (US1)
- **FR-002**: The page MUST search organizations with the Contributors tab's organization picker,
  replacing the older organization search and its results partial. (US1, US3)
- **FR-003**: Choosing an organization the portal does not hold MUST add it from its registry
  record before the person is shown how to take control. (US1)
- **FR-004**: Taking control MUST follow the evidence: owner at once when nobody manages the
  organization and the person has a confirmed email at one of its domains; a request to its
  managers when it has managers; a request to a community manager otherwise. (US1)
- **FR-005**: An organization's domains MUST be the registry's list for it, and its parent's when it holds no registry identifier. (US1)
- **FR-006**: A request to manage MUST record the person, the organization, the evidence, who it
  goes to, the person's position, their note, its status, and who decided it and when. (US1, US2)
- **FR-007**: A person MUST NOT have two requests waiting for the same organization. (US1)
- **FR-008**: The page for managing organizations MUST list the organizations the person manages,
  with their standing and what waits for them, and the requests they made with their outcome.
  (US1)
- **FR-009**: Each organization MUST have a people page open to its managers and to community
  managers, and refused to everyone else. (US2)
- **FR-010**: The organization page's Manage menu action for its members MUST lead to the people page for
  its managers. (US2)
- **FR-011**: Managers MUST be able to list a waiting person as a member or decline them, seeing
  whether the person has a confirmed email at the organization's domains. (US2)
- **FR-012**: Managers MUST be able to approve or decline requests to manage that wait for them.
  Approving makes the person owner when there is none, and an administrator otherwise. (US2)
- **FR-013**: Managers MUST be able to make a member who has joined the portal a manager, make a
  manager other than the owner a member, and remove a member. Nobody changes their own standing,
  and the owner is never removed or made a member. (US2)
- **FR-014**: The owner MUST be able to hand ownership to another manager, becoming an
  administrator in the same step, with the existing checks on the new owner. (US2)
- **FR-015**: The people page MUST list the groups within the organization. (US2)
- **FR-016**: A signed-in person MUST be able to add an organization with a name and a kind, and
  optionally a parent chosen with the picker, a city, a website and a description, and become its
  owner. (US3)
- **FR-017**: Adding an organization and making its owner MUST be one service, used both here and
  where a person says where they work. (US3)
- **FR-018**: The pages of this feature MUST be ported from the accepted prototype's screens, with
  the organization mark drawn by the existing contributor avatar. (US1, US2, US3)

### Key Entities

- **Organization request**: a person's request to manage an organization's page. Holds the
  evidence offered (an email at one of its domains, or the person's word), who decides it (its
  managers, a community manager, or the email domain itself), the person's position and note, its
  status (waiting, approved, declined), and who decided it and when.
- **Affiliation** (existing): a person's tie to an organization. Its type is pending, member,
  administrator or owner, and an end date ends any right it gave. Used as it is.
- **Organization** (existing): gains nothing. Its registry identifier and parent are used as they
  are.

## Boundary

- Saying where you work, the organization picker itself and the service that adds an organization
  are built by "Add, end and remove the organisations you work at, with ROR"
  (https://github.com/FAIR-DM/fairdm/issues/785). This feature reuses them.
- A community manager's page for deciding requests to manage an organization nobody manages
  belongs to "Review profile claims, organisation requests and invitation answers"
  (https://github.com/FAIR-DM/fairdm/issues/788).
- Editing an organization's profile (logo, name, kind, parent, place, description, links) is
  already delivered by the profile editing specification (FS-020) and is unchanged.
- The organization page's "Update from ROR" and "Request to join" actions stay as they are.
- Emailing a person the outcome of their request is not part of this feature: no prototype screen
  or existing page covers it.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A person with a confirmed email at an organization's domain, where nobody manages
  it, manages its page after one search and one confirmation.
- **SC-002**: Every request to manage an organization reaches exactly one decider, matching the
  evidence, and none is lost or duplicated.
- **SC-003**: A person waiting to be listed as a member can be approved from the organization's
  people page, with no use of the Django admin.
- **SC-004**: Ownership changes hands in one step, and an organization is never left with two
  owners or, through this feature, with none.
- **SC-005**: An organization unknown to the registry can be added under its parent and has an
  owner the moment it exists.
- **SC-006**: Each screen of this feature matches its prototype screen at phone and desktop width.

## Assumptions

- A confirmed email is one allauth has verified, the same reading that decides whether a person
  adding where they work is listed as a member at once. An address that only appears on the
  account, with no confirmation, does not count.
- The registry's domain list for an organization is read once and kept with the organization's
  synced data, and an organization with no registry identifier takes its parent's. Saying where
  you work already reads it this way, and this feature reads it the same way.
- The development data gives one organization an owner with a pending member and a request to
  manage it, as the prototype's seed does.
