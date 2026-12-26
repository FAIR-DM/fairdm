# FS-016: Publishing a dataset

**Serves**: G13 (A dataset moves from working state to visible through a checked process), G12 (Private and public data sit side by side, controlled per object), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided), G19 (A dataset carries versions, so an earlier state of it stays retrievable and citable)

A dataset's description and its data are released separately. Its visibility says whether anyone may read what it is about (FS-012, FS-008). Publishing it makes it public and releases the samples and measurements it holds, so that others may cite and reuse them. From then on the dataset cannot be made private again, neither it nor any of its samples and measurements can be deleted (FS-012), and no import is offered on it, so a file can neither add to it nor change it (FS-018); only a granted takedown request unpublishes it. Today a portal administrator publishes a dataset by setting its `published` flag in the administration interface. No page of the portal sets or clears it, and the Publish control beneath a dataset's "Ready to publish?" checklist is shown as not available yet. A developer reads which datasets, samples and measurements are published through a queryset method, and visitors see a published dataset's records under the release rule (FS-008). Today marking a dataset published leaves its visibility as it was, and nothing refuses making a published dataset private, deleting its records or importing into it (US-7, US-8, FS-018 US-13). Declared and not built: a checked process in which a dataset's team asks for publication and a reviewer the portal nominates decides it; a takedown request, reviewed by the portal's data assessors, that unpublishes a dataset so that it can then be deleted; a report of what a dataset still lacks before a publication addon takes it to a publisher; and versions of a published dataset.

## User stories

### US-1 — A developer reads which datasets, samples and measurements are published — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A developer writing a query decides whether publication matters to it, and asks for published records by name.

**Acceptance scenarios**

1. **Given** a dataset created with no `published` value, in code, through the administration interface or from a fixture, **When** it is read back, **Then** it is not published. **Given** a portal upgraded from a version before the flag existed, **When** its migrations run, **Then** every existing dataset is unpublished.
2. **Given** datasets with and without the flag, **When** they are read through `Dataset.all_objects.published()`, **Then** those with the flag set are returned and no others. The method reads the flag alone; who may see a dataset is `visible_to` (FS-008).
3. **Given** samples and measurements in published and unpublished datasets, **When** they are read with `published()`, **Then** those whose own dataset is published are returned. **Given** a measurement in a published dataset made on a sample of an unpublished one, **Then** the measurement is returned: its own dataset decides, not its sample's.
4. **Given** `Sample.objects` and `Measurement.objects`, **When** they are read without `published()`, **Then** publication narrows nothing, so code that needs published records says so.

### US-2 — An administrator marks a dataset published — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A portal administrator marks a dataset published in the administration interface. It is the only place the flag is set, so releasing data is never a single click on a researcher's own page.

**Acceptance scenarios**

1. **Given** an administrator editing a dataset in the administration interface, **When** they mark it published and save, **Then** the value persists and is read back from the dataset.
2. **Given** a dataset that lacks required items on its "Ready to publish?" checklist, **When** an administrator marks it published, **Then** it is saved: setting the flag runs no completeness check, asks for no review and records no transition.
3. **Given** a member of a dataset's team, **When** they open every page of the portal that creates or edits it, **Then** none offers to publish or unpublish it. **When** they write the dataset through the API with a `published` value, **Then** the flag does not change (FS-020).

### US-3 — A visitor reads a dataset's samples and measurements once it is published — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A visitor finds a dataset whose description has interested them. Once it is published, they can open what it holds, wherever the portal shows samples and measurements.

**Acceptance scenarios**

