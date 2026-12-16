# FS-008 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/022-record-contributors-and-access/decisions.md (every section; fully absorbed)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/022-record-contributors-and-access/spec.md (Clarifications, all three sessions)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/decisions.md (the opening, D20, D28, D29, the first D30 (`add_contributor`), the first D31 (`test_contribution_multiple_roles`) and the second D40 (the `contribution_roles` fixture); the other sections are FS-004's, FS-005's, FS-006's and FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/decisions.md (the opening, D-006, D-008 and D-009; the opening is also FS-007's and FS-011's, and the other sections are FS-007's, FS-011's and FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/spec.md (Clarifications, the question on which contribution roles may edit which fields)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/decisions.md (the opening and D-010; the opening is also FS-007's and FS-012's, and the other sections are FS-007's, FS-012's and FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/decisions.md (the opening, D-010, D-018 and D-019; the opening is also FS-007's and FS-013's, and the other sections are FS-007's, FS-013's and FS-015's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/decisions.md (the opening and D10; the opening is also FS-004's and FS-005's, and the other sections are FS-004's, FS-005's and FS-024's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 022 (contributors and access on every core record, now this specification), 009 (contributors and contributions, now FS-004, FS-005 and this specification), 003 (the project record, now FS-007, FS-011 and FS-019), 004 (the dataset record, now FS-007, FS-012 and FS-019), 005 (the sample record, now FS-007, FS-013 and FS-015) and 019 (the contributor pages, now FS-004 and FS-005). Sections of 003 to 006, 009, 018 and 019 that bear on credit and access and are already held in full by another specification are not repeated here: 004's D-006 is in FS-012, 005's D-015 and 018's D17 in FS-013, 006's R7 and D11 in FS-014, 018's D15 in FS-015, 019's D3, D9, D11 and "Private projects and datasets are left out for every viewer" in FS-004 and FS-005. 015 (listing samples and measurements across the portal) is now FS-013, FS-014, FS-015 and FS-016, 017 (portal roles) FS-003, 018 (the record overview pages) FS-009 and FS-011 to FS-015, 020 (editing a profile) FS-004 and FS-005, and 036 (citation downloads) FS-019.

## Contributors and access on every record

From 022. Questions settled while writing the specification, with the reasoning behind each. The
maintainer's own rulings are recorded under *Clarifications* below and are not repeated in the later sections, except where one confirmed a choice first made in this file.

### Clarifications (022)

Questions taken from the old specification's clarifications. FR numbers in them refer to the old 022 files linked above.

#### Session 2026-10-01 and 2026-10-02: the maintainer's rulings

- Q: What can a newly added contributor do on the record? → A: View it. Anything more is given
  deliberately afterwards.
- Q: What happens to a contributor's rights when they are removed? → A: They go with the
  contributor.
- Q: Who can manage a record nobody has been given rights over yet? → A: Whoever creates a record
  becomes a contributor with full rights over it, so no record starts with nobody able to manage
  it.
- Q: Can a record be left with nobody able to manage it? → A: No. The last contributor who can
  manage a record cannot be removed or downgraded.
- Q: An organization is credited on a record. Do its members gain anything? → A: No. Rights apply
  to people. An organization gets credit and nothing else.
- Q: Does a person holding a portal role need to be a contributor to act on a record? → A: No.
  Portal roles keep working on every record without their holders being contributors.
- Q: Can somebody who is not a contributor be let into a private record some other way? → A: Not
  for now. Nobody outside the portal's staff gets into a private record without being listed as a
  contributor.
- Q: Is there a separate page for granting access? → A: No. Access is set per contributor in the
  Contributors tab.

#### Session 2026-10-06: the maintainer's rulings on the tab's design

- Q: Are people and organizations one list? → A: No. The tab shows a People list and an
  Organizations list, each with a count and its own Add button. People have an order set by hand.
  Organizations follow a fixed order.
- Q: Is adding a contributor one page? → A: No. Adding a person and adding an organization are each
  one sheet that opens over the tab from its own list. Changes are made in sheets, and the lists
  redraw after each change with a short notice.
- Q: Must a contributor already have a profile in the portal? → A: No. A person is found by
  searching the portal's people, or by asking ORCID who it knows under a name. They can also be
  added by name alone. An organization is found by searching the portal's organizations, or is
  added as a new one, which asks ROR, or by name alone. There are no separate tabs for these
  ways. The sheet moves through steps and Back returns one step.
- Q: Which organization is a person shown with on a record? → A: The one they were at for that
  work. It is chosen when the person is added and can be changed later. It defaults to their
  primary affiliation, and may be any of their affiliations past or present, any other
  organization, or none. Someone who moved from one institute to another is still credited from the
  first on the dataset they made there.
- Q: Does that organization appear on the record? → A: Yes. It is listed with the record's
  organizations.
- Q: When can an organization be removed from a record? → A: Only when nobody on the record is
  credited from it. Otherwise the removal is refused and the people are named.
- Q: What does an organization's entry on the tab show? → A: Its logo and its name, and nothing
  else.
- Q: Rights are three levels, they flow downward, everything on the tab needs the manage level, and
  a colleague added only for access is listed with no role. Are these right? → A: Yes. All four
  were on the screens that were approved.

#### Session 2026-10-02 and 2026-10-06: settled while writing the specification

- Q: What can be set as a contributor's rights on a record? → A: One of three levels, each
  including the one before it. View opens the record while it is private. Edit also changes the
  record and the data in it. Manage also changes its contributors and their access, changes its
  visibility and deletes it. "Full rights" is manage, and "downgraded" means moved to a lower
  level.
- Q: Which contribution roles are offered on each record type? → A: The ones the roles vocabulary
  already groups for that type. This feature adds and removes none.
- Q: Does a contribution role give any rights? → A: No. A contribution role is credit and decides
  nothing about what its holder may do, as `CONTEXT.md` already says. This is the answer to the
  open question of which roles confer which rights: none do.
- Q: Does a right over a project or dataset reach the records beneath it? → A: Yes. A person's
  level on a project applies to its datasets, and a person's level on a dataset applies to its
  samples and measurements. A record's own Contributors tab can raise a person above what they
  hold from above and cannot lower it.
- Q: Who may change a record's contributors? → A: People who can manage the record, and people holding the Data Curator portal role, which FS-003 gives the right to change any
  research record.
- Q: Where a record names people and organizations together, as in a citation, how do the two
  orders combine? → A: People first, in their order, then organizations in theirs.
- Q: Is the organization a person is credited from read from their profile? → A: No. It is kept
  with the record, so a later change of affiliation never changes a record made before it.
- Q: What happens to an organization that was listed because a person is credited from it, when
  that person leaves the record or is credited from somewhere else? → A: It stays. It no longer has
  anyone credited from it, so it can be removed by hand.
- Q: A person chosen from ORCID, or an organization chosen from ROR, is already in the portal.
  What happens? → A: The existing profile is used. No second one is made. Organizations from ORCID
  are matched by ROR ID. An ORCID affiliation that carries a Funder Registry, Ringgold or GRID ID
  instead is resolved to a ROR ID through ROR's API, cached, and then matched by ROR ID. A Ringgold
  ID resolves only when the ROR record happens to carry it. An organization is made only when
  nothing matches by ROR ID or by name.
- Q: Who holds the Project Member role? → A: Everyone added to a record that offers it, person or
  organization. The role is ticked and locked in the roles field, and a holder keeps it when
  edited.
- Q: What is kept about a person or organization added by name alone? → A: A person's name and
  nothing else. No email address is asked for: an address stored on a profile nobody has claimed could be
  used to take the profile over through the portal's password reset. An organization's name, and
  its ROR ID if one was found. The person has a profile and no account.
- Q: When the last-manager rule is applied, who counts? → A: A person with an active account who
  can manage the record, whether they are listed on it or hold that level from a record above.
  People who can act only through a portal role do not count, so a record never depends on portal
  staff to stay manageable.
- Q: What happens to rights people already hold when a portal is upgraded? → A: Nobody loses
  anything. A person who holds rights over a record keeps the nearest level that covers them, and
  is listed as a contributor on it if they were not already.

### Not yet seen by the maintainer

One choice changes what gets built and has not been in front of the maintainer, on paper or on a
screen:

- **Upgrade keeps access by listing people.** When a portal is brought up to date, anyone holding
  rights over a record they are not credited on is listed on it as a contributor, so that nobody
  loses access. See *Upgrade* below.

Three smaller choices were made when the specification was revised after the prototype was
approved. They follow from what was approved and were not themselves on a screen:

- Where a record names people and organizations together, people come first.
- A match from ORCID or ROR that the portal already holds under the same identifier uses the
  existing profile.
- Choosing an organization for a person's credit does not add an affiliation to that person's
  profile.

### Confirmed by the maintainer on the prototype

These were first decided here and were then on the screens the maintainer reviewed and approved on
2026-10-06.

#### Three levels, not separate permissions

The request speaks of "full rights", of a contributor who "can manage" a record and of one being
"downgraded". Those words describe an ordered scale, so the specification uses one: view, edit,
manage. A list of independent permissions would let a team build combinations nobody can reason
about, such as someone who can delete a dataset and cannot open it. The framework declares several
record-level permissions today, and two of them on projects are checked nowhere. FR-043 requires
every declared right to be governed by a level, which closes that gap without the specification
naming any of them.

