# FS-012: Datasets

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G6 (Core records can be created and edited by hand through the portal), G12 (Private and public data sit side by side, controlled per object), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided)

A dataset is the unit a portal cites and distributes. It may sit in a project, and the samples and measurements of a piece of research are held in it. Beyond what every record carries (FS-007), a dataset carries a licence, the data publication that describes it, links to the other literature it relates to, a visibility that says whether its metadata may be read by anyone, and a separate flag that says whether its data has been published. A developer reads datasets through a default manager that leaves private ones out, loads them with their metadata in a bounded number of queries, and gives a portal FairDM's recommended licences with one command. On a portal, anyone browses the public datasets, a signed-in researcher registers one from its name, visibility, licence and project, and its page tells a reuser what it is, who made it, what it holds, when each step of its life happened and which publications relate to it, while its team sees what still stands between it and publication. A dataset's team edits and deletes it through the pages every record shares (FS-009). A published dataset cannot be deleted. An administrator finds and repairs datasets in the administration interface.

## User stories

### US-1 — A developer relies on what a dataset carries of its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a dataset created with no visibility stated, **When** it is read back, **Then** it is private. **Given** the visibility choices, **When** they are read, **Then** they are private and public and nothing else.
2. **Given** a dataset created with no licence chosen, in code, through the administration interface or from a fixture, **When** it is saved, **Then** it carries the licence `FAIRDM_DEFAULT_LICENSE` names, read when it is saved, or CC BY 4.0 when the portal names none.
3. **Given** a portal that holds no licence of the default's name, **When** a dataset is saved with no licence chosen, **Then** it is saved with no licence.
4. **Given** a dataset, **When** its `published` flag is read, **Then** it is unset until someone sets it, and it is independent of the dataset's visibility, which governs its metadata alone.
5. **Given** several datasets changed at different times, **When** they are read with no ordering stated, **Then** the most recently changed comes first.

### US-2 — A developer relates a dataset to the literature about it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a dataset, **When** a literature item is named as its data publication, **Then** it is recorded as the dataset's `reference`, and a dataset names at most one.
2. **Given** a dataset whose data publication is deleted, **When** the dataset is read, **Then** it survives with no data publication named.
3. **Given** a dataset, **When** a literature item is related to it under a relationship type, **Then** the item and the type are stored. The types offered are DataCite's relation types.
4. **Given** a dataset related to an item under one type, **When** the same item is related under another type, **Then** both relations are kept. **When** the same relation is recorded again, **Then** it is refused.
5. **Given** a dataset with related literature, **When** the dataset is deleted, **Then** its relations go with it and the literature items stay.

### US-3 — A developer reads datasets through a manager that leaves out private ones — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A developer writing a query that does not think about visibility gets no private dataset, and reaching one is an explicit choice a reader of the code can see.

**Acceptance scenarios**

1. **Given** a private and a public dataset, **When** datasets are read through `Dataset.objects`, **Then** only the public one is returned.
2. **Given** the same two datasets, **When** they are read through `Dataset.all_objects`, **Then** both are returned, and every condition applied to that route holds.
3. **Given** a query already narrowed through `Dataset.objects`, **When** its methods are read, **Then** none of them offers to add private datasets back.
4. **Given** a sample, a measurement or a description, date or identifier of a private dataset, **When** it follows its relation to the dataset, **Then** the dataset is reached. **Given** a project being deleted with the choice to delete its datasets too, **When** the deletion reaches its private datasets, **Then** they are reached and deleted with it (FS-011).
5. **Given** an administrator in the administration interface, **When** the list of datasets is shown, **Then** private datasets are in it.

### US-4 — A developer loads datasets and their metadata in a bounded number of queries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** datasets carrying many descriptions, dates, identifiers, contributions and keywords, **When** they are loaded with `with_metadata()`, **Then** the number of queries does not grow with the number of related records.
2. **Given** a page of datasets loaded with `with_list_data()`, **When** each is drawn as a card, **Then** its project, licence, keywords, descriptions and contributors are already loaded and its sample and measurement counts are annotated, so the datasets list's query count does not grow with the number of datasets.
3. **Given** a dataset, **When** it is asked whether it holds data, **Then** it answers in one query: not while it has no samples and no measurements, and yes once either is added.