1. **Given** a public dataset in no private project (in one: FS-008 US-18), **When** it is published, **Then** a visitor sees its samples and measurements: its figures, charts, map and Samples and Measurements tabs (FS-012 US-8), each record's own page (FS-013, FS-014), the portal-wide listings (FS-013, FS-014), the API (FS-020) and its records' metadata (FS-019).
2. **Given** a dataset that is not published, **When** a visitor looks for its samples and measurements anywhere in the portal, **Then** none is shown, counted, linked or offered among a filter's choices, and the visitor reads only the dataset's description where it is public (FS-012 US-9).
3. **Given** a published dataset that is private, **When** a visitor opens its page, its tabs, one of its records' pages or its records in the API, **Then** none of its samples and measurements is shown. The portal-wide listings are FS-008 US-18.
4. **Given** a published dataset whose records a visitor has browsed, **When** it is unpublished, **Then** its records leave every listing, page and count at the next request.
5. **Given** a measurement in a published dataset made on a sample of an unpublished dataset, **When** a visitor reads the measurement, **Then** it is shown, and the sample is neither named nor linked (FS-014).

### US-4 — A user on a dataset's team publishes it through a checked process

Issue: https://github.com/FAIR-DM/fairdm/issues/908

A researcher whose dataset is ready chooses Publish on its page. The portal checks the dataset against its "Ready to publish?" list, a reviewer the portal nominates looks at it, and once approved its data is released to everyone. The team can see each step the dataset went through.

**Acceptance scenarios**

1. **Given** a dataset whose data is not public, **When** someone who may manage it opens its page, **Then** Publish beneath its "Ready to publish?" checklist is available to them.
2. **Given** a dataset missing a required item on the checklist, **When** Publish is chosen, **Then** it is refused, and the page says which items are missing.
3. **Given** a dataset with every required item, **When** Publish is chosen, **Then** the dataset moves from working to in review, and the reviewers the portal nominates are told that it awaits them.
4. **Given** a dataset in review, **When** a reviewer approves it, **Then** it is published and public, and the outcome, who decided it and when are recorded against the dataset. **When** a reviewer returns it, **Then** it goes back to working, with the reviewer's reasons recorded and shown to its team.
5. **Given** a dataset that has moved between states, **When** someone responsible for it reads its history, **Then** each change of state is listed with who made it and when.

### US-5 — A user on a published dataset's team asks for it to be taken down

Issue: https://github.com/FAIR-DM/fairdm/issues/296

A published dataset cannot be deleted (FS-012 US-13). When one has to come down, for instance because it holds data that should never have been released, the person who deposited it asks for a takedown, and the portal's data assessors decide.

**Acceptance scenarios**

1. **Given** a published dataset, **When** its original author, or someone who may manage it, asks for it to be taken down and gives a reason, **Then** a takedown request is recorded against the dataset, and the dataset stays published while the request is open.
2. **Given** an open takedown request, **When** the portal's data assessors review it, **Then** they see the dataset, who asked, when, and the reason given.
3. **Given** a takedown request the data assessors approve, **When** the decision is recorded, **Then** the dataset is unpublished, and someone who may delete it can then delete it (FS-012 US-12).
4. **Given** a takedown request the data assessors refuse, **When** the decision is recorded, **Then** the dataset stays published, and the person who asked is told the decision and its reason.
5. **Given** a takedown request that has been decided, **When** the dataset's history is read, **Then** the request, the decision, who made it and when remain on record.

### US-6 — A developer learns what a dataset lacks before a publication addon submits it — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1026

Issue: https://github.com/FAIR-DM/fairdm/issues/909

A developer writing an addon that submits datasets to a data repository reads a dataset's DataCite metadata (FS-019). Before submitting, the addon asks FairDM what the dataset still lacks, so that a submission never fails at the repository for a gap the portal could have named.

**Acceptance scenarios**

1. **Given** a published dataset missing an element that a publisher's metadata schema requires, **When** an addon asks what it lacks, **Then** each missing element is reported against the dataset.
2. **Given** a published dataset that lacks nothing, **When** an addon asks, **Then** nothing is reported.
3. **Given** the developer documentation, **When** an addon's author reads it, **Then** it states what an addon may rely on: which formats it reads, what is reported missing, and where a DOI the publisher returns is recorded.

### US-7 — A user's published dataset is public and stays public

Issue: https://github.com/FAIR-DM/fairdm/issues/913

A dataset is published while its team still has it set to private. Publishing makes it public, and once it is published nobody on the team can quietly take it private again: others may already be citing it.

