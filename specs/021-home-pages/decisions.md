# FS-021 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/043-dashboard-home/spec.md (its clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/043-dashboard-home/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/spec.md (the two clarifications about the home page's panel; the others are FS-006's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/decisions.md (the opening, D0, D6, D7, D9, D13, D14, D20, D21 and D23; the opening, D0, D9 and D14 are also FS-006's, and the other decisions are FS-006's)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 043 (the signed-in dashboard, all of which is in this file) and 044 (setting up a profile in steps, whose steps are FS-006's; only what it says about the home page's setting-up panel is here). The visitor's landing page had no specification of its own.

## The dashboard

From 043. Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

### Clarifications (043, session 2026-11-28)

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 043 files linked above.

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

### D0. The reading of the issue this specification is written from

**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** The signed-in home page becomes a dashboard laid out as the prototype shows it, with
the welcome as its title and one link to the person's public profile, three ways to start something
new (the import one through a dialog), the person's datasets and projects, their organizations and
Tools. Every other panel of the prototype belongs to its own issue (768 to 773) and gets only an
empty, named place. Two kinds of person gain something: a signed-in user, who now sees and starts
their own work from `/`, and a portal developer, who can now add to or change the signed-in page
without copying it, as they already can the landing page.

**Why.** It is the issue's own list, the prototype's "What is being built now" and the
maintainer's cut of 2026-11-28. The developer story follows from the places the issue asks for:
the same blocks later features fill are the ones a portal fills, so they are one mechanism.

**ADR:** none — a reading of one issue, nothing downstream inherits it

### D1. "Their own work" means the records the person holds a level on

**Ambiguity.** "Their datasets and projects" could mean the records they are credited on, the ones
they created, or the ones they may open.

**Chosen.** The records they hold a level on (view, edit or manage), directly or from the project
above, whatever the visibility. A superuser's page lists only their own, not the whole portal.

**Why.**

- Levels are what decide what a person may do with a record (CONTEXT.md, "Contribution"), and each
  row says what they may do. Credit without a level grants nothing to do.
- `with_level` in `fairdm/core/managers.py` already answers this from contributions alone, so a
  superuser's rights to everything do not flood their page.
- It is the prototype's `Scope`.

**ADR:** none — the rule lives in `with_level`, which already exists and is documented

### D2. A published dataset that is private is marked private

**Ambiguity.** The prototype marks any dataset with the `published` flag as published. On `main`
the published flag and visibility are set separately, and `Dataset.data_is_public` treats a dataset
as released only when both hold.

**Chosen.** One mark per row, from three: published when the dataset is both published and public,
else public or private by its visibility.

**Why.** A mark that says published while nobody outside the team can open the dataset misleads
the one person who can fix it. The project overview already marks its datasets by
`data_is_public`.

**ADR:** none — a display rule for one panel, reversible without a migration

### D3. The datasets and projects panels list a fixed number and count the rest, with no link

**Ambiguity.** The prototype links "see all" to the Datasets and Projects tabs of the person's
profile. On `main` those tabs list only public records, for every viewer, by a documented rule
(`Contributor.get_public_datasets`, and CONTEXT.md, "Visibility": a contributor's page names only
public projects and public datasets). No page on `main` lists a person's private records.

**Chosen.** Each panel lists a fixed number, most recently changed first, and says how many the
person holds in all, private ones included. There is no "see all" link in this feature. The list of
every record the person holds is https://github.com/FAIR-DM/fairdm/issues/775, which adds the link
once it exists. The public profile's tabs are never the target.

**Why.**

- A list page that exists on neither `main` nor the prototype is new scope, and this feature is the
  smallest piece that puts the dashboard in place.
- A count of 18 that links to a public-only list of 11 reads as lost data, so a wrong link is worse
  than none.
- The public profile's rule is there so a visitor never learns of a private record. Changing it for
  the owner would put private records under a "public profile" address.

**ADR:** none — local to this feature, and issue 775 revisits it

### D4. The import dialog lists every dataset the person may import into, and narrows as they type

