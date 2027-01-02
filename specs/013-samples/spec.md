# FS-013: Samples

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G6 (Core records can be created and edited by hand through the portal), G9 (Records in the core model can be searched, sorted and filtered from the portal), G12 (Private and public data sit side by side, controlled per object), G15 (External identifiers for people, organisations and samples are carried through the record)

A sample is a physical or digital specimen collected as part of a dataset: a rock, a water column, a tissue culture, an alloy coupon. Beyond what every record carries (FS-007), a sample says where the specimen is now, from a custody status of its own; records the samples it came from and the subsamples taken from it; carries its team's own label beside the portal ID; and follows IGSN, the generic sample number, as its reference schema, which keeps it neutral between sciences. A portal developer builds every specimen type on it (FS-015) and gets the sample's querysets, its provenance helpers and its administration pages. A reader opens a sample's page to decide whether to re-examine or cite the specimen, follows it to the measurements made on it and to its related samples, browses every published sample of one type across the portal, and browses the samples of a dataset, a project or a contributor from their pages. The sample's team edits and deletes it through the pages every record shares (FS-009), and a sample that measurements were made on cannot be deleted. Adding a sample to a dataset through the portal's pages is still to build.

## User stories

### US-1 — A user records where a specimen is now — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A curator records that a core is in storage, that a thin section is being worked on, or that a sample was used up, and a reader deciding whether to ask for it reads that before anything else.

**Acceptance scenarios**

1. **Given** the sample status vocabulary, **When** its terms are read, **Then** they are the states a physical specimen can be in: available, in use, stored, destroyed and unknown.
2. **Given** a sample saved with no status, **When** it is read back, **Then** its status is unknown.
3. **Given** a sample in any status, **When** it is changed to any other, **Then** the change is accepted, including from destroyed back to available, so a specimen recorded as destroyed in error can be corrected.
4. **Given** samples holding a status from the vocabulary FairDM used before, **When** the migration has run, **Then** each reads as unknown rather than as a term that no longer exists.

### US-2 — A user reads a sample's status by its name wherever it is shown

Issue: https://github.com/FAIR-DM/fairdm/issues/849

**Acceptance scenarios**

1. **Given** a sample, **When** its status is shown on its page, in a listing or a Samples tab, in the status filter or in the administration interface, **Then** the term's label is shown in the reader's language, not the concept's address.
2. **Given** a sample with no status recorded, **When** its page opens, **Then** it says the status is unknown.
3. **Given** a sample read through the API (FS-020), **When** its status is returned, **Then** it is the concept's address, and the API's documentation says so.

### US-3 — A developer records and walks where a sample came from — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

The developer records that a slide was cut from a block, or a subsample split from a core, and walks the chain from a parent to everything taken from it or from a specimen back to its origin.

**Acceptance scenarios**

1. **Given** two samples, **When** one is recorded as having come from the other, **Then** the link is stored and readable from both ends: the parent's children include the child, and the child's parents include the parent.
2. **Given** a chain of samples three deep, **When** the descendants of the first are asked for, **Then** every sample below it is returned and none above it. **When** the ancestors of the last are asked for, **Then** every sample above it is returned and none below it.
3. **Given** descendants or ancestors asked for with a depth limit of one, **When** they are returned, **Then** only direct children or direct parents are.
4. **Given** a sample, **When** it is recorded as having come from itself, **Then** it is refused, through validation and when saved directly.
5. **Given** two samples already linked, **When** the reverse link is recorded, **Then** it is refused, through validation and when saved directly. **Given** the same link recorded twice, **Then** the second is refused.
6. **Given** a sample hierarchy, **When** it is walked through the sample's own helpers or through the queryset, **Then** both give the same answer, because there is one implementation of the walk.
7. **Given** a sample with no parent, **When** it is read, **Then** it is a complete record; provenance is optional.

### US-4 — A developer relies on what a sample carries of its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** two samples in different datasets, **When** both are given the same local ID, **Then** both are accepted: the local ID is the team's own label and means nothing outside its dataset. **Given** a sample with no local ID, **Then** it is valid.
2. **Given** a sample with no measurements, **When** it is read, **Then** it is a complete record, not an incomplete one.
3. **Given** many samples, each with descriptions, dates, identifiers, credits and keywords, **When** they are loaded with the queryset's loading helpers, **Then** the number of queries does not grow with the number of samples or of related records, and the helpers chain with each other and with ordinary query operations.
4. **Given** a sample's field labels, guidance text, status terms, administrative labels and validation messages, **When** the active language changes, **Then** each resolves in that language, not in the one in force when the code was imported.
5. **Given** a portal that needs to record a specimen's material, **When** it defines its sample type, **Then** it adds the field to its own type; the sample record carries no material field.