### US-5 — A developer gives a portal the recommended licences — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a portal with no licences, **When** `seed_licenses` runs, **Then** CC0 1.0, CC BY 4.0 and CC BY-SA 4.0 exist, each with its text and address, and no NonCommercial or NoDerivatives licence is created.
2. **Given** a portal on which `seed_licenses` has run, **When** it runs again, **Then** nothing changes, including a licence the portal has edited under one of those names.
3. **Given** a portal that offers other licences as well, **When** `seed_licenses` runs, **Then** they are left as they are.
4. **Given** a portal being set up, **When** its setup runs `seed_licenses` after `migrate`, as it runs `sync_vocabularies` (FS-007), **Then** the recommended licences are offered. **Given** a portal on which `migrate` has run and `seed_licenses` has not, **Then** it holds no licence and a new dataset carries none.

### US-6 — A user finds a dataset in the datasets list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A visitor opens the datasets list to see what a portal holds, narrows it by licence or project, and opens one.

**Acceptance scenarios**

1. **Given** datasets of both visibilities, **When** anyone opens the datasets list, signed in or not and whatever they hold on any record, **Then** it lists the public datasets, and no other. Where a public dataset sits in a private project is FS-008 US-18.
2. **Given** a public dataset, **When** it is published or unpublished, **Then** the list holds it either way.
3. **Given** a dataset in the list, **When** its card is read, **Then** it shows the dataset's name, its image or icon, its contributors, the name of its project unlinked, its abstract as plain text, its keywords as badges, its portal ID with a way to copy it, its licence and when it was last updated.
4. **Given** a published dataset in the list, **When** its card is read, **Then** it says it is published and counts its samples and measurements, in words where there are none. **Given** an unpublished one, **Then** its card says nothing about publication and counts nothing.
5. **Given** the datasets list, **When** its filters are opened, **Then** it filters by licence and by project, and the project filter offers public projects alone, to everyone.
6. **Given** a card, **When** it is selected, **Then** the dataset's page opens.

### US-7 — A user registers a dataset — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher registers a dataset from its name, whether its metadata is public, the licence its data will carry and, if it has one, the project it belongs to. They are credited on it from the moment it exists.

**Acceptance scenarios**

1. **Given** a visitor who is not signed in, **When** they open the create page, **Then** they are sent to sign in.
2. **Given** a signed-in researcher, **When** they open the create page, **Then** it asks for a name, a visibility, a licence and a project, and nothing else, with Public chosen, the portal's default licence chosen and no project.
3. **Given** a signed-in researcher, **When** they open the project field, **Then** it offers the projects they may edit and no others. **When** a submission names a project they may only view, **Then** it is refused.
4. **Given** a submission with no name, **When** it is saved, **Then** the page says what is wrong and no dataset is created.
5. **Given** a submission with no project, **When** it is saved, **Then** the dataset is created in no project.
6. **Given** a valid submission, **When** the dataset is created, **Then** the researcher is credited on it as Creator, ProjectMember and ContactPerson at the level that lets them manage it, the dataset records who created it, and the researcher lands on the dataset's page.

### US-8 — A user reads a dataset's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reuser opens a dataset and learns what it is, who made it and under which licence, whether its data is published, what it holds and how it grew, when each step of its life happened, how to cite it and which publications relate to it.

**Acceptance scenarios**

