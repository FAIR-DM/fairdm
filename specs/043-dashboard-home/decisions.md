# Decisions: FS-043 A signed-in person's home page shows their own work

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

## D0. The reading of the issue this specification is written from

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

## D1. "Their own work" means the records the person holds a level on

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

## D2. A published dataset that is private is marked private

**Ambiguity.** The prototype marks any dataset with the `published` flag as published. On `main`
the published flag and visibility are set separately, and `Dataset.data_is_public` treats a dataset
as released only when both hold.

**Chosen.** One mark per row, from three: published when the dataset is both published and public,
else public or private by its visibility.

**Why.** A mark that says published while nobody outside the team can open the dataset misleads
the one person who can fix it. The project overview already marks its datasets by
`data_is_public`.

**ADR:** none — a display rule for one panel, reversible without a migration

## D3. The datasets and projects panels list a fixed number and count the rest, with no link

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

## D4. The import dialog lists every dataset the person may import into, and narrows as they type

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

## D5. No caching

**Ambiguity.** The prototype computes every figure on each visit and records caching as unsettled.

**Chosen.** No cache. Each panel's queries are fixed in number, whatever the number of records the
person holds, which a test holds as the landing page's tests already do.

**Why.** The panels in this feature are a handful of indexed counts and two short lists. A cache
would show a person a record they just created as missing, on the page they return to after
creating it. If a later feature's panel needs one, it adds it for that panel.

**ADR:** none — local to this feature, a later panel may add a cache for itself

## D6. The organizations panel lists current memberships, with no requests and no Manage link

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

## D7. The welcome's name falls back to the full name, then the email address

**Ambiguity.** `main` greets by first name, else username. The prototype greets by first name, else
full name, else email, and says "Welcome back" to someone who holds records.

**Chosen.** The prototype's fallback and its two greetings.

**Why.** It is the agreed screen. A person on FairDM has no username at all (`Person.username` is
`None` and email is the sign-in field, `fairdm/contrib/contributors/models.py`), so `main`'s fallback
greets a person with no first name as "Welcome, None!".

**ADR:** none — local to this feature, nothing downstream inherits it

## D8. A portal's own panels get a place at the end of each column

**Ambiguity.** The issue names a place for each panel still to come. It says nothing of panels a
portal adds.

**Chosen.** Besides one place per panel, each column ends with a place for a portal's own panels.

**Why.** A portal can already add before or after any panel by filling that panel's place and
keeping its content, but adding after the last panel of a column should not depend on which
FairDM panel happens to be last, which changes as later features land.

**ADR:** none — the places are documented in the reference page, no later feature depends on this choice

## D9. The panels are Cotton components, not included templates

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

## D10. The panels' data are methods on the home view, with no new app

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

## D11. The dialog's search text is an attribute, never part of an expression

**Ambiguity.** Narrowing the import dialog in the browser could write each dataset's name into the
script expression that filters it.

**Chosen.** Each row carries its lower-cased dataset and project names as a `data-search`
attribute, and the filter reads `$el.dataset.search`.

**Why.** Anyone who may edit a record sets its name. A name written inside an `x-show` expression
would run as script in every other editor's browser, because the browser decodes the escaped quote
before the expression is evaluated. The attribute shape is the one `person_form.html` already
uses.

**ADR:** none — local to this feature, nothing downstream inherits it

## D12. The organizations panel's data is `get_memberships`, because `get_organizations` is taken

**Ambiguity.** D10 names the panel's method `get_organizations`. The home view already has a
`get_organizations` that returns the organizations the landing page names, and an existing test
pins it.

**Chosen.** The panel's method is `get_memberships`. The context key stays `dash["organizations"]`.

**Why.** One name cannot return an organization queryset for a visitor and a list of membership
rows for a signed-in person. Renaming the landing page's method would change the visitor's page
(FR-018).

**ADR:** none — local to this feature, nothing downstream inherits it

## D13. The sample overview's measurements row ends in a `div`, not a `span`

**Ambiguity.** The row component draws its end element as a `div`. The sample overview's
measurements list drew it as a `span`, and every other adopting list drew a `div`.

**Chosen.** The measurements list uses the component's `div`. No other output of the three
adopting lists changed, which the recorded before-and-after comparison shows.

**Why.** A second end shape would need a property on the component for one list, and a `div` with the
same class and the same single child draws the same box.

**ADR:** none — local to this feature, nothing downstream inherits it
