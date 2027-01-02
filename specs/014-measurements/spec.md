# FS-014: Measurements

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G2 (Registering a model is enough to get a working portal surface, with configuration needed only where a default is wrong), G6 (Core records can be created and edited by hand through the portal), G9 (Records in the core model can be searched, sorted and filtered from the portal), G12 (Private and public data sit side by side, controlled per object)

A measurement is the record of one observation or result obtained from a sample: an elemental concentration, a water temperature, a tensile strength, a species count. It belongs to one dataset and names one sample, which may belong to another dataset, so a group can record its own results on a specimen another group collected while each record stays attributed to its own dataset. `Measurement` is the polymorphic base every portal-defined measurement type inherits; a type that nominates a value, and optionally an uncertainty, has its result reported and shown with the uncertainty and units intact. A measurement has a page of its own that shows the result, how it was obtained, the sample it was made on and the other measurements made on that sample. Measurements are listed by type across the portal, under a dataset, a project, a person and an organisation, and all together under the sample they were made on. A measurement's team edits and deletes it from its page, and an administrator manages it in the administration interface. A dataset's Measurements tab and a sample's page offer to add one, and measurements also arrive by import (FS-018), the API (FS-020) or the administration interface.

## User stories

### US-1 — A developer relies on what a measurement carries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

Beyond what every record carries (FS-007), a measurement carries the dataset it belongs to, the sample it was made on, the researcher's own label for it, and an address of its own.

**Acceptance scenarios**

1. **Given** a measurement, **When** it is saved, **Then** it belongs to exactly one dataset and names exactly one sample, and the sample may belong to another dataset.
2. **Given** a measurement, **When** it is saved with or without a local ID, **Then** both are valid. **Given** two measurements in different datasets with the same local ID, or with the same name, **Then** both are valid: the portal ID tells them apart.
3. **Given** a measurement, **When** its address is asked for, **Then** it is the measurement's own page, not its sample's.
4. **Given** several measurements of the same type made on the same sample, **When** they are saved, **Then** all are valid: repeating an analysis is ordinary practice.
5. **Given** a measurement, **When** it is shown as text, **Then** it reads as its value where its type nominates one, otherwise its name, otherwise its portal ID.

### US-2 — A developer's measurement type reports its value with its uncertainty — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A developer defining an ICP-MS measurement type gives it a `value` and an `uncertainty` as quantity fields, and every place the portal shows the result shows "5.00 ± 0.30 µg/l".

**Acceptance scenarios**

1. **Given** a measurement type that nominates a `value`, **When** a measurement's value is asked for, **Then** that value is returned.
2. **Given** a type that nominates a value as a quantity with units and records an uncertainty, **When** the value is asked for, **Then** it carries the uncertainty and its units.
3. **Given** a type that nominates no value, **When** the value is asked for, **Then** the measurement's name is returned instead. **Given** a type that nominates a value and no uncertainty, or a value that is a plain number, **Then** the value is returned as it is.
4. **Given** a value carrying an uncertainty, **When** it is rendered for a person, in a template or outside one (an export, an API response, a management command), **Then** it reads as the value and its uncertainty together, with its units.
5. **Given** a stored uncertainty that cannot be applied to the value, such as a negative one or one in other units, **When** the value is asked for, **Then** the plain value is returned and the measurement still opens, so it can be corrected.
6. **Given** the demonstration portal, **When** its ICP-MS measurement type is read, **Then** it nominates a value and records an uncertainty, so the convention is exercised.

### US-3 — A developer loads many measurements without a query for each — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** measurements with samples, datasets and contributors, **When** they are loaded with `with_related()`, **Then** the number of queries does not grow with the number of measurements.
2. **Given** measurements with descriptions, dates and identifiers, **When** they are loaded with `with_metadata()`, **Then** the number of queries does not grow with the number of measurements.
3. **Given** either loading, **When** it is combined with the other and with ordinary filtering and ordering, **Then** the combination applies correctly.

### US-4 — A user records a measurement on a sample from another dataset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher records their own results on a specimen another group collected. The results are attributed to the researcher's dataset, and the specimen stays attributed to the other group's.

**Acceptance scenarios**