1. **Given** a dataset, **When** its page opens, **Then** its header carries a Dataset badge and one of Published, Unpublished or Private, names its creators, and gives as key facts its project where the viewer may see it (a public dataset in a private project: FS-011 US-12), its licence (a dash when none is chosen) and its DOI, linked.
2. **Given** a dataset, **When** its figures are read, **Then** they count its contributors, leading to its Contributors tab, and its related publications, leading to its related publications panel. **Given** a viewer who may see its records, **Then** they also count its samples and measurements, each leading to its tab, and equal to what those tabs hold for that viewer.
3. **Given** a dataset with collection, submission, publication, availability and withdrawal dates, **When** its timeline is read, **Then** the collection period, the date it was added to the portal and those dates are listed in the order they happened, each as precisely as it was recorded.
4. **Given** a dataset with no Published date, **When** its timeline is read, **Then** it carries a publication step, still to come while its data is not public and done with no date once it is, placed before a withdrawal when there is one.
5. **Given** a dataset with a Withdrawn date, **When** anyone opens it, **Then** a notice says it was withdrawn and is kept so existing citations still resolve, and the withdrawal ends its timeline.
6. **Given** a dataset holding samples or measurements and a viewer who may see them, **When** its page opens, **Then** it shows its records by type as bars, samples and measurements apart, and once they span more than one month, a chart of how many there were over time. A type the portal no longer registers is left out and the page still renders.
7. **Given** a dataset with related publications, **When** its related publications panel is read, **Then** each is worded from the publication's side ("Describes this dataset"), the relations a reuser cares about most come first, and each shows its year and links to its DOI where it has one. **Given** none, **Then** the panel says so.
8. **Given** a dataset in a project the viewer may see, **When** its fact sheet is read, **Then** it names the project, links it and counts the project's other datasets the viewer may open, then the licence and when the dataset was last updated. **Given** a project the viewer may not see, **Then** the project is neither named nor linked anywhere on the page.
9. **Given** a dataset with a data publication, **When** its citation is read in the Metadata viewer, **Then** it is the data publication's citation, with a note to cite that rather than the page. **Given** none, **Then** it is built from the creators credited in the citation and the dataset's name, with the year of its Published date, else its Available date, else the year it was added, pointing at its DOI or, with none, its permalink.
10. **Given** any dataset, **When** its page is rendered, **Then** the page head carries a schema.org `Dataset` description that names the variables its sample and measurement types record, without values, for a viewer who may see its records, and names none for anyone else.
11. **Given** a dataset holding no samples or measurements, **When** someone who may change it opens its page, **Then** a panel says it holds nothing yet, with a way to import data where they may import. **When** anyone else who may see its records opens it, **Then** the panel says nothing has been added yet. Neither draws an empty chart.
12. **Given** a private dataset, **When** someone who may change it opens its page, **Then** a notice above the header says it is private, with a way to change its visibility.
13. **Given** a private dataset, **When** someone who may not see it opens its address, **Then** the portal answers as for a dataset that does not exist.

### US-9 — A user reads a dataset whose data is not published yet — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A visitor finds a public dataset that is still being worked on. They can read what it is about, and are told its records open once it is published.

**Acceptance scenarios**

1. **Given** a public dataset that is not published, **When** a visitor opens it, **Then** they read its descriptions, a notice says its data has not been published yet and its records open to everyone once it is, and they see no sample or measurement figures, no records by type, no growth chart and no map.
2. **Given** the same dataset, **When** a member of its team opens it, **Then** they see the figures and the charts, and the notice says anyone can read the description while the records stay hidden until it is published.
3. **Given** a published, public dataset, **When** anyone opens it, **Then** no notice about publication is shown.

### US-10 — A user on a dataset's team sees what stands between it and publication — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a dataset whose data is not public, **When** someone who may change it opens its page, **Then** the side column opens with "Ready to publish?": ten items, seven required and three recommended, each marked done or not, with how many required items are missing.
2. **Given** the checklist, **When** it is read, **Then** the required items are an abstract, a methods description, at least one creator credited, someone named as the contact, a licence, samples or measurements held, and the collection period recorded; the recommended items are keywords, a related publication linked, and the dataset being public.
3. **Given** a missing item that a page of the portal fixes, **When** it is followed, **Then** it leads there: the descriptions page, the details page, the key dates page or the keywords page. Items with no such page carry no link.
4. **Given** a private dataset that has every required item, **When** the checklist is read, **Then** it says everything required is in place, because publishing makes a dataset public.
5. **Given** the checklist, **When** its foot is read, **Then** a Publish control stands beneath it, shown as not available yet.
6. **Given** a dataset whose data is public, or a viewer who may not change it, **When** the page opens, **Then** no checklist is shown.

### US-11 — A user on a dataset's team corrects its details — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** someone who may manage a dataset, **When** they open its details page, **Then** it offers its image, name, project, licence, data publication and visibility, with their current values.
2. **Given** someone who may change a dataset and not manage it, **When** they open its details page, **Then** it offers the same fields less its visibility and project. **When** they save, **Then** neither changes.
3. **Given** the details page, **When** its project field is opened, **Then** it offers the projects the person may edit, as on the create page.
4. **Given** the details page, **When** a data publication is chosen from the portal's literature and saved, **Then** the dataset's page cites it.
5. **Given** the details page, **When** the name is cleared and saved, **Then** nothing is saved and the field says what is wrong.

### US-12 — A user on a dataset's team deletes it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher removes a dataset they set up by mistake. Before confirming, they are told how many samples and measurements of each type go with it.