**Ambiguity.** The prototype's dialog lists the twelve most recently changed editable datasets, with
no search, and records that as a shortcut this feature must settle.

**Chosen.** Every dataset the person may import into, most recently changed first, each with its
project. Typing part of a dataset's or its project's name narrows the list, and a text that matches
none says so.

**Why.** A cap hides the dataset a person may want with no way to reach it from the dialog, and a
long unfiltered list is what the prototype names as the problem. Narrowing by name is the smallest
addition that solves both. Import needs the dataset's `import_data` permission, which maps to the
edit level (`fairdm/contrib/contributors/access.py`), so the list is the person's editable datasets.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5. No caching

**Ambiguity.** The prototype computes every figure on each visit and records caching as unsettled.

**Chosen.** No cache. Each panel's queries are fixed in number, whatever the number of records the
person holds, which a test holds as the landing page's tests already do.

**Why.** The panels in this feature are a handful of indexed counts and two short lists. A cache
would show a person a record they just created as missing, on the page they return to after
creating it. If a later feature's panel needs one, it adds it for that panel.

**ADR:** none — local to this feature, a later panel may add a cache for itself

### D6. The organizations panel lists current memberships, with no requests and no Manage link

**Ambiguity.** The prototype lists every affiliation without an end date, pending ones included,
counts requests to join the organizations the person runs and links them to the Members tab, and
offers a Manage link to the profile edit page.

**Chosen.** List the organizations the person is a current member of (member, administrator or
owner), the primary affiliation first, each with its picture or initial, its kind of membership and
whether it is primary. No request count, and no Manage link.

**Why.**

- CONTEXT.md, "Member": a pending request is not a member.
- On `main` the Request to join button is disabled, and the Members tab lists current verified
  members only (`OrganizationMembers.get_queryset`), so the count would link to a page that does
  not show the requests. Requests to act on are
  https://github.com/FAIR-DM/fairdm/issues/768.
- The profile edit page on `main` holds no affiliations (requested as `regular.user@example.com` on
  the prototype server, which serves the same page), so a Manage link there would not manage
  anything.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7. The welcome's name falls back to the full name, then the email address

**Ambiguity.** `main` greets by first name, else username. The prototype greets by first name, else
full name, else email, and says "Welcome back" to someone who holds records.

**Chosen.** The prototype's fallback and its two greetings.

**Why.** It is the agreed screen. A person on FairDM has no username at all (`Person.username` is
`None` and email is the sign-in field, `fairdm/contrib/contributors/models.py`), so `main`'s fallback
greets a person with no first name as "Welcome, None!".

**ADR:** none — local to this feature, nothing downstream inherits it

### D8. A portal's own panels get a place at the end of each column

**Ambiguity.** The issue names a place for each panel still to come. It says nothing of panels a
portal adds.

**Chosen.** Besides one place per panel, each column ends with a place for a portal's own panels.

**Why.** A portal can already add before or after any panel by filling that panel's place and
keeping its content, but adding after the last panel of a column should not depend on which
FairDM panel happens to be last, which changes as later features land.

**ADR:** none — the places are documented in the reference page, no later feature depends on this choice

### D9. The panels are Cotton components, not included templates

**Ambiguity.** The planning notes land the prototype's four panel templates at
`dashboard/panels/*.html` and the prototype draws them with `{% include %}`. The repository's
standard is Cotton components for every reusable piece of markup.

**Chosen.** The four panels are components, `c-dashboard.start`, `c-dashboard.work`,
`c-dashboard.organizations` and `c-dashboard.tools`, in `fairdm/templates/cotton/dashboard/`. Their markup and classes are the prototype's. Each place in the
dashboard template is a block holding its component, so a portal fills or replaces a place by block
and never by overriding a file.

**Why.** The standard decides it, and a block is the one way the landing page already lets a
portal change a section. The look is unaffected, since it is the markup that is ported.

**ADR:** none — local to this feature, nothing downstream inherits it

### D10. The panels' data are methods on the home view, with no new app

