# FS-010 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/042-site-search/spec.md (its Clarifications session)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/042-site-search/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/spec.md (the three clarifications on what a list's filter offers: which private records a field offers, a public list's filter, and a list of one person's records; all three are also in FS-002)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/decisions.md (the share on list filters: D20, D21 and D22, and D2, D7, D19 and D32, which bear on the pickers as well and are also in FS-002)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. FR, SC, US and AS numbers are those of the specification the topic came from, linked above. Questions under a **Clarifications** heading were put to the maintainer and are kept as they were answered.

## Finding a record from anywhere in the portal

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

### Clarifications

#### Session 2026-11-25

- Q: Are records indexed, or matched by name and identifier? → A: Matched, by the same fields each
  record type's own list search matches: names, the portal's identifiers and, where the list search
  takes them, external identifiers and a sample's local ID. No index is built for this feature.
  Recorded in `decisions.md`.
- Q: Does a person who holds a level on a private project find it? → A: Yes. Each record type shows
  the records the person may open, which for a private project or dataset includes the ones they
  hold a level on. Recorded in `decisions.md`.
- Q: What does a person see for a record type that found nothing? → A: What django-mvp's search shows
  for it: the dialog leaves the type out, and the results page lists it with a count of none.
- Q: Which record types are searched, and in what order are their groups shown? → A: Projects,
  datasets, samples, measurements, people, organizations, literature, in that order, the order of
  the issue and the prototype.
- Q: Are samples and measurements of a domain's own types found? → A: Yes. A registered sample or
  measurement type is found as a sample or a measurement, with no step for the portal's developer.

### D1. Records are matched by the fields their own list search uses, not indexed

**Ambiguity.** The issue leaves open whether records are indexed (django-mvp's model kind, backed by
modelsearch) or matched by name and identifier.

**Chosen.** Matched. Each record type finds a record by the same text its own list search finds it
by. Every record type already has one: the project, dataset, sample and measurement filters, the
people and organization filters, and the literature catalogue's search.

**Why.**

- One rule for what matches means a person never finds a record from the header that its own list
  will not find for the same text, or the other way round.
- R17 plans to improve matching and ranking on the list pages, with an index. Built this way, that
  work improves the site search at the same time instead of leaving two search mechanisms to keep
  in step.
- django-mvp's model kind does not fit FairDM's models as they are. It searches through the model's
  default manager. `Dataset.objects` excludes private datasets, so a person who holds a level on a
  private dataset could never find it. Samples, measurements and contributors are polymorphic, and
  the model kind asks for a model with "no special manager". Literature's `Item` belongs to another
  package, so FairDM cannot make it indexed.
- django-mvp's documentation offers a kind class over any queryset as a supported way to build a
  kind, so this stays inside what django-mvp provides.

**Revisit if** R17 builds an index for the list searches. The site search then follows it.

**ADR:** docs/adr/0048-the-site-search-matches-with-each-lists-own-search.md

### D2. A person who holds a level on a private record finds it

**Ambiguity.** The issue says each kind shows what the person may see "the same way that record's
list page does", and asks separately whether a person on a private project finds it. On `main` the
project and dataset lists show public records only, to everyone, so the two readings disagree.

**Chosen.** Each record type shows the records the person may open. For projects and datasets that
includes the private ones the person holds a level on, and everything for someone a portal role
lets view every record.

**Why.**

- Searching for a record you work on and not finding it is the failure a site search exists to
  prevent. The list page is a public catalogue. The search is how a person gets to a record.
- Samples and measurements have no list page, so for them the rule is already "what the person may
  open" (`visible_to`). Using the same rule for projects and datasets keeps the four record types
  consistent: otherwise a person would find the samples of a private project and not the project.
- Nobody is shown more than they can already open by following a link, so nothing new is disclosed.
- django-mvp's search states the same principle: a record a visitor may not open is neither listed
  nor counted, and one they may open is.