**Acceptance scenarios**

1. **Given** a dataset holding samples and measurements, **When** someone who may delete it opens its delete page, **Then** it lists what goes with it as counts by type, each sample and measurement type on a line of its own. **Given** a dataset holding none, **Then** it lists none.
2. **Given** a deletion confirmed, **When** it completes, **Then** the dataset, its samples, their measurements and its measurements are gone, the counts shown match what was removed, and the person lands on the datasets list.
3. **Given** a dataset whose measurements were made on a sample of another dataset, **When** it is deleted, **Then** that sample stays.
4. **Given** a dataset with a sample that a measurement in another dataset was made on, **When** someone opens its delete page or confirms its deletion, **Then** it is refused, the page says that measurements stop it, and nothing is deleted.
5. **Given** a public dataset that is not published, **When** its deletion is confirmed, **Then** it is deleted: being public does not stop it.

### US-13 — A user cannot delete a published dataset — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1009

Issue: https://github.com/FAIR-DM/fairdm/issues/884

Once a dataset is published, others may cite it and reuse its data, so it is not removed.

**Acceptance scenarios**

1. **Given** a published dataset, **When** someone who may delete it opens its delete page, **Then** the page says that a published dataset cannot be deleted and offers no way to confirm.
2. **Given** a dataset published after its delete page was opened, **When** the deletion is confirmed, **Then** nothing is deleted and the page says why.
3. **Given** an unpublished dataset, **When** its deletion is confirmed, **Then** it is deleted as in US-12.
4. **Given** a published dataset, public or private, **When** it is deleted through the REST API (FS-020 US-9), the administration interface, or the deletion of the project that holds it, **Then** it is refused, and the dataset and everything it holds stay.
5. **Given** a project that holds a published dataset, **When** someone who may delete the project opens its delete page, **Then** the page says the published datasets stop the deletion, names those the person may see, counts the rest and offers no way to confirm.

### US-14 — An administrator finds and repairs datasets in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A portal administrator repairs what went wrong elsewhere: they find a dataset by its name, its portal ID, one of its identifiers or its project, and correct its metadata on one page.

**Acceptance scenarios**

1. **Given** the list of datasets, **When** a term matching a dataset's name, its portal ID, an identifier it carries or its project's name is searched, **Then** that dataset is found. **When** the project, licence, visibility or published filter is applied, **Then** only datasets matching it remain.
2. **Given** the list of datasets, **When** it is shown, **Then** each row says when the dataset was added and changed, whether it holds data, whether it has an abstract and a DOI, and whether it is published, without a query per row for the abstract and the DOI.
3. **Given** a dataset open for editing, **When** a description, a date and an identifier are added on its page and saved, **Then** all three are kept, each editor offers no more rows than its vocabulary has types, and a collection end before the collection start is refused.
4. **Given** a dataset open for editing, **When** it is shown, **Then** its portal ID and its dates of creation and change cannot be changed, and its project and data publication are chosen by searching.
5. **Given** a dataset carrying a DOI, **When** its licence is changed and saved, **Then** the administrator is warned that metadata published under the old licence may need updating elsewhere.
6. **Given** the actions offered on the list, **When** they are read, **Then** none changes the visibility of several datasets at once.

### US-15 — A user reads a dataset's statistics

Issue: https://github.com/FAIR-DM/fairdm/issues/406

A reader deciding whether to reuse a dataset wants to see, field by field, what its samples and measurements hold.

**Acceptance scenarios**

1. **Given** a dataset, **When** anyone who may open it opens its Statistics tab, **Then** it gives per-field summaries of its samples and measurements, such as count, range, mean, share missing and distribution.
2. **Given** a dataset with records the viewer may not see, **When** they read the tab, **Then** every figure is taken only over records they may see.
3. **Given** a reader who wants one field plotted against another, or the dataset's views, downloads or citations, **When** they read the tab, **Then** none is offered: those are left to an addon.

## Behaviour

### The dataset record