**Ambiguity.** The prototype gathers each panel's data in free functions of a new app,
`fairdm.contrib.dashboard`, called from the home view.

**Chosen.** Each panel's data is a `get_*` method on `FairDMHomeView` (`get_welcome`, `get_work`,
`get_start`, `get_memberships`, `get_tools`), assembled by `get_dashboard_context`, and the work
panels' length is the class attribute `dashboard_work_limit`. There is no new app. The components
sit in the package's own `fairdm/templates/cotton/`.

**Why.** Two or more module-level functions sharing one subject belong on a class (constitution
Article X), and the landing page already publishes one `get_*` method per section for a portal to
override. A free-function module could only be changed by patching it, and the six later panels
would each add another.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11. The dialog's search text is an attribute, never part of an expression

**Ambiguity.** Narrowing the import dialog in the browser could write each dataset's name into the
script expression that filters it.

**Chosen.** Each row carries its lower-cased dataset and project names as a `data-search`
attribute, and the filter reads `$el.dataset.search`.

**Why.** Anyone who may edit a record sets its name. A name written inside an `x-show` expression
would run as script in every other editor's browser, because the browser decodes the escaped quote
before the expression is evaluated. The attribute shape is the one `person_form.html` already
uses.

**ADR:** none — local to this feature, nothing downstream inherits it

### D12. The organizations panel's data is `get_memberships`, because `get_organizations` is taken

**Ambiguity.** D10 names the panel's method `get_organizations`. The home view already has a
`get_organizations` that returns the organizations the landing page names, and an existing test
pins it.

**Chosen.** The panel's method is `get_memberships`. The context key stays `dash["organizations"]`.

**Why.** One name cannot return an organization queryset for a visitor and a list of membership
rows for a signed-in person. Renaming the landing page's method would change the visitor's page
(FR-018).

**ADR:** none — local to this feature, nothing downstream inherits it

### D13. The sample overview's measurements row ends in a `div`, not a `span`

**Ambiguity.** The row component draws its end element as a `div`. The sample overview's
measurements list drew it as a `span`, and every other adopting list drew a `div`.

**Chosen.** The measurements list uses the component's `div`. No other output of the three
adopting lists changed, which the recorded before-and-after comparison shows.

**Why.** A second end shape would need a property on the component for one list, and a `div` with the
same class and the same single child draws the same box.

**ADR:** none — local to this feature, nothing downstream inherits it

## The setting-up panel

From 044. Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

### Clarifications (044, session 2026-12-01)

Questions taken from the old specification's clarifications: the two about the home page's panel. The others are in FS-006. FR, US and D numbers in them refer to the old 044 files linked above.

- Q: Where on the dashboard does the home page panel go, given that the `getting_started` place
  belongs to issue 769? → A: A new named place at the top of the side column, with the same panel
  shown at the top of the page on a narrow screen. The `getting_started` place stays where it is,
  empty, for 769.
- Q: What does the home page panel list? → A: What is left of the parts that make the person
  citable, and confirming. With this feature alone that is the name (always done by the time the
  home page shows, because of the hold) and confirming. Where you work and the ORCID iD join the
  list with their own steps. About you is never listed: it improves the profile but nobody is
  credited by it.

### D0. The reading of the issue this specification is written from

**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** A person who has joined is taken through the steps of setting up a profile in a
full-screen frame. This feature builds the frame, the name, about you and confirm steps, the hold
at the name step, finishing later, and the home page panel of what is left. The other three steps
(where you work, personal identifiers, "Is this you?") are filled in by their own issues (785, 786,
790). New: a person who has joined can give their name in parts, describe themselves and confirm
their profile in one guided run, and pick it up from the home page; a portal developer can replace
the new home page panel like any other.

**Why.** It is the issue's own list, the prototype's feature 2, and the build order agreed on
2026-12-01 in the prototype's hand-over.

**ADR:** none — a reading of the issue for this feature, nothing downstream inherits it

### D6. The home page panel gets its own place