1. **Given** a sample that belongs to one dataset, **When** a measurement in a second dataset names it, **Then** the measurement is saved, it is attributed to the second dataset, and the sample stays attributed to the first.
2. **Given** such a measurement, **When** someone who may change the measurement's dataset and not the sample's tries to edit each, **Then** they may edit the measurement and not the sample.
3. **Given** a person choosing the sample a measurement was made on, **When** they choose a sample from another dataset that they may see, **Then** it is accepted. **Given** a sample they may not see, **Then** it is refused (FS-002).
4. **Given** a measurement whose sample belongs to another dataset, **When** someone who may open the sample opens the measurement's page, **Then** the page says that the two are recorded in different datasets and that this is normal when one group measures specimens another collected.
5. **Given** a measurement, **When** its own dataset is deleted, **Then** the measurement is deleted with it, whatever dataset its sample belongs to.

### US-5 — A user on a dataset's team adds a measurement from the portal's pages — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1100

Issue: https://github.com/FAIR-DM/fairdm/issues/897

A researcher who has just analysed a specimen opens their dataset, or the sample, and adds the measurement there, choosing its type and filling in the type's form, without restating the dataset or the sample.

**Acceptance scenarios**

1. **Given** someone who may add measurements to a dataset, **When** they open the dataset's Measurements tab or a sample's page, **Then** they are offered a way to add a measurement, and choose its type from the registered measurement types.
2. **Given** the form for a chosen type, **When** it is opened from a dataset, **Then** the dataset is already chosen. **When** it is opened from a sample, **Then** the sample is already chosen and its dataset is offered first.
3. **Given** the form, **When** the person names a sample from another dataset that they may see, **Then** it is accepted, as in US-4.
4. **Given** a completed form, **When** it is saved, **Then** the measurement is created and the person arrives at its page. **Given** a value the type does not accept, **Then** nothing is saved and the field says what is wrong.
5. **Given** someone who may not add measurements to the dataset, **When** they open its pages, **Then** no way to add one is offered, and a direct request is refused.
6. **Given** a portal with no measurement type registered, **When** someone on a dataset's team looks for a way to add one, **Then** none is offered.
7. **Given** a published dataset, **When** anyone opens its Measurements tab, or requests the add page directly, **Then** no way to add a measurement is offered and the page is refused, even to someone who may change the dataset, as a published dataset takes no import (FS-016).

### US-6 — A user reads a measurement's result and how it was obtained — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher opens a measurement to judge whether its value is comparable with theirs. They read the result, how it was set up, measured and taken down and by whom, the sample it was made on, and the other measurements on the same sample.

**Acceptance scenarios**

1. **Given** any measurement, **When** it is opened at `/measurements/<portal ID>/`, **Then** it shows in the same tabbed view as projects, datasets and samples, with the overview as its first tab (FS-009).
2. **Given** a measurement whose type nominates a value, **When** its page is shown, **Then** the result is the headline along the foot of the header, with its uncertainty where there is one. **Given** a type that nominates none, **Then** the place is left for the type to fill (US-8).
3. **Given** a measurement's page, **When** its header is read, **Then** it carries the measurement's type as a badge, and its key facts are the sample it was measured on (where the viewer may open it), its dataset and its first identifier that resolves, each linked.
4. **Given** a measurement's page, **When** its content column is read, **Then** it holds, in order, the type's own properties, how it was measured (set up, measured, taken down, each with its date, the people in that role and its description, as precisely as each date was recorded), its notes, the sample it was measured on (its image or icon, type, status, name, local ID and dataset), and up to twelve other measurements on the same sample as a table of name, type, dataset and date added, which becomes a list on a phone.
5. **Given** a sample with more other measurements than the table shows, **When** the page is read, **Then** the rest are counted, and where the viewer may open the sample the count and the table lead to the sample's Measurements tab (US-12).
6. **Given** a measurement's page, **When** its side column is read, **Then** it holds where it was measured, or where its sample was taken (FS-017), then the fact sheet: its project (where the viewer may see it), its dataset, the dataset's licence, when it was added and last updated, and its identifiers. People follows.
7. **Given** a measurement whose sample belongs to a dataset the viewer may not open, **When** they open the measurement, **Then** the sample is described as belonging to a dataset that has not been published, without its name, a link or its location, and the other measurements listed are only those the viewer may see.
8. **Given** any measurement, **When** its page is opened, **Then** the breadcrumbs lead from the list of measurements to this measurement. **Given** a measurement with no name, **Then** the breadcrumbs, the heading and its editing pages call it by its portal ID.
9. **Given** a measurement whose dataset's data is not yet open to everyone, **When** someone who may see it opens its page, **Then** a notice says that only people with access to the dataset can see the measurement until it is published.
10. **Given** a measurement with no DOI, **When** its citation is read in the Metadata viewer (FS-019), **Then** it points at the measurement's permalink and says that most measurements are cited through their dataset, with a link to cite the dataset. **Given** a measurement with a DOI, **Then** it is cited by its DOI and carries no such note.
11. **Given** a measurement's page, **When** its schema.org description is read, **Then** it describes the measurement as data whose measurement technique is its type and carries no result value.
12. **Given** an address under `/measurement/<portal ID>/`, where measurements' pages used to live, **When** it is opened, **Then** it leads permanently to the same page under `/measurements/<portal ID>/`, keeping the rest of the path and the query string.

