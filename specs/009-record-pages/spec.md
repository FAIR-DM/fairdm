# FS-009: A record's pages

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G3 (Addons and community-specific views attach to the core models without changes to the framework), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G12 (Private and public data sit side by side, controlled per object)

Projects, datasets, samples and measurements each have an overview page, and the four read as a set: a reader moving from a project to one of its measurements finds the same facts in the same places, and a portal developer changes any of the four the same way. Every overview page has the same anatomy: notices, a header band in the record's colour with the headline figures along its foot, then a wide content column beside a side column that holds a fact sheet, the people credited and what is particular to the record. Every panel a page has is shown, saying what is missing when it is empty, and anything FairDM cannot do yet is shown as not available rather than looking as if it works. A record's team edits it through six pages every record type shares (details, descriptions, keywords, key dates, identifiers, and delete), each reached from an Edit control on the panel that shows what it changes, never from a tab or a central menu. A project's and a dataset's pages also show what has happened to them lately, newest first and grouped by day, and only ever about records the reader may open.

## User stories

### US-1 — A user finds the same facts in the same places on every record's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a project, a dataset, a sample or a measurement, **When** its page opens, **Then** the overview is the first tab of its tabbed view, and the page reads in this order: notices, the header, then a wide content column beside a narrow side column.
2. **Given** a screen narrower than the `lg` breakpoint, **When** a record's page opens, **Then** the two columns stack with the content first.
3. **Given** any record's page, **When** its header is read, **Then** it is a band in the record's colour carrying its badges, its name, the people behind it by name where the record names any, a line of key facts where it has any, its keywords and its actions, in the same arrangement on every page, with the headline figures along its foot. Each person named links to their page.
4. **Given** any record's page, **When** its actions are read, **Then** they include Metadata, which opens the viewer of the record's metadata formats and its citation, and Share; there is no Cite button and no citation panel.
5. **Given** a record with an image, **When** its page opens, **Then** the image fills the header's trailing side, sits as a 16:9 banner above the header on a phone, and opens at full size when selected. **Given** a record without one, **Then** its icon shows, with the sign-in pages' ruled grid on the header's trailing side only.
6. **Given** a notice about the record, such as that it is private, **When** the page opens, **Then** the notice sits above the header, so it is read first.
7. **Given** any record's page, **When** its side column is read, **Then** its panels come in this order: the readiness checklist where the record has one, the fact sheet, the record's key dates where they sit in the side column, People, then panels particular to the record.
8. **Given** a page in a language the portal translates, **When** it opens, **Then** every label, notice, status description and placeholder is in that language, and dates and numbers follow the active locale. A date recorded only to the month or the year is written as a month or a year.
9. **Given** a chart, map, dialog, tab set, avatar grid or timeline on a record's page, **When** it is used by keyboard or assistive technology, **Then** it is reachable, named, and does not rely on colour alone, and each chart and map has a text alternative.
10. **Given** the chart or map library fails to load in the browser, **When** the page is read, **Then** it still reads, each chart's text alternative still says what the chart shows, and coordinates are still listed with the map.
11. **Given** any record's page, **When** it is rendered, **Then** the schema.org description in its head carries nothing the viewer could not read on the page itself.

### US-2 — A user reads a record's fact sheet, descriptions and people — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** any record, **When** its fact sheet is read, **Then** its details section holds, as rows of one layout, the records it belongs to (linked, and left out when the viewer may not see them), its licence (linked to the licence's text, or saying none is chosen), its status where it has one, and its dates. A row with no value shows a dash.
2. **Given** a record with identifiers, **When** its fact sheet is read, **Then** it lists every identifier the record carries, the team's own ID where there is one, the record's portal ID and its permalink, each with a way to copy it, and DOIs and IGSNs link to their resolver.
3. **Given** a record that carries funding, **When** its fact sheet is read, **Then** each award shows its funder, title and number, linked where the award records a link. **Given** none recorded, **Then** the funding section says so.
4. **Given** a record with more than one description, **When** its page opens, **Then** each description is reachable from a tab in the descriptions panel's heading, the abstract first, and each tab's name is its heading. **Given** one, **Then** its name is the panel's title. **Given** long text, **Then** it folds after a few lines with a way to read the rest.
5. **Given** a record with people credited, **When** its page opens, **Then** People shows everyone credited, including anyone named in the header: the first six by name with their roles, then up to ten more as faces, then a count of the rest that links to the full list of contributors. Each links to the contributor's page, and a face's name is available on hover and to assistive technology.
6. **Given** a contributor credited on a record who is a person or an organisation, **When** the header, People or the citation names them, **Then** either kind is handled.
7. **Given** a very long record title or creator name, **When** the page opens at any breakpoint, **Then** neither the header nor the side column breaks.

