# FS-010: Finding records

**Serves**: G9 (Records in the core model can be searched, sorted and filtered from the portal), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G12 (Private and public data sit side by side, controlled per object), G2 (Registering a model is enough to get a working portal surface, with configuration needed only where a default is wrong)

A portal holds more records than anyone can scroll through, so every list of them can be searched, sorted and filtered, and any record can be found from the header of any page. A developer gets this from FairDM's list views and one filter set per list: a search, a sort and filters drawn in the list's toolbar and filter panel, with a filter that narrows a list by a related record (a dataset, a project, a person) through the same searchable control the portal's forms use. FairDM's own lists and the tables of every registered sample and measurement type are built this way, and the header search finds projects, datasets, samples, measurements, people, organisations and literature with nothing to configure. On a portal a visitor types into a list's search box, sorts it, ticks filters and narrows it by a related record, and from any page searches the whole portal and lands on the record they wanted. Everything they are shown, offered or counted is something they may open. Search that tolerates partial and mistyped words and returns the closest matches first, sorting on every list, and indexes that keep all of it fast as a portal grows are declared here and not built yet.

## User stories

### US-1 — A developer gives a list page its search, sort and filters — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer subclasses `FairDMListView` for a list of cards or `FairDMTableView` for a table, and gives it one filter set holding the search, the sort and the filters. They write no template, script or address for any of them.

**Acceptance scenarios**

1. **Given** a `FairDMListView` whose `filterset_class` declares `q = SearchFilter(fields=[...])`, `o = SortFilter(options=[...])` and further filters, **When** the page is drawn, **Then** the search and the sort are in the toolbar, the filters that `filter_layout` names in a `ToolbarDropdown` or `ToolbarInline` are in the toolbar too, and every other filter is in the filter panel.
2. **Given** a `FairDMTableView` and a filter set naming `toolbar_filters`, **When** the table is drawn, **Then** those filters are in the toolbar and the rest in the filter panel, and the table sorts by its column headers in the order its table class's `order_by` gives. **Given** a table view that declares `order_by` itself, **Then** it is refused when the class is defined.
3. **Given** a `SearchFilter` naming some fields, **When** a term is searched, **Then** a record is kept, once, when any of the term's first ten words appears in any of those fields, ignoring case.
4. **Given** a `SortFilter`'s options, each a key, a label and the columns it orders by, **When** a reader chooses one, **Then** the list is ordered by those columns. **Given** a key that is not among the options, **Then** the list keeps its default order.
5. **Given** a list that sets no page size, **When** it holds more records than one page, **Then** a card list shows 25 a page and a table 100, with a pager.
6. **Given** a filter set built on `BaseListFilter`, **When** the list is drawn, **Then** it offers a "Has image" filter.

### US-2 — A developer narrows a list by a related record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer declares `RecordMultipleFilter` with the multiple picker for one kind of record (FS-002) and the relation it filters, and the list gains a searchable filter that offers only records the person may be shown.

**Acceptance scenarios**

1. **Given** `RecordMultipleFilter(DatasetMultipleChoiceField, field_name="dataset")` on a list's filter set, **When** the list is drawn, **Then** the filter is the dataset picker at `public` scope, offering every visitor, signed in or not, the same public datasets, with no view, address or script written for it.
2. **Given** the filter declared with `scope="view"`, **When** a signed-in person searches it, **Then** it offers the records they may view, private ones included.
3. **Given** a filter set built in code with `request=`, **When** its record filter is drawn or validated, **Then** it offers and accepts what that request's person may be offered. **Given** one built with no request, **Then** it offers and accepts nothing.
4. **Given** `TagFilter(field_name="tags__name")`, **When** the list is drawn, **Then** the filter offers the tags in use on records the list's scope would offer, and never adds one.
5. **Given** a filter set that the REST API also uses, **When** the API builds it, **Then** each record filter is replaced by a plain filter over the records it offers at its scope, so the API matches them by their portal ID (FS-020).

### US-3 — A user searches a list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor, signed in or not, types into the search box at the top of a list and the list narrows to the records that match.

**Acceptance scenarios**

