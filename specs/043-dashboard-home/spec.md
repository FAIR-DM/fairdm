# Feature Specification: A signed-in person's home page shows their own work

**Feature Branch**: `043-dashboard-home`

**Created**: 2026-11-28

**Status**: Draft

**Goals**: G5: a modern, extensible interface that every portal gets by default, with no frontend
work. G6: core records can be created and edited by hand through the portal. G3: addons and
community-specific views attach to the core models without changes to the framework.

**Roadmap**: none. No roadmap item covers the signed-in home page.

**Input**: https://github.com/FAIR-DM/fairdm/issues/767. A signed-in person's home page should be a
dashboard of their own work. The welcome is the page's title, with one link to the person's public
profile. Three cards start the page: a new project, a new dataset, and importing a file into a
dataset. Then their datasets and projects, their organizations and their tools. The page is laid out
as a wide column and a side column, with a named, empty place for each panel still to be built.

## What exists, and what this specification changes

On `main`, `/` shows a signed-in person a page named "My Dashboard" with a greeting under the title
and nothing else. The template, `fairdm/templates/fairdm/dashboard.html`, only extends the generic
page and has no blocks of its own. A portal can extend the visitor's landing page section by
section, through named template blocks, but has no such way into the signed-in page.

After this feature:

- The page is named "Dashboard". Its title is a welcome that names the person, with one link to
  their public profile beside it. The user documentation that names the old title is updated.
- Under the title, in a wide column, the person can start a new project, start a new dataset, or
  import a file into a dataset they may import into, chosen from a dialog.
- Below that, the wide column lists the person's datasets and their projects, most recently changed
  first, each with its state and what the person may do with it.
- A side column lists the organizations the person is a member of, and their tools: API tokens, the
  API documentation, their account settings and, for a superuser, the control room.
- The template has a named place for each panel later features add, and for a portal's own panels.
  A place with nothing in it shows nothing.

## Boundary

These panels each belong to their own feature. This specification gives each one a named, empty
place in the page's template and nothing more:

- Needs your attention: https://github.com/FAIR-DM/fairdm/issues/768
- Getting started, and offering it back from Tools once hidden:
  https://github.com/FAIR-DM/fairdm/issues/769
- Your data in use: https://github.com/FAIR-DM/fairdm/issues/770
- The panels for each portal role: https://github.com/FAIR-DM/fairdm/issues/771
- Latest news, This month and the people the person works with, in the side column:
  https://github.com/FAIR-DM/fairdm/issues/772
- Pick up where you left off: https://github.com/FAIR-DM/fairdm/issues/773

Also outside this feature:

- **A list of every dataset and project the person holds**, private ones included, linked from the
  two panels when they hold more than a panel lists: https://github.com/FAIR-DM/fairdm/issues/775.

- **Requests to join an organization the person runs.** On `main` the Request to join button is
  disabled and no page lists pending requests, so the organizations panel shows none. Acting on
  requests is https://github.com/FAIR-DM/fairdm/issues/768.
- **The visitor's landing page** at `/` is unchanged.
- **The import itself.** Choosing a dataset in the dialog opens that dataset's existing import page,
  which works as it does today.

## Clarifications

### Session 2026-11-28

- Q: Which datasets and projects count as the person's own? → A: Those they hold a level on (view,
  edit or manage), directly or from the project above, whatever their visibility. A superuser's
  page lists the records they hold a level on, not every record in the portal. Recorded in
  `decisions.md` D1.
- Q: What does the state mark say for a dataset that is flagged published but is private? → A:
  Private. A dataset is marked published only when it is both published and public, the same test
  the portal uses to release its data. Recorded in `decisions.md` D2.
- Q: Where does the link to the rest of the person's datasets or projects go, when they hold more
  than the panel lists? → A: Nowhere yet. Each panel lists a fixed number, most recently changed
  first, and says how many the person holds in all. The list of every one of them is
  https://github.com/FAIR-DM/fairdm/issues/775, which adds the link. A contributor's public profile
  names only public records, for every viewer, so it is never the target. Recorded in
  `decisions.md` D3.
- Q: How does a person with many datasets find one in the import dialog? → A: The dialog lists
  every dataset they may import into, most recently changed first, and typing part of a dataset's
  or its project's name narrows the list. Recorded in `decisions.md` D4.