### US-7 — A user opens a measurement only when its own dataset lets them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a measurement whose own dataset is open to a visitor, **When** a visitor opens it, **Then** the page opens, whatever the state of its sample's dataset.
2. **Given** a measurement whose own dataset is private, or public and not yet published, **When** a visitor opens it, **Then** they get the same "not found" as for a measurement that does not exist. **When** someone who may see the dataset's records opens it, **Then** it opens.

### US-8 — A developer shows a measurement type's own result and properties on its page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A developer whose XRF measurement type records an element and a concentration, and no single value, shows both in the header and lists the type's other fields in the content column, by filling the measurement page's own blocks.

**Acceptance scenarios**

1. **Given** a measurement type's own overview template (FS-015), **When** it fills `overview.result` with the `c-overview.result` component, **Then** its result is drawn along the foot of the header as a nominated value would be, with notes beside it.
2. **Given** the same template, **When** it fills `overview.properties` with the `c-overview.props` and `c-overview.prop` components, **Then** the type's own fields are listed at the head of the content column, as label-over-value properties.
3. **Given** the measurement page, **When** a developer reads its blocks, **Then** `overview.result`, `overview.properties`, `overview.procedure`, `overview.notes`, `overview.sample`, `overview.siblings` and `overview.location` each hold the part named in US-6, and each can be added to or replaced as the shared blocks can (FS-009).

### US-9 — A user browses one type's measurements across the portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader opens the listing of a portal's heat-flow measurements, pages through them in a table whose columns are the type's own, and moves to the listing of another measurement type from the same page.

**Acceptance scenarios**

1. **Given** a registered measurement type, **When** its listing is opened at `/collections/measurements/<type>/`, **Then** it shows the type's measurements, and none of another type, in a table with the columns the type's registration produces.
2. **Given** measurements in published and unpublished datasets, **When** anyone opens the listing, signed in or not, **Then** no measurement whose own dataset is unpublished is listed for any viewer, and a signed-in researcher's own unpublished measurements are absent. Which published datasets' measurements are listed is FS-008 US-18.
3. **Given** a listed measurement whose sample belongs to a dataset that is not published, **When** the row is read, **Then** it says the sample is unpublished, without its name or a link to it.
4. **Given** a row, **When** its name is followed, **Then** the measurement's page opens.
5. **Given** more measurements than one page holds, **When** the listing is opened, **Then** it pages at 100 rows. **Given** none, **Then** it says there are no published measurements of that type yet.
6. **Given** a listing of any size, **When** it is loaded, **Then** the number of database queries does not grow with the number of rows.
7. **Given** a measurement listing, **When** its heading is read, **Then** it offers every registered measurement type's listing and no sample type's, each with the number of measurements it lists, the most numerous first, the current one marked. **When** another is chosen, **Then** it opens with no search or filter carried across.
8. **Given** a portal with one registered measurement type, **When** its listing is opened, **Then** the row of types holds that type alone, marked current, and offers no other journey.

### US-10 — A user narrows a list of measurements — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** measurements across several datasets, **When** a list of them is narrowed to one dataset, **Then** only that dataset's measurements remain.
2. **Given** measurements on several samples, **When** the list is narrowed to one sample, **Then** only that sample's measurements remain.
3. **Given** measurements of several types, **When** the type choices are offered, **Then** they are exactly the registered measurement types, and choosing one leaves only measurements of that type.
4. **Given** a search term, **When** it is applied, **Then** measurements whose name or portal ID contains it are returned, with any further fields the type declares for search (FS-015).
5. **Given** measurements with descriptions and dates, **When** the list is narrowed by text in their descriptions, or by a date on or after, or on or before, a year, a month or a day, **Then** only the matching measurements remain.
6. **Given** a date that is not a year, a year and month, or a full date, **When** it is entered in a date filter, **Then** the filter says what form it expects, and the page does not fail.
7. **Given** two filters applied together, **When** the list is shown, **Then** only measurements satisfying both remain.
8. **Given** the dataset and sample filters on a portal-wide listing, **When** their choices are offered, **Then** they offer the same records to a visitor and to a signed-in researcher, and never one the list could not show (FS-010).