**Acceptance scenarios**

1. **Given** a private dataset, **When** it is marked published, in the administration interface or by any other route, **Then** it is saved public as well as published.
2. **Given** a published dataset, **When** someone who may manage it tries to make it private on its details page or through the REST API, **Then** it is refused with the reason, and it stays public.
3. **Given** a published dataset, **When** an administrator tries to save it private in the administration interface, **Then** it is refused with the reason.
4. **Given** a published dataset, **When** a takedown request for it is granted (US-5), **Then** it is unpublished, and its visibility can be changed again.

### US-8 — A user cannot delete a published dataset's samples and measurements

Issue: https://github.com/FAIR-DM/fairdm/issues/913

A researcher on a published dataset's team spots a sample they would rather not have released and tries to delete it. The portal refuses, because the dataset's citation refers to it, and tells them that a takedown request is the way to remove released data.

**Acceptance scenarios**

1. **Given** a sample or measurement of a published dataset, **When** someone who may delete it opens its delete page, **Then** the page says that a record of a published dataset cannot be deleted and offers no way to confirm. **When** the dataset is published after the page was opened and the deletion is confirmed, **Then** it is refused and the page says why.
2. **Given** the same record, **When** its deletion is requested through the REST API, **Then** it is refused with the reason, and the record stays.
3. **Given** the same record, **When** an administrator deletes it in the administration interface, on its own or among others with the delete-selected action, **Then** it is refused, and nothing is deleted.
4. **Given** a published dataset's past imports, **When** its team opens one, **Then** no Undo is offered, so nothing an import added is deleted by undoing it (FS-018 US-13).
5. **Given** a sample or measurement of a dataset that is not published, **When** someone who may delete it deletes it, **Then** it is deleted as before (FS-013, FS-014).
6. **Given** a published dataset whose records have to go, **When** its team wants them removed, **Then** the way offered is a takedown request (US-5).

## Behaviour

### The published flag

- `Dataset.published` (`fairdm/core/dataset/models.py`) is a boolean, unset by default and indexed. The migration that added it (`0012_dataset_published_alter_dataset_name`) left every existing dataset unpublished. It is a separate field from `visibility`, which governs the dataset's metadata (FS-012 US-1). `Dataset.data_is_public` reads both (FS-008).
- `DatasetAdmin` (`fairdm/core/dataset/admin.py`) shows the flag beside the dataset's visibility, lists it and filters by it (FS-012 US-14). Setting it runs no check, review or transition.
- `DatasetForm` and `DatasetCreateForm` leave the flag out, and `DatasetSerializer` returns it read only (FS-020), so the administration interface is the only place a person sets or clears it. Code may set it directly, as the development data does (`demo/seed/`).
- `record_published` (`fairdm/contrib/activity/receivers.py`) records that a dataset was published when it is created published or when the flag is set, and nothing on a later save (FS-009).

### Reading what is published

- `DatasetQuerySet.published()` returns the datasets whose flag is set. It is called on `Dataset.all_objects`, because the default manager leaves private datasets out (FS-012).
- `RecordVisibilityMixin.published()` (`fairdm/core/managers.py`), on the sample and measurement querysets, returns the records whose own dataset is published (`dataset__published`), never their sample's. `Sample.objects` and `Measurement.objects` are not narrowed by publication: `published()` is a queryset method, called where it is wanted (ADR 0018).

### What publishing releases