- `Dataset` (`fairdm/core/dataset/models.py`) adds to what every record carries (FS-007): `visibility` (`Visibility`, private or public, default private), `published` (a boolean, default unset, "Set in the Django admin"), `project` (optional), `license` (a `LicenseField`, optional), `reference` (the data publication, a one-to-one to `literature.Item`, `SET_NULL`), `related_literature` (many-to-many to `literature.Item` through `DatasetLiteratureRelation`) and `created_by` (FS-007). Its portal ID starts with `d`. `Meta.ordering` is `["-modified"]`.
- `visibility` governs who may read the dataset's metadata and `published` whether its data is released; who may see what, `open_to_everyone` and `data_is_public` are FS-008's rules, and setting `published` is FS-016's. Only the administration interface writes `published`: the forms leave it out and the API reads it only.
- `license` defaults to `get_default_license_pk`, which reads `FAIRDM_DEFAULT_LICENSE` (default "CC BY 4.0") each time a dataset is saved without a licence and returns `None` when the portal holds no licence of that name. `DatasetForm` pre-selects the same licence.
- `DatasetLiteratureRelation` links a dataset (reverse `literature_relations`) to a literature item under a `relationship_type` from `DATACITE_RELATIONSHIP_TYPES` (DataCite 4.4), unique per dataset, item and type, indexed on the type. Relations are added in code; no page of the portal adds one, and the checklist's related-publication item carries no link.
- `has_data` is a cached property answering in one query whether any sample or measurement is in the dataset.
- `Dataset.clean()` refuses moving a dataset to another project when that would leave nobody able to manage it (FS-008).

### Reading datasets