### US-3 — A user sees every panel a page has, and what is not available yet — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a record with none of its optional metadata filled in, **When** anyone opens its page, **Then** every panel its kind of page has is shown and says what is missing, and none is left blank or left out.
2. **Given** a record nobody is credited on, **When** its page opens, **Then** People is shown and says so.
3. **Given** a viewer who is not on the record's team, **When** the page opens, **Then** the readiness checklist is the one panel not shown to them.
4. **Given** a capability FairDM does not have yet, such as publishing a dataset, **When** a record's page stands in for it, **Then** it is treated the same way on every page: it says it is not available yet and does not look or behave as if it works. A button standing in for a missing action is disabled and says why.

### US-4 — A developer changes one part of a record's page through its named blocks — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a portal template that extends a record's page, **When** it overrides one of its `overview.` blocks, **Then** that part changes and the rest renders as shipped.
2. **Given** a block that means the same thing on two record pages, such as `overview.details` or `overview.people`, **When** a developer has extended one page, **Then** the same name does the same on the other three.
3. **Given** a block that wraps others, **When** a template fills it using `{{ block.super }}`, **Then** it adds to the block and keeps its content.
4. **Given** a panel a portal builds for its own sample or measurement type, **When** it is drawn with the shared `c-overview.*` components, **Then** it looks and behaves like the page's own panels.
5. **Given** a portal that subclasses a record's `Overview` plugin, **When** it overrides one method or attribute, such as how many people People names, **Then** only that part of the page changes.
6. **Given** a portal that serves the charting or map library itself, **When** it fills `overview.chart_library` or `overview.map_library`, **Then** the page loads the portal's copy.
7. **Given** the developer documentation, **When** a developer reads it, **Then** it lists the blocks in page order with what each holds, describes the shared panels, and works an example of extending a page.

### US-5 — A user on a record's team edits its details and descriptions from its page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A researcher on a dataset's team opens one of its measurements, corrects the value through the header's Edit, then writes up how it was made through the Edit on the panel that shows its notes. The same two controls are on the sample, the dataset and the project.

**Acceptance scenarios**

1. **Given** someone who may change a project, a dataset, a sample or a measurement, **When** they open its page, **Then** its header and its fact sheet offer an Edit for its details, the panel that shows its descriptions offers an Edit for them, and each leads to a working page.
2. **Given** any of the four record types, **When** its page is shown, **Then** none of the editing pages appears as a tab beside the overview or among the actions open to any visitor.
3. **Given** someone editing a record's details, **When** they change a field and save, **Then** they return to the record's page, are told it was saved, and the page shows the new value.
4. **Given** someone editing a record's details, **When** they submit a value a field does not accept or leave out a required one, **Then** nothing is saved, the field says what is wrong, and everything else they entered is still in the form.
5. **Given** a sample or a measurement, **When** its details page is shown, **Then** it offers the fields its registered type offers when a record of that type is created, with their current values, and no field for moving the record to another dataset or sample.
6. **Given** a project or a dataset, **When** its details page is shown, **Then** it carries no key dates and no identifiers, which have pages of their own.
7. **Given** someone editing a record's descriptions, **When** the page is shown, **Then** it carries one area for each description type the record's vocabulary offers, each labelled and explained, filled with what is recorded.
8. **Given** someone editing a record's descriptions, **When** they fill in an area and save, **Then** the record's page shows that description. **When** they empty an area, or leave only spaces in it, and save, **Then** the record no longer carries a description of that type.
9. **Given** a signed-in person who may see a record and may not change it, **When** they open its page, **Then** no Edit control is offered. **When** they request an editing page directly, **Then** they are refused and nothing changes.
10. **Given** a visitor who is not signed in, **When** they request an editing page of a record they may see, **Then** they are sent to sign in, and after signing in the rules above decide whether they may continue.
11. **Given** a record the viewer may not see, **When** they request any of its editing pages, **Then** the portal answers as for a record that does not exist.
12. **Given** a person who loses the right to change a record while its editing page is open, **When** they save, **Then** the save is refused and nothing changes. **Given** the record was deleted meanwhile, **Then** the save answers as for a record that does not exist.
13. **Given** a prompt or checklist item on a record's page that leads its team to an editing page, such as the one shown when no description has been written, **When** it is followed, **Then** it arrives at the shared page for that record.
14. **Given** any of a record's editing pages or its delete page, **When** it is shown, **Then** it offers a way back to the record's page: its breadcrumb trail names the record and links to it, and the delete page also has a Back control that leads there.