### US-11 — A user browses a dataset's, a project's or a contributor's measurements — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader opens a dataset, a project, a person or an organisation and follows its Measurements tab to the measurements associated with it, one type's table at a time.

**Acceptance scenarios**

1. **Given** a dataset, a project, a person or an organisation, **When** its page is opened by someone it opens for, **Then** it carries a Measurements tab, which shows one measurement type's table at a time, with a way to move between the registered types, each with its count, reachable by keyboard and named for assistive technology. The chosen type is part of the address, and an address naming a type that is not registered answers "not found". A type registered later appears with a working table and nothing configured for it.
2. **Given** a dataset, **When** its Measurements tab is opened, **Then** it lists the measurements that belong to the dataset, including those made on a sample in another dataset, and that sample is not listed among this dataset's samples.
3. **Given** a project, **When** its Measurements tab is opened, **Then** it lists the measurements in the project's datasets that the viewer may see.
4. **Given** a person, **When** their Measurements tab is opened, **Then** it lists the measurements they are credited on and every measurement in a dataset or project they are credited on. **Given** an organisation, **Then** it also lists every measurement in the projects it owns. Credit on a sample does not bring in the measurements made on it, and an organisation does not list what its members are credited on.
5. **Given** a person viewing their own Measurements tab, **When** it is opened, **Then** it lists their measurements that they may see, unpublished and private ones included. **Given** anyone else, or any viewer of an organisation's tab, **Then** it lists only measurements whose own dataset is public and published. Where the dataset sits in a private project is FS-008 US-18.
6. **Given** any of these tabs, **When** a measurement is listed or left out, **Then** it is decided by the measurement's own dataset, never its sample's, and the measurement's sample is named and linked only where the viewer may open it.
7. **Given** a public dataset that is not published, **When** a visitor opens it, **Then** it offers them no Measurements tab, the tab's address answers "not found", and its overview shows them no measurement count. **Given** a member of its team, **Then** the tab and the count are there. **Given** a private dataset or a project the viewer may not open, **Then** the tab's address answers the same "not found" as its overview.
8. **Given** a dataset's or project's overview that counts its measurements, **When** the count is followed, **Then** it leads to the Measurements tab, and the tab lists as many as the overview counted for the same viewer.
9. **Given** a type's table on a tab, **When** it is searched, filtered or sorted, **Then** it behaves as on the type's portal-wide listing within the page's own measurements, and the filters offer only what fits who the list is for (FS-010).
10. **Given** a measurement associated with the page's record in more than one way, **When** the tab is opened, **Then** it is listed once.
11. **Given** measurements of a type that is no longer registered, **When** the tab is opened, **Then** they are listed in a table of the fields every measurement has.
12. **Given** a tab's table of 100 rows and one of 10, **When** each is loaded, **Then** both issue the same number of queries.
13. **Given** a page with no measurements of the chosen type that the viewer may see, whether it has none or they are hidden from the viewer, **When** the tab is opened, **Then** the tab is there and says in the same words that there are none here yet.
14. **Given** the Measurements tab of a project, a person or an organisation, **When** a row is read, **Then** it carries the listings' dataset icon, unlabelled, linking to the dataset where the dataset is not private; the row does not name the dataset.

### US-12 — A user reads every measurement made on a sample — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader opens a sample to compare what has been measured on it, and its Measurements tab lists every measurement made on it that they may see, one table per type, so results from different methods are read side by side.

**Acceptance scenarios**

1. **Given** a sample with measurements of two registered types, **When** its Measurements tab is opened, **Then** both types' tables are on the one page, the most numerous type first, each with that type's columns, and there is no search or filter.
2. **Given** a measurement of the sample that belongs to another dataset the reader may open, **When** the tab is opened, **Then** it is listed and its row names and links that dataset. No row names the sample.
3. **Given** a measurement of the sample in a dataset the reader may not open, **When** the tab is opened, **Then** it is neither listed nor counted, even when the reader is on the team of the sample's own dataset.
4. **Given** a sample with no measurements the reader may see, **When** the tab is opened, **Then** the tab is there and says so.
5. **Given** a sample the reader may not open, **When** the tab's address is requested, **Then** the answer is the same "not found" the sample's page gives.
6. **Given** a table with more rows than one page holds, **When** the reader moves to its next page, **Then** that table moves and the others stay where they were.
7. **Given** measurements of a type that is no longer registered, **When** the tab is opened, **Then** they are listed in a table of the fields every measurement has.
8. **Given** the sample's page, **When** the reader follows its Measurements figure, **Then** they reach its Measurements panel. **When** they follow that panel's link, or a measurement page's other measurements on the same sample, **Then** they arrive at this tab.
9. **Given** a tab of any size, **When** it is loaded, **Then** the number of queries does not grow with the number of rows.