### US-5 — A portal administrator manages samples in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** the sample list in the administration interface, **When** a term matching a sample's name, local ID or portal ID is searched, **Then** that sample is found.
2. **Given** the sample list, **When** it is narrowed by dataset, status, type or date added, **Then** only matching samples remain, and the dataset filter offers every dataset, private ones included.
3. **Given** the sample list, **When** it is read, **Then** each row names its type, dataset, status and location.
4. **Given** someone adding a sample, **When** they start, **Then** they are asked which registered type it is and are taken to that type's own page.
5. **Given** a sample open for editing, **When** a description, a date, an identifier, a credit and a link to another sample are added on the same page and saved, **Then** all five are kept, and the description, date and identifier editors offer no more rows than their vocabulary has types.
6. **Given** a sample open for editing, **When** its portal ID and its dates of adding and last change are shown, **Then** they cannot be changed, and its dataset can be chosen from every dataset, private ones included.
7. **Given** any registered sample type, **When** its administration page is opened, **Then** it offers the same editors as every other.

### US-6 — A user reads what a sample is and where it is now — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher opens a sample to decide whether to re-examine it or cite it. They read its type and its status and what that status means for getting hold of it, the steps in its life with who took them and how, where it was taken, and where it sits in the portal.

**Acceptance scenarios**

1. **Given** a sample, **When** its page opens, **Then** its header carries the type and the status as badges, and its line of key facts names its dataset, its local ID where it has one, its first identifier that resolves (an IGSN linked at `https://doi.org/`) and, where it has a location, where it was taken, leading to the location panel.
2. **Given** a sample, **When** its header's figures are read, **Then** they are its measurements and its related samples, each leading to its panel, and the people credited, leading to its Contributors tab.
3. **Given** a sample, **When** its fact sheet is read, **Then** it holds its project (where the viewer may see it), its dataset, its dataset's licence, its status with what it means for re-examining the specimen, and when it was added and last updated, then its identifiers.
4. **Given** a destroyed sample, **When** anyone opens it, **Then** a notice says the specimen no longer exists and cannot be re-examined, and that its record and measurements are kept.
5. **Given** a sample with collection, preparation and storage steps, some dated only to the year or the month, **When** its history is read, **Then** each step joins its date, the people credited with that step's role and the description of that step into one entry, the dated steps are in date order, and each date is shown as precisely as it was recorded.
6. **Given** a sample with notes (its description of type other), **When** its page opens, **Then** they are shown in a panel of their own.
7. **Given** a sample with a location, **When** its page opens, **Then** a map at the head of the side column marks the point and its coordinates are listed. **Given** one without, **Then** the panel says no location has been recorded for this sample.
8. **Given** a sample, **When** its citation is read in the Metadata viewer, **Then** it is in DataCite's form for a physical object: the people credited with collecting it, the year it was collected or else added, its name and type, and its IGSN or, where it has none, its permalink with a note saying why an IGSN is worth having.
9. **Given** any sample's page, **When** its schema.org description is read, **Then** it describes a `Thing` whose `additionalType` names its sample type and whose `isPartOf` names its dataset, and carries nothing the viewer could not read on the page.

### US-7 — A user follows a sample to its measurements and related samples — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher sees the measurements made on a specimen, including those another team recorded in its own dataset, narrows them to one method, and follows the specimen to the samples it came from and those taken from it.

**Acceptance scenarios**