### US-6 — A user on a record's team edits its key dates and identifiers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A researcher records when a sample was collected and prepared from the Edit on its dates, and adds its IGSN from the Edit beside its identifiers. A project's start, end and grant identifier are edited the same way.

**Acceptance scenarios**

1. **Given** someone who may change a record of any of the four types, **When** they open its page, **Then** the panel that shows its key dates and the identifiers section of its fact sheet each offer an Edit leading to a working page.
2. **Given** the key dates page, **When** it is shown, **Then** it offers the date types the record's vocabulary defines, as rows of a type and a date, with the dates already recorded.
3. **Given** the key dates page, **When** someone adds a date, changes one or removes one and saves, **Then** the record's page shows the dates as they now stand.
4. **Given** a record type whose dates include a start and an end, **When** someone saves an end before the start, **Then** nothing is saved and the page says which date is wrong. **Given** a start with no end, **Then** it is saved.
5. **Given** a date known only to the year or the month, **When** it is saved, **Then** it is kept and shown as precisely as it was entered and no more.
6. **Given** the identifiers page, **When** it is shown, **Then** it offers the identifier types the record's vocabulary defines, as rows of a type and a value, with the identifiers already recorded, and not the portal ID the portal gave the record.
7. **Given** the identifiers page, **When** someone adds an identifier, changes one or removes one and saves, **Then** the record's page shows the identifiers as they now stand.
8. **Given** an identifier value already held by another record, or the same value entered twice on the page, **When** it is saved, **Then** the page reports the collision on the row and saves nothing.
9. **Given** someone who may not change the record, **When** they request its key dates or identifiers page, **Then** access is decided exactly as in US-5.

### US-7 — A user on a record's team edits its keywords — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** someone who may change a record of any of the four types, **When** they open its page, **Then** its keywords carry an Edit, or Add keywords when it has none, leading to a working page.
2. **Given** the keywords page, **When** it is shown, **Then** it offers the record's free keywords, the words people type with no vocabulary behind them, with those already recorded shown as chosen.
3. **Given** the keywords page, **When** someone adds and removes keywords and saves, **Then** the record's page shows the keywords as they now stand, and keywords from a vocabulary already on the record are left as they were.
4. **Given** a portal that configures no keyword vocabulary, **When** the keywords page is shown, **Then** it works and says nothing that suggests a fault.
5. **Given** someone who may not change the record, **When** they request its keywords page, **Then** access is decided exactly as in US-5.

### US-8 — A user on a record's team deletes it from its page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A researcher who entered a measurement against the wrong sample deletes it from the last line of its fact sheet, is told what goes with it, confirms, and lands on its dataset.

**Acceptance scenarios**