**Ambiguity.** The prototype puts the panel into the dashboard's `getting_started` place and moves
that place to the side column. Issue 769 owns that place, in the wide column, for a different list.

**Chosen.** A new named place at the top of the side column, shown once at the top of the page on
a narrow screen. `getting_started` stays as 043 built it. 043's list of places is updated in
the same pull request as the build.

**Why.** Both panels then have their own place and a portal that already filled `getting_started`
is not moved.

**ADR:** none — superseded in detail by the place's ADR, the panel is local to the dashboard page

### D7. What the panel lists

**Chosen.** The parts that make a person citable, and confirming: with this feature alone, the
name and confirming. Where you work and the ORCID iD are added by their own work. About you is not
listed. The "in review" note comes with issue 790.

**Why.** It is the prototype's task list, with each sibling's item left to the sibling.

**ADR:** none — what one panel lists is local to the feature

### D9. No menu entries for the steps

**Chosen.** The steps get no menu entry. The way back is the home page panel.

**Why.** The prototype adds none for them: its menu entries are for managing an organisation,
reviewing requests and "Your identity", which belong to issues 787, 788 and 786.

**ADR:** none — a choice not to add something

### D13. The panel's place is a direct child of the dashboard's body

**Ambiguity.** The panel must be drawn once, first on a narrow screen and at the top of the side
column on a wide one, and a place with nothing in it must draw no wrapper. A block inside the side
column is below the whole main column on a narrow screen. A block that draws a wrapper breaks the
dashboard's rule for empty places.

**Chosen.** `dashboard.setting_up` is a block directly in the dashboard's body, before the two
columns. The page's grid puts any such element above the columns on a narrow screen and in the
first row of the side column from `lg` up, and changes the grid only when one exists. A portal
that fills the place puts one element there. The place is documented as first in page order, with
its position at each width.

**Why.** One copy of the panel, no wrapper, and a portal that replaces or empties the place
removes it at every width because there is only one.

**ADR:** docs/adr/0051-the-setting-up-place-holds-one-element.md

### D14. Confirming sets one timestamp

**Chosen.** Confirming sets `completed` and nothing else. The confirm step is not recorded as
"done" separately, and what is left on the home page reads `completed`.

**Why.** There is one fact, when the person confirmed. A second flag for the same fact can drift.

**ADR:** none — a field of one model

### D20. The setting-up entry is in the dashboard context only while something is left

**Decision.** `dash["setting_up"]` is added to the dashboard context only when `get_setting_up`
returns something. `get_setting_up` itself returns `None` for a visitor, a person who never
started and one who confirmed. The template reads `dash.setting_up`, so a missing key and `None`
behave the same.

**Why.** An existing test asserts the exact set of keys of `dash`, and a key that is always there
would have changed it.

**Revisit if.** A portal template needs to tell a missing key from `None`.

**ADR:** none — local to the dashboard's context for this panel

### D21. The page fixture of the dashboard places tests moves to module level

**Decision.** `portal_page`, the fixture that makes the home view draw the test-only template,
moves out of `TestDashboardPlaces` to the module, so the new class that fills the setting-up place
can use it. No assertion of an existing test changes.

**Why.** Two classes need the same fixture and a copy would drift.

**ADR:** none — a test layout change

### D23. The setting-up panel follows the prototype's title, padding and a line under each row

**Decision.** The panel is no longer the tighter side panel, is titled "Finish onboarding", and
shows a line under the link of the name and confirm parts saying why it matters. Those lines
are chosen in the panel's template by the part's step address, because the parts the home view
passes carry only a label and an address. FR-016 to FR-018 word neither the title nor the lines.

**Why.** The panel is meant to look as the approved prototype does. Changing what the parts carry
would touch the model and steps modules, which this change leaves alone.

**Revisit if.** A later feature adds a part to set up, which then needs its own line.

**ADR:** none — local to the panel

## Where the code differs

Checked against the code on this branch.

### The dashboard