1. **Given** a sample with measurements, **When** its page opens, **Then** its Measurements panel lists up to thirty of those the viewer may see, the most recent first, each naming its type and marked when it was recorded in another dataset.
2. **Given** a sample with more measurements than the panel lists, **When** its page opens, **Then** the panel counts them all and leads to the sample's Measurements tab (FS-014).
3. **Given** a sample with measurements of more than one type, **When** its page opens, **Then** buttons above the list narrow it to one type, each with how many of that type the viewer may see, the most measured first. **Given** measurements of one type only, **Then** there is nothing to narrow.
4. **Given** a sample with measurements recorded in a dataset the viewer may not see, **When** its page opens, **Then** those measurements are neither listed nor counted, even when the viewer is on the team of the sample's own dataset.
5. **Given** a sample with parent samples and subsamples, **When** its page opens, **Then** its Related samples panel lists them together, each saying whether it is a parent sample or a subsample, naming its type and marked when it sits in another dataset.
6. **Given** related samples in datasets the viewer may not see, **When** the panel is read, **Then** they are counted without being named or linked, and the figure counts only those shown.

### US-8 — A user opens a sample only when its dataset lets them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a sample whose dataset is public and published, **When** a visitor opens it, **Then** the page opens.
2. **Given** a sample whose dataset is private, or public and not yet published, **When** a visitor opens it, **Then** they get the same "not found" as for a sample that does not exist. **When** a member of the dataset's team opens it, **Then** the page opens, with a notice that only people with access to the dataset can see the sample until the dataset is published.
3. **Given** a sample of a portal's own type, **When** it is opened at the sample's address or its old `overview/` address, **Then** the overview opens at the sample's own address under the same rule.

### US-9 — A user on a dataset's team deletes a sample — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher who entered a sample twice deletes the copy from the last line of its fact sheet, is told what goes with it, confirms, and lands on its dataset. A sample that other teams have measured stays.

**Acceptance scenarios**

1. **Given** a sample nobody has measured, **When** someone who may delete it confirms on its delete page (FS-009), **Then** the sample is deleted, with its descriptions, dates, identifiers, credits and its links to parent samples and subsamples, and the samples it was linked to remain. A sample of a published dataset is FS-016 US-8.
2. **Given** a sample, **When** its delete page is shown, **Then** it lists what will be removed with the sample, leaving out any link to a sample the viewer may not see, which is counted instead.
3. **Given** a sample that measurements were made on, in its own dataset or in another, **When** its delete page is requested, **Then** it says the sample cannot be deleted because of its measurements, names those the viewer may see, counts the rest, and offers no way to confirm.
4. **Given** a sample measured after its delete page was opened, **When** the deletion is confirmed, **Then** nothing is deleted and the page says why.
5. **Given** a sample and the measurements made on it deleted in one operation, such as when their dataset is deleted, **When** it runs, **Then** both go. **Given** a dataset whose sample is measured in another dataset, **Then** deleting the dataset is refused (FS-012).
6. **Given** a sample deleted, **When** the deletion completes, **Then** the person lands on the dataset it belonged to, or on the list of datasets when they may not open that dataset.

### US-10 — A user on a dataset's team adds a sample from the portal's pages — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1093

Issue: https://github.com/FAIR-DM/fairdm/issues/896

A researcher on a dataset's team adds a specimen to it from the dataset's page, choosing its type, without asking an administrator.

**Acceptance scenarios**

1. **Given** someone who may change a dataset, **When** they open its page or its Samples tab, **Then** they are offered a way to add a sample to it, and a person who may not change the dataset is not.
2. **Given** the add page, **When** it opens, **Then** it asks which registered sample type to add when there is more than one, and offers that type's fields, with the dataset already set.
3. **Given** a valid sample, **When** it is saved, **Then** it belongs to the dataset, the person lands on its page and is told it was added.
4. **Given** a value a field does not accept, or a required one left out, **When** it is saved, **Then** nothing is saved, the field says what is wrong and everything else entered is kept.
5. **Given** someone who may not change the dataset, **When** they request the add page directly, **Then** they are refused, as for the editing pages (FS-009).
6. **Given** a published dataset, **When** anyone opens its page or its Samples tab, or requests the add page directly, **Then** no way to add a sample is offered and the page is refused, even to someone who may change the dataset, as a published dataset takes no import (FS-016).

### US-11 — A user browses one type's samples across the portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader opens the listing of a portal's ice cores, pages through them in a table whose columns are the type's own, and moves to the listing of another sample type from the same page.

**Acceptance scenarios**