**Terminology.** The spec says "a person who holds a level on" a record, the phrase `CONTEXT.md` uses
under Visibility. "Member" in `CONTEXT.md` means an affiliation to an organization, so it is not used
for projects.

**ADR:** none — follows the portal's existing rule that a record is shown to the people who may open it

### D3. The rest of a record type's matches are on the search's own results page

**Ambiguity.** django-mvp lets a kind point "see all" at an address of its own. The prototype pointed
projects, datasets, people and organizations at their list pages with the query.

**Chosen.** No kind gives an address of its own, so "see all" opens the search results narrowed to
that record type, twenty to a page, as django-mvp does by default.

**Why.** After D2 the list page can show fewer records than the search found (it leaves out private
ones the person holds a level on), so a link to it would lose matches. Samples and measurements have
no list page, so the default keeps every record type the same.

**ADR:** none — local to this feature, the default django-mvp behaviour

### D4. The record types and their order

**Chosen.** Projects, datasets, samples, measurements, people, organizations, literature, the order of
the issue and of the prototype. Each is registered by FairDM, so a portal gets all seven with no
setting. A portal that wants fewer, or another order, uses django-mvp's `search.kinds` setting, which
already exists.

**ADR:** none — local to this feature, a list in one function

### D5. Registered sample and measurement types are found with no extra step

**Chosen.** The sample and measurement record types search the base models, so every registered
type is found as a sample or a measurement and links to its own page.

**Why.** G2: registering a model is enough to get a working portal surface. A domain type that the
search could not find until its developer registered something would break that.

**ADR:** none — local to this feature, follows from searching the base models

### D6. The visitor's landing page keeps its own header

**Chosen.** The landing page a signed-out visitor sees replaces the app header with one of its own,
on `main` (`fairdm/templates/fairdm/landing.html`, `app.header` block). It stays that way, so it
carries no search. Every other page does, the signed-in dashboard included.

**Why.** The landing page is its own design, and the prototype left it alone. Adding the search to
it is a change to that page, not part of finding a record.

**ADR:** none — local to this feature, the landing page is left as it is

### D7. No look of FairDM's own