- **The import dialog is drawn with `c-modal`, not `c-mvp.modal`** (research, "Build research" and "What already exists"). https://github.com/FAIR-DM/fairdm/pull/780 (the update to django-mvp 0.41) rebuilt every card and dialog from django-mvp's card and dialog parts, so the dialog is `<c-modal id="dash-import">` with a header and a body part, and the start cards are `c-card` with a header and a body. The dialog still narrows with Alpine's `x-data` and `x-show`, reading `$el.dataset.search` (D11).
- **The start cards link only their titles** (planning notes, "The look this feature ports"; research, "The start cards"). https://github.com/FAIR-DM/fairdm/pull/852 (Match the onboarding screens to the approved design) made each card's title the link, through `c-dashboard.tile-title`. The import card is opened by a button stretched over the card, which carries `aria-haspopup="dialog"`.
- **The work panels offer "New dataset" and "New project" at their head** once the person holds one (FR-006 says only what an empty panel offers). The empty panels still explain what a dataset or a project is and offer to create one.
- **The page is compared with the prototype's screens by eye** (SC-006). No test holds the page to the prototype's screens; the parity rule stays a rule for the build (planning notes).

### The setting-up panel

- **The panel has two places, one in each column** (D6, D13, FR-017, FR-019, and docs/adr/0051-the-setting-up-place-holds-one-element.md). Since https://github.com/FAIR-DM/fairdm/pull/852 the panel is drawn twice: `dashboard.setting_up` is the first place of the side column and `dashboard.setting_up_narrow` the first place of the wide column, and the stylesheet hides the copy that does not fit the screen (`.dash-setup-group--wide` below `lg`, `.dash-setup-group--narrow` from `lg` up), so a person sees it once at each width. Nothing sits in the page's body beside the two columns, and the grid rules that placed such an element were removed. The template's comment says that a template that fills one of the two places fills the other the same way; a template that fills only `dashboard.setting_up` still shows FairDM's panel below `lg`. The developer reference (`docs/framework/reference/site-pages-and-appearance/dashboard-page.md`), the how-to's step on the setting-up place (`docs/framework/how-to/extending-pages/add-a-panel-to-the-dashboard.md`) and ADR 0051 still describe one place before the columns.
- **Settled 2026-12-16 by the maintainer: the two places are the intent.** #852 came later than D6, D13 and ADR 0051, was built to the approved onboarding design, and is what the code does, so it supersedes them on this point. The panel has a place at the top of each column, `dashboard.setting_up` in the side column and `dashboard.setting_up_narrow` in the wide one, and a developer who replaces or removes the panel fills or empties both. A new ADR superseding 0051, the corrected reference page and how-to step, and tests that emptying both places removes the panel at both widths are https://github.com/FAIR-DM/fairdm/issues/907.
- **The panel lists more than the name and confirming, and stays after confirming** (D7, the clarification "What does the home page panel list?", FR-016, US2 scenario 4). With every step in `STEPS` (FS-006), the parts are the citable steps not yet done or skipped (your name, where you work) and confirming, with linking an ORCID iD listed right after the name until one is linked, whether the identifiers step was done or skipped (https://github.com/FAIR-DM/fairdm/pull/804). Since #852, a person who has confirmed is not asked to confirm again, and the panel stays while they have no linked ORCID iD, no organisation and no answer that they work at none, or a citable step they skipped (`Onboarding.objects.status_for`). About you is still never listed.
- **A profile claim waiting for a community manager is noted under the panel** (D7: "The 'in review' note comes with issue 790"). `status_for` counts the person's pending `ProfileClaim`s (https://github.com/FAIR-DM/fairdm/pull/803), and the component draws "Your profile is in review" as a panel of its own below what is left, also for a person who has confirmed with nothing else left.
- **The line under each part comes from the step** (D23: "chosen in the panel's template by the part's step address"). Since #852 each `Step` carries `task` (what the home page asks, such as "Link your ORCID iD") and `why` (the line under it), and each part `status_for` returns carries its `label`, `why` and `url_name`. The template no longer chooses a line by address.