Visibility and deletion were put with manage because both affect everyone on the record. The names
of the levels are for the specification's own use and are not required wording.

#### Rights flow downward

The request says nobody gets into a private record without being listed as a contributor on it. An
earlier request, which this feature settles, says membership of a project or dataset should carry
rights over what sits beneath it. Read together: a person must be listed somewhere on the chain
above the record. The framework already works this way for samples, which take their rights from
their dataset, and `CONTEXT.md` says access flows downward. Requiring a person to be listed on
every one of a dataset's thousand samples before they could open them would make the feature
unusable.

A record's own tab can raise a person and cannot lower what they hold from above. Allowing a
dataset to shut out a project manager would make the last-manager rule depend on exceptions
scattered across records.

#### Everything on the tab needs manage

Adding a contributor gives them the view level, and removing one takes their rights away, so both
are changes to access. Letting the edit level do either would let an editor let people into a
private record or remove its manager. The cost is that someone who only enters data cannot credit a
sample's collector without being given manage on the dataset.

#### Access-only contributors are listed, with no role

The maintainer ruled that there is no separate page for granting access and that nobody gets in
without being listed. A colleague who needs to read a private dataset and did no work on it is
therefore a contributor. Requiring a contribution role would force the team to invent credit for
them, so a contributor may hold none. Whether a citation names them is decided by the citation's
own rules, which pick by role.

#### An organization stays when its last person leaves

An organization is listed on a record when a person is credited from it. When that person is
removed, or credited from somewhere else, the organization is left where it is and can then be
removed by hand. Taking it away automatically would remove credit nobody asked to remove, and
would have to guess whether the organization had also been credited in its own right.

### How the request was read

A Contributors tab on all four core record types, where the people who can manage a record add,
edit, remove and order its contributors, and where each person's rights on that record are set next
to their contribution roles. It replaces granting record-level rights in the administration
interface as the way a team shares a private record. Everything under "Agreed so far" in the
request was taken as given. A working prototype was then reviewed, and the specification was
revised to describe what was approved.

### Contribution roles confer no rights

An earlier question asked which contribution roles should confer which rights. `CONTEXT.md` already
says a contribution role "carries no rights of any kind", and the request sets roles and
permissions as two separate things in one edit. The answer is that none do. A team that wants its
project leader to manage the project gives them that level.

### A person listed on a dataset inside a private project can open the dataset

`CONTEXT.md` says a private project hides every dataset in it. That is about visitors. A person
listed on the dataset has been let in deliberately by someone who can manage it, so it opens for
them, and they gain nothing over the project.

### Who counts for the last-manager rule

The rule exists so that a record never becomes unmanageable by its own team. Three choices follow
from that purpose:

- A person who can manage the record through the record above counts, because they can in fact
  manage it. Without this, a sample created by hand could never have its creator removed.
- A person without an active account does not count, because they cannot sign in and act.
- A holder of a portal role does not count, because the point is not to depend on portal staff.

A data curator is bound by the rule like anyone else, and can always raise someone on a record that
has no manager.

### Portal roles

Only the Data Curator role bears on research records, as FS-003 has it. Managing a
record's contributors is treated as part of changing the record, which that role may already do.
The Portal Administrator, Community Manager and Developer roles gain nothing here, and no role's
permissions change. A community manager can make people and organizations elsewhere in the portal.
On this tab, making one is part of crediting a record, so it needs the right to manage the record
and nothing more.

### Two orders, and how they combine

The maintainer ruled that people and organizations are separate lists with separate orders. A
citation is a single sequence, so the specification has to say how the two join. People come
first, in their order, and organizations follow in theirs. That is how author lists are read in
practice: a consortium or an institute named as an author follows the individuals. Each place that
names contributors keeps its own rule for whom it names. A new contributor goes last in their own
list so that adding someone never reshuffles an agreed order.

### The organization a person is credited from

The maintainer ruled that it is chosen for each record and defaults to the primary affiliation.
Three things were added around that ruling:

- It is kept with the record. This is what makes the maintainer's own example work: a dataset
  from someone's time at one institute must go on saying so after they move.
- A person credited with no organization is shown with none. Falling back to their profile's
  primary affiliation would bring back the problem the ruling removes.
- Choosing an organization for a record does not add an affiliation to the person. An affiliation
  is a statement on the person's own profile, which the profile's keeper makes. A manager crediting
  a dataset is not in a position to make it for them.

An organization typed by name that the portal does not hold is made as a new organization, so that
a manager is never stopped partway through crediting someone.

### Creating people and organizations from the tab

The first version of this specification left this out. The maintainer asked for it on the
prototype: search the portal, look up in ORCID or ROR, or enter by hand.

- A profile made from a registry takes the name and the identifier, and nothing else is promised.
  Filling in the rest and keeping it current is the work of identifier synchronisation (R13 and
  R28), and promising it here would duplicate that.
- The identifier decides whether a registry match is already in the portal. Matching by name would
  merge namesakes.
- A person entered by hand whose name is already in the portal can still be made, because two
  people do share names. An organization with the same name is not made twice, because two
  organizations with one name are almost always one organization entered twice.
- A person made here has no account and no email address. Nothing is sent to anyone.
- A registry being unreachable must not stop a team crediting someone, so the other two ways keep
  working.

### The organization's entry on the tab

The maintainer ruled that it shows the logo and the name only. The people an organization is
listed for are therefore named where they matter, which is where its removal is refused. The
specification requires that the reason is given in place of the removal control and that the
people are named on a direct request, and leaves the rest to the page.

### Upgrade

Portals already hold record-level rights granted on creation or in the administration interface.
The specification keeps every one of them by mapping it to the lowest level that covers it. A
person who holds rights over a record without being credited on it is added as a contributor,
because after this feature the tab is the one place that says who can get in, and it has to tell
the truth. Existing contributors with no rights get the view level, the same as a newly added one.

The organization already stored with a person's entry is kept as the one they are credited from,
and is listed on the record. An entry with none is left with none. Filling it from the person's
profile at upgrade would write a guess into the record as if someone had chosen it.

### Left out on purpose