**Chosen.** The results page, dialog, field and button are django-mvp's as they ship. The rule in
the prototype's stylesheet that placed the results page's icon is not carried: that fix is made in
django-mvp (https://github.com/django-mvp/django-mvp/issues/724).

**Why.** The maintainer, 2026-11-25: the search is built off what django-mvp provides and need not match the
prototype exactly.

**ADR:** none — local to this feature, nothing is added

### D8. Stories

One story. Everything a person does with the search (open it, type, narrow to one record type, page
through the rest) is one thing they set out to do, so these are scenarios under it. There is no
developer story: a portal's developer does nothing to get the search, and limiting or reordering
the record types is django-mvp's existing setting.

**ADR:** none — a statement of how the feature is cut, nothing downstream inherits it

### D9. A dataset is found by the text the dataset list matches, descriptions and keywords included

**Ambiguity.** FR-004 listed the dataset's matching fields as name, portal ID and external
identifier. The dataset list's search also matches descriptions and keywords. SC-004 says every
record the list search finds is also found by the site search.

**Chosen.** The dataset kind uses the dataset list's search as it is, so descriptions and keywords
match too. FR-004 is corrected to say so.

**Why.** A narrower rule would break SC-004 and let the header find fewer datasets than the list
does for the same text. Reading the filter itself means the two cannot drift (D1).

**ADR:** none — local to this feature, nothing downstream inherits it

### D10. A type's own search fields match in its own table only

**Ambiguity.** A registered sample or measurement type can add fields to its table's search through
`search_fields` (default `["name"]`). The site search matches samples and measurements by the base
fields only (name, local ID and portal ID), because it searches the base models (D5).

**Chosen.** The site search uses the base filter. A field a type adds matches in that type's own
table and not in the header. With the default registration the site search finds a superset of the
table's matches.

**Why.** Matching on a type's own fields would need one query per registered type. Parity for types
that add search fields is a change to the specification, so it is not made here.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11. Every record type's order ends with the primary key

**Chosen.** Each kind orders by its name or title and then by primary key.

**Why.** The results page pages twenty at a time. Two records with the same name in no fixed order
could appear on two pages or on none. django-mvp's own sort rule says the same.

**ADR:** none — local to this feature, nothing downstream inherits it

### D12. The result line names the record's parent, as the record's card does

**Chosen.** A dataset's result line names its project, a sample's names its dataset and its local
ID, and a measurement's names its sample. A parent is named only when the person may open it: a
person with a level on a dataset alone sees "Dataset" instead of the private project's name, and a
measurement hanging from a sample in a dataset the person may not open names no sample. Nothing
wider: no description and no contributor names.

**Why.** The record's own page withholds the same names, so the result must too. A sample's dataset
needs no check, because a sample follows its dataset's visibility.

**ADR:** none — local to this feature, nothing downstream inherits it

### D13. The three search components are copied into the header block, not set as a layout widget

**Chosen.** `base.html`'s `app.navbar.end` block gains the three components, as the prototype has
them. The `layout.navbar.end` setting is left alone.

**Why.** The look is ported from the prototype's block, and the header changes in
https://github.com/FAIR-DM/fairdm/issues/719 edit the same block. The setting route would put the
search in a second place the next feature has to find.

**ADR:** none — local to this feature, nothing downstream inherits it

### D14. A reference that is only a DOI prefix lists nothing

**Chosen.** When the catalogue's search reads a query as no words, because it is only `doi:` or a
DOI address prefix, the literature kind returns no references.

**Why.** The catalogue's filter returns the unfiltered set for an empty term, which would list every
reference for a query that names none.

**ADR:** none — local to this feature, nothing downstream inherits it

### D15. Registering the kinds twice leaves them as they are

**Chosen.** `register_kinds()` skips a kind whose name is already registered.

**Why.** `FairDMConfig.ready()` runs more than once in one process, and a test calls it again.
django-mvp refuses a second registration under the same name, so an unguarded call stops the app
from starting the second time.

**Revisit if.** django-mvp makes registering the same instance again harmless.

**ADR:** none — local to this feature, nothing downstream inherits it

### D16. The dataset kind's description does not begin with "Published"

**Chosen.** The dataset kind is described as "Collections of samples and measurements".

**Why.** The dialog draws every kind's description on every page, and a dataset card's test asserts
that the word "Published" appears nowhere on a page for an unpublished dataset.

**Revisit if.** The test is written to look inside the card rather than the whole page.

**ADR:** none — local to this feature, nothing downstream inherits it

### D17. Two older tests are narrowed to leave the header's search out

**Chosen.** The dataset listing's test that it offers one search control counts only the fields
outside the header's search dialog. The overview page's test that a record without an image has
nothing to open looks for dialogs other than the header's search dialog. Neither assertion is
weakened: the listing still has exactly one search field of its own, and a record with no image
still opens nothing.

**Why.** Every page with the portal's header now carries the search dialog (FR-002), so a count
over the whole page and a search for any dialog both meet it. The specifications those tests guard
are about the listing's own toolbar and the record's image.

**ADR:** none — local to this feature, nothing downstream inherits it

## Filtering a list by a related record

Rationale too long for the specification, and every ambiguity resolved while it was written.

### Clarifications

#### Session 2026-10-21

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in [decisions.md](decisions.md).

- Q: Which private records does a field offer? → A: It depends on what the field is for. A field
  that places a record inside another, such as the dataset a new sample goes into, offers the
  records the person may edit. A field that links to a record offers the records the person may
  view. A filter on a public list, such as the portal's project or dataset list, offers public
  records only. A developer can change any of these defaults.
- Q: Does a signed-in researcher see their own private records in a public list's filter? → A: No.
  A public list shows public records to everyone, so its filter offers public records to everyone,
  signed in or not. Someone who is not signed in gets public records from every field, and nothing
  from a field that offers only records the person may edit.
- Q: What about a list of one person's records, such as the projects on their profile? → A: That
  person sees their private records and their public ones, and everyone else sees the public ones
  only. A filter on such a list offers the same: the person's private records when they are the
  one viewing, and public records to anyone else.

### D2. A public list's filter offers public records to everyone

The maintainer's ruling: a public list, such as the portal's project or dataset list, shows public
records to everyone, so its filters offer public records to everyone, signed in or not. A signed-in
researcher gets no private records there, because the list would never show them. A list of one
person's records, such as the projects on their profile, is different: that person sees their
private records as well as the public ones, and everyone else sees the public ones only. Its filter
follows the list. The current django-autocomplete-light views return nothing to anyone not signed
in, which cannot stand for filters visitors use.

**ADR:** docs/adr/0038-each-autocomplete-scope-is-its-own-view.md

### D7. Vocabulary concepts keep working through a stopgap

Concepts are out of scope because django-controlled-vocabularies will provide a dedicated field.
Removing django-autocomplete-light now would break the keyword filters and the contribution roles
field in the meantime. They move to django-mvp-forms' tom-select widget that needs no view, which
lets the library go in this feature and costs one swap when the concept field lands.

**ADR:** docs/adr/0037-autocomplete-fields-are-built-on-django-tomselect.md

### D19. A filter hands its field the filter set's request

**Decision**: `RecordMultipleFilter.field` sets `given_request` on the field it builds, from the
filter set's own request. The field reads its person from the form's request, then
`given_request`, then the current request.

**Why**: a django-filter form has no `request`, so a filter set built with `request=` in a script, a
test or a view that skips the middleware would otherwise offer and accept nothing.

**Revisit if**: the filter set's form carries the request, as FairDM's own record forms do.

**ADR:** none — an implementation detail of the filters

### D20. The API swaps a record filter for a plain one

**Decision**: `DatasetFilterSet.match_relations_on_uuid` replaces a `RecordMultipleFilter` with the
plain `ModelMultipleChoiceFilter` that `RecordMultipleFilter.for_api()` returns, over the records
the filter offers at its scope, and then matches on `uuid` as it does for any relation filter.

**Why**: the field behind a record filter keys its choices on the database number and has no control
to draw in the API. The API matches records by short identifier. The mixins' own dataset and sample
filters never reach the API, because the API's filter sets come first in the bases and declare their
own.

**Revisit if**: the API takes the record field's choices directly.

**ADR:** none — local to the API's filter sets

### D21. The no-vocabulary keyword list is left as it is

**Decision**: the generic `keywords` filter used when no vocabulary is configured keeps its checkbox
list. The per-vocabulary keyword filters are `TomSelectMultiple(counted=True)`, and the project
list's owner and contributor filters are record filters over the organization and person fields.

**Why**: the generic list never used django-autocomplete-light.

**Revisit if**: a portal with no vocabulary configured has enough keywords to need the counted control.

**ADR:** none — left as it was

### D22. Tests that offered private records through a list filter changed with the scope

**Decision**: in `test_sample/test_filters.py`, `test_dataset/test_filters.py`, `test_dataset/test_views.py`,
`test_measurement/test_filters.py`, `test_collections/test_views.py` and `test_registry/test_factories.py`,
the tests that pinned a filter's `queryset`, passed a single value for a filter that is now multiple,
or expected a private record to be offered to someone who may view it, now read the field's offered
records, pass a list, and expect public records only.

**Why**: each pinned the type or the visibility of a filter this story moves to public scope.

**Revisit if**: a list filter is to offer a person's private records.

**ADR:** none — test housekeeping

### D32. `owner` selects the profile address, `type` is a model, the multiple field defaults to view

**Decision**: a record field given `owner` (a person or a key) is served by one extra address per
kind, `autocomplete:<kind>-profile`, which reads `owner` from the request. The profile scope offers the
records the owner holds at least view on, private ones only when the person searching is the owner.
`owner` cannot be given with `scope`, and people and organizations take neither. `type` is the model
of a registered sample or measurement type; it is sent as a constant `polymorphic_ctype` filter, which
the views already allow, and validated through `offered(type=)`. Both single and multiple fields now
default to `view`, as decision D4 of the implementation plan (https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/plan.md) says; the list filters still pass `public`.

**Why**: the owner is a request-time fact the page cannot be trusted to name, so it lives on one
address and is checked again by `offered()` when the form validates. The multiple field defaulting to
`public` contradicted D4 and the planned test scenario of a multiple field offering a private record the
person may view.

**Revisit if**: a filter declared on a class needs the owner of the page it is drawn on. The field
takes `owner` at construction, so such a filter builds its field per request.

**ADR:** none — recorded in the reference page

## Where the code differs

- **The header's search is placed by the layout setting, not written into the base template**
  (finding a record, D13; its planning note "The look this feature ports"; research "Planning
  notes answered"). Since #825 ("Update django-mvp to 0.45.2 and use its default layout"),
  `fairdm/conf/settings/addons.py` names `mvp.actions.search` in
  `MVP_CONFIG["layout"]["navbar"]["end"]`, which draws the field, the button and the dialog, and
  `fairdm/templates/base.html` holds no search markup and no "Create new" button. The search
  sits before the theme and language buttons, which `navbar.actions` lists after it, rather than
  at the right-hand end of the header as the 042 specification's FR-002 put it.
  https://github.com/FAIR-DM/fairdm/issues/719, which the planning note expected to remove
  "Create new" after this feature, is closed.
- **django-mvp is at 0.52, not 0.37** (finding a record, research "Assumptions checked" and
  "Planning notes answered"). `pyproject.toml` requires `django-mvp (>=0.52.0,<0.53.0)`. The parts
  of `mvp.search` the research read are unchanged in what they do: the results page at `search/`
  and the dialog's results at `search/panel/`, twenty results a page, the query stripped and cut
  at 100 characters (`QUERY_MAX`), the record types limited or reordered by
  `MVP_CONFIG["search"]["kinds"]`, and the field's Ctrl+K (⌘K) shortcut.
- **A filter on a list of one person's records is now wired** (filtering by a related record,
  research "What the sketch needs and what it faked": "No profile page has a filter today, so none
  is wired"; D32). On a person's or an organisation's page, the Samples and Measurements tabs give
  each record filter `owner` when the page is the viewer's own and `public` otherwise; on a
  project's or a dataset's page they give it `view`, and a dataset's own tab has no dataset filter
  (`RecordsTab.scope_filters` in `fairdm/contrib/collections/plugins.py`). Added in #412 ("Record
  list tabs are shared across the pages that need them"). The Projects and Datasets tabs of a
  person's or an organisation's page (`ContributorProjects` and `ContributorDatasets` in
  `fairdm/contrib/contributors/plugins/person.py`) list public records only, to every viewer,
  the person included, and their filters stay at `public`; the clarification on a list of one
  person's records gives "the projects on their profile" as its example. **Ruled by the maintainer on
  2026-12-16: a person's Projects and Datasets tabs list public records only, to every viewer, the
  person included**, as the code, the contributor pages' decision "Private projects and datasets
  are left out for every viewer" (now in FS-005's decisions) and FS-004 have it. The clarification's
  rule stands for the Samples and Measurements tabs, where `owner` already applies it.
- **The keyword filters are still on the stopgap** (filtering by a related record, D7 and D21;
  research "Vocabulary concepts wait for their own field"). The concept fields on record forms are
  django-controlled-vocabularies' own since #609 ("Store controlled terms as vocabulary addresses
  and remove django-research-vocabs"), but the project list's keyword filters were not swapped:
  each vocabulary named in `FAIRDM_PROJECT["keywords"]` gets a `ModelMultipleChoiceFilter` drawn
  with `mvp_forms.widgets.TomSelectMultiple(counted=True)`, and with none named a single
  `keywords` filter is drawn as a checkbox list (`ProjectFilter` in
  `fairdm/core/project/filters.py`). Both keep a project only when it carries every keyword
  chosen.