- Q: Are the page's figures cached? → A: No. Each panel reads a fixed number of queries whatever
  the number of records the person holds. Recorded in `decisions.md` D5.
- Q: Which organizations are listed? → A: Those the person is a current member of (member,
  administrator or owner). A pending request and an ended affiliation are not listed. Recorded in
  `decisions.md` D6.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A signed-in person returns to their own work (Priority: P1)

A signed-in person opens the portal's home page and finds their own datasets and projects, each
with its state and what they may do with it, the organizations they belong to and their tools, and
goes from there to the record or page they want.

**Why this priority**: it is what the page is for. Today a signed-in person lands on an empty page
and has to know which list their records are on, and private records are on none.

**Independent Test**: seed a person with datasets and projects at each level (view, edit, manage),
public, private and published, more of each than a panel lists, and memberships of two
organizations. Sign in as them and as a person holding nothing, open `/`, and check each panel's
rows, states, counts and links.

**Acceptance Scenarios**:

1. **Given** a signed-in person, **When** they open `/`, **Then** the page's title welcomes them by
   name, and one link beside it opens their public profile.
2. **Given** a person with no first name, **When** they open `/`, **Then** the welcome names them by
   their full name, or by their email address when they have no name at all.
3. **Given** a person who holds a level on datasets, **When** they open `/`, **Then** their
   datasets are listed most recently changed first, each linking to its page and showing one state
   (published, public or private), what they may do with it (view, edit or manage), when it last
   changed, and how many samples and measurements it holds.
4. **Given** a person who holds a level on projects, **When** they open `/`, **Then** their projects
   are listed the same way, each showing its state (public or private), what they may do with it,
   when it last changed, and how many datasets it holds.
5. **Given** a person who holds a level on a private dataset, or on a dataset through its project,
   **When** they open `/`, **Then** that dataset is listed. **And** a dataset they hold no level on
   is not listed, whatever its visibility.
6. **Given** a person who holds a level on more datasets than the panel lists, **When** they open
   `/`, **Then** the panel lists a fixed number, most recently changed first, and says how many they
   hold in all, private ones included. **And** it offers no link to their public profile's tabs as
   the rest of the list. The same holds for projects.
7. **Given** a person holding no dataset, **When** they open `/`, **Then** the datasets panel says
   what a dataset is and offers to create one. **And** a person holding no project is told what a
   project is, that they need none to share a dataset, and is offered to start one.
8. **Given** a person who is a current member of organizations, **When** they open `/`, **Then**
   each organization is listed with its picture or initial, a link to its page, the kind of their
   membership, and which one is their primary affiliation.
9. **Given** a person who is a member of no organization, **When** they open `/`, **Then** the panel
   asks them to name the organization they work for and links to the list of organizations.
10. **Given** a signed-in person, **When** they open `/`, **Then** Tools links to their API tokens,
    the API documentation and their account settings, each with a line on what it is for. **And** a
    superuser also gets a link to the control room, which nobody else is offered.
11. **Given** a portal that does not route one of the tools' pages, **When** a person opens `/`,
    **Then** that tool is left out, and the page still renders.
12. **Given** a person reading the page on a phone, **When** they open `/`, **Then** everything in
    the wide column comes before the side column.
13. **Given** a visitor who is not signed in, **When** they open `/`, **Then** they get the landing
    page as today, and nothing of the dashboard.

### User Story 2 - A signed-in person starts something new (Priority: P1)

From the home page a signed-in person starts a new project, starts a new dataset, or imports a file
into one of the datasets they may import into, chosen from a dialog.

**Why this priority**: starting work is the other half of why a person signs in, and the import has
no starting point today other than finding the dataset first.

**Independent Test**: sign in as a person who may import into several datasets, as one who may
import into none, and as one who may only view datasets. From `/`, follow each of the three choices
and check where each one leads, what the dialog lists, and how typing narrows it.

**Acceptance Scenarios**:

1. **Given** a signed-in person, **When** they choose to start a new project, **Then** the project
   creation page opens. **And** choosing to start a new dataset opens the dataset creation page.
2. **Given** a person who may import into at least one dataset, **When** they choose to import a
   file, **Then** a dialog opens listing every dataset they may import into, most recently changed
   first, each with its project when it has one.
3. **Given** the import dialog, **When** the person chooses a dataset, **Then** that dataset's import
   page opens.