1. **Given** a registered sample type, **When** its listing is opened at `/collections/samples/<type>/`, **Then** it shows samples of that type held anywhere in the portal, and none of another type, in a table with the columns the type's registration produces, the dataset first.
2. **Given** samples in published and unpublished datasets, **When** anyone opens the listing, signed in or not, **Then** no sample whose dataset is unpublished is listed, the same for every viewer, and a signed-in researcher's own unpublished samples are absent. Which published datasets' samples are listed is FS-008 US-18.
3. **Given** a row, **When** its name is followed, **Then** the sample's page opens.
4. **Given** more samples than one page holds, **When** the listing is opened, **Then** it pages at 100 rows and every page is reachable. **Given** none, **Then** it says there are no published samples of that type yet.
5. **Given** a listing of any size, **When** it is loaded, **Then** the number of database queries does not grow with the number of rows.
6. **Given** a sample listing, **When** its heading is read, **Then** it offers every registered sample type's listing and no measurement type's, each with the number of samples it lists, the most numerous first, the current one marked. **When** another is chosen, **Then** it opens with no search or filter carried across.
7. **Given** a listing, **When** its toolbar is read, **Then** it offers to export the samples it shows (FS-018).

### US-12 — A user narrows a list of samples — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a search term, **When** it is applied to a list of samples, **Then** samples whose name, local ID or portal ID contains it are kept, with any further fields the type declares for search (FS-015).
2. **Given** samples in several datasets and of several statuses, **When** a list is narrowed by dataset or by status, **Then** only the matching samples remain, and the dataset and status filters sit in the toolbar.
3. **Given** samples with descriptions and dates, **When** a list is narrowed by text in their descriptions, or by a date on or after, or on or before, a year, a month or a day, **Then** only the matching samples remain.
4. **Given** two filters applied together, **When** the list is shown, **Then** only samples satisfying both remain.
5. **Given** a sortable column, **When** the reader sorts by it, **Then** the rows follow it, both ways. **Given** no sort chosen, **Then** the rows are oldest added first, in a stable order across pages.
6. **Given** a filter on a portal-wide listing that offers records as its choices, **When** it is opened, **Then** it offers the same records to a visitor and to a signed-in researcher (FS-010).

### US-13 — A user browses a dataset's, a project's or a contributor's samples — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader opens a dataset, a project, a person or an organisation and follows its Samples tab to the samples associated with it, one type's table at a time.

**Acceptance scenarios**

1. **Given** a dataset, a project, a person or an organisation, **When** its page is opened by someone it opens for, **Then** it carries a Samples tab, after any Projects or Datasets tab and before its Measurements tab (FS-014). **Given** someone the record's page refuses, **When** they request the tab's address, **Then** they get the same "not found".
2. **Given** a Samples tab, **When** it is opened, **Then** it shows one sample type's table at a time, the most numerous first, with a tab for each registered sample type and its count. The chosen type is part of the address, so a link opens the same table, and an address naming a type that is not registered answers "not found".
3. **Given** a dataset, **When** its Samples tab is opened, **Then** it lists the samples that belong to the dataset, and not a sample of another dataset that this dataset's measurements were made on.
4. **Given** a project, **When** its Samples tab is opened, **Then** it lists the samples in the project's datasets that the viewer may see. **Given** a project whose samples the viewer may not see, **Then** the tab says the same as for a project with none.
5. **Given** a person, **When** their Samples tab is opened, **Then** it lists the samples they are credited on and every sample in a dataset or project they are credited on. **Given** an organisation, **Then** it also lists every sample in the projects it owns. An organisation does not list what its members are credited on.
6. **Given** a person viewing their own Samples tab, **When** it is opened, **Then** it lists their samples that they may see, unpublished and private ones included. **Given** anyone else, or any viewer of an organisation's tab, **Then** it lists only samples whose dataset is public and published, and its filters offer public records only (FS-010). Where the dataset sits in a private project is FS-008 US-18.
7. **Given** a public dataset that is not published, **When** a visitor opens it, **Then** it offers them no Samples tab, the tab's address answers "not found", and its overview shows them no sample count. **Given** a member of its team, **Then** the tab and the count are there.
8. **Given** a dataset's or project's overview that counts its samples, **When** the count is followed, **Then** it leads to the Samples tab, and the tab lists as many as the overview counted for the same viewer.
9. **Given** a type's table on a tab, **When** it is searched, filtered or sorted, **Then** it behaves as on the type's portal-wide listing within the page's own samples, and its filters offer only what fits who the list is for (FS-010).
10. **Given** a sample associated with the page's record in more than one way, **When** the tab is opened, **Then** it is listed once.
11. **Given** samples of a type that is no longer registered, **When** the tab is opened, **Then** they are listed in a table of the fields every sample has, after the registered types.
12. **Given** a tab's table of 100 rows and one of 10, **When** each is loaded, **Then** both issue the same number of queries.
13. **Given** a dataset's Samples tab and a person who may import into the dataset, **When** the tab is opened, **Then** it offers Import for the shown type (FS-018).
14. **Given** the Samples tab of a project, a person or an organisation, **When** a row is read, **Then** it carries the listings' dataset icon, unlabelled, linking to the dataset where the dataset is not private; the row does not name the dataset.