### US-13 — A user on a dataset's team deletes a measurement — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher who entered a measurement against the wrong sample deletes it from its page and lands on its dataset (FS-009).

**Acceptance scenarios**

1. **Given** someone who may delete a measurement, **When** they open its delete page, **Then** nothing in the measurement's own rules refuses it, and the page lists what goes with it: its descriptions, dates, identifiers and credits. Its sample is not among them and stays. A measurement of a published dataset is FS-016 US-8.
2. **Given** a measurement with no name, **When** its delete page is shown, **Then** the deletion is confirmed by typing its portal ID.
3. **Given** a deleted measurement, **When** the deletion completes, **Then** the person lands on the dataset it belonged to, or on the list of datasets when they may not open it.
4. **Given** a sample whose only measurement was just deleted, **When** the sample is deleted, **Then** it is no longer refused (FS-013).
5. **Given** a dataset, **When** it is deleted, **Then** its measurements go with it, whatever dataset their samples belong to.

### US-14 — A portal administrator manages measurements in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

An administrator finds a measurement, corrects it and edits its descriptions, dates, identifiers and credits from one page, whatever its type.

**Acceptance scenarios**

1. **Given** the list of measurements, **When** it is searched by name or by portal ID, **Then** the matching measurements are returned.
2. **Given** the list of measurements, **When** it is narrowed by dataset (private datasets included), by sample, by measurement type or by when it was added, **Then** only the matching measurements remain.
3. **Given** the list, **When** it is shown, **Then** each row names its measurement's type, sample and dataset.
4. **Given** a measurement of any registered type, **When** it is edited, **Then** its descriptions, dates, identifiers and credits can each be added and changed from that page, every type offering the same editors.
5. **Given** a measurement's descriptions, dates or identifiers, **When** rows are added, **Then** no more rows are offered than the type's collection has types. **Given** its credits, **Then** any number may be added.
6. **Given** a measurement, **When** it is edited, **Then** its portal ID and the dates it was added and last changed are shown and cannot be changed, and its dataset and sample are chosen by searching.
7. **Given** an administrator adding a measurement, **When** they choose its type, **Then** the choice offers every registered measurement type and nothing else (FS-015).

## Behaviour

### The record

- `Measurement` (`fairdm/core/measurement/models.py`) is a `BasePolymorphicModel` (FS-007) with `uuid` (prefix `m`), `dataset` (required, `CASCADE`, reverse `measurements`), `sample` (required, `RESTRICT`, reverse `measurements`), `contributors` (a `GenericRelation` to `Contribution`, FS-008), `local_id` (optional, at most 255 characters, indexed, not unique), and `location`, `location_elevation` and `location_uncertainty` (FS-017). `Meta.ordering` is `-modified`. `get_absolute_url()` is `measurement:overview`. `MeasurementDescription`, `MeasurementDate` and `MeasurementIdentifier` are FS-007's.
- A bare `Measurement` is refused by `Measurement.clean()`, `MeasurementForm.clean()`, the administration interface and the manager; refusing it, and every other part of defining and registering a type (`BaseMeasurementConfiguration`, `MeasurementFormMixin`, `MeasurementFilterMixin` and how the registry builds on them), is FS-015's. `Measurement.clean()` also refuses moving a measurement to a dataset that leaves nobody to manage it (FS-008).
- The sample may belong to any dataset: nothing narrows the choice. The measurement form's sample picker lists the chosen dataset's samples first and accepts any sample the person may see (`SampleChoiceField(prefer="dataset")`, FS-002). The dataset is offered only from datasets the person may edit, and on an existing measurement only to someone who may manage it (`manager_only_fields`, FS-008).
- Reusing another group's sample in a dataset without taking ownership of it is not supported: a sample belongs to exactly one dataset (https://github.com/FAIR-DM/fairdm/issues/212).

### The value

- `Measurement.get_value()` returns the type's `value`; where the type has an `uncertainty` that is set and the value supports `plus_minus`, it returns `value.plus_minus(uncertainty)`, falling back to the plain value on a `ValueError` or `DimensionalityError`. A type with no `value` attribute returns `name`. `print_value()` is `str(get_value())`, and the quantity formatter that renders "value ± error unit" is installed on the unit registry at startup in `fairdm/apps.py`, so it applies inside and outside templates. Quantity fields come from `fairdm.db.models` (django-pint); a type is not obliged to use them.
- `__str__` is the value, else the name, else the portal ID.
- The demonstration portal's `ICP_MS_Measurement` (`demo/models.py`) carries `value` and `uncertainty` as `DecimalQuantityField`s in µg/L beside its own `concentration_ppb` and `uncertainty_percent`.
- The convention is recorded in `docs/adr/0005-a-measurement-type-nominates-its-value.md`.