1. **Given** someone who may delete a record of any of the four types, **When** they open its page, **Then** its fact sheet ends with a line for deleting it.
2. **Given** someone who may change a record and may not delete it, **When** they open its page, **Then** the Edit controls are offered and the delete line is not. **When** they request the delete page directly, **Then** they are refused and nothing is deleted.
3. **Given** the delete page, **When** it is shown, **Then** it says what else will be removed with the record and deletes nothing until the person confirms by typing the record's name, or a measurement's portal ID when it has no name.
4. **Given** the delete page, **When** the person leaves without confirming, or types something other than the name, **Then** the record is unchanged.
5. **Given** the delete page, **When** the person types the name with spaces before or after it, **Then** the spaces are disregarded and the deletion is confirmed.
6. **Given** a sample or a measurement deleted, **When** the deletion completes, **Then** the person lands on the dataset it belonged to, or on the list of datasets when they may not open that dataset, and is told it was deleted.
7. **Given** a project or a dataset deleted, **When** the deletion completes, **Then** the person lands on the list of projects or of datasets and is told it was deleted.
8. **Given** a record its own rules protect from deletion, **When** someone requests its delete page, **Then** the page says the record cannot be deleted, names what prevents it by kind (measurements, public datasets) as far as the viewer may see those records and counts the rest, and offers no way to confirm.
9. **Given** a record that became protected after its delete page was opened, **When** the deletion is confirmed, **Then** nothing is deleted and the page says why.
10. **Given** a measurement with no name, **When** its editing or delete pages are shown, **Then** they name it by its portal ID, as its page does.
11. **Given** a published dataset, **When** someone who may delete it requests its delete page, **Then** the page says that a published dataset cannot be deleted and offers no way to confirm. **Given** a dataset published after its delete page was opened, **When** the deletion is confirmed, **Then** nothing is deleted and the page says why.

### US-9 — A developer's registered sample and measurement types get the editing pages with no work — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a portal developer who registers a new sample or measurement type, **When** a record of that type is opened by someone who may change it, **Then** the Edit controls and all six editing pages are there with nothing written for the type beyond its registration.
2. **Given** a registered type with its own form, **When** its details page opens, **Then** that form is used, less any field that would move the record to another dataset or sample, the request is passed only where the form takes it, and the page draws one form with one Save control even when the form's helper would draw its own.
3. **Given** a change to how one editing page behaves, **When** it is made, **Then** it reaches every record type, because each page is defined once.
4. **Given** any record, **When** its editing pages are addressed, **Then** they sit below the record's own address under one pattern on all four types (`edit/`, `descriptions/`, `keywords/`, `key-dates/`, `identifiers/`, `delete/`), and the record's own address does not move.
5. **Given** a developer drawing a type's own panel, **When** they ask `edit_links()` for a record, **Then** they get the address of each editing page the viewer may use, keyed by the part it changes, and nothing for a page the viewer may not use.
6. **Given** the developer documentation, **When** it is read, **Then** it says which pages a registered type receives, how each is reached and which right opens it.

### US-10 — A user sees what has happened to a project or dataset lately — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A reader opens a project and sees, newest first and grouped by day, that a dataset was created in it, that samples and measurements were added to one of its datasets, that a dataset was published, that the project's details were edited and that someone joined it.

**Acceptance scenarios**

