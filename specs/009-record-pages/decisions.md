# FS-009 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the sections on what all four record pages share; the sections on one record's page are FS-011 to FS-014, development data FS-024, the type badge and typed pages FS-015, visibility FS-008)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on what all four record pages share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/024-shared-editing-pages/decisions.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/024-shared-editing-pages/spec.md (Clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/013-project-crud-views/decisions.md (the sections on mechanics every record's editing pages share; the project's own are FS-011)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/decisions.md (D2, D4, D5, D7, D8, D10 and D13; the dataset's own are FS-012)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/038-recent-activity/decisions.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/038-recent-activity/spec.md (Clarifications)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. 018's and 013's sections bear on each record's own spec too (FS-011 to FS-014).

## A record's overview page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about what all four record pages share. The questions about one record's page are with that record (FS-011 to FS-014). FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-25

- Q: The four redesigns disagree on how a page is extended. The sample and measurement pages name
  their blocks after the record (`sample.details`, `measurement.details`), and the project and dataset
  pages have no blocks at all. Which scheme do the pages share? → A: One set of names on every page,
  under `overview.`: `overview.details` means the same place on a project as on a measurement. A
  developer who has extended one page already knows how to extend the other three.
- Q: The side-column cards are built separately on each page. Where do the shared ones live? → A:
  As components under the `overview` namespace, such as `c-overview.sheet` and `c-overview.people`. A
  portal developer uses the same components to build a type's own panels, so they match the rest of
  the page.
- Q: Several parts of the pages stand in for capabilities FairDM does not have yet: publishing,
  and importing data. Do they ship? → A: Yes. They ship, with one treatment
  across all four pages that makes it plain they are not available yet. Nothing that stands in for
  a missing capability looks or behaves as if it works. Recent activity on the project and
  dataset pages is the panel FS-009 adds. The map of a project's or
  dataset's samples is the panel FS-017 adds. The citation and the other metadata formats
  are read in the Metadata viewer (FS-019).
- Q: Projects, datasets and samples open their overview inside a tabbed detail view that plugins
  add pages to. The measurement page stands alone with no tabs. Does it stay that way? → A: No. The
  measurement page gets the same tab strip, so all four records look and extend alike, and a
  measurement plugin added later has somewhere to go. Hiding the strip when a record has only one
  tab is a separate piece of work.
- Q: Projects and datasets have no subtypes. Do their pages look for a type's own template the way
  samples and measurements do? → A: No. A portal changes a project or dataset page by overriding
  the template in the usual way and filling the same `overview.` blocks. Choosing a template by
  record type exists for samples and measurements only, because those are the records portals
  subclass.
- Q: The schema.org description in the page head is read by machines, not people. Does it follow
  the same visibility rules as the page? → A: Yes. It carries nothing the viewer could not read on
  the page. On a public, unpublished dataset it names the variables measured but gives no values.
- Q: Are the pages translatable? → A: Yes. Every label, notice, status description and placeholder
  is marked for translation, like the rest of FairDM. Dates and numbers follow the active locale.

#### Session 2026-09-29: review of the working prototype

- Q: What does the header say beneath the record's name? → A: The people behind the record, each
  with their avatar and name, linking to their page: a project's leaders and a dataset's creators.
  Samples and measurements have no such row. The parent records, dates and identifiers that sat
  there before now live in the side column only, so no fact is shown twice.
- Q: How are the side column's facts grouped? → A: One fact sheet, the Details panel, holds what
  the record belongs to, its licence, its status and its dates, then its identifiers, its funding
  each a section of label-and-value rows. A missing value is a dash.
  The entry that said who can see the data is gone: on a sample or measurement the licence implies
  it, and on a dataset the header's badges and notices already say it.
- Q: In what order do the side column's panels appear? → A: The readiness checklist (team only),
  the fact sheet, a record's key dates where they sit in the side column, People,
  then panels particular to the record. Every page follows that order. A panel the record's kind of
  page has is always shown, and says what is missing when there is nothing to show.
- Q: Who appears in the People panel? → A: Everyone credited, including the people named in the
  header. The first six are named with their roles, then up to ten more are shown as faces, each
  linking to the contributor's page with their name on hover. The rest are counted, and the count
  links to the same full list as the panel's own link.
- Q: How are a record's descriptions shown? → A: With more than one, the tabs stand in the card's
  header, and each tab's name is the heading. With one, its name is the card's title.

#### Session 2026-09-30: walkthrough of the built pages

- Q: Where do notices such as "This dataset is private" go? → A: Above the header, at the top of the
  page, so they are read first.
- Q: Are cards with nothing to show left out? → A: No. Every card a page has is shown, and says what
  is missing. Only the readiness checklist stays hidden from anyone not on the record's team.
- Q: How does a sample's team reach its editing pages (edit, descriptions, keywords, key dates)? →
  A: From the panel that shows what each changes, as on every overview page (FS-009).
  They are not tabs beside the overview.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: How is the header laid out? → A: As a band in the record's colour carrying the type, status
  and access badges, the name, the people behind the record by name, a line of key facts, the
  keywords, the actions, and the headline figures along its foot. The figures lose their icon
  tiles.
- Q: How is a record's image shown? → A: It fills the trailing side of the header at full height,
  and on a phone sits as a 16:9 banner above the header. Selecting it opens it at full size. A
  record without one shows its icon, with the sign-in pages' ruled grid on the trailing side only,
  fading out before the text.
- Q: How does a record's team reach its editing pages? → A: From the panel that shows what each
  changes. There is no central Manage menu (FS-009).

### Where the extra cards go in the side column

The side column's order is readiness, Details, timeline, People, Identifiers, Funding, citation. Two
kinds of card fall outside it. The readiness checklist goes first. It is shown only to the team, and
it is the one card that asks them to act, so it belongs where they look first. Cards particular to
one kind of record (a dataset's related publications, a sample's location and related samples, a
measurement's sample location) go last. The shared cards then sit in the same position on every
page, whatever a record adds.

### Projects and datasets do not choose a template by type

Samples and measurements are polymorphic, and portals subclass them, so a type needs somewhere to
put its own fields. Projects and datasets have fixed schemas that portals do not extend. A portal
that wants a different project page overrides the template the usual way, and the shared
`overview.` blocks give it the same points to change as a sample type has.

### D1 — Implementation starts from the reviewed prototype

The pages were built and reviewed as a working prototype before this plan was written, and the
specification describes what that review settled. The implementation keeps the prototype's markup,
copy and layout, and adds the tests, the documentation and the structural changes it lacks, rather
than rebuilding the pages from the specification.

**ADR:** none — how this feature was sequenced, nothing downstream inherits it.

### D2 — Page logic lives on the overview plugins

The prototype keeps each page's logic in a module of functions called from the plugin. The
cohesion rule in the constitution puts behaviour that shares a subject on a class, preferring the
class Django already owns, so the logic moves onto each page's `Overview` plugin and the shared
part onto `RecordOverviewPlugin`. A portal then changes one piece of a page by overriding one
method.

**ADR:** docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md

### D3 — The header's people row is `overview.byline`

The prototype called the header's people row `overview.meta`, which says nothing about what it
holds, beside `overview.people` for the People card. The specification asks for one name per
thing, so the header row becomes `overview.byline`.

**ADR:** none — a block name, documented with the block list.

### D5 — Review applied to the plan

The review raised eleven findings, all checked against the code. Applied as plan and task
edits: the dataset's `overview.data` block and a slim record-types method stay, because the
first-run state, the figures and `variableMeasured` depend on them; the composition chart skips
unregistered types; dates use locale-aware named formats; the stories run in sequence; the typed
page's permission check goes through the base model's manager; page tests live in each app's
`test_plugins.py`; the seed command leaves existing accounts alone and keeps `regular.user` off
every team; `visible_to` is shared by one QuerySet mixin; `TypedOverviewPlugin` subclasses
`RecordOverviewPlugin`; three helper tests the page scenarios already cover are dropped. Not
applied here: `CONTEXT.md` says a private project hides everything beneath it, which FairDM does
not enforce for datasets. That predates this feature and is raised separately.

Decision numbers in this file and section numbers in `plan.md` are separate series. Tasks cite
plan sections as "plan D<n>".

**ADR:** none — plan edits, recorded here.

### D7 — The shared page logic moved onto the plugin classes in one step, and the other pages call it there

`RecordOverviewPlugin` now holds what every overview page works out the same way: `get_credits`,
`get_people`, `get_identifiers`, `get_citation`, `get_timeline`, `get_license_entry`,
`get_composition_chart` and `get_growth_chart`. `TypedOverviewPlugin` subclasses it and adds
`get_type_info`. The project's own logic moved from `fairdm/core/project/overview.py` onto its
`Overview` plugin, and that module is gone. The four `Overview` plugins all subclass
`RecordOverviewPlugin`.

The dataset, sample and measurement modules stay until their stories, but their `build()`
functions now take the plugin as their first argument and call these methods in place of the
module functions they replace. Keeping both would have left the same chart, credit and identifier
code in two places for three more stories, and every fix this story makes (translatable strings,
locale-aware dates, skipping types the registry does not hold) would have had to be made twice.
What stays in `fairdm/core/overview.py` is what no class owns: `format_authors`, `author_name`,
`json_ld`, `as_date`, `sentence_case`, `safe_reverse`, and the small readers of a credit
(`contributions_of`, `roles_of`, `is_person`, `with_role`) that the dataset module's own logic
still calls.

The project page's own steps have their own names on the plugin: `get_progress` for how far
through its dates the project is (the shared `get_timeline` joins dated steps of a sample or
measurement), `get_citation_details` for the project's citation with its DOI facts (the shared
`get_citation` only writes the text), and `get_readiness(page)` and `get_details(licenses)`, which
take what the page has gathered so far, so nothing is queried twice.

Checked by rendering every project, dataset, sample and measurement in the development data as a
visitor, as `staff.user` and as `regular.user` before and after the move: 297 responses, byte for
byte the same.

**Revisit if:** a story finds a method that belongs on one page's plugin alone.

**ADR:** docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md

### D8 — Dates on the pages use `SHORT_DATE_FORMAT` and `YEAR_MONTH_FORMAT`

Every date the four pages and the cards write out goes through one of Django's named formats, so
it follows the active language: `SHORT_DATE_FORMAT` for a day, `YEAR_MONTH_FORMAT` for a month and
for the growth chart's axis and description. A date recorded only to the month is written as a
month, and one recorded only to the year as the year. In English a day now reads `09/29/2026`
where the prototype wrote `29 Sep 2026`, because the named format is the locale's own. If that
reads badly to the portal's audience, the change is one format name in the templates.

**Revisit if:** the maintainer prefers `DATE_FORMAT` (`Sept. 29, 2026`) for days.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D19 — The credit readers are methods of `RecordOverviewPlugin`, or already on the model