- Who may see a dataset's samples and measurements is the release rule, which is FS-008's: a record is released to everyone once its own dataset is public and published, whatever the dataset's project, on every page, list, count and filter choice, the portal-wide listings included (FS-008 US-17, US-18). FS-016 says what publishing changes under it.
- Publishing a dataset makes it public, wherever the flag is set, and a published dataset cannot be made private again on its details page, through the API or in the administration interface; only a granted takedown request (US-5) unpublishes it (US-7). A published dataset is therefore always public, and its records are released.
- A dataset that is not published releases no sample or measurement to anyone without a level on it: a visitor reads its description where it is public, and no figures, charts, map or variables drawn from its records (FS-012 US-9). Its team sees them (FS-008).
- Nothing caches what a listing holds, so unpublishing a dataset withdraws its records at the next request.
- **What the code does today, until https://github.com/FAIR-DM/fairdm/issues/913.** Setting the flag does not change the dataset's visibility: the administration interface saves a private dataset as published (`tests/test_core/test_dataset/test_admin.py`), and nothing refuses making a published dataset private. Most views release a record when its own dataset is public and published and no private project is above it (`released_to_everyone()`, `RecordVisibilityMixin.visible_to`, `Dataset.data_is_public`, `dataset_records_visible`), and `data_is_public` checks both fields because they are still set separately. The portal-wide listings test that the record's own dataset is published and that no private project is above it, without its visibility (`DataTableView.get_queryset`, FS-013, FS-014).
- "The dataset is public" is only a recommended item on the checklist (FS-012 US-10), because publishing makes the dataset public.

### Publishing from the dataset's page