4. **Given** the import dialog, **When** the person types part of a dataset's name or of its
   project's name, **Then** only the datasets that match are listed. **And** a text that matches
   none says that nothing matches.
5. **Given** a person who may view a dataset but not edit it, **When** they open the import dialog,
   **Then** that dataset is not offered.
6. **Given** a person who may import into no dataset, **When** they choose to import a file,
   **Then** they are told that a file is imported into a dataset and are taken to create one, with
   no dialog.
7. **Given** a person using only a keyboard, **When** they reach the import choice and activate it,
   **Then** the dialog opens with focus inside it, the datasets can be reached and chosen from the
   keyboard, and the dialog closes back to the page.

### User Story 3 - A portal developer adds or replaces a panel on the dashboard (Priority: P2)

A portal's developer adds a panel of the portal's own to the dashboard's wide or side column, or
replaces or removes one of the panels FairDM ships, by extending FairDM's dashboard template and
filling a named place, without copying the rest of the page.

**Why this priority**: portals extend the landing page this way today and have no such way into the
signed-in page. It is also how later features add their panels without changing the layout, so the
places have to exist from the start.

**Independent Test**: in the demo portal, extend the dashboard template to fill one place in each
column with a panel of its own, replace one of FairDM's panels, and check the page as a signed-in
person: the new panels appear where their places are, everything else is unchanged, and the
unfilled places show nothing.

**Acceptance Scenarios**:

1. **Given** a portal template that extends FairDM's dashboard and fills a named place in the wide
   column, **When** a signed-in person opens `/`, **Then** the portal's panel appears at that place
   and every other panel is where it was.
2. **Given** the same for a place in the side column, **When** a signed-in person opens `/`,
   **Then** the portal's panel appears at that place in the side column.
3. **Given** a portal template that fills the place of one of FairDM's panels and keeps FairDM's
   content in it, **When** the page renders, **Then** the portal's content appears beside FairDM's
   panel, before or after it as the template puts it.
4. **Given** a portal template that fills the place of one of FairDM's panels with something else,
   or with nothing, **When** the page renders, **Then** FairDM's panel is replaced, or left out.
5. **Given** a place no template fills, **When** the page renders, **Then** it adds nothing a reader
   can see or a screen reader announces: no heading, no empty card and no space.
6. **Given** a developer reading the documentation, **When** they look up the dashboard, **Then**
   every named place is listed in page order, with which column it is in and what fills it by
   default.

### Edge Cases

Each one below about what `main` already does was checked against the code on `main` (see
`research.md`, "Assumptions checked").

- **An inactive person** cannot sign in, so never reaches the page. The levels the page reads give
  an inactive person nothing.
- **A dataset inside a private project** that the person holds a level on, through the project or
  the dataset, is listed: a person who holds a level opens a record whatever the visibility above
  it.
- **A dataset flagged published that is private** is marked private (D2).
- **A dataset the person may import into only through its project's level** is offered in the
  import dialog, because a level on a project applies to its datasets.
- **A superuser** sees only the records they hold a level on in their own panels, and is the only
  person offered the control room.
- **A person whose only affiliation is a pending request or has ended** is shown the empty
  organizations panel.
- **The organization list, the creation pages and the import page** require a signed-in person and
  exist on `main`. The dashboard adds no page of its own for them.
- **A record changed by someone else since the person last looked** moves up its list: the order is
  by when the record last changed, not by when the person last opened it. Opening order is
  https://github.com/FAIR-DM/fairdm/issues/773.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `/` for a signed-in person MUST show the dashboard, laid out as a wide column and a
  side column that stack on a narrow screen with the wide column first. The page's name MUST be the
  one the user documentation gives it (`planning-notes.md`, "The page's name"). (US1)
- **FR-002**: The page's title MUST welcome the person by name, falling back from their first name
  to their full name to their email address, with one link beside it to their public profile and
  no other action. (US1)
- **FR-003**: The datasets panel MUST list the datasets the person holds a level on, directly or
  from the project above, whatever their visibility, most recently changed first, a fixed number at
  most. Each row MUST show one state (published only when the dataset is both published and public,
  else public or private), what the person may do with it (view, edit or manage, the highest level
  that applies), when it last changed, and its counts of samples and measurements. (US1)