1. **Given** a list, **When** a person types a word held in a record's name, **Then** the record is listed and records that hold the word in no searched field are not.
2. **Given** a record's portal ID, **When** it is typed into its list's search, **Then** the record is found. **Given** a project or dataset with an external identifier, or a sample with a local ID, **When** that is typed, **Then** the record is found.
3. **Given** a term of several words, **When** it is searched, **Then** a record holding any one of them is listed.
4. **Given** a search that matches nothing, **When** the list is drawn, **Then** it says that nothing matches rather than drawing an empty page.
5. **Given** a search, **When** the list is drawn, **Then** it says how many records match across every page, and pages through them.
6. **Given** a searched list, **When** its address is opened again or by someone else, **Then** the same search is applied and shown in the box.
7. **Given** a record of any kind, **When** a text is typed into its list's search, into the picker that chooses a record of that kind, or into the header's search, **Then** the record is found by the same fields on each. A sample or measurement type's own search fields are added to those of its kind in its own list and in a picker narrowed to the type.

### US-4 — A user sorts a list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor, signed in or not, orders a list from its sort, or a table by its column headings, and the order holds across every page.

**Acceptance scenarios**

1. **Given** the projects list, **When** a person opens the sort, **Then** it offers name and date created, each in both directions, and choosing one orders the whole list, every page of it.
2. **Given** the datasets list, **When** a person opens the sort, **Then** it offers date created and name, each in both directions, and most recently updated.
3. **Given** a table of samples or measurements, **When** a person chooses a column heading that sorts, **Then** the rows are ordered by that column, and choosing it again reverses the order.
4. **Given** a list opened with no sort chosen, **When** it is drawn, **Then** its records are in the list's default order, the same on every visit.

### US-5 — A user narrows a list with filters — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor opens a list's filters, from the toolbar or the filter panel, and narrows the list to the records they want.

**Acceptance scenarios**

1. **Given** a list with filters, **When** a person applies one, **Then** only the records that satisfy it remain. **Given** two filters applied, **Then** a record must satisfy both.
2. **Given** filters applied, **When** the list is drawn, **Then** each applied filter and the search are shown, each can be removed on its own, and all of them can be cleared at once.
3. **Given** a filter no record satisfies, **When** it is applied, **Then** the list says that nothing matches rather than drawing an empty page.
4. **Given** a filtered list, **When** its address is opened again, **Then** the same filters are chosen and the same records listed.
5. **Given** a filter whose choices come from related records, **When** it is opened, **Then** it offers no record the viewer may not see, and no choice reveals that one exists.
6. **Given** a type's table, **When** a person filters it by a partial date, **Then** a date that is not a date is refused in the field, and the list is not broken by it.

### US-6 — A user filters a list by a related record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor filters a table of samples by dataset: they search for datasets by name, tick several, and the table narrows to the samples in any of them. The project, dataset and measurement lists filter by their related records the same way.

**Acceptance scenarios**

1. **Given** a visitor who is not signed in, **When** they search the dataset filter of a sample type's table, **Then** public datasets are offered and private ones are not.
2. **Given** a signed-in researcher with a private dataset, **When** they search the same filter, **Then** their private dataset is not offered, because the table never shows it.
3. **Given** two datasets ticked in the filter, **When** it is applied, **Then** the table holds the samples of either dataset and no others.
4. **Given** a filtered table, **When** its address is opened again, **Then** the filter shows the same datasets chosen.
5. **Given** a sample or measurement type a portal registered, **When** its table's dataset filter, or a measurement table's sample filter, is searched, **Then** it behaves as the dataset filter above.
6. **Given** the projects list, **When** a visitor searches its owner and contributor filters, **Then** organisations and people are offered, and the list narrows to the projects of the ones ticked. **Given** the datasets list's project filter, **Then** only public projects are offered.
7. **Given** a person's own page, **When** they search a record filter on one of its tables of samples or measurements, **Then** their own private records and the public ones are offered.
8. **Given** that page opened by anyone else, **When** they search the same filter, **Then** only public records are offered, including to someone who may view that person's private records elsewhere.
9. **Given** a project's or a dataset's page, **When** a person searches a record filter on its tables, **Then** it offers the records they may view. **Given** a dataset's own tables, **Then** they have no dataset filter.
10. **Given** a caller over a filter's request limit (FS-002), **When** they search it again, **Then** the request is refused without searching and the answer says when to try again. **Given** another visitor searching the same filter at that moment, **Then** their search is answered as normal.