### Loading

- `MeasurementQuerySet` (`fairdm/core/measurement/managers.py`): `with_related()` selects `sample` and `dataset` and prefetches the contributions with their contributors and roles; `with_metadata()` prefetches descriptions, dates and identifiers. `published()` and `visible_to()` come from `RecordVisibilityMixin` (`fairdm/core/managers.py`), reading the measurement's own dataset. `with_effective_location()`, `inside()`, `within_distance()` and `nearest()` are FS-017's.

### The measurement's page

- The `Overview` plugin in `fairdm/core/measurement/plugins.py` is a `TypedOverviewPlugin` registered on `Measurement` with `order=0` and `url_path = None`, so the page stays at `/measurements/<uuid>/`. It draws `measurement/measurement_overview.html`, which extends `overview/page.html` (FS-009); a type's own template is FS-015's. It reads only the base `Measurement` model and what the registry says about the type.
- Who may open it is decided by the measurement's own dataset through `visible_to()` (FS-008); a viewer who may not gets "not found". `FormerAddressRedirect` (`fairdm/core/measurement/views.py`) answers `/measurement/<uuid>/…` with a permanent redirect, looking at no record.
- The header: the type badge (`overview/includes/type_badge.html`, whose dialog is FS-015's); `overview.facts` with "Measured on" (the sample, where `sample_visible`), the dataset and `primary_identifier`; `overview.result` inside `overview.figures`, drawn with `<c-overview.result>` from `get_result()` when the type nominates a value. `overview.notices` shows the notice while `dataset.data_is_public` is false.
- The content column: `overview.properties` (empty; the type fills it); `overview.procedure`, a `<c-overview.history>` timeline built by `get_timeline()` from `procedure_steps` (setup date, preparation role, setup description; collection role, conditions description; tear-down date and description), Edit leading to the key dates page; `overview.notes`, the `other` description, shown when there is one; `overview.sample`, the sample's small header, or the not-published sentence; `overview.siblings`, from `get_siblings()`: the other measurements on the sample that the viewer may see, newest first, `siblings_shown = 12`, leading to `sample:measurements` where the sample is visible.
- The side column: `overview.location`, then the shared fact sheet from `get_details()` (project and dataset where the viewer may see them, the dataset's licence, added, last updated) with the identifiers, then People. The location panel is always drawn, and says why there is no map when there is none to show (FS-017).
- `get_page_title()` and `get_breadcrumbs()` use the portal ID when the measurement has no name. `get_citation_details()` builds the citation the Metadata viewer shows, with the "Cite the dataset" note when there is no DOI (FS-019). The page's JSON-LD (`fairdm/contrib/formats/writers/jsonld.py`) describes a measurement as a schema.org `Dataset` with `measurementTechnique` set to its type and no result value (FS-019).

### Where measurements are listed

- **By type, across the portal**: `DataTableView` (`fairdm/contrib/collections/views.py`) at `/collections/measurements/<slug>/`, named `<slug>-list` in the `collections` namespace, one route per registered type, built by `DataTableView.get_urls()`. Under FS-008's release rule a measurement is listed when its own dataset is public and published, whatever its project, and a row names its sample on the same rule (FS-008 US-18). Its queryset loads the sample's dataset and project and `with_effective_location(user)`. The table is the type's registered one, built on `MeasurementTable` (`fairdm/contrib/collections/tables.py`), ordered by `-modified` then `id`; `render_sample` writes "Unpublished" for a sample it does not name. The row of type tabs comes from `get_listing_entries()`: every registered measurement type with its count of listed measurements, most numerous first, then by name. Today, until https://github.com/FAIR-DM/fairdm/issues/913, the queryset is `published().outside_private_projects().with_related()`, and it, `render_sample` and the counts read the dataset's `published` flag and the project's visibility, not the dataset's own visibility. Pages hold 100 rows (`FairDMTableView.paginate_by`). The filter set is the type's, passed through `PublishedChoicesMixin`. Each listing offers Export (FS-018). Navigation entries under Measurements are FS-015's.
- **Under a dataset, a project, a person and an organisation**: the `Measurements` plugin (`fairdm/contrib/collections/plugins.py`), a `RecordsTab` registered on `Dataset`, `Project` and `Contributor` at `measurements/` with `order=400`, after Samples. `scope()` is `filter(dataset=…)`, `filter(dataset__project=…)` or `Contributor.get_associated_records(Measurement)`; `visible_records()` applies `visible_to(viewer())`, where the viewer is `None` (released records only) on a contributor's page unless a person is looking at their own. `type_counts()` and `all_types()` offer every registered type with its count, then the records of types no longer registered (`FallbackType`, slug `other`). The type's address is `measurements/<type>/`, under the tab's own URL name. `type_rows()` annotates each row with `dataset_open` and `sample_open` and the effective location. `scope_filters()` drops the dataset filter on a dataset's own tab and sets the record filters' scope (FS-010). A dataset's tab is offered through `records_are_offered` and `dataset_records_visible`; anyone else gets 404. Pages hold 50 rows. Importing into a dataset from the tab is FS-018's.
- **On these tabs the dataset column is the listings' icon column** (`BaseTable.render_dataset`), linked when the dataset is not private, and does not name the dataset; a dataset's own tab shows it too. `DatasetColumn`, which names the dataset and links it by `dataset_open`, is used only on a sample's Measurements tab. That icon is the intended form on a project's or contributor's tab (decided 2026-12-16).
- **Under a sample**: `SampleMeasurements`, registered on `Sample` at `measurements/` (`sample:measurements`), a `MultiTableMixin` page drawn by `record_lists/sample_measurements.html`: one table per type in `type_counts()` order, each with its own query-string prefix, its dataset and sample columns hidden and a `DatasetColumn` added, 50 rows a page. Its check is the sample overview's.
- **A dataset's Measurements tab and a sample's page offer Add a measurement** to a person who may change an unpublished dataset (and, on a sample, may open it). `ChooseMeasurementType` at `add-measurement/` under the dataset or the sample asks which registered type to add and goes straight to its form when the portal registers one; `AddMeasurement` at `add-measurement/<type>/` is the form the type's registration creates records with, on a measurement already in the dataset or on the sample. From a dataset the `dataset` field is fixed; from a sample the dataset choices are the unpublished datasets the person may change. Both pages answer as the editing pages do (`RecordEditingPage.verdict`), and 403 for everyone once the dataset is published. The import (FS-018), the API (FS-020) and the administration interface also create measurements; `measurement.add_measurement` is one of the rights the portal roles grant (FS-003).

### Editing and deleting

- A measurement is edited and deleted through the six shared pages of FS-009 (`/measurements/<uuid>/edit/` and the rest). The details page uses the form the type's registration creates measurements with, less `dataset` and `sample`.
- A measurement's own rules refuse no deletion; the delete page lists its rows and leaves out any relationship naming a sample the viewer may not see. Its descriptions, dates and identifiers are deleted with it (`CASCADE`), and its contributions with it through the generic relation. Deleting a measurement never deletes its sample. A measurement of a published dataset cannot be deleted, on its delete page, through the API or in the administration interface (FS-016 US-8); today nothing in the code refuses it (https://github.com/FAIR-DM/fairdm/issues/913).
- A measurement stops its sample being deleted on its own (`Measurement.sample` is `RESTRICT`), and is deleted with its own dataset (`CASCADE`). Deleting a dataset whose samples another dataset's measurements name is refused by the same restriction (FS-013, FS-007).

### Administration

- `MeasurementParentAdmin` (`fairdm/core/measurement/admin.py`) is registered for `Measurement`: it lists name, sample, dataset, measurement type, added and modified, searches `name` and `uuid`, filters by type (`PolymorphicChildModelFilter`), dataset (`DatasetListFilter`, which offers every dataset through `all_objects`), sample and added, and takes its child models from `registry.measurements`.
- `MeasurementChildAdmin` is the base each type's administration class builds on (FS-015): the same list, search and filters less the type, `readonly_fields` `uuid`, `added` and `modified`, `autocomplete_fields` `dataset` and `sample`, `base_fieldsets` with name, sample, dataset, image and location, and four inlines: `MeasurementDescriptionInline`, `MeasurementDateInline` and `MeasurementIdentifierInline` (each `OneRowPerTypeInline`, capped at `len(get_type_concepts())`) and `ContributionInline`, uncapped.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **On a project's or contributor's tab a row shows its dataset as the listings' unlabelled icon link** (decided 2026-12-16), the same table the portal's listing of the type draws, rather than naming the dataset.
- **A measurement may name a sample from any dataset**, so a group's results are attributed to its own dataset and the specimen to the group that collected it. Narrowing the choice waits on reusing a sample without moving it. The person linking must be able to see the sample.
- **A measurement's own dataset decides who may see it**, never its sample's (ADR 0015). Its page names, links and maps its sample, and the Measurements tabs name and link it, only where the viewer may open it.
- **A measurement is a record with a page of its own**, so every record can be audited and edited the same way (ADR 0007).
- **A type nominates its value**, and an uncertainty with it, and one formatter renders it everywhere (ADR 0005). A type that nominates none reads back by its name.
- **What a measurement's page shows** answers a reuser's four questions in order: what the result was, how it was measured, what it was measured on, and whether they can cite and reuse it.
- **A listing shows one type**, its columns its own, and moving to another type's listing carries no search or filter across. Ordering is declared on the table.
- **A measurement is listed under the dataset it belongs to**, under a project through its datasets, and under a contributor through what they are credited on, with credit flowing down and nowhere else. A sample lists every measurement made on it, one table per type.
- **A published dataset's measurements cannot be deleted** (ruled 2026-12-16): they are removed only through a takedown request, as the dataset is (FS-016).
- **A measurement is deleted with its dataset**, and blocks its sample's deletion while it remains (`RESTRICT`, not `PROTECT`, so a dataset holding both can still be deleted).
- **Loading many measurements takes a fixed number of queries**, the one performance property worth asserting.

## Out of scope

- What every record carries, the hierarchy, portal IDs and permalinks, and measurement descriptions, dates and identifiers: FS-007.
- Credit and access: who may see, change or delete a measurement, the release rule, and crediting people on it: FS-008. What "published" means for a dataset's measurements, and deletion protection for a published dataset: FS-016.
- The shared page anatomy, the six editing pages and the shared delete page: FS-009. List and filter mechanics shared by every list, and site search: FS-010.
- Samples, their page and their own Measurements panel and figure: FS-013.
- Defining and registering a measurement type, the configuration base, the generated form, filter, table and serializer, the form and filter mixins, the type dialog, a type's own template, its search fields and its place in navigation: FS-015.
- Locations, maps and finding measurements by area: FS-017. Import and export: FS-018. Citations and metadata formats: FS-019. The REST API: FS-020.
- Reusing a sample across datasets without its ownership moving (https://github.com/FAIR-DM/fairdm/issues/212); relationships between measurements, such as a derived result; versioning a value over time; statistical analysis or quality control of values; minting identifiers.

## Code

- `fairdm/core/measurement/models.py` (`Measurement`, `get_value`, `print_value`, `effective_location_for`), `managers.py` (`MeasurementQuerySet`), `fairdm/core/managers.py` (`RecordVisibilityMixin`), `fairdm/apps.py` (the quantity formatter)
- `fairdm/core/measurement/plugins.py` (`Overview`), `templates/measurement/measurement_overview.html`, `views.py` (`FormerAddressRedirect`), `urls.py`
- `fairdm/core/measurement/forms.py`, `filters.py` (`MeasurementFilter`; the mixins are FS-015's, and `PartialDateFilter` is in `fairdm/core/filters.py`), `admin.py` (`MeasurementParentAdmin`, `MeasurementChildAdmin`); `DatasetListFilter`, `OneRowPerTypeInline` and `ContributionInline` are in `fairdm/core/inlines.py`
- `fairdm/contrib/collections/views.py` (`DataTableView`), `tables.py` (`BaseTable`, `MeasurementTable`), `plugins.py` (`RecordsTab`, `Measurements`, `SampleMeasurements`, `DatasetColumn`, `type_rows`, `type_counts`), `fairdm/templates/record_lists/records.html`, `record_lists/sample_measurements.html`, `fairdm/contrib/collections/templates/collections/listing.html`, `fairdm/registry/factories.py` (`PublishedChoicesMixin`)
- `fairdm/contrib/contributors/models.py` (`get_associated_records`), `fairdm/core/dataset/plugins.py` (`dataset_records_visible`)
- `demo/models.py` (`ICP_MS_Measurement`)
- Docs: `docs/users/measurements/`, `docs/users/datasets/browse-samples-and-measurements.md`, `docs/framework/reference/plugins.md`, `docs/portal-developers/guides/sample-types.md`, `docs/portal-developers/guides/measurement-types.md`, `docs/portal-developers/tutorial/3-add-a-measurement-type.md`, and `docs/adr/0005-a-measurement-type-nominates-its-value.md`, `0007-every-record-has-a-page-of-its-own.md`, `0013-a-listing-shows-published-records-only-for-everyone.md`, `0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md`, `0017-listings-are-addressed-and-named-apart-from-records.md`, `0018-publication-is-a-queryset-method-not-a-default-manager.md`