### US-14 — A developer's registered sample type is listed with no work — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a portal developer who registers a sample type, **When** the portal starts, **Then** the type has its own listing at `collections/samples/<slug>/`, named `<slug>-list`, and a table on every Samples tab, with no URL, template or menu written for it.
2. **Given** two registered types whose registrations declare different fields, **When** their listings open, **Then** each shows the columns its own registration produces. **Given** a type registered with no field declarations, **Then** its listing works with the framework's default columns.
3. **Given** a type whose registration names its own table class or filter set, **When** its listing or a tab shows it, **Then** that class is used unchanged, and the filters that list records as their choices are still limited to published records.
4. **Given** two registered types that would resolve to the same listing address, **When** the portal starts, **Then** it is refused with a message naming both.

## Behaviour

### The sample record

- `Sample` (`fairdm/core/sample/models.py`) is the polymorphic base every sample type inherits; registering a type and refusing a bare `Sample` are FS-015's. Beyond what every record carries (FS-007), it has `dataset` (required, `CASCADE`, reverse `samples`), `uuid` (prefix `s`), `local_id` (optional, at most 255 characters, not unique), `status`, the location fields `location`, `location_elevation` and `location_uncertainty` (FS-017), `contributors` (credits, FS-008) and `related`, the samples it is linked to through `SampleRelation`. Samples carry no creator and no material field. Its `Meta.ordering` is by `added`, with indexes on `modified` and the location.
- `Sample.objects` (`SampleManager`: the samples whose own dataset is public and published) and `Sample.all_objects` (every sample) are `PrefetchPolymorphicManager`s over `SampleQuerySet` (`fairdm/core/sample/managers.py`): `with_related()` (dataset, project, contributors and their roles), `with_metadata()` (descriptions, dates, identifiers), `with_keywords()`, `by_relationship()`, `get_descendants()` and `get_ancestors()`, beside `published()`, `released()`, `visible_to()` and `with_open_parents()` from `RecordVisibilityMixin` (`fairdm/core/managers.py`; who may see a sample is FS-008's rule) and the location queries from `LocatedQuerySet` (FS-017). Every method chains.
- Moving a sample to another dataset is refused when it would leave nobody to manage it (`RecordAccess.refuse_move_without_manager`, FS-008). No portal page moves a sample (FS-009).
- The sample record follows IGSN as its reference schema: a portal that registers IGSNs for its samples needs nothing the record does not hold. Validating an IGSN, and the sample's description, date and identifier types, are FS-007's.

### Status

- `status` is a `ConceptField` over FairDM's sample-status vocabulary (`SAMPLE_STATUS`, `https://w3id.org/fairdm/vocabularies/sample-status`), defaulting to its `unknown` concept (`SAMPLE_STATUS_UNKNOWN`). Its terms are available, in use, stored, destroyed and unknown. Any status may follow any other. The vocabulary is loaded by `sync_vocabularies` as part of setting up a portal, and a sample cannot be saved until it is (FS-007). Where a status is still shown by its concept's address instead of its label (https://github.com/FAIR-DM/fairdm/issues/849), US-2 is not built.
- The sample's page shows the status as a badge in the colour `status_variants` gives it (destroyed is the one warning) and, in the fact sheet, with what `status_meanings` says it means for re-examining the specimen. Both are attributes of the sample's `Overview` plugin, which a portal changes by subclassing it.

### Provenance

- `SampleRelation` links a `source` sample to a `target` sample with a `type`. The one type is `child_of`: the source is a subsample of the target. A relation to itself, the reverse of an existing one, and one that closes a loop through any number of samples are refused in `clean()` and in `save()`; the same link twice is refused by the `(source, target, type)` constraint. A relation is deleted with either sample.
- `get_children()` and `get_parents()` read direct links; `get_descendants(depth=None)` and `get_ancestors(depth=None)` delegate to `SampleQuerySet.get_descendants(sample, max_depth)` and `get_ancestors(sample, max_depth)`, the one implementation of the walk. `get_related_samples()` and `get_all_relationships()` read links in either direction.
- Links are made in the administration interface, an import (FS-018) or the API (FS-020). No portal page edits them.

### Administration

- `SampleParentAdmin` is registered for `Sample`: it lists every sample with its name, dataset, status, type, location, added and modified, filters by type, dataset (`DatasetListFilter`, every dataset), status and date added, searches `name`, `local_id` and `uuid`, and asks which registered type to add. `SampleChildAdmin` is the base each type's administration page uses: the same list, `uuid`, `added` and `modified` read-only, every dataset offered, and editors on the sample's own page for its descriptions, dates and identifiers (each capped at its vocabulary's number of types), its credits and its links to other samples, as the source.

### The sample's page

- The overview is the `Overview` plugin in `fairdm/core/sample/plugins.py`, a `TypedOverviewPlugin` drawn from `sample/sample_overview.html` on the shared page (FS-009). A sample type's own template, its type badge and the dialog it opens are FS-015's. `OverviewRedirect` sends the old `overview/` address to the sample's own, and `CitationFile` serves its citation downloads (FS-019).
- The page's blocks beyond the shared ones: `overview.properties` (empty, for a type's own fields), `overview.notes` (the description of type other), `overview.history`, `overview.measurements` and, in the side column, `overview.location` (FS-017) and `overview.samples` (related samples). Notices: destroyed, and, for the team, that the dataset has not released the sample yet.
- `lifecycle` lists the steps the history joins, each as its date type, the contributor role that performs it, the description type that explains it and its label: created, collected, prepared, archived, returned, restored and destroyed. `get_timeline()` (FS-009) puts the dated steps in date order.
- `get_measurements()` reads the measurements made on the sample that the viewer may see (`Measurement.objects.filter(sample=...).visible_to(user)`), most recent first, up to `measurements_shown` (30); `get_measurement_types()` counts them by type for the buttons. `get_related_samples()` reads parents and subsamples through `visible_to()` and counts the rest as `hidden`. The Measurements figure and the Related samples figure lead to their panels; the Measurements panel's link leads to the sample's Measurements tab (`sample:measurements`, FS-014).
- The page opens for whoever `Sample.objects.visible_to(user)` admits, through the check `TypedOverviewPlugin` builds from `base_model`; anyone else gets 404 (FS-008).

### Editing and deleting a sample

- A sample is edited and deleted through the six pages every record shares (FS-009). Its details page offers the fields of the form its registered type creates samples with, less `dataset`, so a sample's local ID, status and location are changed there. The pages require `sample.change_sample` or `sample.delete_sample`, which a dataset's team holds on its samples through its contribution level (FS-008).
- `Measurement.sample` is `on_delete=RESTRICT`: deleting a sample on its own is refused while any measurement, in any dataset, names it, and the delete page says so (`protected_kind` "measurements", naming only measurements the viewer may see). A sample deleted with the measurements made on it in one operation, as when their dataset is deleted, goes. The same restriction refuses deleting a dataset whose sample another dataset measures (FS-012). Nothing else refuses deleting a sample.
- A sample of a published dataset cannot be deleted, on its delete page, through the API or in the administration interface (FS-016 US-8). Today nothing refuses it: `DeleteRecord` reads no `published` flag (https://github.com/FAIR-DM/fairdm/issues/913).
- Deleting a sample deletes its descriptions, dates and identifiers (FS-007), its credits and its `SampleRelation` rows. After the deletion the person lands on its dataset, or on the dataset list when they may not open the dataset (FS-009).

### Adding a sample

- A dataset's page and its Samples tab offer **Add a sample** to a person who may change the dataset, while it is not published. `ChooseSampleType` at `add-sample/` under the dataset asks which registered type to add and goes straight to its form when the portal registers one; `AddSample` at `add-sample/<type>/` is the form the type's registration creates records with, less the `dataset` field, on a sample already in the dataset, so the model is validated there. A valid sample is saved and its page opens with a message that it was added; a refused value saves nothing and the form keeps what was entered. Both pages answer as the editing pages do (`RecordEditingPage.verdict`): 404 to someone who may not see the dataset, a sign-in for a visitor and 403 for a signed-in person who may not change it, and 403 for everyone once the dataset is published. Samples also reach a portal through the administration interface, an import into a dataset (FS-018) or the API (FS-020).

### Where samples are listed

- **One type across the portal**: `DataTableView` (`fairdm/contrib/collections/views.py`) mounts one listing per registered sample type at `collections/samples/<slug>/`, named `<slug>-list`, refusing two types that resolve to the same address (`ImproperlyConfigured`). It lists the same samples to every viewer. Which records a visitor may see is FS-008's release rule: a sample is listed when its dataset is public and published, whatever its project, as on every other page (FS-008 US-18). Today, until https://github.com/FAIR-DM/fairdm/issues/913, it lists `published().outside_private_projects().with_related()`, which reads the dataset's `published` flag and the project's visibility, not the dataset's own visibility. Its table is the type's registered table class (`SampleTable` in `fairdm/contrib/collections/tables.py` by default: the dataset icon pinned first, linked unless the dataset is private, then the name linked to the sample, latitude and longitude, default order `("added", "id")`), less bookkeeping columns, 100 rows a page (`FairDMTableView`). Its filter set is the type's own with `PublishedChoicesMixin` applied (FS-010). The row of type tabs is `<c-list.type-tabs>` from `get_listing_entries()`: every registered sample type with its count of listed samples, most first, then by name. The template is `collections/listing.html`, with the export menu in the toolbar (`RecordExportMixin`, FS-018).
- **Under a dataset, a project or a contributor**: `Samples`, a `RecordsTab` (`fairdm/contrib/collections/plugins.py`) registered on `Dataset`, `Project` and `Contributor` at `samples/` and `samples/<type>/` (order 300), drawn by `record_lists/records.html`. `scope()` gives the page's samples (`dataset`, `dataset__project`, or `Contributor.get_associated_records(Sample)`), `visible_records()` narrows them with `visible_to()` for the viewer (`viewer()` is `None` on a contributor's page unless a person views their own), and `type_counts()` and `all_types()` give the type tabs: every registered type, a type with none here at 0, then the records of types no longer registered in a table of the base fields (`FallbackType`). The tab is offered by `records_are_offered()`: a dataset's when the viewer may see its records (`dataset_records_visible`), a project's when the project opens, a contributor's always; anyone else gets 404. `scope_filters()` sets each record filter's scope and drops the dataset filter on a dataset's own tab (FS-010). Rows are ordered with the primary key last (`StableOrderData`), 50 a page. A dataset's tab offers Import to a person holding `dataset.import_data` (FS-018).
- Every Samples tab, a dataset's own included, uses the type's own table, so each row carries the table's dataset icon, linked when the dataset is not private, and does not name the dataset. That icon is the intended form on a project's or contributor's tab (decided 2026-12-16). `type_rows()` also annotates each row with `dataset_open`, whether the viewer may open its dataset, which the table does not read.
- **On a sample's page**: its Measurements panel and its Measurements tab list the measurements made on it (US-7; the tab is FS-014's).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **On a project's or contributor's tab a row shows its dataset as the listings' unlabelled icon link** (decided 2026-12-16), the same table the portal's listing of the type draws, rather than naming the dataset.
- **A sample's status says where the physical specimen is**, from a vocabulary of custody states FairDM publishes, defaulting to unknown, with no restriction on moving between states. Statuses from the data-collection vocabulary used before were migrated to unknown rather than mapped.
- **IGSN is the reference schema because it is generic**, which keeps the record neutral between sciences. No material field and no relationship types beyond one sample coming from another: both would need a vocabulary spanning every science.
- **There is one walk of a sample's provenance**, in the queryset, and the model's helpers delegate to it.
- **Loading samples costs a number of queries that does not grow with them**, stated as that guarantee rather than as a percentage against a naive baseline.
- **A published dataset's samples cannot be deleted** (ruled 2026-12-16): they are removed only through a takedown request, as the dataset is (FS-016).
- **A sample type's listing shows the same records to every viewer**: its own dataset's publication decides, never the dataset of a record it points at, and a row never links to a record the viewer cannot read. A researcher's own unpublished samples are on their dataset's page, not in a listing.
- **Listings are addressed apart from records** (`collections/samples/<slug>/`) and named like the portal's other lists (`<slug>-list`). Their order is declared on the table, and moving between types carries no search across.
- **A record's Samples tab is one plugin registered on a dataset, a project and a contributor**, listing one type at a time with the type in the address. Credit flows down from a project to its datasets and from a dataset to its samples, and nowhere else.
- **No access means no access**: a viewer who may not see a public, unpublished dataset's records gets no Samples tab and no sample count (ruled 2026-11-03).
- **A sample that measurements were made on cannot be deleted on its own**, so another team's results are never left without the specimen they describe.

- **A published dataset takes no new sample** (decided 2027-01-02): a sample added to a published dataset is released the moment it is saved, so the page is refused to everyone once the dataset is published, as an import is (FS-016).

## Out of scope

- What every record carries, including a sample's descriptions, dates and identifiers, IGSN validation, the portal ID and its permalink, and keywords: FS-007.
- Who may see, change or delete a sample, crediting people on it and the release rule a listing and a sample's page follow: FS-008. Publishing a dataset, what it releases, and protecting a published dataset's samples from deletion: FS-016.
- The shared page layout, the editing and delete pages and the delete page's wording: FS-009. Searching, sorting and filtering lists in general, and the header search: FS-010.
- The dataset a sample belongs to, its page and its own delete rules: FS-012. Measurements, the measurement listings and tabs, and a sample's Measurements tab: FS-014.
- Defining and registering a sample type, refusing a bare sample, the inherited form and filter mixins, the generated table and filter set, a type's own template and type badge, its declared search fields and its place in the navigation: FS-015.
- Storing and finding a sample's location, and the map on its page: FS-017. Importing and exporting samples: FS-018. Its citation and metadata formats: FS-019. Samples through the API: FS-020. Development data: FS-024.
- Registering IGSNs with an issuing agency; a material field; relationship types other than a sample having come from another.

## Code

- `fairdm/core/sample/models.py` (`Sample`, `SampleRelation`), `fairdm/core/dataset/receivers.py` (`refuse_base_record`), `fairdm/core/sample/managers.py` (`SampleQuerySet`), `fairdm/core/managers.py` (`RecordVisibilityMixin`), `fairdm/core/vocabularies.py` (`SAMPLE_STATUS`, `SAMPLE_STATUS_DESTROYED`, `SAMPLE_STATUS_UNKNOWN`)
- `fairdm/core/sample/admin.py` (`SampleParentAdmin`, `SampleChildAdmin`, `DatasetListFilter`, the inlines)
- `fairdm/core/sample/plugins.py` (`Overview`, `OverviewRedirect`), `fairdm/core/sample/templates/sample/sample_overview.html`, `fairdm/core/sample/urls.py`, `fairdm/core/plugins.py` (`TypedOverviewPlugin`)
- `fairdm/core/sample/filters.py` (`SampleFilterMixin`, `SampleFilter`)
- `fairdm/core/editing.py` (`DeleteRecord`), `fairdm/core/measurement/models.py` (`Measurement.sample`)
- `fairdm/core/sample/adding.py` (`ChooseSampleType`, `AddSample`, `add_sample_url`), `fairdm/core/sample/templates/sample/add_sample_types.html`
- `fairdm/contrib/collections/views.py` (`DataTableView`), `tables.py` (`BaseTable`, `SampleTable`), `plugins.py` (`RecordsTab`, `Samples`, `type_counts`, `all_types`, `type_rows`, `FallbackType`, `records_are_offered`), `fairdm/contrib/collections/templates/collections/listing.html`, `fairdm/templates/record_lists/records.html`, `fairdm/templates/cotton/list/type_tabs.html`; `fairdm/contrib/contributors/models.py` (`get_associated_records`)
- Tests: `tests/test_core/test_sample/` (`test_adding.py`), `tests/test_contrib/test_collections/`, `tests/test_core/test_editing.py` (`TestDeleteRecord`)
- Docs: `docs/users/samples/` (`sample.md`, `samples.md`, `edit-details.md`, `delete-a-sample.md`), `docs/users/collections.md`, `docs/users/datasets/browse-samples-and-measurements.md`, `docs/users/guides/samples.md`, `docs/framework/guides/records.md`, `docs/portal-developers/tutorial/4-add-your-records.md`, `fairdm/contrib/collections/README.md`