### US-7 — A user finds a record from any page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

Anyone, signed in or not, types part of a record's name or one of its identifiers into the header's search, and sees the matching projects, datasets, samples, measurements, people, organisations and literature, grouped by record type, each one a link to the record's page.

**Acceptance scenarios**

1. **Given** any page that shows the portal's header, **When** a person opens the search from the header, **Then** the search dialog opens with its field ready for typing, on a wide screen from the field and on a phone or tablet from the button.
2. **Given** any page that shows the portal's header, **When** a person presses the search's keyboard shortcut, **Then** the same dialog opens.
3. **Given** a public project, dataset, sample, measurement, person, organisation and literature reference whose names share a word, **When** a person types that word, **Then** each record is listed under its own record type, in that order of types, and links to the record's page.
4. **Given** a sample with a local ID, **When** a person searches for that local ID, **Then** the sample is found. **And** a project, dataset, sample or measurement is found by its portal ID. **And** each record type finds a record by the same text its own list's search finds it by.
5. **Given** a record the person may not open (a private project, a private dataset, a sample of a private dataset), **When** they search for its name, **Then** it is neither listed nor counted.
6. **Given** a person who holds a level on a private project, **When** they search for its name, **Then** the project is found, and so are its datasets, samples and measurements that they may open.
7. **Given** a signed-out visitor, **When** they search, **Then** the search works and finds only the records a visitor may open.
8. **Given** a query that matches more records of a type than the dialog or results page shows, **When** the person follows that type's link to the rest, **Then** they see every match of that type that they may open, twenty a page.
9. **Given** a query that matches nothing, **When** the person searches, **Then** they are told nothing was found, and no record type is shown with results. **Given** an empty query, **Then** the dialog lists the record types it searches, each with a line about what it holds.
10. **Given** a person on the search results page, **When** they choose one record type, **Then** only that type's matches are shown.
11. **Given** a sample or measurement of a type a domain package registered, **When** a person searches for its name, **Then** it is found among the samples or measurements and links to its own page.
12. **Given** people who are superusers, **When** anyone searches for their names, **Then** they are not found among the people, as they are not listed on the people list. **Given** a person with no account, **Then** they are found.
13. **Given** a dataset whose project the person may not open, or a measurement whose sample they may not open, **When** it is found, **Then** its result line does not name that project or sample.
14. **Given** a visitor who is not signed in and has searched more often than the portal allows in a minute or a day, **When** they search again from the results page or the dialog, **Then** the request is refused without searching and the answer says when to try again. **Given** another visitor searching at that moment, or a signed-in person, **Then** their search is answered as normal.

### US-8 — A user finds the closest matches first, even with a word mistyped or cut short — **delivered, except scenario 3**

Scenarios 1 and 2 delivered in https://github.com/FAIR-DM/fairdm/pull/1014; scenario 3 is tracked in https://github.com/FAIR-DM/fairdm/issues/1021

Issue: https://github.com/FAIR-DM/fairdm/issues/881

A person searching a list, or the whole portal from the header, finds what they meant when they type part of a word or misspell it, and the records that match best come first.

**Acceptance scenarios**

1. **Given** a record whose name holds a word, **When** a person types the start of that word, or the word with a letter wrong, **Then** the record is found, on its list and from the header.
2. **Given** several records that match a search, **When** they are listed, **Then** the closest matches come first.
3. **Given** a portal holding many records, **When** a person searches or filters any list, **Then** the first page answers within the time the portal states as usable, because the fields that are searched and filtered are indexed.
4. **Given** the header search and a list's search for the same text, **When** both are run, **Then** they find the same records of that type in the same order.

### US-9 — A user sorts any list by the columns they expect — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1017 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/882

A person sorts any list, the people and organisations lists included, by the columns a reader would expect, and two lists of the same kind of record sort the same way.

**Acceptance scenarios**

1. **Given** any list of records, people or organisations included, **When** a person opens it, **Then** they can sort it by the columns a reader would expect to sort it by, in both directions.
2. **Given** two lists of the same kind of record, **When** a person sorts each, **Then** both offer the same sorts and order the same way.