- **FR-004**: The projects panel MUST do the same for the projects the person holds a level on, each
  row showing its state (public or private), what the person may do with it, when it last changed,
  and its count of datasets. (US1)
- **FR-005**: Each of the two panels MUST say how many records the person holds a level on in all,
  private ones included, whether or not that is more than it lists. Neither panel links to a list of
  the rest in this feature, and neither links to the public profile's tabs as one. (US1)
- **FR-006**: An empty datasets or projects panel MUST say what the record is for and offer to
  create one. (US1)
- **FR-007**: The organizations panel MUST list the organizations the person is a current member of
  (member, administrator or owner), the primary affiliation first, each with its picture or
  initial, a link to its page, the kind of membership and whether it is the primary one. With none,
  it MUST offer the list of organizations. (US1)
- **FR-008**: The Tools panel MUST link to the person's API tokens, the API documentation and their
  account settings, and, for a superuser only, the control room. A tool whose page the portal does
  not route MUST be left out without an error. (US1)
- **FR-009**: The page MUST start with three choices: one opening the project creation page, one
  opening the dataset creation page, and one importing a file. (US2)
- **FR-010**: For a person who may import into at least one dataset, the import choice MUST open a
  dialog listing every such dataset, most recently changed first, with its project when it has one,
  each opening that dataset's import page. For a person who may import into none, it MUST say a
  file is imported into a dataset and lead to the dataset creation page. (US2)
- **FR-011**: The import dialog MUST let the person narrow its list by typing part of a dataset's or
  its project's name, and say when nothing matches. (US2)
- **FR-012**: The import choice and the dialog MUST be operable from the keyboard alone and
  announced as opening a dialog. (US2)
- **FR-013**: The dashboard template MUST give each panel, and each panel a later feature adds, its
  own named place, in page order: before both columns, a place for what is left of setting up a
  profile, which holds one element; in the wide column getting started, start something new, pick up
  where you left off, needs your attention, the portal role panels, the person's work, and their
  data in use; in the side column latest news, this month, their organizations, the people they
  work with, and tools. It MUST also give a place at the end of each column for a portal's own
  panels. (US3)
- **FR-014**: A place that nothing fills MUST render nothing: no element, heading or space. (US3)
- **FR-015**: A portal template that extends the dashboard MUST be able to add to, replace or empty
  any place without copying the rest of the page. (US3)
- **FR-016**: The developer documentation MUST list every place of the dashboard, in page order,
  with its column and its default content, and show how to add a panel. The user documentation
  that describes the signed-in home page, or names it, MUST describe the page as it is now. (US1,
  US3)
- **FR-017**: The number of database queries the page makes MUST NOT grow with the number of
  datasets, projects or organizations the person holds. (US1, US2)
- **FR-018**: The visitor's landing page at `/` MUST be unchanged. (US1)

### Key Entities

No new data is stored. The page reads:

- **Dataset** and **Project**: those the person holds a level on, their visibility, published flag,
  last change and counts.
- **Contribution level**: what the person may do on each record.
- **Affiliation**: the person's current memberships of organizations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A signed-in person reaches any dataset or project the panels list in one action, and
  the panels count every record they hold a level on, private ones included.
- **SC-002**: A signed-in person who may import into a dataset reaches its import page from the
  home page in at most three actions: choose import, narrow if needed, choose the dataset.
- **SC-003**: No dashboard panel lists or counts a record the person holds no level on.
- **SC-004**: The page's query count is the same for a person holding one record and for one
  holding a hundred.
- **SC-005**: A later feature, or a portal, adds a panel to the dashboard by filling one named place,
  with no change to the rest of the template.
- **SC-006**: For `regular.user@example.com` and `regular.user2@example.com`, and the import dialog,
  the dashboard on `main` matches the prototype's screens at 390 and 1280 pixels wide, with the
  later features' panels absent.

## Assumptions

- The prototype on the `prototype-dashboard` branch is the agreed look. Its templates and styles for
  these panels are ported, not redrawn (`planning-notes.md`).
- The project and dataset creation pages, each dataset's import page, the organization list, the
  API token page, the API documentation, the account settings and the control room all exist on
  `main` and are reused as they are.
- The development database's seeded accounts have drifted since the prototype was built: on
  2026-11-28 `regular.user2@example.com` held three datasets and `regular.user@example.com` ran no
  organization. The prototype's seed command is run again before the screens are compared.