1. **Given** a project or a dataset, **When** a reader opens its page, **Then** its Recent activity panel lists what happened to it, grouped under the day it happened, the newest day first and the newest line first within a day, each line naming the record it is about and leading to it.
2. **Given** a project, **When** its panel is read, **Then** it covers the project being created, its datasets being created and published, its own and its datasets' details being edited, people joining it or one of its datasets, and per day one line per dataset counting the samples added to it and one counting the measurements. **Given** a dataset, **Then** its panel covers the same for the dataset alone.
3. **Given** samples added to a dataset on two days, or to two datasets on one day, **When** the panel is read, **Then** there is one line for each dataset on each day, with that day's count, and measurements are counted on a line of their own.
4. **Given** a measurement that belongs to one dataset and was made on a sample in another, **When** the panels are read, **Then** it counts in the dataset it belongs to.
5. **Given** a record's details edited several times in one day, **When** the panel is read, **Then** one line for that day says its details were edited.
6. **Given** a contributor added to a project or dataset, **When** the panel is read, **Then** a line names the contributor, leading to their page, and the record they joined. The line stays if they are removed again.
7. **Given** a sample's or measurement's own details edited, or a contributor added to a sample or measurement, **When** the project or dataset panel is read, **Then** nothing is shown for it.
8. **Given** activity just before midnight, **When** the panel is read, **Then** the line falls on that day in the portal's time zone.
9. **Given** more than 8 lines, **When** the panel is read, **Then** it shows the newest 8 and links to the full list. **Given** none the reader may see, **Then** it says nothing has happened yet.
10. **Given** a page in a language the portal translates, **When** the panel is read, **Then** its text and each line's description of what happened are in that language, with counts that read correctly for one and for many.
11. **Given** a public project with a private dataset, **When** a reader who may not open that dataset opens the project's page, **Then** nothing about that dataset, its samples or its measurements is shown, and the project's other activity is. **When** a member of the dataset's team opens it, **Then** the dataset's activity is shown to them.
12. **Given** a dataset later made public or made private, **When** a reader opens the pages, **Then** what they see follows who may open the dataset now, not when the activity happened.
13. **Given** a dataset whose samples or measurements the reader may not see, **When** its panel is read, **Then** it shows no counts of them, as the page's own figures show none.
14. **Given** samples added and some later deleted, or a dataset deleted, **When** the panels are read, **Then** counts cover only what still exists, a line whose records are all gone is not shown, and nothing is shown about the deleted dataset.
15. **Given** a dataset moved to another project, **When** the panels are read, **Then** its activity shows on the project it now belongs to and not on the one it left.

### US-11 — A user reads all of a project's or dataset's activity — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a project or a dataset, **When** a reader follows the panel's link to its full list, **Then** they see every line the panel would show, newest first and grouped by day, under the same rules for who sees what, 25 lines to a page.
2. **Given** a page number beyond the last, **When** it is asked for, **Then** the portal answers "not found".
3. **Given** a project or dataset the reader may not open, **When** they ask for its full list, **Then** the portal answers as for a record that does not exist.

### US-12 — A developer's portal records activity and never exposes it elsewhere — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a dataset published, a project's or dataset's details edited, or a contributor added to a project or dataset, through the portal's pages, an import, the API or the administration interface, **When** the change is saved, **Then** the event is recorded, and a failure to record it never makes the change fail.
2. **Given** projects, datasets, samples and measurements created, **When** a panel is read, **Then** their creation and addition are read from when each record was added, so an import of thousands of samples writes nothing extra and shows as one line per dataset per day.
3. **Given** a sample or measurement type a portal defines, **When** records of it are added, **Then** they are counted like any other, with no code or configuration in the portal.
4. **Given** the activity package's own feeds, following page and views, **When** anyone opens them, **Then** no activity about these records reaches them, because every event is recorded as not public and FairDM includes none of the package's addresses.
5. **Given** a portal that already holds records, **When** it upgrades with its usual migration, **Then** the creation of its projects and datasets and the addition of its samples and measurements show on the days they were added, and no line is shown for publishing, edits or contributors added before the upgrade.

## Behaviour

### The overview page