## Behaviour

### List pages

- A list of records is a `FairDMListView` (cards, `paginate_by = 25`) or a `FairDMTableView` (a table, `paginate_by = 100`), both from `fairdm.views`. Each takes its search, its sort and its filters from one `filterset_class`.
- The search is `mvp.filters.SearchFilter` under the name `q`: each of the term's first ten words is matched, ignoring case, as a substring of each named field, and a record matching any word in any field is kept once. The sort is `mvp.filters.SortFilter` under `o`: a fixed set of `(key, label, columns)` options read from the address, an unknown key leaving the default order. A table sorts by its column headers instead, and its default order is its table class's `order_by`.
- A card list draws the search and the sort in its toolbar, the filters `filter_layout` names in `ToolbarDropdown` or `ToolbarInline` beside them, and the rest in its filter panel. A table draws the filters its filter set names in `toolbar_filters` in the toolbar (`("q", "status", "dataset")` for samples, `("q", "dataset", "sample")` for measurements) and the rest in the panel.
- A list says how many records match across every page, shows each applied search and filter so it can be removed alone, offers to clear them all, and says when nothing matches. It updates in place, and the search, the sort, the filters and the page are read from its address, so opening the address again gives the same list.
- Filters on one list combine: a record must satisfy every filter applied. Within a record filter or a tag filter, ticking several keeps records that point at any of them. A keyword filter keeps a project only when it carries every keyword chosen.
- `BaseListFilter` (`fairdm.core.filters`) adds "Has image" to the project and dataset lists. `RecordTypeFilter` chooses a polymorphic record's type by its verbose name, and `PartialDateFilter` refuses a date it cannot read in the field.
- What each list's search matches. The fields of each kind are defined once, in `SearchFields` (`fairdm/core/searching.py`); the lists, the pickers and the header search read them from there, and a sample's identifier values are searched by its picker as well:

| List | Filter set | The search matches |
|---|---|---|
| Projects | `ProjectFilter` | `name`, `uuid`, `identifiers__value` |
| Datasets | `DatasetFilter` | `name`, `uuid`, `identifiers__value`, `descriptions__value`, `keywords__search_text` |
| Samples, every type | `SampleFilterMixin` | `name`, `local_id`, `uuid`, and a registered type's own search fields (FS-015) |
| Measurements, every type | `MeasurementFilterMixin` | `name`, `local_id`, `uuid`, and a registered type's own search fields (FS-015) |
| People | `PersonFilter` | `name`, `alternative_names` |
| Organisations | `OrganizationFilter` | `name`, `alternative_names` |
| Literature | django-literature's `ItemFilterSet` | its own search fields, with a DOI prefix removed |

- Every card list draws one sort control, built once by `record_sort` (`fairdm/core/sorting.py`), in the toolbar's controls at the end of the row. Lists of the same kind of record offer the same sorts in the same order, and every sort ends with the primary key, so records that tie keep one order and a page never repeats or skips one.

| List | Sorts offered, in order |
|---|---|
| Projects, datasets | Name (A-Z), Name (Z-A), Date added (newest first), Date added (oldest first), Recently updated |
| People | Name (A-Z), Name (Z-A), Date added (newest first), Date added (oldest first) |
| Organisations | the people's, then Country (A-Z), Country (Z-A) |

- An organisation's country sorts by its name in the reader's language, not by its code, and an organisation with no country comes last either way. Opened with no sort chosen, projects and datasets are most recently updated first, the people list is in its own default order, and a table follows its table class's `order_by` and sorts by its column headers.

### Filtering by a related record