- `objects = DatasetManager()` is declared first, so it is the default manager, and excludes private datasets. `all_objects = DatasetQuerySet.as_manager()` returns every dataset. No queryset method widens a narrowed query. Following a relation to a dataset, or a deletion that reaches one, uses the base manager, `prefetch_manager`, which sees every dataset (FS-007). A project's `datasets` is built on the default manager's class, so it leaves private datasets out; code that needs every dataset of a project reads `Dataset.all_objects.filter(project=…)`.
- `DatasetQuerySet` offers `get_visible()` (public datasets; today also outside private projects, which FS-008 US-17 removes), `outside_private_projects()`, `visible_to(user)` (FS-008), `published()` (FS-016), `with_related()`, `with_contributors()`, `with_list_data()` (the list's card data and `sample_count` and `measurement_count` annotations) and `with_metadata()` (descriptions, dates, identifiers, contributors and keywords).

### Licences

- `seed_licenses` (`fairdm/management/commands/seed_licenses.py`) creates the licences in `RECOMMENDED_LICENSE_NAMES` (CC0 1.0, CC BY 4.0, CC BY-SA 4.0) with `get_or_create` on the licence name, reading their text and address from `django-content-license`'s own fixture, and leaves alone a licence already recorded under one of those names. Running it is a required step of every portal's setup, after `migrate`, as `sync_vocabularies` is (FS-007); neither `migrate` nor the base image's start sequence runs it, and the portal tutorial runs it after `migrate` and `sync_vocabularies`. A portal adds any other licence it wants itself.

### The datasets list

- `DatasetListView` at `datasets/` (`dataset-list`) lists `Dataset.objects` through `with_list_data()`, and today only those outside private projects (FS-008 US-18, https://github.com/FAIR-DM/fairdm/issues/913), as cards (`<c-dataset.card>`, `fairdm/core/dataset/templates/cotton/dataset/card.html`), one column wide, with the filters in a panel that slides in from the end. Whether a dataset is published does not change which datasets it lists. A person's levels do not add private datasets to it.
- `DatasetFilter` searches the name, portal ID, identifiers, descriptions and keywords, sorts by date created, last update and name, and filters by licence and project (a `RecordMultipleFilter` at public scope). How lists search, sort and filter is FS-010's.

### Creating a dataset

- `DatasetCreateView` at `datasets/create/` (`dataset-create`) needs a signed-in person and uses `DatasetCreateForm` (`name`, `project`, `license`, `visibility`), passing it the request. The project field is a `ProjectChoiceField` at `edit` scope over the projects the person holds the edit level on, none for a visitor who is not signed in. `visibility` is drawn as a choice with Public pre-selected, while the model's own default stays private.
- On save the view sets `created_by` and calls `Crediting.make_creator` with Creator, ProjectMember and ContactPerson, which lists the person at the manage level, or does nothing for a superuser (FS-008). The person lands on the dataset's page. The project page's Add dataset and the dashboard lead to this page with no project chosen.

### The dataset's page

- The dataset's `Overview` plugin (`fairdm/core/dataset/plugins.py`) draws `dataset/dataset_detail.html`, which extends the shared page (FS-009). Its check, `dataset_is_visible`, opens a dataset that is `open_to_everyone` to anyone and otherwise needs `dataset.view_dataset`; anyone else gets "not found". `dataset_records_visible` decides whether the viewer is offered the dataset's records: its counts, charts, map and Samples and Measurements tabs (FS-013, FS-014).
- The dataset's own blocks: `overview.about` (descriptions), `overview.lifecycle` (the timeline from `get_lifecycle`), `overview.data` (the empty-dataset panel), `overview.charts` (records by type and the growth chart), `overview.map` (FS-017), `overview.activity` (FS-009) and, in the side column, `overview.publications` (from `get_literature`). It also fills `overview.badges`, `overview.facts`, `overview.readiness`, `overview.notices` and `overview.figures`.
- Samples and measurements are counted through `visible_to`, so the figures equal the tabs. `get_record_types` lists the registered types the dataset holds, largest first, with each type's kind, label and field labels; a type the registry no longer holds is left out. It feeds the figures, the checklist and the schema.org `variableMeasured`.
- `get_access` names the state Private, Unpublished (public, data not public) or Published (`data_is_public`). Notices: Private for someone who may change it, with Change visibility; Unpublished, worded for the team or for a visitor; Withdrawn when a Withdrawn date is recorded.
- `get_citation_details` cites the data publication when `reference` is set, else builds the citation from the creators whose credit is `in_citation`, the Published, Available or added year, and the DOI or the permalink. The Metadata viewer and the formats are FS-019's.
- `get_readiness` builds the checklist for someone who holds `dataset.change_dataset` while `data_is_public` is false. The Publish control beneath it is `<c-actions.pending>` (FS-016).
- `get_project_info` names the project only where `project_is_visible` (a private project is to be named and linked, FS-011 US-12), and counts the project's other datasets the viewer may open (all of them for someone who may change the project).
- A dataset has no Statistics tab (US-15, https://github.com/FAIR-DM/fairdm/issues/406).

### Editing and deleting a dataset

- A dataset is edited through the shared editing pages (FS-009). `EditDetails` uses `DatasetForm` (`image`, `name`, `project`, `license`, `reference`, `visibility`; `reference` a `PublicationChoiceField`, `visibility` a choice of Private and Public). `DatasetForm.manager_only_fields` are `visibility` and `project`, which `ManagerOnlyFieldsMixin` leaves out for someone who may not manage the dataset (FS-008). A published dataset cannot be made private (FS-016 US-7); today nothing refuses it.
- `DeleteRecord` lists what goes with a dataset as counts by record type (`related_objects_summary`) and lands on `dataset-list`. Deleting a dataset deletes its samples and measurements and its descriptions, dates, identifiers and literature relations; a sample of another dataset that its measurements name stays. It is refused while a measurement in another dataset names one of its samples (`Measurement.sample` is `on_delete=RESTRICT`, FS-013).
- A published dataset cannot be deleted. Removing one means unpublishing it first, which is FS-016's. On `main` this is not built: `DeleteRecord` does not read `published`, so a published dataset is deleted like any other (https://github.com/FAIR-DM/fairdm/issues/884).
- A dataset in a project is kept when the project is deleted, no longer in any project, unless the person deleting the project chooses to delete its datasets too; that choice is refused if any of them is published (FS-011 US-11). On `main` a dataset is deleted with its project, which is refused while any of the project's datasets is public.

### Administration

- `DatasetAdmin` (`fairdm/core/dataset/admin.py`) reads `Dataset.all_objects`, annotated with whether each dataset has an abstract and a DOI. It searches `name`, `uuid`, `identifiers__value` and `project__name`, filters by project, licence, visibility and published, lists name, added, modified, `has_data`, abstract, DOI and published, and shows `uuid`, `added` and `modified` read-only. Its inlines (`DescriptionInline`, `DateInline`, `IdentifierInline`) are capped at the number of types each vocabulary has, and `DateInline` refuses a collection end before the start. `project` and `reference` are autocomplete fields, for which `ItemAdmin` registers the literature items. It declares no action of its own. Saving a changed licence on a dataset with a DOI shows a warning.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Private by default, with openness encouraged at every reasonable step** (ruled 2026-12-16, #764). A dataset created in code is private; the create page pre-selects Public, so a person who registers one is invited to share it.
- **`Dataset.objects` leaves private datasets out**, so code that forgets to ask exposes nothing. `Dataset.all_objects` is the explicit route, and no method widens a query already narrowed.
- **Visibility governs a dataset's metadata; publication governs its data.** Saying what one is working on belongs to the researcher; releasing data is a checked process (FS-016).
- **The create page asks for four things** (name, visibility, licence, project) through one declared form, and offers only projects the researcher may use.
- **A licence default applies however a dataset is created**, read from the portal's setting when the dataset is saved.
- **FairDM recommends three licences**, CC0 1.0, CC BY 4.0 and CC BY-SA 4.0, and seeds them with the `seed_licenses` command, a required step of setting up a portal (ruled 2026-12-16), not with a migration, because which licences a portal offers is its own choice. The NonCommercial and NoDerivatives licences fail the Open Definition and are not seeded.
- **The datasets list shows public datasets to everyone**, whether published or not, and whatever their project's visibility (FS-008, ruled 2026-12-16).
- **A visitor reads an unpublished dataset's description and nothing drawn from its records**: no counts, charts, map or variables.
- **"The dataset is public" is a recommended checklist item**, because publishing makes a dataset public.
- **A published dataset cannot be deleted** (ruled 2026-12-16). A public dataset that is not published can be, and the delete page says what goes with it. Removing a published dataset will mean unpublishing it first, through a takedown request the portal's data assessors review (FS-016).
- **The administration interface sees every dataset and never changes the visibility of several at once.**

## Out of scope

- What every record carries, including a dataset's descriptions, dates, identifiers, keywords, portal ID, permalink and creator, and what becomes of a dataset when its project is deleted: FS-007, FS-011.
- Credit, contributors, roles and levels on a dataset, who may see, change, manage or delete it, the fields only a manager is offered, and the release rule, under which a project's visibility has no bearing on its datasets: FS-008.
- The shared page anatomy, the editing pages and the delete page every record has, and recent activity: FS-009. How lists search, sort and filter, and the site search: FS-010.
- A project's page, its Add dataset and the rule that a project holding a public dataset cannot be deleted: FS-011. A dataset's Samples and Measurements tabs: FS-013 and FS-014.
- Publishing a dataset, the Publish action, what release means for a dataset's samples and measurements, and unpublishing a dataset through a takedown request the portal's data assessors review, so that it can then be deleted: FS-016.
- The map of a dataset's samples: FS-017. Importing into a dataset: FS-018. A dataset's citation formats, metadata formats and the Metadata viewer: FS-019. The REST API: FS-020. Dataset cards on the home page: FS-021. Development data: FS-024.
- Funding recorded against a dataset (#175), a visibility level between private and public (#168), revision history (#170), versions of a dataset, creating a dataset from a project with its project chosen in advance, and linking related publications from the portal's pages.

## Code

- `fairdm/core/dataset/models.py` (`Dataset`, `DatasetManager`, `DatasetQuerySet`, `DatasetLiteratureRelation`, `DATACITE_RELATIONSHIP_TYPES`, `get_default_license_pk`), `fairdm/utils/choices.py` (`Visibility`)
- `fairdm/management/commands/seed_licenses.py`; `FAIRDM_DEFAULT_LICENSE` in `fairdm/conf/settings/addons.py`
- `fairdm/core/dataset/views.py` (`DatasetCreateView`, `DatasetListView`), `fairdm/core/dataset/forms.py` (`DatasetForm`, `DatasetCreateForm`), `fairdm/core/dataset/filters.py` (`DatasetFilter`), `fairdm/core/dataset/urls.py`, `fairdm/core/forms.py` (`ManagerOnlyFieldsMixin`)
- `fairdm/core/dataset/plugins.py` (`Overview`, `dataset_is_visible`, `dataset_records_visible`), `fairdm/core/dataset/templates/dataset/dataset_detail.html`, `fairdm/core/dataset/templates/cotton/dataset/card.html`
- `fairdm/core/editing.py` (`EditDetails`, `DeleteRecord`), `fairdm/core/dataset/admin.py` (`DatasetAdmin`, `ItemAdmin`)
- Docs: `docs/framework/reference/dataset.md`, `docs/portal-developers/reference/management-commands.md`, `docs/users/datasets/`, and `docs/adr/0009-a-form-default-and-a-model-default-may-differ.md`, `0014-publication-is-a-separate-flag-from-visibility.md`, `0018-publication-is-a-queryset-method-not-a-default-manager.md`