`contributions_of`, `roles_of` and `with_role` shared a subject with `get_credits` (a record's
credits), so they are now `get_contributions()`, `get_role_names()` and
`get_contributors_with_role()` on `RecordOverviewPlugin`, and `fairdm/core/overview.py` holds only the
six functions with no shared subject. `is_person` needed no replacement: `Contribution.is_person()`
already answers it, and the one place that holds a bare contributor (the dataset's JSON-LD) checks
`isinstance(person, Person)`. The measurement's steps became methods of its `Overview` plugin the
way the sample's did, with `procedure_steps` and `siblings_shown` as attributes a portal can replace.

**Revisit if:** a fifth record page needs the same readers, which would argue for the credits moving
onto the record's own manager.

**ADR:** docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md

### D20 — The People card lists everyone credited, so the tests that asserted the exclusion changed

`get_people` no longer takes `exclude`: the header names the leaders or creators and the People card
lists them again beside everyone else. Four tests written on this branch asserted the old rule and now
assert the new one. In `tests/test_core/test_project/test_plugins.py`,
`test_the_people_card_shows_everyone_else_and_not_the_leaders` became
`test_the_people_card_shows_everyone_credited_the_leaders_included`;
`test_when_everyone_credited_leads_the_people_card_is_left_out` became a test that a leader is listed
and a test that the card still shows with nobody credited; the face count and the "and N other
contributors" link moved from 20 to 22 people because the two leaders are counted. In
`tests/test_templates/test_overview_page.py`, `test_a_card_with_nobody_to_show_is_left_out` became
`test_the_people_card_shows_when_nobody_is_credited`. The card is found by a `data-card` attribute, not
by its wording.

**Revisit if:** the header stops naming people, which would make the repetition pointless.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D21 — Every side-column card is drawn, and the tests that asserted a card was absent changed

A card a page has now always renders, with a short line saying what is missing; only the readiness
checklist stays team-only. Each card carries a `data-card` attribute so a test finds it without
reading its wording. Three tests written on this branch asserted the old rule and changed:
`tests/test_templates/test_cards.py::TestFundingCard::test_with_no_funding_a_visitor_gets_no_card`
became `test_with_no_funding_a_visitor_still_gets_the_card`; in
`tests/test_core/test_project/test_plugins.py`,
`test_a_project_without_funding_shows_a_visitor_no_funding_card` became
`test_a_project_without_funding_still_shows_a_visitor_the_funding_card`, and
`test_the_team_of_a_project_without_funding_still_gets_the_card`, which counted card titles, was
removed because a visitor and a team member now see the same funding card. The dataset page has no
Funding card, since a dataset carries no funding. The location component still draws nothing when
it is given neither a location nor an empty line, so a caller must pass one.

**Revisit if:** a record type gains funding, which would add the card to its page.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D22 — The sample's editing pages leave the tab strip with `menu=False`, not as `extra_views`

The Edit, Descriptions, Keywords and Key Dates pages stay registered as plugins of their own and are
registered with `menu=False`, so they drop out of the tab strip while the Manage menu in the
sample's header links to them. Making them `extra_views` of the overview, as the dataset does, would
rename their URL names (`sample:key-dates` would become `sample:overview-key-dates`) and break the
two tests from `main` that reverse those names. This way the addresses and URL names are unchanged
and each page keeps its own permission. The menu is shown on `sample.change_sample`, the right the
pages themselves require.

**Revisit if:** the sample's editing pages are moved under the overview for another reason, at which
point the URL names change together with those two tests.

**ADR:** none — local to this feature, nothing downstream inherits it.

## The shared editing pages

From 024. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The request in #404 named the six pages, the four record types, the Manage menu and the
rule that each page is shown only to someone who may use it. Everything below fills a place where it
was silent.

### Clarifications (024, session 2026-10-02)

Questions answered while writing the old specification, as recorded there. FR numbers in them refer to the old 024 specification linked above.

These questions came out of reading the request against the code as it stands. Each was answered
from the request, the plan in #397 and the earlier specifications, without putting it to the
maintainer. The reasoning is in the sections below, which also list the answers the
maintainer should confirm.

- Q: Who may use each page? → A: Whoever may change the record uses the five editing pages, and
  whoever may delete it uses the delete page. Both are the rights the portal already checks today.
  This feature grants nothing new and takes nothing away. How those rights are given to a research
  team is #402's subject.
- Q: A project's and a dataset's key dates and identifiers are edited today on the same page as
  their other details. Do they stay there? → A: No. Each is edited on its own page, on all four
  record types, and the details page no longer carries them.
- Q: Descriptions are edited two ways today: one area per description type on a project and a
  dataset, and rows that are added and removed on a sample. Which does the shared page use? → A: One
  area per description type the record's vocabulary offers.
- Q: Keyword editing is to be rebuilt in #298. What does this feature ship? → A: The keywords page
  as it works today, registered on all four record types. #298 replaces what is inside it and
  inherits the registration, the keywords' Edit control and the access rule from this feature.
- Q: What does the details page edit on a sample or a measurement? → A: The fields its registered
  type offers for editing, which are the same ones offered when a record of that type is created. It
  does not offer moving a sample to another dataset or a measurement to another sample or dataset.
- Q: What stops a record being deleted? → A: What stops it today. A project with a public dataset is
  refused. A sample with measurements made on it is refused. Nothing else is added.
- Q: Do the addresses of the existing editing pages keep working? → A: Each record's own address
  does not move. The editing pages take one address pattern across all four record types, and the
  old addresses of the pages being replaced are not kept.
- Q: Can an addon add its own action to a record's page? → A: Not through this feature. It covers the
  six pages above and leaves alone whatever else the page carries.
- Q: Where is each page reached from? → A: From the panel that shows what it changes (settled on
  https://github.com/FAIR-DM/fairdm/issues/668): the header's Edit and the Details panel's Edit for
  the details, an Edit beside the keywords (Add keywords when there are none), an Edit on the
  descriptions, the notes, the key dates and the identifiers, and Delete as the last line of the
  Details panel. There is no central Manage menu.

### For the maintainer to confirm

Each of these changes what gets built and was not stated in the request. The specification is
written on the reading given here. If any is wrong, it is one requirement to change.

1. **Key dates and identifiers leave the details page.** On a project and a dataset they are edited
   today on the same page as the other details. The request lists them as entries of their own, so
   the specification moves them to their own pages and takes them off the details page (FR-016). The
   alternative is to keep them on the details page as well, which would mean two places to edit the
   same thing.
2. **Descriptions use one area per description type.** A project and a dataset edit descriptions
   that way. A sample uses rows that are added and removed, each with a type chosen from a list. The
   specification takes the first for all four (FR-020), because the vocabulary already says which
   descriptions a record can carry and the row form lets the same type be chosen twice. A sample's
   descriptions page changes as a result.
3. **The keywords page ships as it is, on all four record types.** Only a sample has a keywords
   page today. A dataset's was removed on the grounds that #298 would replace it whole. The request
   lists keywords among the six and puts the rebuild out of scope, so the specification registers
   the existing page everywhere (FR-022 to FR-024) and leaves its interior to #298. The alternative
   is to leave the keywords entry out until #298 is built. That is why keywords are the last story:
   dropping it costs nothing else.
4. **A sample's and a measurement's details page edits the type's own fields.** A sample's edit
   page offers only its name and image today, and a measurement has none. The specification makes
   the details page offer what the registered type offers on creation (FR-016), since the request
   says a measurement cannot be edited beyond what its create form offered. It does not offer moving
   a record to another dataset or sample (FR-017), because that changes who has rights over it and
   deserves a decision of its own.
5. **Deleting adds no new protection.** A project with a public dataset is refused, and a sample
   with measurements on it is refused, as now. A sample or a measurement in a public dataset can
   still be deleted by someone with the right, as it can be today through other routes. The glossary
   says publication constrains deletion. If a public dataset should also protect its samples and
   measurements, that is a requirement to add here (FR-031).
6. **The right to delete is the one the portal checks.** Deleting any of the four record types
   needs the manage level, which FS-008 settles. The specification does not change it
   (FR-012).

### Rights are the ones the portal checks today

The request says each page is shown only to someone who may use it. It does not say who that is.
The portal already has a right to change and a right to delete each record type, and FS-003 gives
portal roles their share of both. Using those keeps this feature to its subject, which is the pages,
and leaves granting rights to a research team with #402. Nothing in the specification depends on
#402 being delivered first.

### No dependency on a sibling feature

The specification relies on nothing the other six features in #397 deliver. The Manage menu exists
already on three of the four record types (FS-009). #401 adds page actions, overview cards and
replacing a plugin, none of which these pages need. #403 removes and adds tabs, and these pages are
not tabs. The epic's `Depends on:` footer is therefore empty.

### Manage menu entries from addons are out of scope

#397 lists the Manage menu as one of four places something can appear on a record's page, and #401
opens two of the others to addons. Neither issue asks for addons to add Manage menu entries. The
specification covers the six entries and requires that the menu's other entries survive (FR-009). A
general way for a plugin to contribute an entry would be a feature of its own.

### Old addresses are not kept

The existing pages sit at different addresses on each record type. Sharing one set means one
pattern. The package is at version 0.0.1 with no stable release, so the specification does not ask
for the old addresses to redirect. The record's own address is the one that must not move (FR-005),
because that is what a citation points at.

### Landing place after a deletion

A deleted sample or measurement leaves its dataset behind, so that is where the person lands
(FR-033). A project and a dataset land where they do today. The specification says only that the
page still exists, so the choice stays with the build.

### How a deletion is confirmed is left open

A project and a dataset are confirmed today by typing the record's name. A measurement may have no
name. The specification requires a deliberate confirmation and a statement of what goes with the
record (FR-030), and leaves the form of the confirmation to the build.

### Simultaneous edits are not detected

Two saves of the same page are applied in order and the later one stands. No editing page in the
portal detects this today, and adding it is not what the request asks for.

### No sketch before the build

Every page here is a form or a confirmation in a layout the portal already has, reached from a menu
that already exists. Nothing needs to be drawn first.

### Decisions made while planning the build

Read against `main` on 2026-10-07, after the profile editing pages (FS-004, FS-005) and FS-008 were delivered and #401 was
closed.

### D1. The right to delete is no longer uneven

Item 6 above described deleting a sample as needing the right to change its dataset, and deleting a
measurement as needing the right to delete its dataset. FS-008 changed both: deleting any
of the four record types needs the manage level, through `<type>.delete_<type>`. The delete page
asks that permission and nothing else. FR-012 holds because the page reads the right that exists.

**ADR:** none — the rule is recorded in 0025, and this page only reads it

### D2. A viewer who may see a record and not use a page gets 403, not 404

**Decision:** a request for an editing page answers 404 only when the viewer may not see the
record. A signed-in viewer who may see it is refused with 403, and a visitor is sent to sign in.
**Why:** FR-013 and FR-014 draw that line. The project and dataset pages answer 404 to every
refusal on a private record today, and FS-008 (old 022's D29) left that to be revisited when
these pages were rebuilt.
On a sample the old pages asked only for the permission, so a person granted
`sample.change_sample` for the whole portal, with no level on a record, could open the pages of a
sample they could not see. They now get 404. FR-014 is taken over a literal reading of FR-012 here,
and it is the rule the project and dataset pages already apply. A Data Curator is unaffected.
**Revisit if:** a refusal is found to reveal something the record's own page does not.

**ADR:** docs/adr/0026-a-records-editing-pages-are-six-shared-pages.md

### D3. The project's "Manage contributors" entry is not carried into the shared menu

**Decision:** the shared Manage menu has the six entries and no entry for contributors.
**Why:** FS-008 (old 022's FR-007) says managing contributors must not appear in the Manage menu.
The entry on the project page predates it. FR-009 here keeps whatever else the menu carries, and it
was written with entries such as importing data in mind, none of which is in the menu today.
**Revisit if:** the Contributors tab stops being offered on a record type.

**ADR:** none — local to this feature, and the rule it follows is FS-008's

### D4. The keywords form is repaired to a working state

**Decision:** `KeywordForm` is changed so that it reads the configured vocabularies with a default
of none and no longer rewrites its own class. Nothing else about it changes.
**Why:** FR-024 asks for the page as it works today, and it does not work: the form raises for every
sample type because it reads a setting that does not exist. FR-023 asks for a page that works with
no vocabulary configured. The smallest change that satisfies both is this one.
**Revisit if:** #298 lands first, in which case US-4 only registers its page.

**ADR:** none — a repair inside this feature, and the form is replaced by #298

### D5. Dates and identifiers leave the details page, and the pages are registrations of their own

**Decision:** the six pages are six registered plugins, not additional views of the overview, and
dates and identifiers are edited on their own pages.
**Why:** the specification asks for both (FR-003, FR-016). Architecture decision 0008 says the
opposite on each point, so a new record supersedes it.
**Revisit if:** never without a new specification.

**ADR:** docs/adr/0026-a-records-editing-pages-are-six-shared-pages.md

### D6. Started while another pull request is open

**Decision:** the build started while #383, which shows a record's image as a banner on its
overview, is open and waiting for review.
**Why:** the maintainer asked for this feature to be built now. #383 changes the overview's header
image and two user guide pages. If it merges first, this branch is brought up to date before it is
marked ready.
**Revisit if:** #383 changes the overview's actions block.

**ADR:** none — an ordering note for this run

### D7. The review's findings, and what was done with each

One reviewer read the plan through three lenses before any code was written. One finding was high:
a form built by the registry draws its own form element, which would have left the page's Save
buttons outside any form. The plan now turns that off (D4, D7 of the plan). The others changed the
order in which old code is removed so no story leaves a broken page, limited the measurements a
sample's delete page names to those the viewer may see, and removed one test nothing asked for.

One edge is recorded and built the simple way: a person who holds the manage level on a sample
alone, and no level on its dataset, lands on the dataset list after deleting it, because they may
not open the dataset.

**ADR:** none — review record for this feature

### D8. The shared pages are imported from the last of the four record plugin modules

**Decision:** `fairdm/core/editing.py` is imported at the foot of `fairdm/core/measurement/plugins.py`,
not at the foot of `fairdm/core/project/plugins.py` as the plan says.
**Why:** plugin discovery loads the project, dataset, sample and measurement modules in that order.
Importing from the project module registers the six pages on `Sample` and `Measurement` before
those models' own overview pages, and an existing test in `tests/test_contrib/test_plugins/`
(`test_a_predicate_written_to_the_wrong_signature_hides_its_entry`) takes the first plugin
registered on `Sample` to be the overview. Importing from the measurement module keeps each
overview first on every record type and leaves that test as written.
**Revisit if:** a fifth core record type is added, or that test stops reading `registered[0]`.

**ADR:** none — an import placement

### D9. Dates and identifiers on the details page draw stacked until they leave it

**Decision:** `EditDetails` sets no template of its own. A project's and a dataset's identifier and
date rows draw in django-mvp's default stacked layout, where the dataset's old update page drew
them as a two-column table through `dataset/plugins/update.html`.
**Why:** the shared page serves four record types and only two of them carry row sets, and US-2
takes the rows off this page. A template that exists for two stories would be deleted by US-2.
**Revisit if:** the stacked rows read badly enough that US-2 should not wait.

**ADR:** none — a short-lived layout choice

### D10. An empty crispy helper is falsy, so the registry's own button never nests

**Decision:** `EditDetails.get_form` still sets `form_tag = False` and empties `inputs` on any form
that carries a helper.
**Why:** django-mvp draws the helper only when `form.helper` is truthy, and a `FormHelper` with no
layout is falsy. The registry's default form therefore never nested a second `<form>`. A form whose
helper has a layout does, and a portal can supply one through its configuration. The test
`test_a_form_whose_helper_draws_its_own_tag_and_button_still_gives_one_form` builds such a form.
**Revisit if:** django-mvp stops drawing the helper from `form.helper`.

**ADR:** none — a test note

### D11. The sample keywords page is reachable from the menu and fails to open

**Decision:** the Manage menu keeps the sample's keywords item through the component's slot, and the
tests assert the item and not that the page opens.
**Why:** `Keywords` in `fairdm/core/sample/plugins.py` sets no `model`, `queryset` or
`get_queryset`, and the page raises `ImproperlyConfigured` on the base commit. Repairing the
keywords page is story US-4.
**Revisit if:** US-4 lands, when its page tests take over.

**ADR:** none — a pre-existing fault left for US-4

### D12. The descriptions page does not handle a vocabulary with no types

**Decision:** `EditDescriptions` draws the form its vocabulary gives it and has no separate
state for a record type whose description vocabulary offers nothing.
**Why:** the four core vocabularies are fixed and never empty, so the state cannot occur on a core
record, and a test of it would have to empty a vocabulary by patching library internals. The
specification lists the edge as a requirement for a record's vocabulary, which only a portal that
replaces one could meet.
**Revisit if:** a portal can configure a core record's description vocabulary, or a test seam for
an empty vocabulary exists.

**ADR:** none — a scope note

### D13. The Manage menu draws no divider or flag for the delete entry yet

**Decision:** `manage_menu` entries carry a label, an icon and an address, and
`<c-actions.manage>` draws them in order. The delete entry reaches the menu through the
component's slot, with its own divider, until the delete page is registered.
**Why:** the plan gives each entry a flag marking the delete entry and a divider before it. Nothing
in this story registers a delete page, so neither branch could be exercised by a test.
**Revisit if:** the delete page is registered, when the flag and the divider move into the
component.

**ADR:** none — deferred to the story that needs it

### D14. Existing tests changed in story 1 were checked against the list in the progress log

Twelve existing test modules were flagged as changed. Each change is one the task list allows: the
test requested a page this feature removes or reversed its old URL name. The build's progress log named every class. The two reversals of behaviour are the ones decisions D2 and D3
record.

**ADR:** none — a record of a check on this feature's tests

### D15. The key dates and identifiers pages draw their rows as a table

**Decision:** `EditKeyDates` and `EditIdentifiers` use `editing/rows.html`, which extends
django-mvp's `form_view.html` and asks `<c-form.formset>` for its `tabular` layout.
**Why:** a row is a type and a value, which reads as a table. The layout is chosen in the page
template's `formset` block, and neither the view nor the row set can ask for it, so one small
template serves both pages. It is the layout the dataset's old details page used for the same rows.
**Revisit if:** django-mvp lets a row set name its own layout.

**ADR:** none — a layout choice

### D16. The vocabulary-with-no-types state is not built for dates and identifiers

**Decision:** the key dates and identifiers pages have no separate state for a record whose
vocabulary offers no date types or no identifier types.
**Why:** the four core date vocabularies and the four core identifier vocabularies are fixed and
never empty, so the state cannot occur on a core record, and a test of it would have to empty a
vocabulary by patching library internals. This is the same reasoning as D12.
**Revisit if:** a portal can configure a core record's date or identifier vocabulary.

**ADR:** none, a scope note

### D17. `DateForm` is left in place

**Decision:** `fairdm/contrib/generic/forms.py` keeps `DateForm`, which only the removed
`KeyDatesPlugin` used.
**Why:** the instructions for this story forbade tidying that module. It was reported as dead code
when the story was done.
**Revisit if:** a later tidy of that module is scheduled.

**ADR:** none, a scope note

### D18. Existing tests changed in story 2 were checked against the list in the progress log

Five existing test modules were flagged. The row-set tests on the old details pages are replaced by
the tests of the two new pages, and the tests of one save covering a form and its rows no longer
have a page to describe, because a page is now either a form or rows. The build's progress log
named every class.

**ADR:** none — a record of a check on this feature's tests

### D19. Any measurement that blocks a deletion is named only if the viewer may see it

**Decision:** the delete page filters every protected measurement through
`Measurement.objects.visible_to(request.user)`, not only the ones that block a sample. Those the
viewer may see are named by `name_of`, the rest are counted in the `protected_unlisted` context
entry, and a small template over django-mvp's `delete_view.html` draws that count.
**Why:** a dataset whose samples another dataset measures is refused by the same RESTRICT relation,
and its old page printed `str()` of a measurement from a dataset the viewer might hold no level on.
One rule on the page closes both, and `str()` of a measurement is its value, not its name.
**Revisit if:** a record type other than a measurement can sit in a dataset the viewer cannot see.

**ADR:** none, a scope note

### D20. The delete entry is drawn after the menu's slot items

**Decision:** `<c-actions.manage>` draws the delete entry, after a divider, within the entries
loop, so a sample's Edit keywords item, still passed through the slot, comes after it until the
keywords story removes that item.
**Why:** the component draws the entries and then the slot, and moving the slot above the entries
would change where every record's own items sit. The keywords item goes in the next story.
**Revisit if:** the keywords story is dropped.

**ADR:** none, a scope note

### D21. Existing tests changed in story 3 are listed in the progress log

The old project and dataset delete pages are gone, so the tests that requested them were swapped to
the shared page where they assert something the new tests do not, and removed where they do. The build's progress log named every class.

**ADR:** none, a record of a check on this feature's tests

### D22. Existing tests changed in story 3 were checked against the list in the progress log

Eight existing test modules were flagged. Each change is to a test of a delete page this story
removes, or to one that reversed its URL name. The build's progress log named every class. The one reversal of behaviour is the 403 that decision D2 records.

**ADR:** none — a record of a check on this feature's tests

### D23. The helper reset moves onto the shared page base so the keywords page reuses it

**Decision:** the two lines in `EditDetails.get_form` that turn off a crispy helper's form tag and
empty its buttons are now `RecordEditingPage.without_form_tag`, and `EditDetails` and
`EditKeywords` both call it.
**Why:** the instructions asked for the keywords page to treat its helper as the details page does and not to
write a second copy. The details page had the reset inline, not as a function, so it was lifted
unchanged.
**Revisit if:** a page needs a different helper treatment.

**ADR:** none, a refactor inside the module

### D24. The keywords form shows and saves free-text keywords as well as vocabulary ones

**Decision:** `KeywordForm` offers the record's recorded tags as the choices of its tag input and
as its initial value, and passes the tags to `instance.tags.set` as one list.
**Why:** FR-022 asks the page to show the keywords a record carries and let them be removed. The tag
input drew no option for a recorded tag, so opening the page and saving it would have cleared every
tag. The save also called `set` with the tags spread as separate arguments, which the installed
taggit version rejects with a `TypeError`, so a save with any tag failed. On a record type with no
vocabulary configured the tag input is the whole page, so both repairs are what FR-023 needs.
Vocabulary fields are unchanged.
**Revisit if:** #298 replaces the form.

**ADR:** none, a repair inside this feature

### D25. The module that held the sample keywords page's base class goes with the page

**Decision:** `fairdm/contrib/generic/plugins.py` is deleted. It held `KeywordsPlugin` and nothing
else, and only the removed sample page used it.
**Why:** the plan removes code that only a removed page used.
**Revisit if:** none.

**ADR:** none — removing a module only the removed page used, local to this feature

### D26. Existing tests changed in story 4 were checked against the list in the progress log

Four existing test modules were flagged. The changes are to tests of the sample's old keywords page
and of the retired dataset keywords address, and to the readiness link set, which gains the keywords
page. The build's progress log named every class.

One unrelated test errored once in a full run and passed on the next:
`TestOrganizationUpdate` in the contributors tests, on a uniqueness collision between two
affiliations built from random data. Nothing in this feature touches it.

**ADR:** none — a record of a check on this feature's tests

### D27. The delete page drops hidden relationships and the record's own row from the cached walk

**Decision:** `DeleteRecord._collect_deletion_data` removes, once per request, the record's own base
row and every sample relationship that reaches a sample the viewer may not see, and keeps the
number of relationships removed in `related_unlisted`. The page draws that number in
`delete_record.html` beside the count of blocking measurements it already does not name.
**Why:** the instructions asked for the filter in `get_context_data`. The list in `related_objects` is
built by the parent view from the walk, capped at 25 rows per model, and the "and N more" line is
counted from the same walk. Filtering the walk keeps both honest: a hidden relationship cannot be
counted in the overflow, and the record's own row cannot take a place in the cap. The result is the
same as the instructions described.
**Revisit if:** a second kind of row that names another record needs the same treatment.

**ADR:** none — the rule is the one D19 sets for blocking measurements

### D28. The row pages hide the row set's heading with one stylesheet rule

**Decision:** `editing/rows.html` wraps its row sets in `.editing-rows`, and `fairdm.css` hides the
divider inside it.
**Why:** the maintainer asked at the walkthrough for the heading and its line to go, since the
page's title already names the rows. django-mvp 0.26 draws the divider above every row set with no
way to turn it off from the template.
**Revisit if:** django-mvp gains an option to draw a row set without its heading, which is asked
for in django-mvp/django-mvp#511. The wrapper and the rule then go, which is #448 here.

**ADR:** none — a layout choice on two pages

### D29. The delete page says what stops a deletion by its kind

**Decision:** `DeleteRecord` passes `protected_kind`, and `editing/delete_record.html` draws the
refusal itself, naming measurements or public datasets.
**Why:** the maintainer asked at the walkthrough for "measurements" in place of "records", so the
person knows what has to be removed. django-mvp's page has one sentence for every case and no block
around it, so the refusal is drawn in this project's template.
**Revisit if:** another kind of record comes to stop a deletion.

**ADR:** none — wording on one page

### D30. The keywords page offers free keywords alone

**Decision:** `KeywordForm` has one field, the free keywords. It reads no keyword vocabulary from
settings, and saving leaves the vocabulary keywords a record already carries as they are.
**Why:** the maintainer ruled at the walkthrough that the page should carry nothing but free
keywords, and that keyword editing against vocabularies is a feature of its own. The only
vocabulary the shipped settings offered was the list of contributor roles, on projects, which makes
no sense as keywords. This replaces D4 and D24 where they kept the vocabulary fields, and narrows
FR-022 and FR-024 to free keywords. The earlier form cleared a record's vocabulary keywords on every
save; this one never writes them.
**Revisit if:** #298 is built, which replaces the page.

**ADR:** none — the page is replaced by #298

## Editing a project's pages, as first built

From 013. This records the audit behind the rewritten `spec.md`, dated 2026-08-23. Each entry states what the
previous specification said, what the code does, which way it was settled and why. It exists so a
later reader can tell a deliberate narrowing from an oversight.

The previous specification was written on 2026-05-11 and described four views: a listing, a
creation form, an attributes form and a deletion page. All four were built and most of what it
asked for is present and correct. Three things changed underneath it. Later work added an image
field and a record of who created a project, neither of which it mentions. One requirement was
quietly abandoned in the code with a note explaining why. And one requirement was implemented
halfway, in a way that passes its test while doing nothing a user can see.

The larger change is to scope rather than to accuracy. The previous specification managed a
project's own fields and left its descriptions, dates and identifiers to the Django admin, which is
the thing the roadmap item exists to stop needing. Those records are now part of the feature.

### D2 — Descriptions, dates and identifiers join the feature

**Previous specification**: FR-018 excluded them, and the assumptions said related data was
"managed through separate, dedicated interfaces outside the scope of this feature". No such
interface was ever built, so in practice they were managed through the Django admin.

**Code**: `ProjectDescription`, `ProjectDate` and `ProjectIdentifier` exist as related models with
controlled type vocabularies (`models.py:155, 185, 257`) and are editable in the Django admin
(`admin.py:16, 70, 79`). There is no portal page for any of them. Issue #171 records the gap.

**Settled**: all three join the feature. Descriptions get a page of their own. Dates and
identifiers are edited alongside the project's own attributes. Issue #171 is closed by this feature
except for keywords.

**Why**: the roadmap item this feature serves is about managing records without the Django admin,
and a project whose descriptions can only be written by an administrator has not met it. The
application shell already provides view classes for editing related records alongside a parent, so
this is configuration rather than new machinery, which is what Article XIII asks for. Descriptions
are separated from the rest because they are long-form prose and the others are short values.

**Left open**: which of the shell's facilities fits each case, and how the descriptions page is
laid out. Both are settled during planning.

**ADR:** none — a scope boundary for this feature. What the pages do with related records is ADR 0008's subject.

### D3 — Keywords stay out

**Previous specification**: silent on keywords beyond excluding them from the attributes form.

**Code**: keywords are configured per portal through a setting, which the project filter reads to
build its filters (`filters.py:51-106`). There is no editing interface.

**Settled**: keywords remain uneditable through the portal and issue #171 stays open for them
alone.

**Why**: keywords are chosen from controlled vocabularies, and the package that will hold those
vocabularies is not yet integrated. Building a picker now means building it against a vocabulary
layer that is about to be replaced. This is a deferral with a named trigger, not an omission.

**ADR:** none — a deferral, recorded in the specification and in the issue that still holds keywords.

### D5 — The deletion refusal never says what it is refusing

**Previous specification**: FR-023 required the page to be redrawn listing the blocking datasets by
name, and SC-003 measured it.

**Code**: the refusal itself is correct and well placed. A signal on the project raises when a
public dataset exists (`models.py:280-298`), the page catches it inside the ordinary form flow and
puts the datasets into the page's context (`views.py:211-219`), and there is no custom request
handling, exactly as the previous specification asked.

Nothing then reads that context. The name it is stored under appears twice in the repository: once
where it is written, and once in a test asserting it was written. The page that renders is the
shell's standard deletion page, which reads a different name populated by a different mechanism:
the database's own protection, which this signal never triggers. What a user sees is the ordinary
confirmation page, unchanged, still inviting them to delete, with no explanation and no dataset
named.

**Settled**: the specification keeps its requirement. This is a defect and closing it is work in
this feature.

**Why**: the requirement was right, and the direction of this drift is that the code is wrong. It
is worth recording how it survived: the test asserts the datasets reached the context rather than
that they reached the reader, so it passes on an implementation that shows the user nothing. The
replacement test asserts on what the page says.

**ADR:** none — page-level behaviour on one page, superseded in this same feature by showing the refusal on open.

### D6 — The pages use a mechanism the shell has deprecated, and their links are broken

**Previous specification**: silent on navigation entirely. It specified four pages and never said
how anyone reaches them.

**Code**: the listing and attributes pages set attributes named for permissions
(`views.py:44-45, 150-151`) that the shell renamed at 0.16 and removes at 0.18. They still work,
they emit a deprecation warning, and despite their names they decide only whether a link is drawn.
Two consequences are visible now. The deletion page sets none of them, so its back link resolves to
nothing and renders empty. The attributes page draws no link to deletion. Beyond that, no page in
the feature links to any other: neither the project's own page nor its listing entry mentions the
attributes, descriptions or deletion pages, so all three are reachable only by typing an address.

**Settled**: navigation joins the feature. The attributes are renamed to the shell's current ones,
the missing links are added, and each page's links are tested for resolving.

**Why**: these are this feature's own pages, and a page nobody can reach has not been delivered.
The rename is on a removal clock that would otherwise be hit blind, and the two names differ in a
way worth writing down: the old one reads as though it controls access and it never did. Access is
checked separately on every page, as it was before.

**ADR:** none — replacing a superseded attribute name with its current one. Mechanical, and the deprecation notice is the record.

### D9 — Undocumented behaviour, now written down

Found during the audit, correct, and previously unrecorded. Each is now in the specification.

- A project records who created it (`views.py:94`, `models.py:113-125`). Added by later work.
- A project's image is validated for size and rendered through a thumbnailing widget
  (`forms.py:24-32`). Added by the image field specification, 015.
- Creation, change and deletion each report success to the user. The shell does this.
- A page's configured destination is overridden by a validated destination in the request when one
  is present. The shell does this, so the destinations in this specification are what happens
  absent that, not guarantees.

**ADR:** none — the specification itself is the record of what was undocumented.

### D10 — A record's pages are one registered collection, not one registration each

**Previous specification**: silent on how a page is addressed. The pages were given routes of their
own, outside the portal's per-record navigation, which is why none of them links to any other.

**Code**: a navigation entry's address is built from the record's name and the registration's own
name, so a page addressed independently can never appear in that navigation. Rendered as an
anonymous visitor, a project's navigation offers datasets, export, configure and contributors, with
no entry for the project itself and no entry marked as current.

**Settled**: the project's own page is its overview registration, and the attributes and deletion
pages belong to that registration rather than standing beside it. `ProjectConfigure` and the
independent editing and deletion routes are retired.

**Why**: a registration carries one navigation entry. One registration per page fills the record's
navigation with noise as soon as add-ons contribute their own, so a registration is a collection of
related functionality with a single entry, and the collection's own template links whatever else it
owns. The portal was built this way until three months ago: nine registrations existed against a
project, among them the overview, the editing page and the deletion page, and the record's address
method returned the overview. The registry rework of 2026-08-11 cut them to three while migrating to
decorator arguments, and six lost their registration in the move with no reason recorded in any
commit message, specification or plan. This restores an architecture that was dismantled in passing.

**Left open**: the layout of the overview template, which links the collection's other pages. Out of
scope here per FR-047.

**ADR:** docs/adr/0008-one-editing-page-per-record-with-its-rows-inline.md

### D11 — One address prefix, and it is the plural one

**Previous specification**: silent. The convention was never written down, and both forms are in use.

**Code**: a project is at `projects/<uuid>/` while the pages registered against it mount under
`project/<uuid>/`. Datasets carry the same split. Samples are plural already, and measurements are
singular throughout.

**Settled**: the singular form goes. A project keeps `projects/<uuid>/` and its pages become segments
below it.

**Why**: the plural address is the one a reader may have cited, and the inconsistency is worth
removing rather than entrenching. The cost is that the pages already registered against a project —
contributors, datasets, export — change address, which is accepted.

**Left open**: nothing for this feature. Datasets and measurements are raised separately so the
singular form leaves the repository in one pass rather than one record type at a time.

### Decisions made while building the shared pieces

Short decision records from building the shared pieces. Lighter-weight than the
entries above: these are choices made while building, not settled during
planning.

#### `fields` on `RelatedRecordInline` is a tuple, not a list

**Decision**: `RelatedRecordInline.fields = ("type", "value")`.

**Why**: it was first written as a list. `BaseInlineFormSet.__init__` appends the parent foreign
key's name to `form._meta.fields` in place when it is a list
(`django/forms/models.py:1115-1118`), and `get_factory_kwargs()` passes the class attribute through
by reference, so building one subclass's formset (`ProjectDateInline`) permanently mutated the
shared base class attribute for every other subclass, including `DatasetDateInline`'s. Reproduced
with a failing test (`test_each_subclass_names_only_its_model`) before fixing; kept as a permanent
regression test (`test_building_one_declarations_formset_does_not_mutate_the_shared_fields_tuple`).
A tuple is immutable, which routes Django through its own copy-on-write branch instead.

**Revisit if**: a future subclass needs to override `fields` with something other than a 2-tuple —
still fine as a tuple, but worth re-reading this note before changing it back to a list for any
reason.

#### The row sets and the descriptions form are separate modules

**Decision**: `fairdm/core/related_records.py` (row sets) and `fairdm/core/descriptions.py`
(the vocabulary form) are two files, not one.

**Why**: built together first, in one module, since both are "shared related-record pieces" per
the instructions. Split before committing so each task keeps its own clean commit, and because they serve
different consumers later: US-3's attributes page lists row sets, US-4's descriptions page uses the
form. Keeping them apart now means neither future story imports something the other doesn't need.

**Revisit if**: nothing currently anticipated - this is a module-boundary call, not a load-bearing
constraint.

#### The shared rule's message drops "collection" from the dataset wording

**Decision**: `date_ordering_formset`'s message reads "The %(noun)s's end date (...) cannot be
before its start date (...)" for both project and dataset, rather than keeping the dataset-specific
"collection end date"/"collection start date" phrasing the duplicate carried.

**Why**: the rule is parameterised on the noun alone (as the instructions specify), not on a
per-record-type phrase fragment. No test in this repository asserts the literal error string - the
existing admin tests for both `ProjectAdmin` and `DatasetAdmin` assert refusal (`response.status_code
== 200`, no object created), not wording - so this was free to standardise. Recorded here because
it is still user-facing text that changed on purpose.

**Revisit if**: a future test starts asserting the literal message text, or a portal's translators
report the wording is now ambiguous for dataset collection dates specifically.

### Decisions made while building the pages

#### `ProjectDatesInline` (identifier row set + ordering rule combined) lives in `plugins.py`, not `related_records.py`

**Decision**: the subclass that pairs `ProjectDateInline` (from `related_records.py`) with
`date_ordering_formset(ProjectDate.START_TYPE, ProjectDate.END_TYPE, ...)` is declared in
`fairdm/core/project/plugins.py`, next to `Attributes`, rather than added to
`related_records.py` alongside the base declarations.

**Why**: the story's instructions scope it to `forms.py`, `plugins.py`, templates and
tests — `related_records.py` is a shared module built and tested in an earlier phase and is not
to be rebuilt or extended here. More fundamentally, *which* shared rule pairs with *which* shared
declaration is a choice this page makes for itself (plan P6: a dataset's dates page will pair the
same `DatasetDateInline` base with its own `CollectionStart`/`CollectionEnd` parameterisation) —
it is page-specific configuration, not a third shared declaration.

**Revisit if**: three or more record types end up writing the identical
`<Type>DatesInline(<Type>DateInline)` combining pattern — at that point a small factory in
`related_records.py` (`with_ordering(base, start, end, message)`) might be worth it, but plan P6
already rejected a resolver-based version of this same idea for hiding the real difference
between record types that have an ordered pair and those that do not.

#### `Overview` mixes in `mvp.views.detail.CRUDDirectoryMixin` directly

**Decision**: `Overview` (a `TemplateView`-based registration, not a `DetailView`) gained
`mvp.views.detail.CRUDDirectoryMixin` in its own bases, plus `model = Project`, `directory =
["update", "delete"]` and a `crud_views` override reversing those two actions to `Attributes`'
and `Delete`'s registered names (`project:overview-attributes`/`-delete`) rather than the
default `{model_name}-update`/`-delete` shape, which resolves to the standalone routes this
feature retires.

**Why**: the instruction was to switch the shell's existing action-link mechanism on
rather than write a parallel one, and `detail_view.html` (which `project_detail.html` extends
without overriding `page.actions`) already checks `directory.update_url`/`directory.delete_url`
and draws "Edit"/"Delete" buttons — it was simply never wired up for `Overview`, because
`OverviewPlugin`/`FairDMTemplateView` builds on `MVPTemplateView`, which carries no
`CRUDDirectoryMixin` at all (only `MVPDetailView` does, and `Overview` is not one — it has no
`SingleObjectMixin` of its own; the record comes through `Plugin.base_object`). No existing code
in this repository mixes `CRUDDirectoryMixin` into a plain `TemplateView` this way; it is the
first instance.

**Revisit if**: a later record type's own page (dataset, sample, measurement, per plan P6) needs
the same treatment — the shape here (mixin + `model` + `directory` + `crud_views` override +
one `show_<action>_action` per extra view, reusing that view's own `permission` string rather
than restating it) generalises directly.

#### `Delete.get_back_url()` falls back to the project, not the list

**Decision**: overridden rather than left to `MVPDeleteView`'s own `get_back_url()`, which falls
back to `resolve_crud_url("list")`.

**Why**: `Delete`'s own `directory` (inherited default, unset) carries no `"list"` entry, so
`resolve_crud_url("list")` always returns `None` regardless of `show_list_action` — the shell
rendered the "Go Back" control as a destination-less `<button>` (`cotton/button.html` picks the
element by `href|yesno:"a,button"`). Even set to a working list URL, "list" is the wrong
destination: from a project's own deletion page, "back" means back to the project being
considered for deletion, not the collection everyone reaches it through (FR-044). The `?back`
query-string override is preserved unchanged — only the two-step fallback chain's *final* step
changes, from `resolve_crud_url("list")` to `self.base_object.get_absolute_url()`.

**Revisit if**: `Delete` ever gains a genuine `"list"` action of its own — the override would then
need to choose explicitly between the two rather than only ever preferring the project.

### Raised separately

Found while checking the specification against the code, real, and not this feature's work.

- **Issue #174** — the attributes page fetches its project without using the queryset the view
  declares, so no prefetching applies and the fetch runs twice on a submission. Already open.
- **Issue #173** — the project's forms and views resolve their translations when the module is
  imported rather than when a page is rendered, so a portal serving more than one language gets
  whichever was active at startup. Already open.
- **The project's own page decides visibility by comparing against a bare number** rather than the
  named value (`views.py:256`). Inside a method this feature does not otherwise touch, and the page
  itself is out of scope. Raised separately.
- **Issue #283** — datasets and measurements keep the singular address prefix that D11 removes from
  projects. A dataset's pages mount under the singular form while the dataset itself is plural, and
  measurements are included under the singular form throughout. Samples are already plural. Raised
  separately so the convention lands across the repository rather than one record type at a time.
- **An extra view's owner `check` is not actually consulted through a real HTTP request** —
  verified while linking the project's pages, not this feature's to fix (touches shared
  `fairdm/contrib/plugins/base.py`/`access.py`, and the instructions forbade changing `check`).
  `Plugin.has_permission()` calls `can_open(self.__class__, ...)`, and `can_open` reads
  `owner = getattr(view_class, "plugin_class", None) or view_class` — but `plugin_class` is only
  ever set as an *instance* attribute, by `View.as_view()`'s `cls(**initkwargs)` call inside
  `Plugin.get_urls()`'s `mount()` closure. Reading it off the *class* (`self.__class__`, not
  `self`) therefore always finds the un-set `ClassVar` default (`None`), so `owner` resolves to
  the extra view itself, never its declared owner. Concretely: `Attributes.check` (unset, default
  `True`) is what actually gates a real request to the attributes page — `Overview.check`
  (`project_is_visible`) is never reached — so a private project is reachable through `Attributes`
  or `Delete` by anyone holding the model-level permission alone, with no `view_project` grant at
  all. Reproduced directly: `can_open(Attributes, request, private_project)` returns `True` for a
  user holding only global `change_project`, no per-object grant, on a `Visibility.PRIVATE`
  project. The existing test believed to cover this
  (`TestTheOverviewGuardsAPrivateProjectsVisibility.test_the_attributes_page_inherits_the_visibility_check_from_its_owner`,
  `tests/test_core/test_project/test_plugins.py`) passes for an unrelated reason — its fixture's
  user is refused by the `permission` check alone, so it never exercises whether `check` itself
  was inherited. `tests/test_core/test_project/test_plugins.py::TestAttributesPageOverHTTP::test_a_user_holding_change_permission_at_the_model_level_is_admitted`
  independently demonstrates the same gap is already relied upon as intended behaviour (its
  docstring: "the retiring standalone page's behaviour and must survive"), which is what makes
  this a design question for the registry's own maintainer rather than a one-line fix here.
- **FR-045 — "the attributes page MUST offer the deletion page to a user who may delete the
  project" — has no task among the plan's US-5 tasks and so was not built here.**
  `form_view.html` (the attributes page's own template, via `MVPUpdateView`) already has a slot
  for exactly this: `{% if delete_url %}` in its `actions` block, fed by
  `MVPUpdateView.get_delete_url()` → `resolve_crud_url("delete")`, gated by
  `show_delete_action`/`crud_views["delete"]` on `Attributes` itself (not `Overview` — a
  different instance of the same mechanism the project's own page switched on). Left alone rather than added
  speculatively: the story's acceptance criteria are what was authorised, and
  its instructions called for keeping to scope. Flagged here so it is not read as
  forgotten.

**ADR:** docs/adr/0010-record-addresses-name-the-record-type-in-the-plural.md

### D13 — The descriptions page belongs to the project's page, and takes no navigation entry

**Previous specification**: FR-050 required every page to be registered against the record, and this
plan read that as one registration each for the project's page, its descriptions page, and its
update and deletion pages as belongings of the first.

**Code**: the descriptions page was a registration of its own, so the navigation strip carried a
"Descriptions" entry beside Datasets and Export.

**Settled**: it belongs to the project's page, exactly as the update and deletion pages do. The
strip carries one entry for the whole collection, and the project's own page draws the link.

**Why**: a navigation entry per page does not scale. Every add-on that registers a page against a
record competes for the same strip, and a strip carrying one entry per action stops being
navigation and becomes a list of everything. One entry per collection, with the collection's own
page linking the rest, is the design the registry's additional-view mechanism exists to support.

The earlier reasoning — that the descriptions page should match Dataset and Sample — was matching
the wrong thing. Those two are registrations because nothing has restructured them yet, not because
that is where they should end up.

**Left open**: datasets and samples still register their descriptions and key-date pages
separately. That is their own restructuring and is not this feature's work.

**ADR:** docs/adr/0011-one-navigation-entry-per-collection.md

### D14 — Every page states its own visibility rule, because inheriting one does not work

**Previous specification**: silent. FR-051 required each page to state its own permission and said
nothing about visibility.

**Code**: the project's page declared the visibility rule and its belongings were expected to
inherit it. They do not. The decision is made from the view class, and the link back to the owning
page is only ever set on the view instance, so the owner resolves to the page itself and its own
permissive default is what applies.

**Reproduced through a real request**, not by reading: for a user holding the model-level right to
change projects and no grant at all on one particular private project, the project's own page
returns 403 and its update page returns 200.

**Settled**: every page states its own visibility rule. Nothing relies on inheriting one.

**Why**: a rule that silently does not apply is worse than no rule, because the page carrying it
reads as guarded. Stating it per page costs one line and is checkable by reading the page. The
underlying resolution defect belongs to the registry rather than to this feature, and is raised
separately.

**Left open**: the registry's owner resolution is still wrong for every additional view in the
repository, including the contributor pages. Raised as issue #284.

**ADR:** docs/adr/0012-every-page-states-its-own-access-rules.md

### D15 — The stated visibility rule admits a record-level holder of the page's own permission, not bare `project_is_visible`

**Previous specification**: D14 settled that `Update` and `Delete` each state a visibility rule
directly. It did not specify the rule's exact predicate, on the assumption that reusing
`project_is_visible` verbatim — the same one `Overview` and `Descriptions` already use — was the
obvious, and only, implementation.

**Code (probed by running the suite, not by reading)**: reusing bare `project_is_visible` on
`Update` and `Delete` regressed 29 previously-accepted tests in `test_views.py` (identifier and
date row sets, atomic submission, the whole `TestProjectDeleteView` class) and one more in
`test_plugins.py` — every one a real request granting `change_project` or `delete_project` at
record level on a private project (the default), expecting 200. `project_is_visible` requires
`project.view_project` specifically; a record-level grant of `change_project` alone does not carry
it, because Django-guardian treats permissions as independent grants with no implied relationship.

**Settled**: `Update` and `Delete` use `visible_to_holder_of(permission)`
(`fairdm/core/project/plugins.py`), not bare `project_is_visible`. It is `project_is_visible`,
plus: a private object also stays visible to a user holding `permission` — the page's own,
`change_project` or `delete_project` — on it specifically, checked at record level only
(`request.user.has_perm(permission, obj)`, which per `fairdm.contrib.plugins.access.has_perm`'s
own docstring consults only the object-level backend once an object is passed, never the
model-level one). `Overview` and `Descriptions` are unchanged — bare `project_is_visible` was
already correct for them and nothing regressed there.

**Why**: `conftest.py`'s `user_with_change_permission` fixture already documents the reasoning
this decision needed: "a project is private by default and its pages check visibility, so a
holder of editing rights who cannot view the record is a state no grant path produces —
registering a project gives its creator all five rights at once. Granting change alone here would
model a user who cannot exist." `ProjectCreateView.form_valid` confirms it: creation grants
`view_project`, `change_project`, `delete_project` and both metadata permissions on the record in
one pass. So a record-level grant of `change_project` is itself evidence of legitimate access —
refusing it as if it were the D14 defect would refuse every ordinary editor of a private project,
not just the scenario D14 names. The record-level restriction (object-only, not model-level) is
what keeps D14's actual fix intact: a user holding `change_project` **only** at the model level —
D14's reproduction case — still finds no grant on `request.user.has_perm(permission, obj)` and is
refused exactly as before.

**Left open**: nothing for `Update`/`Delete`. Whether `Descriptions` should get the same
`visible_to_holder_of` treatment (rather than bare `project_is_visible`) is not raised here
because nothing in this story's tests exercises a record-level-`change_project`-without-`view`
holder against it — `TestDescriptionsPageStatesItsOwnPermission` and its siblings all use
`user_with_change_permission`, which the fixture's own docstring says always carries view rights
too. If a future story adds that test, the same asymmetry would surface there.

**ADR:** none — a detail of how ADR 0012's rule is written for these pages, recorded there.

### D19 — Eleven names split across two pages, not one

**Previous specification**: the task's acceptance text: "Put each name where a reader would look for
it, not in one dumping-ground page."

**Code**: `RelatedRecordInline`, `ProjectDateInline`, `ProjectIdentifierInline`,
`DatasetDateInline`, `DatasetIdentifierInline` (`related_records.py`), `date_ordering_formset`
(`formsets.py`) and `VocabularyDescriptionsForm` (`descriptions.py`) share one purpose stated in
their own module docstrings almost verbatim: "This module is not itself a page, view or URL —
later stories register those and list the pieces declared here." `project_is_visible` and
`visible_to_holder_of` (`project/plugins.py`) are a different kind of thing — visibility-check
functions a reader meets while reading `create_a_plugin.md`'s existing "Who can see it, and who
can open it" section, which already explains `check` in the abstract.

**Settled**: the seven building-block names get one new page,
`docs/contributing/record-page-building-blocks.md`, grouped by the shared purpose the source
itself already states rather than split one-name-per-page. The two visibility functions become a
worked-example addition to `create_a_plugin.md`'s existing section on `check`, rather than a page
of their own.

**Why**: "not in one dumping-ground page" reads as a prohibition on grouping by *convenience*
(alphabetical, by-file, whatever is fastest to write), not a prohibition on grouping by *topic*. A
reader who wants to know how a record's page gets its dates and identifiers finds all of that in
one place; a reader learning `check` finds a real example where the abstract explanation already
lives, instead of a cross-reference to an unrelated page.

**Left open**: `Overview` (`project/plugins.py`) needed no separate placement — the rewrite of
`base-views.md` already names and links it while explaining what replaced the removed
`ProjectDetailView`.

**ADR:** none — where eleven names were documented. Local to this feature.

### D20 — One precision-aware date comparison, three consumers

**Previous specification**: none. The review of the final diff found the fault.

**Code**: `formsets.py`'s `date_ordering_formset` carried its own copy of the precision-aware
comparison two `PartialDate` values need. `ProjectDate` and `DatasetDate` already carried one
each, identical to it and to each other, both predating this branch. Lifting the admin's two
hand-rolled date rules into one shared formset had therefore reduced the duplication it was
extracted to remove while adding a third copy of the comparison underneath it.

**Settled**: the comparison moves to `fairdm/core/dates.py` as `precedes()`. The formset and both
models call it. Three copies become one.

**Why**: this is the algorithm every date rule in the platform turns on, and getting it wrong is
silent — a wrong precision branch accepts a backwards pair rather than raising. Three copies is
three places to fix it. The shape of each record type's rule stays duplicated per record type,
which is a deliberate earlier decision (FS-012, Article III) about the *rule*, not about the
comparison it calls.

**Left open**: `_sibling_value` is still a copy on each of the two models. It is a queryset over
the model's own table, so a shared version would take the model as an argument and save nothing.

**ADR:** none — where one function lives. Local to this feature.

## Editing a dataset's pages, as first built

From 014. The previous specification was written on 2026-05-12, before the project's equivalent pages were
rewritten, and describes four standalone views. This records what was found when it was checked
against the code on 2026-08-25, which way each disagreement was settled, and why.

The short version: the code does very nearly what the old specification said, and the old
specification asked for the wrong thing. The four views work and are tested. What they are not is
part of the portal — no page links to them, they sit under two different address prefixes, and the
record's own metadata pages each take a navigation entry of their own. The project's pages had all
the same faults and were repaired in 013. This feature applies that repair to datasets.

### D2 — No deletion refusal for datasets, a warning instead

**Previous specification**: assumptions said "no model-level deletion guard is required for
datasets", protected only by name confirmation and the permission check.

**Code**: agrees.

**Settled**: the old specification's outcome stands and its reasoning is replaced. A **published**
dataset may not be deleted, because others may cite it and reuse its data. Publication is the later
feature above, and no such state exists yet, so nothing in this feature refuses a deletion — not
even for a public dataset, and not for one holding samples and measurements. What the deletion page
gains is a prominent warning naming what will go with the record: how many samples, how many
measurements, and that descriptions, dates and identifiers go too.

**Why**: the right question is not whether a record is visible but whether anything outside the
portal has come to depend on it, and today nothing can. Refusing to delete a public dataset would
punish the researcher for having advertised their work, and would make the visibility switch a trap
— flip it once and the record can never be removed. The real protection arrives with publication.
Meanwhile the honest defence against an accidental deletion is telling someone what they are about
to destroy, which is exactly what the page never did.

### D4 — The keywords page is removed, not carried over

**Previous specification**: silent on keywords.

**Code**: a `Keywords` page is registered against the dataset with a navigation entry of its own,
built on a form that reads vocabularies out of portal settings. It is the only registration of that
page anywhere — no other record type has one.

**Settled**: the page is removed. Keyword editing is rebuilt whole, against the controlled
vocabularies, in a later specification.

**Why**: it had to move or go, because a record's pages now carry one navigation entry between them
(D7). Moving it would mean adopting an interface that is going to be replaced entirely, and paying
to relocate it first. The project side reached the same conclusion from the other direction: 013
deferred keywords rather than building them. This leaves the two record types consistent, at the
cost of a capability that was reachable only by someone who knew the address.

**Consequence**: the shared base page and its form become unused once this registration goes. That
is left as a finding rather than absorbed here — removing framework surface nothing registers is a
different kind of work with a different risk.

### D5 — The DOI box becomes identifier rows

**Previous specification**: FR-028 and the key entities described a dedicated `doi` field on the
form, format-hinted, which created and cleared an identifier record on save.

**Code**: agrees, and the mechanism is more delicate than the specification suggests — the field
writes through `update_or_create` on save and deletes the row when the box is emptied, none of
which is visible from the form.

**Settled**: the box goes. Identifiers are edited as typed rows on the update page, the same
facility the project's page uses.

**Why**: a dataset's identifier vocabulary holds DOI alone today, so the two arrangements are
equivalent right now and the bespoke one is strictly more code. The moment a second identifier type
is admitted, the box has to be replaced anyway, and until then it is a second way of writing the
same records that has to be kept in step with the first. The capability the researcher loses is
none; the format hint the box carried belongs to the identifier vocabulary, not to this page.

### D7 — A dataset's pages are one registered collection, not one registration each

**Previous specification**: specified four independent views and never mentioned navigation, the
dataset's own page, or how anyone would reach anything.

**Code**: the dataset's own page is a standalone view; its update and deletion pages are standalone
views; its descriptions and key dates are separate registrations, each taking a navigation entry.
Nothing links any of them to anything. No overview page is registered for a dataset at all, which
is why a template written for one sits in the app unused.

**Settled**: the dataset's own page becomes its registered overview, and the update, descriptions
and deletion pages belong to that registration rather than taking entries of their own. The strip
carries one entry for the whole collection, and the dataset's page draws the links.

**Why**: this is 013's D10 applied to datasets, and the argument is unchanged: a page per
navigation entry does not scale past a handful, and a record's management pages are one collection
from the reader's point of view. It also fixes the reason none of these pages was reachable — an
address nobody links to is a page nobody has.

### D8 — One address prefix, and it is the plural one

**Previous specification**: FR-029 to FR-031 named the four routes and required the plural form,
silently, by naming them.

**Code**: both forms answer. The dataset itself and its standalone pages sit under `datasets/`,
while its registered pages sit under `dataset/`. The two were never reconciled.

**Settled**: the plural form, throughout. A dataset keeps the address it has and its pages become
segments below it, so the pages registered against a dataset change address.

**Why**: 013's D11, and the convention it settled, applied here. The singular form leaving the
codebase is tracked separately as an issue covering the record types this feature does not touch.

### D10 — Undocumented behaviour, now written down

Behaviour the code has and the old specification never mentioned. All of it is kept.

- **A dataset nobody may see answers "not found", not "refused"**, on every page, so that the portal
  does not confirm a private dataset exists to someone guessing addresses. The API does the same.
  Worth stating, because the obvious reading of a permission requirement is the other answer.
- **The listing shows public datasets because the default way of asking for datasets excludes
  private ones**, rather than because the listing filters them out. The old FR-003 named the filter
  the listing used to apply. The mechanism changed when the model was rewritten and the outcome is
  unchanged and better — a page that forgets to filter now shows nothing rather than everything.
- **The licence carries a portal-configured default**, applied when a dataset is created, and the
  form pre-selects the same value. Both are deliberate.
- **The publication reference field removes itself** when the portal is running without the
  literature app installed. The page works either way.

### D13 — A measurement's link to its sample became a restriction rather than a protection

**Flagged**: FR-049 requires that deleting a dataset takes the samples and measurements beneath it.
It could not, and this was not a defect in the deletion page. `Measurement.sample` was
`on_delete=PROTECT`, and Django's collector raises against a protected row even when that row is
itself scheduled for deletion in the same operation. Samples with measurements recorded on them is
the ordinary shape of a dataset carrying data, so in practice no dataset holding data could be
deleted at all — through this page, through the project's page, or through the shell.

**Settled**: `on_delete=RESTRICT`, with a migration. It refuses the same thing at the level the
protection was placed to defend — a sample cannot be deleted out from under a measurement that
needs it, whether the measurement belongs to the same dataset or another one — and permits the
cascade when the measurement is going too. The existing assertions that a sample cannot be deleted
while measured are unchanged in substance; only the exception they expect differs.

**Why it matters**: the requirement said data attached to a dataset is deleted with it and warned
about beforehand, not that its presence blocks the deletion. Refusing was not a stricter reading of
the requirement, it was a different one, and it would have shipped as a page that works on empty
datasets and fails on real ones.

**Consequence**: `RestrictedError` is a sibling of `ProtectedError` under `IntegrityError`, not a
subclass, and the shell catches only the latter. A dataset whose samples are measured by another
dataset therefore raised out of the deletion page rather than drawing the refusal the template
already has. Handled in `FairDMDeleteView`, so the project's deletion page is covered by the same
path rather than by a copy, and raised upstream as django-mvp#308 to be removed when that lands.

## Recent activity

From 038. Each decision below was made without putting it to the maintainer, from the request, the
prototype he has seen and liked, and his decisions on
https://github.com/FAIR-DM/fairdm/issues/668. Each can be overturned before the build starts.

### Clarifications (038)

Questions answered while writing the old specification, as recorded there.

#### Session 2026-11-13

Each question was answered from the request, the prototype the maintainer has seen and liked, and
the decisions recorded on https://github.com/FAIR-DM/fairdm/issues/668, without putting it to him
again. The longer reasoning is in the sections below.

- Q: Which events are shown? → A: A project created, a dataset created, samples added to a dataset,
  measurements added to a dataset, a dataset published, a project's or dataset's details edited,
  and a contributor added to a project or dataset. Edits to samples and measurements, contributors
  added to samples and measurements, and deletions are not shown.
- Q: Does each sample added make its own entry? → A: No. As in the prototype, the samples added to
  one dataset on one day are one entry that says how many, and so are the measurements. Edits to
  one record on one day are one entry too.
- Q: What does the project page show? → A: The project's own activity and the activity of every
  dataset in it the viewer may open, including the samples and measurements added to those
  datasets. The dataset page shows the dataset's own activity, including its samples and
  measurements.
- Q: How is activity about a record the viewer may not open kept from them? → A: An entry is shown
  only to a viewer who may open the record it is about, decided when the page is viewed. A dataset
  made public later shows its earlier activity to everyone from then on. A dataset made private
  stops showing its activity to those who may no longer open it.
- Q: Where does a measurement count, when its sample is in another dataset? → A: In the dataset
  the measurement belongs to.
- Q: Does an entry say who did it? → A: A contributor being added names the contributor. Other
  entries name the record and what happened to it, as the prototype does, and not who made the
  change, since one entry can gather several people's additions.
- Q: Which day does an entry fall on? → A: The day in the portal's own time zone.
- Q: What does an existing portal show the day it upgrades? → A: The creation of its projects and
  datasets and the samples and measurements added to them, from when each was added. Publishing,
  edits and contributors added before the upgrade were never recorded and are not shown.
- Q: What happens to an entry about a record that is later deleted? → A: It is no longer shown. A
  count of samples or measurements added counts only those that still exist, and an entry whose
  count falls to none is not shown.

#### Session 2026-11-16

Both answers are the maintainer's own decisions.

- Q: Does this feature change django-mvp-community's recent-activity component so it can take the
  actions to show? → A: No. Changing it is outside that package's bounds. FairDM chooses the
  actions itself, keeps those the viewer may open, gathers them and hands them to the package's
  existing list of activity, which already draws a list it is given. The prototype's look comes
  through FairDM's own panel, and through FairDM's own version of a row where the package's row
  differs. django-mvp-community is not edited.
- Q: What does the project page show? → A: Project-level and dataset-level events only: datasets
  created and published, the project's and its datasets' details edited, people joining the
  project or one of its datasets, and per day, one line per dataset counting the samples added to
  it and one counting the measurements. A sample's or measurement's own changes never appear on the
  project or dataset pages. The dataset page follows the same rule for the dataset alone.
- Q: How many lines does the panel show? → A: The newest 8, with a link to the full list of the
  record's activity.

### D1 — The events shown

Shown: a project created, a dataset created, samples added to a dataset, measurements added to a
dataset, a dataset published, a project's or dataset's details edited, and a contributor added to
a project or dataset.

Not shown: edits to samples and measurements, contributors added to samples and measurements,
deletions and visibility changes.

The request names additions, publishing, edits and people joining. On a project or dataset page,
the reader wants to know what happened to that project or dataset. A portal edits samples and
measurements in bulk, and an entry per sample edit would bury everything else. A sample's own
history is its timeline on the sample page. A deletion leaves nothing to link to, and the reader of
a deleted record's page is not on it. Publishing already covers the visibility change a reader
cares about.

**ADR:** none — which events show is this feature's scope.

### D2 — Additions and edits are gathered by record and day

The samples added to one dataset on one day are one entry with a count, and so are the
measurements. Edits to one record's details on one day are one entry.

This is what the prototype shows, and it is what keeps an import of thousands of samples from
filling the panel. Whether each addition is recorded on its own and gathered when shown, or
recorded once per batch, is for the plan. The reader sees the same either way.

**ADR:** none — how lines are grouped is this feature's look.

### D3 — Visibility is judged when the page is viewed

An entry is shown only to a viewer who may open the record it is about, judged when the page is
viewed. Judging it when the activity was recorded would be simpler, and wrong twice over: a
dataset made public later would hide its own history from everyone, and a dataset made private
later would keep showing its history to people who may no longer open it. FS-008's rule
for who may open a record is used unchanged.

**ADR:** docs/adr/0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md

### D4 — Activity is recorded as not public in the activity package

django-activity-stream marks each action public or not, and django-mvp-community's feeds,
following page and recent-activity component show public actions to everyone, with no regard to
who may open the records they name. FairDM's records have their own visibility, which those feeds
cannot see. So every action FairDM records is marked not public, and FairDM chooses which actions a
viewer sees itself (D3). The feeds django-mvp-community offers show public actions only, so
they show none of these. Some of django-activity-stream's own views, `actstream.urls`, show
actions that are not public, so FairDM includes none of its URLs and a portal must not either
(FR-013).

**ADR:** docs/adr/0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md

### D5 — FairDM chooses the lines and hands them to django-mvp-community's list of activity

The maintainer's decision (2026-11-16): django-mvp-community is not changed. Its recent-activity
component shows the public actions around one object, and changing it to take a chosen list is
outside that package's bounds.

FairDM chooses the actions for a project or dataset itself, keeps those about records the viewer
may open (D3, D4), gathers them into lines (D2) and passes them to the package's existing
`<c-mvp_community.activity.feed :actions="…" />` component, which already draws whatever list it is
given and its empty state. The heading, the "See all" link and the grouping by day come from
FairDM's own overview panel. Where the package's row does not look like the prototype's line,
FairDM overrides the row's template, as the package's documentation allows. The package itself is
not edited.

**ADR:** none — the maintainer's ruling on this feature's use of the package, recorded in the specification.

### D6 — The project page includes its datasets' activity

The prototype's project panel lists samples and measurements added to each dataset, and datasets
created. A project's own events alone would leave a project page nearly empty, since a project
changes little once its datasets exist.

**ADR:** none — what the project panel covers is this feature's scope.

### D7 — A measurement counts in the dataset it belongs to

A measurement can belong to one dataset while its sample is in another (CONTEXT.md, Measurement).
It is added to the dataset it belongs to, and the team of that dataset made it, so that is where it
counts. Its visibility follows that dataset too.

**ADR:** none — follows the existing rule that a measurement belongs to its own dataset.

### D8 — Entries name the record, not who made the change

As in the prototype. One entry can gather the additions of several people on one day, so naming
one of them would be wrong, and naming them all would make the panel a list of people. The entry
for a contributor added names the contributor, since that is the event. Who made a change belongs
to revision history (https://github.com/FAIR-DM/fairdm/issues/170).

**ADR:** none — a wording rule of this panel.

### D9 — Days are the portal's own

Entries fall on the day in the portal's configured time zone. FairDM sets no per-viewer time zone
anywhere else, and a research group's portal serves one community, usually in one region.

**ADR:** none — the portal's time zone is already the only one FairDM uses.

### D10 — An upgraded portal shows its past additions

The prototype works activity out from when records were added, so the pages it showed the
maintainer already have history. An upgrade that left every existing project's panel empty until
the next change would be a step back from what he approved. Every record already carries when it
was added, so the creation of projects and datasets and the additions of samples and measurements
are shown from that date. Publishing, edits and contributors added before the upgrade were never
recorded, and nothing pretends they were.

**ADR:** none — a consequence of D16, recorded in ADR 0045.

### D11 — The newest 8 lines, with a link to the full list

The maintainer's decision (2026-11-16). The panel shows the newest 8 lines and links to a page
listing all of the record's activity, one for each project and each dataset, newest first, grouped
by day and paged. The page applies the same rule for who sees what as the panel (D3), so it is
FairDM's own page, not the activity package's feed view, which shows public actions only.

**ADR:** none — this feature's scope.

### D12 — Sample, measurement, person and organization pages are left out

The prototype puts the panel on project and dataset pages only. The sample page shows its history
as a timeline (https://github.com/FAIR-DM/fairdm/issues/672). Person and organization pages keep
their "not yet available" card from FS-009.

**ADR:** none — this feature's scope.

### D13 — Specification 018 is amended, not replaced

Specification 018 lists recent activity as not yet available (FR-016, FR-017). For project and
dataset pages that statement stops being true. The pull request that delivers this feature edits
018 so FR-016 no longer lists recent activity for project and dataset pages, and it keeps the item
for person and organization pages. The placeholder card on the project page is removed by
https://github.com/FAIR-DM/fairdm/issues/672.

**ADR:** none — an edit to another specification, made in this pull request.

### D14 — The project and dataset pages show project-level and dataset-level events only

The maintainer's decision (2026-11-16). The project panel shows datasets created and published,
the project's and its datasets' details edited, people joining the project or one of its datasets,
and per day one line per dataset counting the samples added to it, and one counting the
measurements. A sample's or measurement's own changes never appear on either page. The dataset
panel follows the same rule for the dataset alone.

**ADR:** none — this feature's scope.

### D15 — A project's own creation stays on its panel

The maintainer's list for the project panel names its datasets' creation and not the project's own.
His rule is "only project-level and dataset-level events", and a project being created is one, so it
stays, as the first line of a project's history. It is one line, at most, in a project's life.

**ADR:** none — this feature's scope.

### D16 — Additions are counted from when each record was added

Samples and measurements added, and projects and datasets created, are worked out from each
record's own `added` time, as the prototype does. Only the events that leave no other trace are
recorded as actions: a dataset published, details edited, a contributor added.

Counting from `added` counts only what still exists (FR-015), shows an upgraded portal's past with
no migration (FR-016, SC-005), and adds nothing to an import (SC-003). Recording an action for each
sample would need all three solved again.

**ADR:** docs/adr/0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md

### D17 — The package's list draws the days, and FairDM's row draws one day

django-mvp-community's list, `<c-mvp_community.activity.feed :actions="…" />`, is used as
published: a card holding a list, one row per item it is handed, or its own empty state. FairDM
hands it one item per day, newest day first, each holding that day's lines. FairDM overrides only
the row, `cotton/mvp_community/activity/entry.html`, which the package documents as a template a
project may override, so that a row draws the prototype's day: the date beside its lines, each line
a square in its record's colour. The card's frame is taken off inside FairDM's panel by FairDM's
stylesheet, so the panel reads as the prototype's. When there is nothing to show, the package's own
empty state is drawn. FairDM includes none of the package's pages, so nothing else draws through the
overridden row.

the row as an override point.

**ADR:** none — local to this feature's templates, and the package's documentation names the row as an override point.

### D18 — Sample and measurement counts follow who may see the records

A line counting samples or measurements added to a dataset counts only the records the viewer may
see, by the same rule as the page's own Samples and Measurements figures. A visitor reading a
public dataset whose data is not yet published sees the dataset's other lines and no counts, as
the page shows them no samples.

**ADR:** none — follows the page's existing rule for its Samples figure.

### D19 — Projects and datasets declare their own change tracker

The review found that `tracker = FieldTracker()` on the abstract `BaseModel` never takes
effect: django-model-utils sets the tracker up when a model's class is prepared, which Django does
for concrete models only, so `Project`, `Dataset`, `Sample` and `Measurement` have no `tracker` at
all. Recording an edit needs to know what changed, so `Project` and `Dataset` each declare their own
tracker, and the dead declaration on `BaseModel` is removed. A tracker is not a field and needs no
migration. django-lifecycle's `has_changed()` is not used: it resets on commit, and the portal runs
each request in one transaction.

**ADR:** none — a fix to a declaration that never took effect, with no choice in it.

### D20 — The documentation group was written directly

The last group edits specification 018 and writes the user and developer pages and the changelog.
It holds no code and no design, so it was written directly rather than as a separate story.

**ADR:** none — how this build was run, nothing downstream inherits it.

### D21 — The full list's count is the sources' count

`ActivityLines` counts its lines in the database, source by source, and draws a line only when the
record or contributor it names still exists. The two agree because registering Project, Dataset and
Contributor with django-activity-stream deletes an object's actions with it, and the datasets an
action can name are already limited to those in the scope. A count that ran ahead of the lines would
show as a page of the full list a line short, never as a wrong line.

**ADR:** none — a detail of one class.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### A record's overview page

- **Identifiers and funding are inside the fact sheet, and the citation is not a panel** ("Where the extra cards go in the side column": readiness, Details, timeline, People, Identifiers, Funding, citation). `fairdm/templates/overview/page.html` draws the readiness checklist, then one fact sheet (`c-overview.sheet`: details, identifiers, funding where the record carries it, and Delete last for whoever may), then the key dates where a record shows them in the side column, then People, then what is particular to the record. `overview.cite` is an empty block: the citation is read in the Metadata viewer (FS-019). Why: the review of 2026-09-29 and the Metadata viewer, both recorded in the Clarifications above.
- **Only Publish is still shown as not available yet on the four record pages** (Clarifications, 2026-09-25: "publishing, and importing data"; FR-016 of the old specification). Importing data is live on a dataset's page (`<c-import.import-menu>` in `dataset/dataset_detail.html`, #708), and metadata downloads are in the Metadata viewer (FS-019). The one control still drawn with `<c-actions.pending>` on a record page is the dataset's Publish, beneath its "Ready to publish?" checklist. `<c-card.placeholder>` is used only on person and organisation pages (FS-004, FS-005), for publications, the map and recent activity. No later decision records the import half; the old specification was not amended when import was built.
- **The per-record modules of functions are gone** (D7: "The dataset, sample and measurement modules stay until their stories"). No `overview.py` module remains under `fairdm/core/project/`, `dataset/`, `sample/` or `measurement/`; each page's logic is on its `Overview` plugin. `fairdm/core/overview.py` holds `format_authors`, `author_name`, `json_ld`, `as_date`, `sentence_case` and `safe_reverse`.
- **The composition chart became bars of records by type, and some credit readers were renamed or dropped** (D7's `get_composition_chart`; D19's `get_role_names()`). `RecordOverviewPlugin` has `get_type_mix` (records by type as bars in each type's colour) and `get_growth_chart`; it has `get_contributions`, `get_role_uris` and `get_contributors_with_role`, and no `get_role_names` or `get_composition_chart`. Why: #688 (Redesign the dataset overview page) and #685 (Redesign the shared overview page and the project page), which carried out the redesign agreed in #668.
- **The sample's editing pages are the shared ones, and there is no Manage menu** (D22: "The Edit, Descriptions, Keywords and Key Dates pages stay registered as plugins of their own … while the Manage menu in the sample's header links to them"). The sample's own editing plugins are gone. A sample is edited through the six pages every record shares (`fairdm/core/editing.py`), each reached from the panel that shows what it changes. Why: #410 (One set of editing pages for projects, datasets, samples and measurements), then #685, which removed the Manage menu (`docs/adr/0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md`).

### The shared editing pages

- **There is no Manage menu; each part is edited from its own panel** ("Manage menu entries from addons are out of scope", "No sketch before the build", D3, D11, D13, D20, and the research's finding 6). `<c-actions.manage>` and `manage_menu` no longer exist. `edit_links()` in `fairdm/core/editing.py` returns the address of each editing page the viewer may use, keyed by the part it changes (`details`, `descriptions`, `keywords`, `dates`, `identifiers`, `delete`), and the overview draws each as the Edit control on its panel (`c-overview.edit`, `c-overview.panel`), with Delete as the fact sheet's last line. The old specification's Clarifications already record this (settled on #668). Why: #685 and ADR 0044.
- **The keywords form is in `fairdm/core/forms.py`, and `fairdm.contrib.generic` is gone** (D17: "`fairdm/contrib/generic/forms.py` keeps `DateForm`"; D4 and D24 on `KeywordForm` in that module). `KeywordForm` is defined in `fairdm/core/forms.py`; the `fairdm.contrib.generic` app, with `DateForm`, no longer exists. Why: "Move TaggedItem and KeywordForm out of fairdm.contrib.generic and remove the app".
- **The row pages no longer hide the row set's heading** (D28: `editing/rows.html` wraps its row sets in `.editing-rows`, and `fairdm.css` hides the divider). `editing/rows.html` draws each row set with `<c-mvp.form.formset … layout="tabular" />` and no wrapper, and `fairdm.css` has no `.editing-rows` rule. Why: #480 (Remove the row-set divider stopgap and the dormant GeoDjango support), the issue D28 named as the way out (#448).
- **A deletion is confirmed by typing the record's name** ("How a deletion is confirmed is left open"). `DeleteRecord` sets `require_confirmation = True` and asks for the record's name, or a measurement's portal ID when it has none (`get_confirmation_value`). A project and a dataset list what goes with them as counts by record type; a sample and a measurement list the rows.
- **A project or a dataset lands on its list after deletion** ("Landing place after a deletion": "the choice stays with the build"). `DeleteRecord.get_success_url` leads to `project-list` or `dataset-list`.
- **A published dataset cannot be deleted** (the clarification "What stops a record being deleted?" and item 5 under "For the maintainer to confirm", above; and D2 under "Editing a dataset's pages, as first built"). The clarification and item 5 add no protection, so nothing refuses deleting a dataset for being public or published. D2 says a published dataset may not be deleted, but that until publication exists nothing refuses a deletion. **Ruled by the maintainer on 2026-12-16: a published dataset cannot be deleted.** Its delete page says why and offers no way to confirm. If a published dataset ever has to be removed, a takedown request reviewed by the portal's data assessors would let the portal unpublish it, so that it can then be deleted. That state management is future work and belongs to publishing a dataset (FS-016); no story for it is written yet. FS-012 states the ruling in US-13, and FS-009's Behaviour and Decisions point to it. A dataset's `published` flag exists today (set in the administration interface), but the code does not read it on deletion: `DeleteRecord` in `fairdm/core/editing.py` refuses only a project that holds a public dataset, and a sample that measurements were made on (`Measurement.sample` is `on_delete=RESTRICT`). Refusing to delete a published dataset is https://github.com/FAIR-DM/fairdm/issues/884. The rule is a dataset's own delete rule, so on 2026-12-16 it moved to the datasets specification (FS-012 US-13), and FS-009 US-8 now describes only the delete page every record shares.

### Editing a project's pages, as first built

- **The project's update, descriptions and delete pages are gone, replaced by the six shared pages** (D2's "Dates and identifiers are edited alongside the project's own attributes"; D10's "the attributes and deletion pages belong to that registration"; the decisions on `Overview` and `CRUDDirectoryMixin`, `Delete.get_back_url()`, D14 and D15's `visible_to_holder_of`; the research's "Navigation is a switch" and "The deletion refusal"). Each of the six pages is its own plugin registered with `menu=False` on all four record types, so a record still has one entry in its tabs. Who may open each is decided by `RecordEditingPage.verdict`, which asks the record's overview check and the page's own right on every request; `visible_to_holder_of` no longer exists. Dates and identifiers have pages of their own. The project's own page draws no `directory` of Edit and Delete buttons: `edit_links()` does that work. Why: #410, recorded in `docs/adr/0026-a-records-editing-pages-are-six-shared-pages.md`, which supersedes ADR 0008, then #685 and ADR 0044.
- **Keywords are edited in the portal** (D3: "keywords remain uneditable through the portal"). A free-keywords page is registered on all four record types (`EditKeywords`). Choosing keywords from a vocabulary is still #298. Why: #410 (see the shared editing pages above, D30).
- **The project's dates row set lives in `related_records.py`, and each model carries its own message** (the decision placing `ProjectDatesInline` in `plugins.py`; "The shared rule's message drops 'collection'"). `ProjectDatesInline` and `DatasetDatesInline` are declared in `fairdm/core/related_records.py`, each passing its model's `END_BEFORE_START_MESSAGE` to `date_ordering_formset`. Why: #410, which moved the row sets beside the shared pages.
- **The precision-aware comparison comes from a library** (D20: "the comparison moves to `fairdm/core/dates.py` as `precedes()`"). `fairdm/core/dates.py` no longer exists; `date_ordering_formset` uses `PartialDate` and `Relation` from the `partial_dates` package. Why: "Replace django-partial-date with django-partial-dates".
- **The building-blocks page was folded into the reorganised documentation** (D19: `docs/contributing/record-page-building-blocks.md`). That page no longer exists; the editing pages are described in `docs/framework/reference/record-pages/record-editing-pages.md`. Why: "Rewrite the developers' guide as tutorial, how-to guides, reference and explanation".
- **The update page offers no Delete** ("Raised separately", FR-045 of the old specification). Delete is the last line of the fact sheet on the record's page. Why: #410 and #685.

### Editing a dataset's pages, as first built

- **The dataset's pages are the six shared pages** (D7, R1: `extra_views` of a registered overview). As for the project above. Why: #410.
- **There is a keywords page for a dataset** (D4: "the page is removed"; R12). `EditKeywords` is registered on datasets as on every record, for free keywords. `KeywordsPlugin` is gone with `fairdm.contrib.generic`. Why: #410, and the maintainer's ruling in D30 of the shared editing pages above.
- **The delete page counts what goes with a dataset itself, without a template of the dataset's own** (R4: a `dataset/dataset_confirm_delete.html` overriding `before_form`). `DeleteRecord.related_objects_summary` counts datasets, samples and measurements by type for a project or dataset, drawn by `editing/delete_record.html`. Why: "014: take django-mvp 0.19.3, and use its cascade preview instead of a template", then #410.
- **The delete view no longer catches `RestrictedError` itself** (D13's consequence: "Handled in `FairDMDeleteView` … raised upstream as django-mvp#308"). `FairDMDeleteView` in `fairdm/views/base.py` adds nothing to django-mvp's delete view; `Measurement.sample` is still `on_delete=RESTRICT`. Why: #852 (Match the onboarding screens to the approved design and fix record tabs, DataCite XML and the docs) removed the handling; no decision records why.

### Recent activity

- **Four of the seven events are worked out, not recorded** (the specification's "The portal MUST record" all seven, and "Key Entities: … the activity package's own record of each event is used"). As D16 decided, `fairdm/contrib/activity/receivers.py` records only `edited`, `published` and `joined`; projects and datasets created and samples and measurements added are read from each record's `added` (`ActivityLines` in `lines.py`). Recording runs on `post_save`, so a queryset `update()` or a bulk create would record nothing; no such call exists in `fairdm/` today.
- **A contributor named in an entry is always linked** (the edge case "a contributor whose own page is not public: the entry names them without a link"). `ActivityLines.link` links whenever the contributor's address resolves. Every person's and organisation's page is open to everyone (FS-004, FS-005), so the case does not arise.
- **Only the row is overridden** (research, "The look is ported": "FairDM's overrides of the package's `entry.html` and `feed.html`"). `fairdm/contrib/activity/templates/cotton/mvp_community/activity/` holds `entry.html` alone, as D17 records.
- **The dependencies moved on** (research, "Assumptions checked": `django-mvp-community[activity]` 0.1.4 and `django-mvp>=0.33.2,<0.34`). `pyproject.toml` asks for `django-mvp-community[activity]` `>=0.2.2,<0.3.0`, `django-activity-stream` `>=2.0,<3.0` and `django-mvp` `>=0.52.0,<0.53.0`; `fairdm.contrib.activity`, `mvp_community` and `actstream` are in `INSTALLED_APPS`.