- `RecordMultipleFilter(field_class, *, scope="public", **kwargs)` in `fairdm.contrib.autocomplete.filters` draws the multiple picker of one kind (FS-002) and narrows the list to records pointing at any chosen one. The picker's view decides what is offered and validates what is sent, never the page's own queryset. It hands its field the filter set's request (`given_request`), so a filter set built with `request=` works outside a view, and one built with none offers and accepts nothing.
- Scope follows the list: `public` (the default) on a public list, so everyone, signed in or not, is offered the same public records; `view` on a project's or a dataset's page, where the list shows what the viewer may see; and on the samples and measurements tables of a person's or an organisation's page, `owner` when it is the viewer's own page and `public` otherwise (`RecordsTab.scope_filters`, `fairdm/contrib/collections/plugins.py`). A dataset's own tables drop their dataset filter. What counts as public, and who may view, are FS-008's.
- `TagFilter` draws the tags picker without adding (FS-002), at `public` scope unless told otherwise.
- FairDM's lists use them: the projects list's owner (organisations) and contributor (people) filters and its tag filter, the datasets list's project filter, and every sample and measurement type's dataset filter, with the measurement types' sample filter. The project list's keyword filters are a `ModelMultipleChoiceFilter` per vocabulary named in `FAIRDM_PROJECT["keywords"]`, drawn with `TomSelectMultiple(counted=True)`, or one checkbox list of every keyword when none is named.
- A type's table applies `PublishedChoicesMixin` to its filter set, so a related-record filter that lists its own choices offers only published records. A record filter's choices come from its picker instead.
- The picker's addresses are public and limited per caller (FS-002): over a limit the answer is 429 with `Retry-After`, before any search, and other callers are unaffected.
- The REST API swaps each record filter for the plain filter `RecordMultipleFilter.for_api()` returns, over the records it offers at its scope, and matches it on `uuid` (`DatasetFilterSet.match_relations_on_uuid`, `fairdm/api/filters.py`).

### The header search

- django-mvp's site search (`mvp.search`) is mounted at `search/` (the results page, `mvp-search`, and the dialog's results, `mvp-search-panel`), open to everyone, through FairDM's own views (`fairdm/views/search.py`), which refuse a visitor who is not signed in once they pass 30 searches a minute or 1000 a day (`search_anon_burst`, `search_anon_day`, in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`) with 429 and `Retry-After`, before any search. A signed-in person is not limited. `mvp.actions.search`, named in `MVP_CONFIG["layout"]["navbar"]["end"]`, draws the header's field on a wide screen, its button on a phone or tablet, and the dialog, before the theme and language buttons. The field's shortcut is Ctrl+K (⌘K). The visitor's landing page replaces the app header with its own and carries no search; every other page, the signed-in dashboard included, does.
- `fairdm/search.py` registers seven kinds from `FairDMConfig.ready()` through `register_kinds()`, which skips a kind already registered: projects, datasets, samples, measurements, people, organisations, literature, in that order. A portal limits or reorders them with `MVP_CONFIG["search"]["kinds"]`.
- Each kind is a `RecordKind`: it runs the `q` filter of its list's filter set over the records the person may open, without building the filter set, ordered by name (literature by title) and then primary key. The records: projects `get_visible()` together with `accessible_to(user, VIEW)`; datasets `Dataset.all_objects.visible_to(user)`; samples and measurements `visible_to(user)`, of every registered type through their base models; people `Person.objects.real()`, which leaves out superusers; every organisation and every literature reference. A query that is only a DOI prefix finds no literature. Nothing is cached: each search reads visibility as it is then.
- The query is stripped and cut to 100 characters before any kind sees it. The dialog shows each type with results and leaves out the rest; the results page lists every type with its count, and narrowing to one (`?kind=`) pages its matches twenty at a time. Each result links to the record's page. Its line names a dataset's project, a sample's type, local ID and dataset, and a measurement's type and sample, a project or sample only when the person may open it.
- A type's own search fields match on its own table and not in the header search, which reads the base sample and measurement filters.
- A person whose name is withheld (FS-006) is listed and found under the placeholder, as everywhere else.

### Not built yet (R17)

