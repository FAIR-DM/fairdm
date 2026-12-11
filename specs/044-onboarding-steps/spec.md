# Feature Specification: Set up a profile in six steps after joining

**Feature Branch**: `044-onboarding-steps`

**Created**: 2026-12-01

**Status**: Draft

**Goals**: G15: external identifiers for people, organisations and samples are carried through the
record. G14: dataset metadata is complete enough for a formal-publication addon to submit it
unaided. G5: a modern, extensible interface that every portal gets by default, with no frontend
work.

**Roadmap**: none. No roadmap item covers setting up a profile after joining.

**Input**: https://github.com/FAIR-DM/fairdm/issues/784. After joining, a person is taken through
six steps: your name, where you work, personal identifiers, is this you, about you, and confirm.
Only the name is required and every other step can be skipped. "Finish later" goes to the home
page, which shows what is left. Confirm shows only what everyone will see, "Change" edits one part
and comes straight back, and confirming goes to the dashboard. An account with no name yet is held
at the name step. The screens and decisions are on the `prototype-onboarding` branch
(https://github.com/FAIR-DM/fairdm/issues/779).

## What exists, and what this specification changes

On `main`, a person who signs up with an email and password gets an account with no name: allauth's
sign-up form asks only for an email and a password, and `Person.save` fills the public name from
the given and family names, which are empty. Nothing then asks for a name. The person can change
their name, other names, biography, links and profile image on the profile edit page, where other
names and links are typed one per line and a link may start with `http://` or `https://`. The
signed-in home page is the dashboard, whose wide column starts with an empty place named
`dashboard.getting_started`.

After this feature:

- A person who has started setting up their profile goes through a run of steps in a full-screen
  frame of its own: the portal's logo on the page background, no header bar, the run of steps
  above one card that holds the step. On a narrow screen the run of steps gives way to the step's
  number and a progress bar.
- The name step asks for the name in parts (given names and family name, or a single name), how
  others on the portal see the person, and the other names they have published under, each in
  parts.
- The about you step takes a profile image, a short biography and up to three links, each a web
  address with `https://` already in front of it.
- The confirm step shows what everyone will see, with a way to change each part that comes
  straight back. Confirming ends setting up and goes to the dashboard.
- A signed-in account with no name, or one that has started setting up and not yet given its name,
  is held at the name step.
- "Finish later" goes to the home page, which shows what is left of setting up at the top of its
  side column, and at the top of the page on a narrow screen.

## Boundary

The run of steps lists all six steps in their agreed order. Three of them belong to other work,
which fills each one into this frame:

- Where you work: https://github.com/FAIR-DM/fairdm/issues/785
- Personal identifiers, ORCID iD first: https://github.com/FAIR-DM/fairdm/issues/786
- "Is this you?": https://github.com/FAIR-DM/fairdm/issues/790

Until a step's own work is delivered, the run of steps does not list it, so this feature alone
gives three steps: your name, about you and confirm. The order of all six is fixed here so each
later step goes in at its own place.

Also outside this feature:

- **Sending a new account to the steps when it signs up**, confirming its email with a code and
  recording how the person joined (`Onboarding.route`) are part of sign-up, which allauth does and
  FairDM changes through settings and adapters, as the profile-claiming specification describes.
- **The note on the home page while a community manager checks a profile the person said is
  theirs.** It is shown apart from what is left, not as a task. It comes with "Is this you?"
  (https://github.com/FAIR-DM/fairdm/issues/790), which is where such a claim is made.
- **The rows of the confirm step for where the person works, their ORCID iD and their other
  identifiers.** Each comes with the step that collects it (785 and 786).
- **The getting-started list that walks a new person to a public dataset**
  (https://github.com/FAIR-DM/fairdm/issues/769). It keeps the dashboard's `getting_started`
  place. Setting up gets a place of its own.
- **A page to restart setting up once confirmed.** None exists in the prototype or on `main`. A
  person who has confirmed changes their profile on the profile edit page, or reopens a step by
  its address.

## Clarifications

### Session 2026-12-01

- Q: Which accounts are held at the name step? → A: A signed-in account whose public name is
  empty, and an account that has started setting up and not yet saved the name step. A superuser
  is never held. An account that had a name before this feature and never opens the steps is
  never held and never shown the home page panel.
- Q: What does confirming require? → A: Only the name. The issue says every other step can be
  skipped, so a step the person never opened does not stop them confirming.
- Q: Does confirming change who can see the profile? → A: No. It ends setting up and nothing
  else. The profile's visibility is what it was.
- Q: Where on the dashboard does the home page panel go, given that the `getting_started` place
  belongs to issue 769? → A: A new named place at the top of the side column, with the same panel
  shown at the top of the page on a narrow screen. The `getting_started` place stays where it is,
  empty, for 769.
- Q: What does the home page panel list? → A: What is left of the parts that make the person
  citable, and confirming. With this feature alone that is the name (always done by the time the
  home page shows, because of the hold) and confirming. Where you work and the ORCID iD join the
  list with their own steps. About you is never listed: it improves the profile but nobody is
  credited by it.
- Q: What happens to links stored before this feature that do not start with `https://`, or to
  more than three stored links? → A: The about you step shows every stored link. A link that is
  not an `https://` address is refused on saving until the person changes or removes it. A
  profile already holding more than three links keeps them all, but no link can be added past the
  third.
  The profile edit forms, for a person and for an organization, take the same rule: `https://`
  only and at most three links, with more already stored kept. The organization's website counts
  among its links, and the same refusal message is shown wherever a link is typed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A person who has just joined sets up their profile (Priority: P1)

A person who has just joined a portal goes through the steps of setting up: they give their name
in parts, may add a profile image, a short biography and links, and confirm what everyone will see.
Only the name is required. They can skip any other step, go back, change one part from the confirm
step, and leave to finish later once they have a name.

**Why this priority**: a portal that publishes DOIs credits people by name, and on `main` a person
who signs up has none and nothing asks for one. This is the feature.

**Independent Test**: sign in as an account with no name, be held at the name step, give a name,
skip about you, confirm, and land on the dashboard with the name on the public profile.

**Acceptance Scenarios**:

1. **Given** a signed-in account with no name, **When** they open any page of the portal,
   **Then** they are sent to the name step.
2. **Given** a person held at the name step, **When** they sign out, confirm an email address, or
   open the portal's legal pages, **Then** those pages open without being sent to the name step.
3. **Given** the name step, **When** the person enters a given name and a family name and
   continues, **Then** both are stored as their given and family names, the public name is the
   two together, and the next step opens.
4. **Given** the name step, **When** the person says they have only one name and enters it,
   **Then** it is stored as their given name with no family name, the public name is that name,
   and the step does not ask for a family name.
5. **Given** the name step, **When** the person continues with no given name, or with no family
   name and without saying they have only one name, **Then** the step is shown again with what
   they entered and an error on the missing part, and nothing is stored.
6. **Given** the name step, **When** the person fills in how others on the portal see them,
   **Then** that becomes their public name and their given and family names are kept as entered.
   **When** they leave it empty, **Then** the public name is their given and family names
   together.
7. **Given** the name step, **When** the person adds other names they have published under, each
   as a given and a family name, and removes one, **Then** the remaining names are stored as their
   other names.
8. **Given** an account whose given and family names, public name or other names are already
   stored, **When** the name step opens, **Then** it is filled with them, each stored other name
   split into a given and a family name.
9. **Given** the name step, **When** it is shown, **Then** each part is explained (why the name is
   asked in parts, what the public name is for), the required parts are marked as required and no
   part is labelled as optional.
10. **Given** the about you step, **When** the person adds a profile image, a biography and two
    links and continues, **Then** all three are stored on their profile and the next step opens.
11. **Given** the about you step, **When** the person types a web address into a link, **Then**
    it is stored with `https://` in front. **When** they enter an address that starts with
    `http://` or is not a web address, **Then** the step is shown again with the error on that
    link.
12. **Given** the about you step holding three links, **When** the person looks for a way to add
    a fourth, **Then** there is none.
13. **Given** a step that can be skipped, **When** the person skips it, **Then** nothing they
    entered on it is stored, it is shown in the run of steps as skipped, and the next step opens.
14. **Given** any step after the first, **When** the person goes back, **Then** the step before
    it opens with what was stored.
15. **Given** a person part-way through, **When** they open a step they have done, skipped or
    reached, or any step once they have a name, from the run of steps, **Then** it opens. **When**
    they have no name, **Then** the steps after the name step are not offered.
16. **Given** a person with a name, **When** they choose to finish later, **Then** they go to the
    home page with a message that they can pick up where they left off. **Given** a person with no
    name, **When** they look for a way to finish later, **Then** there is none, and a way to sign
    out is offered instead.
17. **Given** the confirm step, **When** it opens, **Then** it shows the person's public name,
    their other names and their biography and links, with an em dash for each that is empty, and
    nothing a visitor to the profile would not see.
18. **Given** the confirm step, **When** the person chooses to change one part, **Then** the step
    that holds it opens, and saving it returns to the confirm step rather than going on to the
    next step.
19. **Given** the confirm step, **When** the person confirms, **Then** setting up is recorded as
    finished, they go to the dashboard, and they are no longer held at any step or shown what is
    left on the home page.
20. **Given** a person who has confirmed, **When** they open a step again by its address, **Then**
    it opens, the frame offers a way back to the portal instead of finishing later, and confirming
    again goes to the dashboard.
21. **Given** a step that shows an error or a message, **When** it is shown, **Then** the message
    uses the portal's own messages, which can be dismissed.
22. **Given** any step, **When** it is used with the keyboard alone and read by a screen reader,
    **Then** every field, the run of steps and every action can be reached and is announced with
    its label, and an error is announced with the field it belongs to.

---

### User Story 2 - A person picks up setting up from the home page (Priority: P2)

A person who chose to finish later sees on the home page what is left of setting up, and how far
they have come, and opens the step that is left from there.

**Why this priority**: finishing later only works if the person can find their way back.
Story 1 is usable on its own without it.

**Independent Test**: give a name, choose to finish later, see the panel on the home page with
confirming left, open it, confirm, and see the panel gone.

**Acceptance Scenarios**:

1. **Given** a person who has started setting up and not confirmed, **When** they open the home
   page, **Then** a panel lists each part of setting up that is left, each linking to its step,
   with how many of them are done out of how many.
2. **Given** the panel, **When** a part is done, **Then** it is no longer listed.
3. **Given** a wide screen, **When** the home page opens, **Then** the panel is the first thing in
   the side column. **Given** a narrow screen, **When** the home page opens, **Then** the panel
   comes before everything else on the page, and it is shown once.
4. **Given** a person who has confirmed and has nothing left, or an account that never started
   setting up, **When** they open the home page, **Then** there is no panel and no space where it
   would be.
5. **Given** a portal that has filled the dashboard's `getting_started` place, **When** a person
   with setting up left opens the home page, **Then** the portal's content and the panel both
   show, each in its own place.

---

### User Story 3 - A portal developer replaces or removes the setting-up panel on the dashboard (Priority: P3)

A portal developer who extends the dashboard template changes or empties the place that holds the
setting-up panel, the same way as every other place on the dashboard.

**Why this priority**: the dashboard promises that every panel sits in a named place a portal can
change (FS-043). A new panel that broke that promise would break the dashboard's own contract.

**Independent Test**: a portal's `fairdm/dashboard.html` that extends the dashboard and fills the
setting-up place with nothing shows no panel, and one that fills it with its own content shows
that content in the panel's place.

**Acceptance Scenarios**:

1. **Given** a portal template that extends the dashboard and fills the setting-up place without
   the panel, **When** a person with setting up left opens the home page, **Then** the portal's
   content shows there and the panel does not, at every screen width.
2. **Given** the developer documentation of the dashboard's places, **When** a developer reads it,
   **Then** it lists the setting-up place in page order, with its column and its default content.

---

### Edge Cases

- **An account created before this feature that has a name** is not held and is not shown the
  panel. It can open the steps by their address, which starts setting up for it.
- **An account created before this feature with no name** (an email sign-up on `main` gets none) is
  held at the name step on its next page load.
- **A superuser with no name**, as `createsuperuser` makes one, is not held.
- **A request that is not a page load** (a form post, an htmx request, an API call) is never
  redirected to the name step. Only a full page load is.
- **The public name is filled from the given and family names** by `Person.save` on `main` when it
  is empty. The name step keeps that: leaving "how others see you" empty gives the two together.
- **Other names stored on `main` as whole strings** (the profile edit page takes one per line) are
  split into a given and a family name at the last space when the name step opens. A single word
  becomes a family name.
- **A link stored on `main` with `http://`**, which the profile edit page accepts, is shown on the
  about you step and refused on saving until it is changed or removed.
- **More than three links stored on `main`**, which the profile edit page allows, are all shown and
  all kept. No link can be added past the third.
- **A person who confirms and then opens the name step and removes their family name** without
  saying they have only one name gets the same error as anyone else. A name cannot be emptied by
  coming back.
- **Opening the step list address with nothing left** goes to the dashboard once setting up is
  confirmed, and to the first step not yet done otherwise.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The portal MUST record, for each person who has started setting up, which steps
  they have done, which they skipped, and when they confirmed. (US1, US2)
- **FR-002**: The steps MUST run in this order: your name, where you work, personal identifiers,
  "Is this you?", about you, confirm. A step whose own feature is not installed MUST NOT be listed
  or counted. (US1)
- **FR-003**: Each step MUST be shown in a full-screen frame with the portal's logo, the run of
  steps, and the step in a single card with no card inside it. On a narrow screen the run of steps
  MUST give way to the step's number out of the total and a progress bar. The frame MUST be ported
  from the prototype's frame (planning notes), not redrawn. (US1)
- **FR-004**: Every step but the first MUST offer Back to the step before it, and every step MUST
  offer Continue to the next. (US1)
- **FR-005**: A signed-in person who is not a superuser, whose public name is empty or who has
  started setting up and not saved the name step, MUST be sent to the name step on any full page
  load, except the steps themselves, allauth's account pages (signing out and confirming an email
  among them), the portal's legal pages, static and media files and the administration site.
  (US1)
- **FR-006**: The name step MUST ask for given names and a family name, or a single name when the
  person says they have only one; for how others on the portal see them; and for any number of
  other names they have published under, each as a given and a family name, added and removed as
  rows. It MUST store the given and family names, the public name, and the other names. (US1)
- **FR-007**: The name step MUST refuse to continue without a given name, and without a family
  name unless the person has only one name, keeping what was entered. (US1)
- **FR-008**: The about you step MUST take a profile image, a biography and up to three links, and
  store them on the person's profile. Each link MUST be a web address shown with `https://` in
  front and stored with it, and an address starting with `http://` MUST be refused. (US1)
- **FR-009**: Every step except the name step and the confirm step MUST be possible to skip.
  Skipping MUST store nothing from that step and record it as skipped. (US1)
- **FR-010**: Forms on the steps MUST mark required fields as required, explain the others in help
  text, and never label a field as optional. (US1)
- **FR-011**: Once the person has a name, every step MUST offer to finish later, which goes to the
  home page with a message. Before then it MUST offer to sign out instead. (US1)
- **FR-012**: The run of steps MUST link to every step the person has done, skipped or reached, and
  to every step once they have a name, and show each step as done, skipped, current or to come.
  (US1)
- **FR-013**: The confirm step MUST show only what a visitor to the profile sees: the public name,
  the other names, and the biography and links, with an em dash for an empty value. Each MUST have
  a way to change it that opens its step and returns to the confirm step on saving. (US1)
- **FR-014**: Confirming MUST need only the name, MUST record setting up as finished, and MUST go
  to the dashboard. It MUST NOT change who can see the profile. (US1)
- **FR-015**: Messages on the steps MUST be the portal's own dismissible messages. (US1)
- **FR-016**: The home page MUST show a panel, for a person who has started setting up and not
  confirmed, listing each part that is left with a link to its step, and how many are done out of
  how many. With this feature alone the parts are the name and confirming. (US2)
- **FR-017**: The panel MUST sit in a named place of its own at the top of the dashboard's side
  column, and MUST be shown once, before everything else on the page, on a narrow screen. The
  `getting_started` place MUST stay where it is. (US2, US3)
- **FR-018**: When nothing is left, or the person never started setting up, the panel's place MUST
  render nothing. (US2)
- **FR-019**: A portal template extending the dashboard MUST be able to replace or empty the
  panel's place, and doing so MUST remove the panel at every screen width. (US3)
- **FR-020**: The developer documentation of the dashboard's places MUST list the new place, and
  the dashboard specification's list of places (FS-043, FR-013) MUST be updated to include it.
  The user documentation MUST describe setting up a profile after joining. (US2, US3)
- **FR-021**: Every step and the panel MUST be usable with the keyboard alone and meet WCAG 2.2 AA,
  each error announced with its field. (US1, US2)

### Key Entities

- **Setting up** (one per person): which steps the person has done and which they skipped, whether
  they have only one name, and when they confirmed. Created the first time the person opens a
  step or is held at the name step.
- **Person** (existing): its given name, family name, public name, other names, profile image,
  biography and links are what the steps in this feature change.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every account that signs up after this feature and continues past the name step has
  a given name, and a family name unless it has only one name.
- **SC-002**: A person can go from the name step to the dashboard by giving only a name, with one
  action on each other step and none of them asking for anything.
- **SC-003**: No account with an empty public name, other than a superuser, can open a portal
  page outside the exceptions of FR-005 without being sent to the name step.
- **SC-004**: Every step and the home page panel match the prototype's screens at 390 and 1280
  pixels wide.

## Assumptions

- The order of all six steps, and which of them can be skipped, are the prototype's and the issue's,
  agreed with the maintainer.
- The profile edit page on `main` keeps its own rules for links and other names. This feature does
  not change it.
- django-mvp's formset rows, its messages, crispy forms with the daisyUI template pack, and the
  image widget from django-mvp-forms are used as they are installed. No other repository changes.