- Telling a person they were added, and asking for access. The first needs a notification system
  and the second belongs to the contact feature (#407).
- Inviting a person by email.
- Editing a person's affiliations from the tab.
- Leaving a record without being able to manage it.
- Giving a manager to records created by import or in the administration interface.
- Which lists show a private record to the people who may open it. The record list feature (#403)
  states that every list shows only what the viewer may see.
- The editing pages themselves (#404). This specification says which level each kind of page needs.

### Dependencies on sibling features

None. The tab is an ordinary plugin on a record's page and needs nothing from the feature that adds
page actions, overview cards and plugin replacement (#401). The editing pages feature (#404) and
the record list feature (#403) rely on the levels defined here and not the other way round.

### Decisions made while planning the build

Each has a number so later notes can point at it.

### D1. Stored record permissions stop applying to core records

**Decision**: a level on a contribution is the only thing that gives a person rights over a
project, dataset, sample or measurement. Rows stored by django-guardian for those records are
converted once, at upgrade, and are not consulted afterwards. The two backends that passed a
dataset's rows down to its samples and measurements are removed.
**Why**: the specification wants one decision for every page (FR-051) and a private record open
only to people who hold a level (FR-048). A second route through stored rows would be a way in
that the Contributors tab does not show.
**Revisit if**: a portal needs to grant rights over core records to a whole group. That would be a
feature of its own, with the group shown on the tab.
**ADR:** docs/adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md

### D2. Visibility and the record a record sits under need the manage level on the update forms

**Decision**: on the existing update forms of the four record types, the visibility field and the
parent field (a dataset's project, a sample's or measurement's dataset, a project's owner) are
offered only to someone who can manage the record.
**Why**: the review showed that the edit level otherwise reaches both through the ordinary
update page. FR-037 puts visibility with manage. Moving a record changes who holds rights over it
from above, which is a change to access, and the specification puts every change to access with
manage. The specification does not name the parent field, so this is a reading of it and not a
quotation.
**Revisit if**: the feature that rebuilds the editing pages (#404) gives moving a record a page of
its own.
**ADR:** none — a rule about four forms in this feature; the feature that rebuilds the editing pages will restate it

### D3. Group-level rows are converted too

**Decision**: at upgrade, each current member of a group that holds stored rows on a core record
gets the level those rows map to.
**Why**: FR-063 says nobody loses anything at upgrade. Leaving group rows behind would have taken
access away from their members with only a changelog line to say so.
**Revisit if**: never. It runs once.
**ADR:** docs/adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md

### D4. Deleting a sample now needs the manage level on it or above

**Decision**: before this feature a person holding only the right to change a dataset could delete
its samples. Deleting is now a manage-level action on every core record.
**Why**: the specification puts deleting with manage (FR-037) without an exception for samples.
The people affected are those given a change right and no delete right by hand, in code or a
shell. The pages that create records grant both together. The changelog says so.
**Revisit if**: a portal reports data-entry staff who need to delete samples they added.
**ADR:** docs/adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md

### D5. Classes for the access questions, the changes and the registries

**Decision**: `RecordAccess(record)`, `Crediting(record)`, `Orcid` and `Ror`, with no shared base
classes.
**Why**: the constitution's cohesion article asks that functions sharing a subject and a first
argument sit on a class. `Crediting` also gives the transaction and the row lock one home.
**Revisit if**: a third registry is added, which is when a shared shape would have three callers.
**ADR:** none — how this feature's modules are laid out, following an article the constitution already has

### D6. The default affiliation is the page's, not the model's

**Decision**: the model hook that filled a new contribution's affiliation from the person's
primary affiliation is deleted. The primary affiliation is only the option selected to begin with
on the page.
**Why**: a person added with no organization must be shown with none (FR-024). The hook made that
impossible for anyone who has a primary affiliation.
**Revisit if**: never.
**ADR:** none — one hook removed; the rule it served is in the specification

### D7. A superuser is not credited

**Decision**: the existing rule that a superuser cannot be saved as a contributor stays. Adding
one from the tab is refused with a message, and a superuser who creates a record is not listed on
it.
**Why**: the rule predates this feature and the specification does not ask for it to change. A
record a superuser creates is the one case where a record starts without a manager from its own
team, and a superuser can always add one.
**Revisit if**: the maintainer wants superusers credited like anyone else.
**ADR:** none — an existing rule left as it was

### Decisions made while building story 1

### D8. Levels set on the edit page and by the seeds are written to the field directly

**Decision**: until the story that gives `Crediting.update` a `level`, the edit page and the seeds
set `Contribution.level` with a plain save. `Crediting.add` gives a person the view level; the
seed and the page raise or clear it from there.
**Why**: `update` with a level, and the refusal of a level below what is held from above, belong to
the story that moves levels into the service. The edit page already had that refusal and the
last-manager refusal, and both stay in the page for now.
**Revisit if**: never. That story moves the page's level handling into `Crediting.update` and the
seeds follow it.
**ADR:** none — an interim state that ended in story 4

### D9. A person added from the tab holds no stored permission row until the backend switches

**Decision**: the add page no longer writes the guardian rows the prototype wrote. A person added
from the tab holds the view level on the contribution and nothing else.
**Why**: the module that wrote those rows is replaced, and rewriting them in the page would be
code the backend story deletes. Until it lands, a person added from the tab cannot open a private
record the permission backends still guard.
**Revisit if**: a release is cut between this story and the backend story.
**ADR:** none — an interim state that ended in story 4

### D10. `entry.manages` replaces a comparison with the word "manage"

**Decision**: the page's description of a contributor carries `manages`, true when their
effective level is manage, and `cotton/contribution/access.html` reads it in place of comparing
`entry.effective` with a string. The `:outline` attribute on that badge is a Cotton dynamic
attribute that cannot be resolved from an expression, so it was never applied, before or after;
the badge draws as it did.
**Why**: levels are integers now, so the comparison had to change, and the instruction was to
change a template only where a context name has to.
**Revisit if**: the maintainer wants the non-manage badges outlined, which needs a boolean in the
context rather than an expression.
**ADR:** none — a context name on one page

### D11. The edit page checks the roles by asking the service, inside a transaction

**Decision**: the edit page calls `Crediting.update` and, when other fields on the form are also
refused, rolls the roles back with `transaction.set_rollback`.
**Why**: the page must report every refused field in one answer and save nothing, and the offered
roles must be decided in one place.
**Revisit if**: `Crediting.update` takes the level and the organization as well, which makes the
whole save one call.
**ADR:** none — how one page calls the service

### D12. The tab's page tests live in test_shared.py

**Decision**: the tests of the Contributors tab and its pages are in
`tests/test_contrib/test_contributors/test_plugins/test_shared.py`, not in the
`test_contribution_tab.py` that the old folder's `tasks.md` named.
**Why**: the pages are in `plugins/shared.py`, and the conformance step refuses a test module that
mirrors no source module.
**Revisit if**: the pages move to a module of their own, which is when a test module of that name
would mirror it. Later stories add their classes to `test_shared.py`.
**ADR:** none — where one test module lives

### Decisions made while building story 2

### D13. `Crediting.update` tells three answers apart with a module constant

**Decision**: `update(contribution, *, roles, organization=UNCHANGED)`. `UNCHANGED` is a public
constant in `services/crediting.py`. Leaving the argument out leaves the organization as it is, an
organization sets it, and `None` sets it to none. An organization argument is ignored for a
contribution whose contributor is an organization, in `add` and `update` alike.
**Why**: `None` has to mean "none", and the edit page must be able to save the roles without
touching the organization. A keyword default of `None` cannot say both.
**Revisit if**: `update` takes the level too, which makes the sentinel one of three.
**ADR:** none — the signature of one method

### D14. The choice accepts an affiliation only from the person's own, and makes the organization at save time

**Decision**: `AffiliationChoice` accepts `org:<id>` only for an affiliation the person holds. Any
other organization is chosen with `other` and a name, matched case-insensitively against the portal
and made when it is not there. `organization()` does the matching and the making, and the pages
call it inside the transaction that saves the credit.
**Why**: the prototype made the organization while reading the form, so a save refused for another
field (a level, a role) left an organization behind. A request naming an organization the person
holds no affiliation with by id is outside what the page offers.
**Revisit if**: the registry ways of adding (story 3) need to credit a person from an organization
by id.
**ADR:** none — validation on one field group

### D15. The two components fall back through `get_real_instance`, not through the credit

**Decision**: `c-contributor.item` and `c-contributor.card.person` read the fallback organization
from `contributor.get_real_instance.primary_organization`, a name a contribution does not have, in
place of `c.primary_organization`, which resolved the contribution to its person first.
**Why**: only that expression had to change. A filter argument that does not resolve raises
instead of falling through, so the name is read in the outer `with`, where a missing name is an
empty value. `get_real_instance` keeps the fallback for a plain contributor row that is really a
person, which the old expression also handled.
**Revisit if**: a third component needs the same rule, which is when it belongs in a template tag.
**ADR:** none — an expression in two components

### D16. Callers of the deleted hook

**Decision**: `Contribution.add_to`, `Contributor.add_to`, `add_contributor` and the other seeds
(`seed_profiles`, `generate_fake_data`, the project, sample and measurement seeds) are left as they
are and now credit a person from none unless an organization is passed. `demo/seed/contributors.py`
credits through `Crediting`. The one pre-existing test that asserted the hook
(`test_models.py::...::test_contribution_default_affiliation`) is updated to assert the new
behaviour.
**Why**: nothing but that test read the default. A seeded record whose people had a primary
affiliation drew it through the hook, and now shows them with none, which is what FR-024 says a
credit with no organization is.
**Revisit if**: the maintainer wants the example records to show organizations again, which is a
change to the seeds.
**ADR:** none — a list of call sites that were updated

### Decisions made while building story 3

### D17. A registry that has no such record is an answer, not a failure

**Decision**: `fetch` returns `None` for an identifier that is malformed (no request is made), for a
404, for an ORCID record with no public name and for a ROR record that is not active. Anything else
that is not a 200, a network error, a timeout and an answer that is not in the documented form each
raise `RegistryUnavailable`. A search by identifier is one `fetch`, so an identifier nobody holds
finds nothing instead of reporting the registry as down.
**Why**: the instructions for the story said every non-200 raises, and the old folder's tasks.md listed a timeout, a connection error and
a 500. A 404 from the record endpoints is how ORCID and ROR say "no such record", and reading it as
"unavailable" would tell a manager the registry is down when they mistyped an identifier.
**Revisit if**: a registry starts answering 404 for an outage.
**ADR:** none — how one module reads one status code

### D18. The country is typed as a name or a code, and the approved input stays an input

**Decision**: the country field of an organization entered by hand takes a name or a two-letter code
from the country field's own list, in any case, and refuses what does not resolve with the code
`invalid_country`. The template still draws the text input it was approved with.
**Why**: a select would change what the approved page draws beyond the input becoming a select
(it would carry two hundred and fifty options on a narrow card), and the instructions for the story allowed that only when
nothing else changes. Resolving through `django_countries` gives the same stored value.
**Revisit if**: the maintainer wants a select on that card.
**ADR:** none — one input on one form

### D19. No email address is collected for a person entered by hand

**Decision**: the by-hand form asks for a given name and a family name and nothing else. A person
made this way has no email address, an unusable password and no account.
**Why**: the first build stored an optional address that was never shown. A profile with an address
and no account is what the portal calls invited, and the portal's password-reset page mails a reset
link to any address it holds. The owner of the address could then set a password and take the
profile over without the claiming process, and a mistyped address would hand the profile to a
stranger. The maintainer decided the field goes. How the reset page treats unclaimed profiles is a
separate question with its own issue, and the account adapter is not changed here.
**Revisit if**: inviting a person by email is built, which would collect the address as part of an
invitation and not as a field on this form.
**ADR:** none — the absence of one field; the reason is in the specification's clarifications

### D20. The registry is asked only when its tab is the one open, and only the first ten matches are kept

**Decision**: `ContributionAdd` searches or fetches only when `via` is `registry`, so a portal
search or a request with a stray `rq` never makes an outbound request. `RESULTS_SHOWN` is ten for
both registries, and ORCID is asked for ten rows. The portal search keeps the prototype's twenty,
and asks for one more to know whether there are more.
**Why**: a manager switching tabs does not reload the page, so each search is its own request, and
a request for one tab has no business asking another service. ROR returns twenty at a time and ORCID
as many rows as asked, so ten keeps the list short enough to tell namesakes apart.
**Revisit if**: managers ask for more matches on one page.
**ADR:** none — two limits on one page

### D21. The same-name check offers people and organizations by what a profile holds

**Decision**: a person's name matches a profile when the full name matches without regard to case,
or when the given and family names both do, since `Person.name` can differ from the two names.
Superusers and the placeholder user are never offered. An organization matches on its name without
regard to case, and no `confirmed` field lets a second one be made. The check runs only when every
field is valid, so a form with a missing name never produces an offer.
**Why**: FR-018.
**Revisit if**: two organizations that really share a name need to be made by hand.
**ADR:** none — validation on one form

### D22. The ORCID and ROR patterns became two constants in models.py

**Decision**: `ORCID_PATTERN` and `ROR_PATTERN` in `fairdm.contrib.contributors.models` replace the
two literals inside `Person.clean` and `Organization.clean`, and `services/registries.py` matches
with `re.fullmatch` on them, so a trailing newline is not part of an identifier.
**Why**: the instructions for the story asked the registries to reuse the pattern near `Person` and the ROR cleaner in
`utils/transforms.py`. The pattern was a literal inside a method, so reusing it meant naming it.
The two `clean` methods behave as before.
**Revisit if**: never.
**ADR:** none — two constants moved

### D23. A person the portal holds under an ORCID iD is offered their own affiliations

**Decision**: on the chosen step the choice is built for `Orcid.known(record)`, and
`AffiliationChoice.choice()` now selects the person's primary affiliation before it falls back to
the employer ORCID lists. A person ORCID names who is not in the portal is offered the first
current employer, typed into the other-organization field.
**Why**: D14 left the registry ways for this story, and a person already in the portal holds
affiliations that `org:<id>` can name. FR-023 selects the primary affiliation to begin with.
**Revisit if**: the employer ORCID lists should be offered next to the person's own.
**ADR:** none — the starting value of one choice

### D24. The ROR identifier is stored as the bare ID, and either form finds it

**Decision**: `Ror.profile` saves the ID without `https://ror.org/`, the form the resolver table and
`RORTransform` use. `Ror.known` looks for the bare ID and for the address, since
`Organization.from_ror` has stored the address.
**Why**: both forms exist in a portal's data, and a second organization for the same ROR ID is the
failure FR-016 rules out.
**Revisit if**: the two forms are made one.
**ADR:** none — how one identifier is stored, matching the existing cleaner

### Decisions made while building story 4

### D25. The upgrade's tests run its function on the historical apps of the state before it

**Decision**: `test_migrations.py` takes the historical `apps` for the state just before the data
step from `MigrationLoader` (with `MIGRATION_MODULES` overridden to `{}`), and calls the migration's
`convert_stored_permissions` on them against the test database.
**Why**: the suite runs with `--no-migrations`, so the executor has no migration history to walk, and
the project has no migration-test helper. Building the database from every migration for each case
would take minutes. The test database already has the tables the models give it, and the data step
changes no table, so the historical models read and write the same rows.
**Revisit if**: a later migration changes the schema the data step reads, which would make the two
differ.
**ADR:** none — how one test module is built

### D26. The data step reads what the permission table can map, and nothing else

**Decision**: a stored permission the table does not know maps to no level. A superuser is never
listed, and the django-guardian anonymous user's rows are deleted without a credit. A person who
cannot sign in is listed all the same.
**Why**: the level is "the lowest that covers every right held" and an unknown right is not covered
by any of the three. A superuser cannot be saved as a contributor outside debug and passes every
check anyway, and the anonymous user is a placeholder. A person with no active account keeps the
level their rows gave, which takes effect when the account is active (FR-042).
**Revisit if**: a portal stored custom permissions on core records that it needs kept. It would have
to map them to a level before upgrading.
**ADR:** none — the detail of a migration that runs once

### D27. Choice lists add the portal-wide right with `accessible_to`

**Decision**: `with_level` answers only for levels. The sample and measurement forms, the measurement
filter, the dataset filter's projects, the dataset page's sibling count and the API's list read
`accessible_to`, which is `with_level` plus every record for someone who holds `view_<model>` (for the
view level) or `change_<model>` (above it) for the whole portal.
**Why**: the guardian calls these replaced returned every record to a superuser and to a Data Curator,
because they accepted the model-level right. Moving them to `with_level` alone would have taken the
choices away from both, which D1 and FR-062 do not ask for.
**Revisit if**: the model-level right and the level are ever to be told apart on a list.
**ADR:** none — one queryset method beside the one the decision record names

### D28. A first credit through the three older helpers starts at the view level

**Decision**: `Contribution.add_to`, `Contributor.add_to` and `add_contributor` set the view level
when they make a credit for a person, and none for an organization. A credit that exists is left as
it is.
**Why**: FR-038 says a person newly added as a contributor is at the view level, and the upgrade
gives the same level to every existing credit with none. Leaving these helpers at no level would have
made a record's people hold different access depending on which helper listed them.
**Revisit if**: a caller wants a credit that holds no access. It sets the level to none afterwards,
as `seed_contributors` does.
**ADR:** none — a default on three existing helpers

### D29. A refused editing page of a private project or dataset still answers 404

**Decision**: the update and deletion pages of a private project or dataset keep answering 404 to
anyone refused, including a person who may open the record. The tab's own pages answer 403 to such a
person, and 404 only to someone who may not open the record.
**Why**: `PrivateRecordNotFoundMixin` already has that rule, with its own tests, and the instructions for the story asked for 403 on the tab's pages only. The mixin shows a reader nothing they could not already learn from the
record.
**Revisit if**: the editing pages are rebuilt (#404).
**ADR:** none — the status code of two existing pages, unchanged from before

### D30. A form for an existing record leaves the manager-only fields out, and a new one leaves nothing out

**Decision**: `ManagerOnlyFieldsMixin.withhold_manager_only_fields(request)` removes visibility and
the parent field from the update forms unless `RecordAccess(instance).can_manage(user)`. With no
request it removes them. A form with no instance yet is untouched.
**Why**: the field is absent, so a posted value is never read, which is stronger than a field that is
shown disabled. A caller that builds a form without a request is asking for the safe default, the same
as the dataset choices do.
**Revisit if**: someone wants the field shown read-only to editors.
**ADR:** none — the same rule as D2

### D31. `Crediting.update` reports every refusal in one error

**Decision**: when both a role and the level are refused, `update` raises one `ValidationError`
holding both, and the edit page reads each from its `error_list`. When only one is refused the error
is that one, with its `code`.
**Why**: the page must tell the person every field at fault in one answer and save nothing (D11).
**Revisit if**: a third refusal is added to `update`.
**ADR:** none — how one method reports errors

### D32. The last-manager rule is a question `Crediting` answers before it changes anything

**Decision**: `Crediting.would_leave_no_manager(contribution, level=None)` is public. `update` and
`remove` ask it inside the row lock and raise `last_manager`; the remove page asks it to draw
`refused` before anyone submits. It reads the contribution's stored level, not the object it was
handed, and a person who also holds manage on a record above does not make it true.
**Why**: the page has to say so on a GET, and asking the service keeps one copy of the rule. The
stored level is what the other request may have changed while this one waited for the lock.
**Revisit if**: a page needs to know about a change to several contributions at once.
**ADR:** none — where one rule is asked, inside the class the decision record names

### D33. The refusal of a move is a method of `RecordAccess`, called from three `clean` methods

**Decision**: `RecordAccess.refuse_move_without_manager(parent_field)` compares the record with the
stored one and raises `no_manager` on the parent field. `Dataset.clean`, `Sample.clean` and
`Measurement.clean` each call it with `"project"` or `"dataset"`.
**Why**: the three models share the rule and `RecordAccess` already answers who counts as a manager,
for the record as it is and, because `above` follows the attributes of the object, for the record as
it would be. A private record is read through `all_objects`.
**Revisit if**: a fourth record kind gets a parent.
**ADR:** none — where one check is written

### D34. The lock test is the one skip

**Decision**: `TestRecordLock` is skipped when `connection.features.has_select_for_update` is false,
which it is on the SQLite the test settings use. It asserts on the queries issued, as the instructions for the story said.
**Why**: SQLite issues no FOR UPDATE. I ran the same assertions once on a scratch copy with the lock
clause replaced by a comment, saw them pass, and saw them fail with the lock removed and with the
default manager in place of `all_objects`. That copy was not kept.
**Revisit if**: the test settings move to PostgreSQL.
**ADR:** none — one skipped test and why

### D35. `Crediting.move` renumbers a tied kind, and the page answers a bad direction with 400

**Decision**: `move` swaps `order` with the neighbour of the same kind, read as `people()` or
`organizations()`. When two of that kind share an order value, it first spreads them from the
first one's value in (order, pk) sequence, then swaps. An unknown direction raises `direction` and
a contribution not on the record raises `not_listed`; `ContributionMove` answers the first with 400
and the second, found through `get_contribution()`, with 404.
**Why**: swapping two equal values changes nothing, so old data with ties would not move. Spreading
only the moved kind leaves the other kind's values alone. The previous page treated any direction
but `up` as `down`.
**Revisit if**: a record's two kinds come to share one list.
**ADR:** none — the behaviour of one method on old data, and one status code

### D36. The seed creates only the Data Curator development account, and credits the profile seed's people from where they are

**Decision**: `seed_contributors` creates `data.curator@fairdm.org` through `demo.seed.common.data_curator()`, which reads the same `DEV_ACCOUNTS` entry `create_dev_accounts` uses, and does not run `create_dev_accounts`. `seed_profiles` ends with one pass that credits each seeded person from their primary affiliation on every credit that names no organization, through `Crediting.update`. `seed_overviews`' own seeds (projects, samples, measurements) are not changed: their people have no affiliation, so there is nothing to credit from.
**Why**: running `create_dev_accounts` adds a second person called Regular User beside `regular.user@example.com`, and `ContributorSeed.affiliate` looks people up by name, so it then fails with two matches. One pass at the end of `seed_profiles` reaches the credits `seed_overviews` made before the affiliations existed, which crediting at each `add_to` would not.
**Revisit if**: the example people of the other seeds are given affiliations.
**ADR:** none — what a development seed creates

### Decisions made when the stories were merged

### D37. The upgrade is two migrations

**Decision**: the three migrations the stories wrote became two: one that adds the level and
changes what happens to a credit when its organization is deleted, and one that converts stored
permissions.
**Why**: the two schema changes have nothing between them. The data step cannot be regenerated by
`makemigrations`, so it stays a file of its own.
**Revisit if**: never.
**ADR:** none — how many files a migration is

### Decisions made in the review fixes

### D38. The API's manager-only fields and parent choices live on `CreatorCreditMixin`

**Decision**: `CreatorCreditMixin` in `fairdm/api/serializers.py` holds `manager_only_fields`, refuses a changed one in `update` unless `RecordAccess(instance).can_manage`, and narrows the `project`, `dataset` and `sample` fields to the records the requester holds the edit level on in `get_fields`. The names are `visibility`, `owner`, `project`, `dataset` and `sample`.
**Why**: it is the one class the generated project and dataset serializers and the base sample and measurement serializers all share, so one check covers all four record types and every serializer a portal builds on them. `ManagerOnlyFieldsMixin` holds no shared list: each form declares its own tuple, and the four tuples together are these names. A record being updated keeps its current parent among the choices, so a `PUT` that repeats it is not refused.
**Revisit if**: the forms and the serializers should read one list, which needs a place both import.
**ADR:** none — where a check sits

### D39. The Contributors tab prefetches what its templates read for each row

**Decision**: besides the real contributors and the levels, `ContributionList.get_context_data` prefetches each contribution's `content_object` and each contributor's `identifiers`.
**Why**: the cotton components call `as_contributor`, whose `hasattr(value, "content_object")` reads the generic foreign key, and `default_identifier`, which reads the identifiers. Each was one query per person, so the count still grew after the levels and profiles were read once. The templates are unchanged.
**Revisit if**: a component reads another relation per row; the count test would show it.
**ADR:** none — query counts of one page

### D40. A role-only save of the edit page passes no level when the posted one is the inherited one

**Decision**: `ContributionEdit.post` sends `level=None` to `Crediting.update` when the posted level equals the level held from the record above and is higher than the person's own stored level.
**Why**: the page preselects the inherited level and disables every lower one, so the stored level cannot be posted back, and storing the preselected one turned an inherited level into the person's own. A level above the inherited one is still stored.
**Revisit if**: the form can post the stored level.
**ADR:** none — what one page posts

### D41. Tests that existed before the review fixes and were changed by them

**Decision**: five test modules that predate the fixes were edited in them, and each edit changes how the test is set up, never what it asserts. In `tests/test_api/test_viewsets.py` the two tests that a created sample or measurement lists its creator now credit the user at the edit level on the dataset first. In `tests/test_contrib/test_plugins/test_registration.py` the project plugin page test uses a public project. In `tests/test_core/test_dataset/test_forms.py`, `test_plugins.py` and `test_views.py` the user is credited on the project at the edit level where a credit with no level, or the view level, was enough before.
**Why**: each test reached a state the fixes now refuse: creating a record inside a dataset held at no level, opening a private project's tab as a visitor, and choosing a project held below the edit level. Every changed line was read against the commit before the fixes and found no assertion removed or weakened.
**Revisit if**: never; this records a check that was made.
**ADR:** none — a record of test changes in one fix cycle

## Credit on a record

From 009. Every disagreement between the specification written on 2026-02-18 and the code as it stands on
2026-08-20, and how each was settled. Decisions marked **ruled** were settled by the maintainer.
Decisions marked **self-resolved** were settled against the repository's own conventions, the
sibling specifications, or evidence in the code, and are recorded here for veto.

The original text was accompanied by a task list of 174 items, every one of them marked complete.
Those marks are not treated as evidence anywhere below. The clearest reason why: the whole of its
Phase 7, "Organisation Ownership by Authenticated Users", is marked complete, and the mechanism it
describes was deleted by migration `0017_remove_manage_organization_permission`.

### D29 — `Contributor.samples`/`.measurements` fixed for polymorphic content types, in scope

**Self-resolved, US7.**

**Decision:** the story's test for FR-034 ("a contributor credited across all four kinds... reports
each of them") surfaced that `Contributor.samples` and `.measurements` were always empty for any
real credit, because `Sample`/`Measurement` can only be instantiated as a concrete subclass (the
polymorphic base cannot be created directly - see `fairdm/factories/core.py`'s own factory
docstrings), so every real credit is stored under that subclass's content type, and a
`GenericRelation` reverse query from the polymorphic base only matches its own content type, never
a subclass's. Fixed via `Contributor.credited_object_ids(base_model)`, checking each of the
contributor's distinct content types against the base model with `issubclass()` and relying on
Django's multi-table inheritance sharing one primary key across the hierarchy. `projects` and
`datasets` were untouched - `Project` and `Dataset` have no polymorphic subclasses, so their
existing `Model.objects.filter(contributors__contributor=self)` form is already correct.

**Why in scope, not routed out:** the task's text is literally "the projects, datasets, samples
and measurements it is credited on" against FR-034, in `fairdm/contrib/contributors/models.py` -
the exact method and the exact file this story owns. The review's "Open" annotation for
the task only named the missing counts-by-kind method, not this bug, most likely because nobody had
previously tested crediting a concrete specimen/measurement type through these properties. Under the test-first rule for defects (reproduce before fix), a genuine defect surfaced by a test this
story was already writing, in this story's own target method, is this story's to fix - not a
finding to route to an issue.

**Revisit if:** a future story finds this pattern (polymorphic subclass credited, base-class
`GenericRelation` reverse query) recurring elsewhere - `credited_object_ids` could become a
shared utility rather than a `Contributor`-only method.

### D30 — `fairdm/core/abstract.py`'s `add_contributor` keeps the same `roles.set()` defect, left alone

**Self-resolved, US7.**

**Decision:** `BaseModel.add_contributor` (`fairdm/core/abstract.py:81`) - a third entry point
alongside `Contributor.add_to` and `Contribution.add_to` for crediting a contributor, used by
`Sample`/`Measurement`/`Dataset`/`Project` test suites as `obj.add_contributor(contributor,
with_roles=[...])` - calls `contribution.roles.set(roles_qs.filter(name__in=with_roles))`, the
identical SPEC-001 pattern this story fixed in the two named entry points. Not touched here.

**Why:** the review (D21) named exactly two call sites - `models.py:470` and
`models.py:1127` (now `models.py:478` and `models.py:1187` after this story's edits) - and the
story's instructions mirror those two, line for line. `fairdm/core/abstract.py` is
outside `fairdm/contrib/contributors/`, a shared base class consumed by every core record type
(`Project`, `Dataset`, `Sample`, `Measurement`), several of which belong to other stories/features
entirely. Fixing it here would be undirected scope expansion into a file this story was never
given, for a defect the review may have deliberately left for whichever story owns
`fairdm/core/abstract.py`, or may simply have missed - either way, not this story's call to make
silently.

**Revisit if:** a future story owning `fairdm/core/abstract.py` (or a dedicated fix) applies the
same `roles.set()` → `roles.add()` change there. Recorded as a concern in this story's completion
report so that it could be sorted.

### D31 — `test_contribution_multiple_roles` edited under the story's explicit instruction

**Self-resolved, US7.**

**Decision:** `TestMultipleRolesPerContribution::test_contribution_multiple_roles`
(`tests/test_contrib/test_contributors/test_models.py`), a pre-existing test not authored this
story, is edited to remove a `try`/`except Concept.DoesNotExist`/`pytest.skip` block that skipped
the test whenever fewer than two `fairdm-roles` concepts existed in the database.

**Why:** the story's instructions named this exact test by file and approximate line
number and instructed directly: "Use the conftest fixture that seeds the vocabulary instead of
skipping, and say what you did." The general rule against editing a test not
authored this story is real, but the story's own instructions are the more specific and more recent instruction for this exact test, not a
license to edit other pre-existing tests found along the way. Verified the premise before acting:
the session-scoped `django_db_setup` fixture (`tests/conftest.py`) calls `Concept.preload()` for
every test in the suite, so the skip path defended against a scenario (`fairdm-roles` vocabulary
absent from the database) that cannot occur in this test suite - the skip was dead code, not a
guard against a real gap.

**Revisit if:** a future change makes vocabulary preloading conditional or optional, at which
point the skip path this decision removed would need to come back in some form.

### D40 — The task's fixture is added despite the substance already existing

**Self-resolved.**

The task asks for a `contribution_roles` fixture "so credit tests have real concepts to attach".
That substance was already true for every test in the suite before this task: `Concept.preload()`
runs once per session (`tests/conftest.py:33`), and existing tests
(`TestContributionRoles`, `TestMultipleRolesPerContribution`) already read
`Concept.objects.filter(vocabulary__name="fairdm-roles")` directly, with one of them
(`test_contribution_multiple_roles`) documenting in its own docstring why no per-file fixture is
needed to avoid a false-skip.

Added the fixture anyway. It is genuinely additive — a named queryset, not a second seeding
mechanism — and the story's own rule ("where the substance matches under another name, satisfy
the substance and say so") is about not renaming existing things, not about refusing to add a
harmless convenience the task asks for by name. Did not retrofit it onto the tests that predate
it, since editing a test authored by an earlier story is prohibited regardless of how small the
change.

**Revisit if:** a review judges the fixture an unjustified duplicate of the global seed and
asks for it removed — nothing currently depends on it besides the one new test that proves it
works.

From 003. The original specification was written on 2026-01-14, before most of the project app existed. It
described five layers at once: the domain model, the forms, the portal views, the admin, and a set
of cross-cutting concerns. Nineteen of its twenty-five requirements no longer match the code.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision below was taken on 2026-08-18. Where a decision was settled without the maintainer
present it is marked **self-resolved**, and it stands unless he says otherwise.

### D-008 — Contribution roles keep the shipped vocabulary

**Self-resolved.**

The old FR-009 named Principal Investigator, Co-Investigator and Data Manager. The code offers
Creator, ProjectLeader, ProjectMember, ProjectManager, ContactPerson and Other
(`fairdm/core/vocabularies.py:616`).

Settled in the code's favour. The shipped set follows DataCite contributor types, which is what
metadata export has to emit anyway, whereas the old list was grant-office vocabulary that would need
translating at every export boundary.

## Rights over a record before levels

From 009, 003, 004 and 005. The openings of 009 and 003 are under "Credit on a record" above.

From 009.

### D20 — Deleting a credit withdraws rights, and the asymmetry is routed

**Self-resolved.**

Deleting a person's credit on an object withdraws every object-level right that person holds over
that object (`models.py:1168`). Nothing grants any right when a credit is created. So a person who
holds rights by some other route — as the creator of the record, say — loses them if an unrelated
credit of theirs on the same object is removed.

The behaviour is specified as it stands, because it is coherent as cleanup and removing it would
leave rights behind after the credit that justified them. The asymmetry is a policy question about
which contribution roles confer which rights, which is exactly what issue #169 already asks, and it
is recorded there rather than answered here.

### D28 — The story's receiver is additive, not a replacement for the lifecycle hook

**Self-resolved, US7.**

**Decision:** `withdraw_rights_on_credit_deletion` (`receivers.py`) is added alongside
`Contribution.remove_user_perms` (the existing `AFTER_DELETE` lifecycle hook), not in place of it.
On an ordinary instance delete both now run and both call `remove_all_model_perms`, which is
idempotent (it iterates `get_perms()` and removes each; the second call iterates nothing).

**Why:** the lifecycle hook is real, working code that the reconciliation only faulted for the path it
cannot cover (`QuerySet.delete()`), and `TestContributionRevocationIsNormalised`
(`tests/test_core/test_sample/test_permissions.py:186`, the test an earlier task cited, not authored this
story) exercises exactly the instance-delete path the hook already handles. Removing the hook
would touch a test file outside the task's scope to keep it green, for a consolidation that buys
nothing beyond one fewer method - the duplicate work it costs is a single idempotent function
call, not a correctness risk. The story's own instructions ("THIS FEATURE IS ALREADY LARGELY BUILT...
rewriting existing code is the worst outcome") read as pushing toward the additive option here.

**Revisit if:** the lifecycle hook and the receiver are ever found to disagree (e.g. one gets a
scope the other doesn't), or if a future story wants a single canonical place for this
policy - at which point consolidating onto the receiver alone (it is the strict superset) and
updating that earlier test to match becomes the right move.

From 003.

### Clarifications (003, session 2026-08-18)

The original text was written before the app existed and disagreed with the code in nineteen places.
Each disagreement was settled and recorded in `decisions.md`; the questions and answers below are
the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 003 files linked above.

- Q: Which contribution roles may edit which fields? → A: Out of scope. The matrix in the original
  text named roles the vocabulary does not contain, and deciding the real one is a separate piece of
  design (D-009).

### D-009 — The role-to-permission matrix is dropped from this specification

**Self-resolved.**

The old FR-018 laid out a matrix: principal investigators edit everything, data managers edit
metadata only, everyone else reads. None of it exists. Permissions are granted to the creator alone
(`fairdm/core/project/views.py:98`), and two of the five declared permissions —
`change_project_metadata` and `change_project_settings` (`fairdm/core/project/models.py:122`) — are
never checked anywhere.

The matrix as written is unbuildable in any case, because it names three roles the vocabulary does
not contain (see D-008). It is dropped here and routed out as a request in its own right: deciding
which contribution roles confer which rights is a real piece of design, and it belongs to the goal
about portal roles rather than to the project model.

The two unchecked permissions are left declared. Removing them is a migration on a core model for no
present benefit, and the routed request will decide their fate.

### D-006 — Visibility stays private or public

**Self-resolved.**

The old FR-007 called for a third, organisation-scoped level. The code has two
(`fairdm/utils/choices.py:14`) and 013 built its whole list-page guarantee on them.

Settled in the code's favour here, because an organisation-scoped tier is a genuine feature rather
than a defect, and it reaches well past this specification — it would change dataset visibility,
the API serialisers and every queryset that filters on public. It is routed out as its own request
rather than smuggled in through a repair.

From 004. The original specification was written on 2026-01-15, before most of the dataset app existed. It
described five layers at once: the domain record, the querysets, the forms, the filters and the
admin, plus a set of testing requirements. Its `tasks.md` reports 162 of 163 tasks complete and the
directory carries a file announcing the same, which is what prompted this rewrite.

Two of those five layers have since been specified properly and separately — FS-012 owns the pages and the forms, FS-007 owns the image field — so most of the
disagreement below is about which document owns what, and the rest is about which of the code and the
text was right.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### D-010 — The role-to-permission map is dropped from this specification

**Self-resolved.**

`Dataset.ROLE_PERMISSIONS` (`models.py:541-545`) maps three role names to permission lists. Two of
the three — Viewer and Manager — are not members of the dataset role collection, which contains
Creator, ContactPerson, DataCollector, DataCurator, DataManager, Editor, Producer, RelatedPerson,
Researcher, ProjectLeader, ProjectManager, ProjectMember, Supervisor, WorkPackageLeader, RightsHolder
and Other. The attribute has no readers anywhere in the package.

This is the same unbuildable matrix 003 dropped in its D-009, copied one model over. It is dropped
here for the same reason and joins the request already open as issue #169: deciding which
contribution roles confer which rights is a real piece of design and belongs to the goal about portal
roles, not to the dataset model.

The dead attribute is removed rather than left as a claim about a permission model that does not
exist. `for_user()` goes with it (see D-004): it has no callers and its only condition is a
permission that is never declared. What stays is the declared permission list, which 014's create
view is supposed to grant and does not — routed out below.

From 005. The original specification was written on 2026-01-16, before most of the sample app existed. It
described five layers at once — the polymorphic record, the querysets, the forms, the filters and
the admin — and its file is physically damaged: user stories 3, 4 and 5 each appear twice with
different content, and the `## Requirements` and `### Edge Cases` headings appear twice apiece.

What sets this rewrite apart from the two before it is that most of the disagreement is not about
which document owns what. It is that the code does not work. Nine of its requirements are
implemented by code that cannot run, or that runs backwards, or that validates against a vocabulary
it was never given.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### D-010 — Sample access derives from the dataset, and none of it is tested

**Self-resolved.**

The old FR-058 to FR-060 require declared permissions, guardian object-level enforcement, and
inheritance from the parent dataset. All three are implemented — `SamplePermissionBackend`
(`fairdm/core/sample/permissions.py:10`), registered at `fairdm/conf/settings/auth.py:52`, with a
permission map at `permissions.py:81`.

Every test of it is skipped. Both classes in `tests/test_core/test_sample/test_permissions.py`
carry class-level skips covering ten test functions, so the file executes nothing.

The requirements are kept unchanged and the work is the proof. This is the case the reconciliation
rule exists for: code with no executing test does not satisfy its task.

### D-018 — Removing the raw object-permission backend needs its replacement registered, not inherited

**Self-resolved at review.**

The fix for D-010 takes the raw object-permission backend out of the chain so nothing can delegate
around the normalisation. The first draft left the three record-specific backends to answer in its
place, which works only because each of them hands an object it does not own to its parent.

That is an unwritten contract, and the obvious future tidy-up of any one of them — having it answer
only for its own records — would silently switch off object permissions for datasets, projects and
organisations. The shared backend is therefore registered directly, and a test asserts that grants on
those three records still resolve.

### D-019 — The check side and the grant side fail separately

**Self-resolved at review.**

The fix for D-010 is an authentication backend, and backends take no part in granting a right — the
grant resolves the object's own content type directly and looks for a permission that is not filed
under it. So a repair that only replaces the backend leaves a right that can be consulted and never
given, and the test that proves the check works cannot set itself up.

Both sides need the same normalisation, in two places. Recorded because the symmetry is easy to
assume: a permission system that reads correctly is not therefore writable.

## What a contributor is credited on

From 019. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* with the person's page (FS-004) and the organisation's page (FS-005).

### D10. Samples and measurements are resolved to ids

**Decision:** `get_visible_contributions` marks each contribution with `kind`, and with `record`
only for projects and datasets. Samples and measurements are checked against `visible_to(user)` and
the project rule by id, and never loaded. `get_collaborators` builds one condition per kind of
record, matching the ids with `__in`, instead of one per credit.

**Why:** no card lists a sample or a measurement, and loading polymorphic rows to throw them away
costs a query per kind and a row per credit. The
tests compare the kind and the id of each
credit for the same reason.

**Revisit if:** a card ever lists samples or measurements.

**ADR:** none. An implementation detail of one method.

## Rulings during the review of this specification

Ruled by the maintainer on 2026-12-16, on two questions this specification first recorded as open. Each section gives the ruling, his reasoning, what had been weighed, and what the code did when it was ruled. The code change is https://github.com/FAIR-DM/fairdm/issues/913; US-17 and US-18 state what it builds. Related rulings of the same day are recorded in FS-016's decisions.md: publishing a dataset makes it public and it cannot be made private again, a published dataset's samples and measurements cannot be deleted, and a published dataset offers no import and no undo (FS-018).

### Q1 — What releases a sample or a measurement to everyone

**Ruled: a sample or measurement is released to everyone once its own dataset is public and published. Publishing a dataset makes it public. A project's visibility has no bearing on whether its datasets or their records are visible; at most it sets the default visibility of a new dataset created in it.** A team keeps a dataset private, for instance under embargo, by setting the dataset's own visibility. A public dataset in a private project links to the project, and a visitor who may not see the project is shown that it is private, with a lock symbol, instead of the project's page (FS-011 US-12).

**The maintainer's reasoning.** "Whether a project is private should have no bearing except perhaps controlling the default state." A dataset is the unit a portal cites and releases, so its own visibility is the one place a team says whether it may be read; a project above it is how a team organises its work, not a second lock on what it has chosen to release. The ruling reverses the rule the code had, in which a private project hid every dataset and record beneath it everywhere (https://github.com/FAIR-DM/fairdm/pull/629). Today every new dataset starts private (FS-012); nothing yet reads the project's visibility for that default.

**What was weighed.**

**The case.** A sample or a measurement has no visibility of its own. It follows its own dataset (a measurement its own, never its sample's). For someone who holds no level on it, on its dataset or on that dataset's project, and no portal-wide right, what makes it visible: its dataset being public, its dataset being published, or both? And does a private project above the dataset hide it?

**The dataset's visibility and rights decide.**

- 005 US6 and FR-031: "A user's rights over a sample MUST derive from their rights over the dataset it belongs to: reading a dataset confers reading its samples". 006 US4 and FR-021 say the same of a measurement. The roadmap's R14 asks for "Sample and measurement access derived from the dataset they belong to, consistently across the portal and the API."
- 022 FR-048 to FR-050 and its key entity Visibility ("whether a record is private or public. A level matters for opening a record only while it is private"), with FR-044 carrying a dataset's levels to its samples and measurements.
- 018's assumption: "Access to projects and datasets follows the rules FairDM already enforces. The rules for samples and measurements in FR-019 and FR-020 apply the same principle one level down." 018 FR-022 and SC-003 showed a visitor a public, unpublished dataset's sample and measurement counts and charts; the later list-tabs specification (023) withdrew that, and FS-012 US-9 states what a visitor sees now.

**Publication decides, and publishing makes a dataset public.**

- 018 FR-019: "A sample MUST follow its dataset. Its page opens for everyone once that dataset is published, and otherwise only for the dataset's team." FR-020 says the same of a measurement and its own dataset.
- 018's key entity Published: "Publishing a dataset makes it public, so a published dataset is never private. A visitor sees a dataset's samples and measurements only once it is published." Its assumption: "A published dataset is always public, because publishing makes it public. The code does not enforce that yet. Enforcing it belongs to the checked publication process (R22), not to these pages."
- 023's key entity Released: "A record whose own dataset is public, published and not in a private project." `CONTEXT.md`, "Visibility": "A private project hides everything beneath it. Under a public project, each dataset's own visibility decides, and samples and measurements follow their dataset."
- ADR 0014: publication "decides whether the data held beneath the dataset may be shown; visibility decides whether the dataset's own metadata may be read."

**Publication alone decides, for the portal-wide listings.** 015 and ADRs 0013, 0014 and 0015 (see Q2).

**A private project.** 023's Released, `CONTEXT.md` and https://github.com/FAIR-DM/fairdm/pull/629 ("Hide every dataset and record inside a private project") hide a dataset's records behind a private project. 022 FR-046: "A person listed on a record MUST be able to open it at their level whatever the visibility of the records above it, and MUST gain nothing over those records from it."

**What the code did when it was ruled.**

- `released_to_everyone()` (`fairdm/core/managers.py:25-38`): the record's own dataset is public **and** published, and no private project hides it (`no_private_project`, `fairdm/core/managers.py:9-22`).
- `RecordVisibilityMixin.visible_to(user)` (`fairdm/core/managers.py:179-206`): those records, and those the user holds the view level on, on the record or from its dataset or that dataset's project, and every record for a user whom `view_dataset` or `change_dataset` reaches on every record (a superuser or a Data Curator).
- A sample's and a measurement's page, and every tab of it: the check `TypedOverviewPlugin` builds from `_visible_through` (`fairdm/core/plugins.py:805-823`) asks `visible_to`. Anyone else gets 404.
- A dataset's Samples and Measurements tabs, its record counts, charts and map: `dataset_records_visible` (`fairdm/core/dataset/plugins.py:75-96`) opens them when the dataset is published and `open_to_everyone` (public, and its project public or absent), and otherwise needs `dataset.view_dataset`. The map's samples (`fairdm/core/dataset/plugins.py:139-149`, `fairdm/core/project/plugins.py:106-112`) and a project's figures (`fairdm/core/project/plugins.py:112-128`) ask `visible_to`.
- `Dataset.data_is_public` (`fairdm/core/dataset/models.py:390-398`): public and published. It does not read the project; its docstring leaves that to `visible_to`. The "data not published yet" notices on a sample's and a measurement's page read it (`fairdm/core/sample/templates/sample/sample_overview.html:50`, `fairdm/core/measurement/templates/measurement/measurement_overview.html:39`).
- The REST API's lists: `get_public_filter` (`fairdm/api/filters.py:38-68`) uses `released_to_everyone()` for samples and measurements, and `FairDMVisibilityFilter.filter_queryset` (`fairdm/api/filters.py:110-130`) adds what the caller holds a level on. A single record: `has_object_permission` (`fairdm/api/permissions.py:76-92`) lets anyone read a sample or measurement whose dataset's `data_is_public` is true, after the list filter has removed one a private project hides.
- The site search (`fairdm/search.py:178`, `:215-217`), the home page's counts and record types (`fairdm/views/generic.py:134`, `:138`, `:186`), the samples and measurements tabs of a project and a contributor and their exports (`fairdm/contrib/collections/plugins.py:389-391`; `RecordExportMixin.export_queryset`, `fairdm/contrib/import_export/mixins.py:63-100`), the sample and measurement pickers (`DatasetRecordsAutocompleteView.public_q`, `fairdm/contrib/autocomplete/views.py:479-481`), a dataset's JSON-LD (`fairdm/contrib/formats/writers/jsonld.py:218-219`), and the location a measurement borrows from its sample (`fairdm/core/measurement/managers.py:67`) all go through `visible_to` or `released_to_everyone()`.
- The portal-wide listings do not: see Q2.
- Nothing makes a published dataset public. `published` is set in the administration interface only (FS-012), and neither `Dataset.clean()` nor any form reads it against `visibility`.

### Q2 — The records of a published but private dataset on the portal-wide listings

**Ruled: this follows from Q1. The portal-wide listings, their counts and their filter choices use the same rule as every other view: a record is listed when its own dataset is public and published. A published dataset cannot be made private again; only a granted takedown request unpublishes it (FS-016 US-5, https://github.com/FAIR-DM/fairdm/issues/296).**

**The maintainer's reasoning.** With publishing making a dataset public, and a published dataset unable to return to private, the published-but-private state the listings were built around stops arising, and one rule serves every view. A row on a listing then never leads to a page that refuses the same visitor. ADRs 0013 and 0015, which describe the listings' old rule, are amended when the code changes.

**What was weighed.**

**The case.** A dataset that is published and private. The portal-wide listing of each sample and measurement type lists its records, to every viewer. Every other view lists or opens them only for someone holding a level, because they require the dataset to be public as well as published. A row on a listing can therefore lead to a sample whose page answers "not found" to the same visitor.

**Publication alone decides presence on a listing.**

- 015 Clarifications: a listing shows "Public data exclusively", the same for every viewer, decided by "A new `published` boolean on `Dataset`". FR-011: "A listing MUST show a record if and only if the dataset that owns it is published. This rule MUST hold identically for every viewer, signed in or not, and MUST NOT be widened for a record's owner, its contributors or portal staff." FR-055: no publication workflow, review step or state beyond the flag.
- 015's clarification on what decides that a record is public starts from the dataset pages' specification (014, now FS-012) having "settled that a dataset's visibility governs its metadata alone", and answers with the `published` flag. Its assumption: "A dataset's metadata visibility, its two values and its existing behaviour are as [014, now FS-012] left them, and are untouched here."
- ADR 0013 ("A listing shows published records only, for everyone"), ADR 0014 ("a dataset that is published while private is an ordinary state rather than a contradiction"), ADR 0015 ("the common shape is a published but private dataset. Its records belong in every listing, and the dataset column on those rows would otherwise link to a page the same visitor is refused. The rows stay, because publication alone decides presence. The link does not."), ADR 0018 ("the published-but-private datasets whose rows sit beside it in the listing").

**Public and published, as every other view has it.** 018's key entity Published and its assumption, 023's Released and `CONTEXT.md` "Visibility", quoted under Q1, and every surface Q1 lists.

**What the code did when it was ruled.**

- `DataTableView.get_queryset` (`fairdm/contrib/collections/views.py:79-92`) lists `published().outside_private_projects()`, and its type tabs count the same (`fairdm/contrib/collections/views.py:122-128`). `published()` (`fairdm/core/managers.py:159-169`) reads `dataset__published` alone and `outside_private_projects()` (`:171-177`) the project; neither reads the dataset's visibility.
- The filters' choice lists: `published_related_queryset` (`fairdm/registry/factories.py:386-415`) offers `Dataset.all_objects.published().outside_private_projects()`; its docstring calls a published-but-private dataset "the ordinary state".
- The rows: `BaseTable.render_dataset` (`fairdm/contrib/collections/tables.py:69-80`) leaves the dataset icon unlinked when the dataset is private. `MeasurementTable.render_sample` (`fairdm/contrib/collections/tables.py:226`) decides by `sample_open` where a tab supplies it, and otherwise links the sample when its dataset is published and no private project hides it.
- FS-013 and FS-014 describe these listings as the code has them and point here.

## Where the code differs

Checked against the code on `main` on 2026-12-16. The sections above keep what they said when they were written; this is what the code does instead.

### Contributors and access on every record

- **The tab's pages and their tests moved** (D12, D20, D35, D11, D40). The pages are in `fairdm/contrib/contributors/plugins/tab.py`, `tab_people.py`, `tab_organizations.py` and `tab_credits.py`: `ContributionList` (the tab) with `AddPerson`, `AddPersonStep`, `AddOrganization`, `EditCredit`, `CreditOrganization`, `RemoveCredit`, `UndoRemove` and `Reorder`. `plugins/shared.py` keeps only their base, `ContributionPage`. The names `ContributionAdd`, `ContributionEdit` and `ContributionMove` no longer exist, and the tests are in `tests/test_contrib/test_contributors/test_plugins/test_tab.py`, `test_tab_people.py`, `test_tab_organizations.py` and `test_tab_credits.py`, not `test_shared.py`.
- **The affiliation choice** (D14, D23). `AffiliationChoice` no longer exists. The affiliation step is part of `AddPersonStep` (`affiliation_flow`, `affiliation_results`, `picked_affiliation`) and of the Edit sheet (`cotton/contributor/tab/person_form.html`), which offer the person's own affiliations under "From their profile", then other organisations, then "No affiliation", and make an organisation the portal lacks through ROR or by name.
- **The order is saved whole** (D35, FR-057). The Reorder sheet posts the people's new order and the citation switches together, and `Reorder` saves them with django-mvp's `save_order`; dragging and the arrow keys come from django-mvp's reorder component. `Crediting.move` is still there and nothing calls it.
- **The level badge** (D10). `entry.manages` and `cotton/contribution/access.html` are gone with the level badge; FR-006 shows a person's level only in their Edit sheet, and the people above are listed under "Access from other records" (`cotton/contributor/tab/region.html`).
- **The fallback organisation** (D15). `c-contributor.item` and `c-contributor.card.person` read `contributor.get_real_instance.primary_organization` as D15 describes.
- **A level that has not taken effect** (FR-042, US4 scenario 13). The level set for a person without an active account is kept and counts once the account is active (`with_level` gives nothing for an inactive user, `fairdm/core/managers.py:93-94`), but the tab does not tell a manager that it has not taken effect yet: neither the Edit sheet (`cotton/contributor/tab/person_form.html`, `levels_field.html`) nor the rows say so.
- **Creating a sample or a measurement** (FR-052, US5 scenario 1). The project and dataset create pages and the REST API credit the creator at the manage level (`Crediting.make_creator`). The portal still has no page that creates a sample or a measurement (FS-013, FS-014), so nothing yet credits a person who adds one there.
- **Merging organisations** (edge cases, research "Merging"). Nothing merges two organisations; `merge_persons` (`fairdm/contrib/contributors/services/merge.py`) merges people and keeps the higher of two levels on a record, as the edge case on merged profiles says.
- **Who counts for the last-manager rule** (research "Who counts", item 3). It is `RecordAccess.managers()` and `Crediting.would_leave_no_manager()`, not a `managers(record)` function. The one backend the research proposes is `RecordLevelBackend`, registered after `PolymorphicObjectPermissionBackend` and `OrganizationPermissionBackend` and before `PortalRolePermissionBackend` (`fairdm/conf/settings/auth.py`).
- **The migrations** (D37). The upgrade is `0022_contribution_level` and `0023_levels_from_stored_permissions` in `fairdm/contrib/contributors/migrations/`.

### Credit on a record

- **The credit's organisation** (009 FR-033, US7 scenario 3, SC-010). A person credited with no organisation is credited from none: 022 D6 removed the hook that filled it from their primary affiliation, and FS-008 says so.
- **`add_contributor` adds roles** (009 D30). `BaseModel.add_contributor` (`fairdm/core/abstract.py`) now adds the named roles to the credit already there and starts a person at the view level (022 D28); it no longer replaces the roles.
- **`credited_object_ids`** (009 D29) is on `Contributor` (`fairdm/contrib/contributors/models.py`) as described, and `Contributor.samples` and `.measurements` use it.
- **003's research** (Contributions). The line numbers it cites have moved. `Contribution` is an `OrderedModel` in `fairdm/contrib/contributors/models.py` with `roles`, `affiliation` (`SET_NULL`), `level` and `in_citation`, and the project and dataset create pages credit their creator through `Crediting.make_creator`, not `add_contributor`.

### Rights over a record before levels

- **Rights no longer come from stored permissions** (009 D20, D28; 005 D-010, D-018, D-019; 003 D-009; 004 D-010). A level on the contribution decides every right over a project, dataset, sample or measurement (ADR 0025, `RecordLevelBackend`), and permissions stored with django-guardian on those records grant nothing. `SamplePermissionBackend` and `MeasurementPermissionBackend` are gone. The receiver `withdraw_rights_on_credit_deletion` and the hook `Contribution.remove_user_perms` are gone too: a credit's level goes with the credit, whether one credit or many are deleted (`TestDeletingACreditTakesTheLevelWithIt`). `PolymorphicObjectPermissionBackend` still normalises a registered type to its base for permissions on other models.
- **Which roles confer which rights** (003 D-009, 004 D-010). Issue #169 is closed: no contribution role confers any right (022). `change_project_metadata` and `change_project_settings`, which D-009 found checked nowhere, are answered from the edit and manage levels (`REQUIRED_LEVEL`, `fairdm/contrib/contributors/access.py`). `Dataset.ROLE_PERMISSIONS` no longer exists.

### What a contributor is credited on

- **019 D10** holds: `get_visible_contributions` marks each credit with `kind`, and with `record` for projects and datasets only.

### The release rule

- **A private project still hides what is beneath it, and the listings still test publication alone** (the rulings on Q1 and Q2 above, US-17, US-18). Until https://github.com/FAIR-DM/fairdm/issues/913 is built, the code does what those sections list under "What the code did when it was ruled": `no_private_project`, `outside_private_projects()` and `released_to_everyone()` (`fairdm/core/managers.py`), `Dataset.open_to_everyone` and `get_visible()` (`fairdm/core/dataset/models.py`), `get_public_filter` (`fairdm/api/filters.py`), the pickers (`fairdm/contrib/autocomplete/views.py`), the listings (`fairdm/contrib/collections/views.py`, `tables.py`, `fairdm/registry/factories.py`) and `get_public_datasets` and `get_visible_contributions` (`fairdm/contrib/contributors/models.py`) read a project's visibility, and nothing makes a published dataset public.