- Search on the lists and from the header finds a word typed in part or with a letter wrong, and puts the closest matches first (US-8). Fields of the record's own table are matched with trigram operators and carry trigram indexes (`docs/adr/0016-the-framework-indexes-the-fields-it-searches-by-default.md`); an identifier (local ID, UUID) matches only as a substring, as a letter wrong in one names another record. Fields on another table, such as identifier values and a dataset's descriptions, match as substrings, rank below a close match in the record's own fields, and read the rows. The first page of a search comes back within 2 seconds on a portal of 25,000 samples, stated in the user guide and held by a test that fails when a search is slower.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The header search matches each record type with its own list's search, not an index** (`docs/adr/0048-the-site-search-matches-with-each-lists-own-search.md`). The header and the list never disagree on what matches, and improving one improves the other.
- **The header search shows what the person may open**, private records they hold a level on included, while a public list shows public records only. "See all" therefore opens the search's own results for one type, not the list page.
- **Seven record types in a fixed order, registered by FairDM**; a portal reorders or limits them with django-mvp's setting. A registered sample or measurement type is found with no step of its own; a type's own search fields match on its own table only.
- **A result names a record's parent only when the person may open it**, as the record's own page does.
- **The search, the dialog and the header field are django-mvp's as they ship.** FairDM adds no look of its own.
- **What a list's filter offers follows the list** (`docs/adr/0038-each-autocomplete-scope-is-its-own-view.md`): a public list's filter offers public records to everyone; the samples and measurements tables on a person's page offer that person their private ones and everyone else public ones.
- **A person's Projects and Datasets tabs list public records only, to every viewer, the person included** (ruled 2026-12-16), so their filters offer public records to everyone. This follows FS-004.
- **Keyword filters stay on a counted multiple select** until a concept filter exists.
- **The API swaps a record filter for a plain one**, as it matches records by portal ID and draws no control.

## Out of scope

- Which lists each record appears on, what their cards and columns show, and the tabs that list samples and measurements on a record's page: FS-011 to FS-014. The people and organisations lists: FS-004 and FS-005.
- A registered type's generated filter set, its table and its own search fields: FS-015.
- The pickers themselves, their scopes, results and request limits: FS-002. The ROR lookup: FS-005. The header around the search: FS-002.
- What is public, who may view a record, and the release rule: FS-008.
- Finding records by area, and the sample map: FS-017. Exporting a list's records: FS-018.
- Searching, sorting and filtering through the REST API: FS-020.
- The visitor's home page: FS-021.
- Searching other portals (R29).

## Code

- `fairdm/views/base.py` (`FairDMListView`, `FairDMTableView`); `fairdm/core/filters.py` (`BaseListFilter`, `RecordTypeFilter`)
- The list filter sets: `fairdm/core/project/filters.py` (`ProjectFilter`), `fairdm/core/dataset/filters.py` (`DatasetFilter`), `fairdm/core/sample/filters.py` (`SampleFilterMixin`, `SampleFilter`), `fairdm/core/measurement/filters.py` (`MeasurementFilterMixin`, `MeasurementFilter`), `fairdm/core/filters.py` (`DatasetRecordFilterSet`, the filters a sample and a measurement share, and `PartialDateFilter`), `fairdm/contrib/contributors/filters.py` (`PersonFilter`, `OrganizationFilter`)
- `fairdm/contrib/autocomplete/filters.py` (`RecordMultipleFilter`, `TagFilter`); `fairdm/contrib/collections/views.py` (`DataTableView`), `plugins.py` (`RecordsTab.scope_filters`); `fairdm/registry/factories.py` (`PublishedChoicesMixin`); `fairdm/api/filters.py` (`DatasetFilterSet.match_relations_on_uuid`)
- `fairdm/search.py` (`RecordKind`, the seven kinds, `register_kinds`); `fairdm/apps.py`; `fairdm/conf/urls.py` (`search/`); `fairdm/conf/settings/addons.py` (`MVP_CONFIG["layout"]`)
- From django-mvp: `mvp.filters.SearchFilter` and `SortFilter`, `mvp.views.MVPListView`, `mvp.search`; from django-mvp-tables: `mvp_tables.views.MVPTableView`
- Tests: `tests/test_search.py`, `tests/test_contrib/test_autocomplete/test_filters.py`, `tests/test_contrib/test_collections/`, `tests/test_core/test_*/test_filters.py`
- Docs: `docs/framework/reference/site-search.md`, `docs/framework/guides/views.md`, `filter-a-list-by-a-record.md`, `filter-projects-by-vocabulary-keywords.md`, `docs/portal-developers/reference/form-and-filter-mixins.md`, `docs/users/collections.md`; ADRs 0038, 0039 and 0048 in `docs/adr/`