- Every record's overview template extends `overview/page.html`, which draws the shared anatomy. Its blocks, in page order: `overview.notices`, the header's `overview.image`, `overview.badges`, `overview.name`, `overview.byline`, `overview.facts`, `overview.keywords`, `overview.actions` (holding `overview.manage`, the header's Edit), `overview.figures`; then `overview.main`, and `overview.side`, which holds `overview.readiness`, `overview.cite` (empty), `overview.details` (with `overview.details_extra`), `overview.timeline`, `overview.people` and `overview.record_facts`; then `overview.chart_library` and `overview.map_library`. A record's own template adds its own blocks under the same prefix (a project's and a dataset's `overview.activity`, for example). The overview is the first tab of every record's tabbed view (`order=0`).
- The shared panels are components under `fairdm/templates/cotton/overview/`: `panel` (a heading, a count, the panel's Edit control and a See all link), `edit`, `sheet` (the fact sheet: details, identifiers, funding where the record carries it, and the delete line), `people`, `descriptions`, `figure`, `readiness`, `history` (a dated timeline), `props` and `prop` (a type's own properties), `location`, `mix` (records by type as bars), `status` and others. Each side-column panel carries a `data-card` attribute naming it.
- `RecordOverviewPlugin` in `fairdm/core/plugins.py` holds what every page works out the same way, as methods a portal overrides one at a time: `get_contributions`, `get_contributors_with_role`, `get_credits`, `get_people` (with `people_named = 6` and `people_faces = 10`), `get_identifiers`, `get_citation`, `get_timeline`, `get_license_entry`, `get_type_mix`, `get_growth_chart` and the sample map. Its context carries `edit`, from `edit_links()`. `TypedOverviewPlugin` adds a sample's or measurement's type; choosing a type's own template is FS-015's. `fairdm/core/overview.py` holds `format_authors`, `author_name`, `json_ld`, `as_date`, `sentence_case` and `safe_reverse`.
- A private project or dataset answers a stranger with "not found" through `PrivateRecordNotFoundMixin`; who may open a record is FS-008's rule.
- Dates use the named formats `SHORT_DATE_FORMAT` and `YEAR_MONTH_FORMAT`. Charts are drawn with django-mvp-charts and painted from the theme by `chart-theme.js`; maps with MapLibre GL, loaded only when the page has a map.
- What a capability FairDM does not have yet looks like: `<c-actions.pending>` draws a disabled button whose title and screen-reader text say it is not available yet and what it will do; `<c-card.placeholder>` draws a panel with a "Coming soon" badge and a line on what it will show. On `main`, the only such item on the four record pages is a dataset's Publish (FS-016). Person and organisation pages use the placeholder panel for what they cannot show yet (FS-004, FS-005).

### The editing pages

- `fairdm/core/editing.py` defines the six pages once, each a plugin registered on `Project`, `Dataset`, `Sample` and `Measurement` with `menu=False`, so none is a tab: `EditDetails` (`edit`), `EditDescriptions` (`descriptions`), `EditKeywords` (`keywords`), `EditKeyDates` (`key-dates`), `EditIdentifiers` (`identifiers`) and `DeleteRecord` (`delete`). Each sits below the record's address, for example `/projects/<uuid>/edit/` or `/measurements/<uuid>/delete/`. The module is imported from the foot of `fairdm/core/measurement/plugins.py`, so each record's overview is registered first.
- `RecordEditingPage` decides every request, GET and POST alike, in one order: a viewer who may neither see the record nor holds the page's right on it gets 404; a visitor who may see it is sent to sign in; a signed-in person who may see it and may not use the page gets 403. The right is `<type>.change_<type>` for the five editing pages and `<type>.delete_<type>` for the delete page, read through the record-level rules of FS-008. `edit_links(request, record)` returns `{part: address}` for the pages the viewer may use, and the overview draws each as the Edit control of its panel (`c-overview.edit`): the header and the fact sheet for the details, the keywords (Add keywords when there are none), the descriptions and notes, the key dates, the identifiers section, and Delete as the fact sheet's last line. People's Manage, for who is credited, is FS-008's.
- `EditDetails` uses `ProjectForm` for a project, `DatasetForm` for a dataset, and for a sample or measurement the form its registered type creates records with (`registry.get_for_model(...).get_form_class()`), dropping `dataset` and `sample`. `RecordEditingPage.without_form_tag` turns off a form helper's own tag and buttons.
- `EditDescriptions` uses `VocabularyDescriptionsForm` (`fairdm/core/descriptions.py`) over the record's description model: one area per type, an empty area removing that description.
- `EditKeywords` uses `KeywordForm` (`fairdm/core/forms.py`), which edits free keywords only and leaves vocabulary keywords on the record untouched. Choosing keywords from a vocabulary is #298.
- `EditKeyDates` and `EditIdentifiers` are pages of rows alone, drawn as a table by `editing/rows.html` from the row sets in `fairdm/core/related_records.py`. A project's and a dataset's dates refuse an end before the start through `date_ordering_formset` (`fairdm/core/formsets.py`); dates keep their precision (`PartialDateField`). The portal ID is the record's `uuid` and is never a row.
- A successful save says "Saved <name>." and returns to the record's page. A measurement is named by its name, else its portal ID (`RecordEditingPage.name_of`). Two saves of one page one after the other: the later one stands; nothing detects or merges them.

### Deleting a record

- `DeleteRecord` asks for the record's name, or a nameless measurement's portal ID, before it deletes (`require_confirmation`). A project and a dataset say what goes with them as counts by record type (`related_objects_summary`); a sample and a measurement list the rows, leaving out the record's own base row and any relationship that names a sample the viewer may not see, which are counted instead.
- A published dataset (its `published` flag set) cannot be deleted. Its delete page says that a published dataset cannot be deleted and offers no confirmation, and a dataset published after the page was drawn is caught when the deletion is confirmed. Removing a published dataset means unpublishing it first, which is FS-016's. On `main` this is not built: https://github.com/FAIR-DM/fairdm/issues/884.
- A record that cannot be deleted gets a page that says what stops it by kind (`protected_kind`: measurements or public datasets), names the blocking records the viewer may see and counts the rest, and offers no confirmation (`editing/delete_record.html`). A protection that takes effect after the page was drawn is caught when the deletion is confirmed, and the page is drawn again in its protected state. On `main`, what protects a record is: a project with a public dataset (`PublicDatasetsProtect`, FS-011), and a sample with measurements made on it (`Measurement.sample` is `on_delete=RESTRICT`, FS-013), which also stops deleting a dataset whose samples another dataset measures. Nothing else refuses a deletion on `main`; each record's own delete rules are its spec's.
- After a sample or measurement is deleted the person lands on its dataset, or on the dataset list when they may not open the dataset; after a project or dataset, on its list. The message says "Deleted <name>."

### Recent activity

- `fairdm.contrib.activity` is installed with `mvp_community` and `actstream` (`django-mvp-community[activity]` and `django-activity-stream`). Its receivers record three events with django-activity-stream, each as not public and inside a savepoint whose error is logged and swallowed: `edited` (actor the project or dataset; a save in which a field other than `modified`, `visibility` and `published` changed, or a save or deletion of one of its descriptions, dates or identifiers; keywords are not counted), `published` (actor the dataset) and `joined` (actor the contributor, target the project or dataset). `Project` and `Dataset` declare their own `tracker = FieldTracker()` so a receiver sees what changed. FairDM includes none of django-activity-stream's or django-mvp-community's URLs, and a portal must not either.
- `ActivityLines(record, user)` gathers the lines: projects and datasets created and samples and measurements added are read from each record's `added`, grouped by dataset and `TruncDate` in the portal's `TIME_ZONE`; the recorded events are grouped by record and day. A project covers itself and the datasets `Dataset.all_objects.visible_to(user)` returns in it; samples and measurements count only where the viewer may see them. Each source is cut to the lines wanted and the sources are merged by time.
- `recent_activity(record, request)` gives the panel its days and, when there are more than `PANEL_LINES` (8), the address of the full list. The panel is `cotton/overview/activity.html`, in the `overview.activity` block of the project and dataset pages, handing the days to django-mvp-community's activity list with FairDM's override of its row (`cotton/mvp_community/activity/entry.html`).
- The full list is `ProjectActivity` and `DatasetActivity` at `<record address>/activity/` (`activity/activity_list.html`), 25 lines a page, behind the record's own visibility check. Sample, measurement, person and organisation pages have no activity panel; a person's and an organisation's show it as not available yet.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **One anatomy and one set of block names on all four record pages**, so a reader finds a fact in the same place and a developer who has extended one page can extend the other three. Page logic sits on the overview plugins, one method per piece.
- **Every panel a page has is shown**, saying what is missing; only the readiness checklist is the team's alone. A missing capability is shown as not available, never as if it works.
- **The citation is in the Metadata viewer**, not a panel; identifiers and funding are sections of the one fact sheet.
- **A record's editing pages are six shared pages**, each a plugin registered on all four record types, so a fix reaches every type and a registered type gets them for free.
- **Each part is edited from the panel that shows it.** There is no central Manage menu and no editing tab.
- **Dates and identifiers have pages of their own**, and descriptions are one area per type the vocabulary offers.
- **Who may use an editing page is the right the portal already checks**: 404 only when the viewer may not see the record, 403 when they may see it and may not use the page, and the check is repeated on save.
- **The keywords page edits free keywords alone.** Choosing keywords from a vocabulary is its own feature.
- **A published dataset cannot be deleted** (ruled 2026-12-16). Removing one will mean unpublishing it first, through a takedown request the portal's data assessors review, which belongs to publishing a dataset (FS-016).
- **Otherwise deleting adds no protection of its own.** The page says what goes with the record, asks for its name, and refuses only what the record's own rules refuse.
- **Recent activity shows project-level and dataset-level events only**, the newest 8 lines, and judges who may see each line when the page is viewed.
- **Additions are read from when each record was added**; only publishing, edits and joining are recorded, all as not public. An import writes nothing extra and an upgraded portal shows its past.

## Out of scope

- What one record's page shows, its create page, its own delete rules and where it is listed: FS-011 (projects), FS-012 (datasets), FS-013 (samples), FS-014 (measurements). Publishing a dataset, and unpublishing one so that it can be deleted: FS-016.
- Who may see, change or delete a record, crediting people and the Contributors tab People's Manage leads to: FS-008.
- The fields every record carries, including its descriptions, dates, identifiers, keywords, portal ID and permalink: FS-007.
- List pages and search: FS-010.
- A sample or measurement type's own template and its type badge: FS-015.
- Plugins, tabs, page actions and overview panels added by addons, and the base view classes: FS-022.
- The Metadata viewer and citations: FS-019. Maps and locations on record pages: FS-017. Person and organisation pages: FS-004, FS-005. Development data: FS-024.
- Choosing keywords from a vocabulary (#298), a record's revision history (#170), following a record and notifications, a site-wide activity page, activity on the home page, moving a sample or measurement to another dataset, and detecting two people saving the same page.

## Code

- `fairdm/templates/overview/page.html`, `fairdm/templates/cotton/overview/`, `fairdm/templates/cotton/actions/pending.html`, `fairdm/templates/cotton/card/placeholder.html`
- `fairdm/core/plugins.py` (`OverviewPlugin`, `RecordOverviewPlugin`, `TypedOverviewPlugin`), `fairdm/core/overview.py`, `fairdm/contrib/plugins/mixins.py` (`PrivateRecordNotFoundMixin`)
- `fairdm/core/editing.py` (`RecordEditingPage`, `EditDetails`, `EditDescriptions`, `EditKeywords`, `EditKeyDates`, `EditIdentifiers`, `DeleteRecord`, `edit_links`), `fairdm/templates/editing/rows.html`, `fairdm/templates/editing/delete_record.html`
- `fairdm/core/related_records.py`, `fairdm/core/formsets.py`, `fairdm/core/descriptions.py`, `fairdm/core/forms.py` (`KeywordForm`), `fairdm/views/base.py` (`FairDMUpdateView`, `FairDMDeleteView`)
- `fairdm/contrib/activity/` (`lines.py`, `receivers.py`, `plugins.py`, `templates/cotton/overview/activity.html`, `templates/cotton/mvp_community/activity/entry.html`, `templates/activity/activity_list.html`)
- Docs: `docs/framework/reference/record-pages/overview-page-blocks.md`, `record-editing-pages.md`, `recent-activity.md`, `docs/framework/how-to/extending-pages/extend-an-overview-page.md`, `change-what-the-edit-details-page-offers.md`, `docs/users/editing-a-record/`, and `docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md`, `0026-a-records-editing-pages-are-six-shared-pages.md`, `0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md`, `0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md`