- Publish stands beneath "Ready to publish?" on the dataset's page, drawn with `<c-actions.pending>`, disabled, for someone who may manage a dataset whose data is not public (`fairdm/core/dataset/templates/dataset/dataset_detail.html`; FS-012 US-10). The checklist it will check is FS-012's.
- `dataset.can_publish` is declared in `Dataset.Meta.permissions`, held at the manage level (`fairdm/contrib/contributors/access.py`) and by the Data Curator across the portal (`fairdm/portal_roles.py`). Nothing a person can reach checks it: `DatasetPublishConfirm` (`fairdm/contrib/import_export/views.py`), an older publish confirmation, is routed nowhere (https://github.com/FAIR-DM/fairdm/issues/347, https://github.com/FAIR-DM/fairdm/issues/616).
- The checked process (US-4) is not built. It gives a dataset states from working through review to published, checks the required items at the move to review, has a reviewer the portal nominates decide, and keeps the history of each change. No portal role reviews datasets yet (FS-003); one ships when the process does.

### Deleting and taking down a published dataset

- A published dataset cannot be deleted (FS-012 US-13; through the API, FS-020 US-9). On `main` nothing refuses it (https://github.com/FAIR-DM/fairdm/issues/884, https://github.com/FAIR-DM/fairdm/issues/904). Deleting a project together with its datasets is refused if any of them is published (FS-011).
- Nor can any of its samples and measurements, by any route: their delete pages (FS-013 US-9, FS-014 US-13), the API (FS-020), the administration interface, or undoing an import, which a published dataset does not offer (FS-018 US-13) (US-8). On `main` none of these reads the `published` flag (https://github.com/FAIR-DM/fairdm/issues/913).
- Removing a published dataset, or any of its records, means unpublishing it first, through a takedown request the portal's data assessors review (US-5, https://github.com/FAIR-DM/fairdm/issues/296). The request is a record of its own, not a switch. It is not built.
- A published dataset offers no import and no undo, on its pages or anywhere else, so a file can neither add to it nor change it; its records can still be exported (FS-018 US-13). Today `can_import`, `RecordResource`, `ImportRun` and `ImportUndo` read no `published` flag (https://github.com/FAIR-DM/fairdm/issues/913).

### Handing a dataset to a publisher

- FairDM registers no DOI and contacts no registration agency. A dataset's DataCite metadata, as JSON and as XML, is FS-019's (US-5 there), and a publication addon reads it. The DOI a repository issues is recorded on the dataset's identifiers page (FS-007), after which the dataset's page links it and its citation points at it (FS-012 US-8).
- What a dataset lacks for a publisher (US-6) is reported by `fairdm.contrib.formats.publication.what_is_missing()`, which checks the DataCite JSON the portal serves against the elements a registered publisher schema requires. The "Ready to publish?" checklist (FS-012 US-10) tells a dataset's team the same gaps for the elements both ask for, and an addon can register a schema of its own for another publisher.

### Versions of a dataset

- Declared, not built, and more than one feature's worth (roadmap R23): a published dataset that changes produces a new version rather than overwriting the old; earlier versions stay retrievable and are marked superseded; a dataset's version history is shown on the record, with what changed between versions; a citation of a dataset resolves to a specific version; and versions are reachable through the API alongside the current state (FS-020 points here). Minting a separate identifier for each version with an external agency belongs to a publication addon.
- Until then a dataset's page announces no versions (FS-012).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Publication is a separate flag from visibility** (ADR 0014). Visibility says whether anyone may read what a dataset is about, which the researcher decides; publishing releases its data, which belongs to a checked process.
- **Only the administration interface sets the flag** until the checked process exists. A control on the researcher's own page would make publishing a click, and the awkwardness of the placeholder stops it hardening into the workflow before the workflow is designed. Every dataset starts unpublished, and an upgraded portal's existing datasets are left unpublished.
- **Publication is a queryset method, not a default manager** (ADR 0018), so reading published records is explicit and nothing else changes.
- **A record's own dataset decides whether it is released**, never the dataset of a record it hangs from (research R1; ADR 0015, held by FS-013 and FS-014).
- **A published dataset may not be deleted** (ruled 2026-12-16). Removing one goes through a takedown request the portal's data assessors review, which unpublishes it so that it can then be deleted.
- **Publishing makes a dataset public, and a published dataset cannot be made private again** (ruled 2026-12-16). Only a granted takedown request unpublishes it.
- **A published dataset's samples and measurements cannot be deleted anywhere** (ruled 2026-12-16): not on their delete pages, through the API, in the administration interface, or by undoing an import. They are removed only through a takedown request, as the dataset is.
- **A published dataset offers no import and no undo** (ruled 2026-12-16): a file can neither add to it nor change it. Export stays (FS-018). The release rule itself is FS-008's.

## Out of scope

- The dataset record, its visibility, the "Ready to publish?" checklist, the dataset's page and its delete page and rules: FS-012. A project's delete rules: FS-011.
- Who may see a dataset's samples and measurements (the release rule), levels and who may manage a dataset: FS-008. What a visitor who may not see a dataset's project is shown of it: FS-011.
- The portal's roles, and a reviewer role for the checked process until it exists: FS-003. Recent activity: FS-009.
- The portal-wide listings and the Samples and Measurements tabs: FS-013 and FS-014. Maps: FS-017. Importing into a dataset and undoing an import: FS-018. Citations and DataCite metadata: FS-019. The REST API: FS-020.
- Submitting a dataset to an external publisher, minting identifiers and talking to a registration agency: a publication addon.

## Code

- `fairdm/core/dataset/models.py` (`Dataset.published`, `Dataset.data_is_public`, `DatasetQuerySet.published`, `can_publish` in `Dataset.Meta.permissions`), `fairdm/core/dataset/migrations/0012_dataset_published_alter_dataset_name.py`
- `fairdm/core/managers.py` (`RecordVisibilityMixin.published`, `released_to_everyone`)
- `fairdm/core/dataset/admin.py` (`DatasetAdmin`), `fairdm/core/dataset/forms.py` (`DatasetForm`, `DatasetCreateForm`), `fairdm/api/serializers.py` (`DatasetSerializer`)
- `fairdm/core/dataset/templates/dataset/dataset_detail.html` (Publish beneath the checklist), `fairdm/contrib/import_export/views.py` (`DatasetPublishConfirm`)
- `fairdm/contrib/contributors/access.py`, `fairdm/portal_roles.py` (`dataset.can_publish`), `fairdm/contrib/activity/receivers.py` (`record_published`)
- Docs: `docs/about/features/publication.md`, `docs/users/explanation/publication-and-dois.md`, `docs/users/explanation/record-access.md`, `docs/reference/glossary.md` (Published), and `docs/adr/0013-a-listing-shows-published-records-only-for-everyone.md`, `0014-publication-is-a-separate-flag-from-visibility.md`, `0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md`, `0018-publication-is-a-queryset-method-not-a-default-manager.md`
