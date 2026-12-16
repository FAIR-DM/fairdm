# FS-016 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/decisions.md (the opening, D1, D2, D9, D14 and D15; the opening, D1 and D9 are also FS-013's and FS-014's, and the opening FS-015's; D3, D5 to D8, D11, D13, D16 to D19 and D22 to D27 are FS-013's and FS-014's, and D4, D10, D12, D20 and D21 FS-015's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/spec.md (Clarifications, the two questions on the published flag)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the question on where Publish sits, also FS-012's; the other questions are FS-009's, FS-011 to FS-015's, FS-017's and FS-024's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 015 (browsing a portal's samples and measurements by type, which added the published flag), 014 (managing a dataset through the portal, whose requirement on publication 015 superseded) and 018 (the record overview pages). FR, US and SC numbers refer to the old specification of the section they are in. 015's other sections are in FS-013 and FS-014 (the listings) and FS-015 (navigation and a type's search fields); 014's and 018's are in FS-008, FS-009, FS-011 to FS-015, FS-017, FS-019 and FS-024. R17, R18, R21 and R22 are items of the repository's roadmap (`docs/ROADMAP.md`).

## Marking a dataset published

From 015. The specification says what a reader gets. This records the judgements behind it: what was
ambiguous, which way it was settled, and why. Rationale short enough to sit in a requirement is in
the specification instead.

The short version: `fairdm/contrib/collections` already tries to be this feature and is not trusted
to be any part of it. It has no tests, no page template of its own, a redirect view resolving to
addresses that do not exist, a plugin no registration reaches, and a README describing a
configuration style the registry stopped using. More seriously, it serves records from private
datasets to anonymous visitors today. This feature owns the app and is judged on behaviour, not on
what it preserved.

### Clarifications (015, session 2026-09-01)

Questions put to the maintainer and their answers, as recorded in the old specification: the two on the published flag. The ones about the listings are in FS-013 and FS-014, and the one on a type's search fields in FS-015. FR numbers in them refer to the old 015 specification linked above.

- Q: What decides that a record is public? 014 settled that a dataset's visibility governs its metadata alone, and FR-066 of that specification forbids introducing a published state. → A: A
  new `published` boolean on `Dataset`, added by this feature. This deliberately supersedes 014's FR-066, which is annotated in place in that specification rather than deleted. The
  checked process that decides when a dataset is fit to publish remains R22's work: this feature
  adds no transitions, no completeness rules and no review step.
- Q: If no workflow sets the flag, what does? → A: The Django admin, and nothing else. No portal
  page exposes it. A fresh portal's collections are therefore empty until an administrator
  publishes a dataset, which is accepted: the alternative puts a one-click publish control in
  front of researchers, and R22 exists precisely because publishing should not be one click.

### D1 — A collection shows public data only, for everyone

**Ambiguity**: a listing could show what the viewer is entitled to see, which is what most portals
do and what a naive reading of "collection view" suggests.

**Settled**: it shows published data, identically for every viewer. A signed-in researcher does not
see their own unpublished records mixed into a listing.

**Why**: the entitlement reading costs more than it gives. It makes every listing viewer-dependent,
so nothing about it can be cached, every filter's choice list has to be computed per viewer, and
every future addition to the page inherits the obligation to get the same rule right again. The
value it buys is small — a researcher browsing their own unpublished records is looking at their
dataset's page, not at a portal-wide listing of every ice core in the portal. The uniform rule also
turns a leak into a test: one assertion, made once, covers every viewer.

**What it does not settle**: whether a dataset-scoped listing showing a researcher their own
records should exist. It should, and it is R18's plugin work.

**ADR:** docs/adr/0013-a-listing-shows-published-records-only-for-everyone.md

### D2 — The published flag, and why it is not a workflow

**Ambiguity**: 014's FR-066 forbade introducing a published state, and R22 owns
publication. A listing needs *something* to decide what is public, and a dataset's visibility is
already spoken for — it governs metadata, settled in that feature's D1.

**Settled**: a boolean on `Dataset`, added here, set in the Django admin and nowhere else.
014's FR-066 is annotated in place as superseded rather than deleted.

**Why a new field rather than reusing visibility**: they answer different questions. Visibility
answers "may anyone read that this dataset exists and what it is about", which a researcher decides
about their own work as a community act. Published answers "may anyone read the data beneath it",
which is a release and belongs to a reviewed process. 014 already drew that line in prose. This
feature is where the line needs a field, because it is the first thing that shows the data.

**Why the admin and nothing else**: the alternative recommended while the feature was agreed was a control on
the dataset's own attributes page, which is where a researcher would look for it. The maintainer chose the admin, and the choice is the right one for a reason worth recording: a control on the researcher's
own page makes publishing a click, and R22 exists precisely because publishing should not be a
click. An administrator-only flag is a deliberately awkward placeholder, and its awkwardness is
what stops it hardening into the workflow before the workflow is designed.

**The cost, accepted**: a portal upgrading to this version finds its listings empty until an
administrator publishes something. That is correct — the alternative is defaulting existing
datasets to published, which publishes data nobody chose to publish. The migration leaves every
dataset unpublished.

**ADR:** docs/adr/0014-publication-is-a-separate-flag-from-visibility.md

### D9 — Publication is a queryset method, not a default manager

**Ambiguity**: `Dataset.objects` already excludes private rows by default. `Sample.objects` and
`Measurement.objects` could get the same treatment for `published`.

**Settled**: `published()` is a queryset method — `Sample.objects.published()`,
`Measurement.objects.published()` — not a default-manager filter.

**Why**: `Sample.objects` and `Measurement.objects` are read everywhere in the codebase today — the
API, the admin, the demo app — and FR-006 forbids this feature from changing behaviour outside the
listings it specifies. Narrowing the default manager would silently change every one of those call
sites without the audit that would take. A queryset method is opt-in at the one call site that
needs it and composes with the registry-generated filterset without a manager override fighting it.

**ADR:** docs/adr/0018-publication-is-a-queryset-method-not-a-default-manager.md

### D14 — Comparing a page across `published` states means blanking the CSRF token first

**Decision:** The "renders identically" tests (`TestNonCollectionPagesIgnorePublished`,
`tests/test_core/test_dataset/test_views.py`) compare two responses to the same page, one fetched
with the record `published=False` and the other `published=True`, with each response's
`csrfmiddlewaretoken` value blanked before the comparison.

**Why:** the first run of the update-page test failed on a page that has nothing to do with
`published`, at the point where `csrfmiddlewaretoken` differs. Django's CSRF middleware masks the
token afresh per response by design, so two GETs to the same form-carrying page from the same
session are never byte-identical even with no feature code involved. Comparing raw response bodies
across any page with a form will trip on this the same way, so every test in the class blanks the
token rather than only the one that first surfaced it.

**Revisit if:** a later story (US-2 onward) adds its own "renders identically" or snapshot-style
comparison against a page carrying a form — reach for the same helper rather than re-discovering
this.

**ADR:** none - test construction, local to the test that carries it.

### D15 — Proving the migration's effect on existing rows without replaying it

**Decision:** The published-flag test's second assertion (`TestDatasetPublished.test_every_existing_dataset_reads_back_unpublished`,
`tests/test_core/test_dataset/test_models.py`) proves "every existing row reads back unpublished"
by creating several datasets through the ordinary factory route, none of them naming `published`,
and reading them back through `Dataset.all_objects`. It does not replay `0012_dataset_published.py`
against a database that already held rows.

**Why:** the suite runs with `--no-migrations` (plan.md, Technical Context), so the test database's
schema is built directly from current model state — there is no window in which the migration can
be applied to a database that already held pre-feature rows. `0012_dataset_published.py` is a bare
`AddField` with no data-migration callable to invoke directly either, unlike the forward-rewrite
migration `TestStatusMigration` exercises in `test_sample/test_models.py`. What the acceptance
criterion is actually asking for — that a row nobody touched ends up `False` — is fully expressed by
the field's own default, so a batch of untouched rows read back through the unfiltered manager is
the closest available proof.

**Revisit if:** the project ever drops `--no-migrations` from its test configuration, or this
migration grows a data-migration step — either would make a direct replay both possible and the
stronger test.

**ADR:** none - test construction, local to the test that carries it.

## Publishing from the dataset's page

From 018.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the one on where Publish sits, which FS-012 holds as well. The others are in FS-009, FS-011 to FS-015, FS-017 and FS-024.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: Where does Publish sit on a dataset? → A: In its "Ready to publish?" panel.

## Deleting a published dataset: the maintainer's ruling of 2026-12-16

**Ruled by the maintainer on 2026-12-16: a published dataset may not be deleted.** Others may cite it and reuse its data. Its delete page says that a published dataset cannot be deleted and offers no way to confirm. FS-012 states the rule as its US-13, and FS-020 US-9 states it for the API. 014 had said the same before a published state existed, in its clarification "A project refuses deletion while any of its datasets is public. What is the dataset's equivalent?": "A **published** dataset may not be deleted, because others may cite it and reuse its data, but publication is the later feature above and no such state exists yet." FS-009's and FS-012's decisions.md record that history.

**Future work, in the same ruling: a takedown request, reviewed by the portal's data assessors, lets a portal unpublish a dataset so that it can then be deleted.** This specification declares it as US-5. It is https://github.com/FAIR-DM/fairdm/issues/296, which was written before the ruling and says that the portal administrators decide a request. The ruling names the portal's data assessors, and this specification follows the ruling. The issue also records that the request is a record in its own right, not a switch, and that it is to be designed alongside the checked publication process (R22), which this specification declares as US-4.

The same day, the maintainer ruled on deleting a project (https://github.com/FAIR-DM/fairdm/issues/297): its datasets are kept, no longer in any project, unless the person deleting it chooses to delete them too, and that choice is refused if any of them is published (FS-011).

The ruling did not say whether the samples and measurements of a published dataset may be deleted, or changed by an import or its undo. The maintainer ruled on deleting them later the same day ("Rulings during the review of this specification", below); the maintainer then ruled that a published dataset offers no import and no undo (below).

On `main`, nothing refuses deleting a published dataset. `DeleteRecord` (`fairdm/core/editing.py:384`) does not read `published` (https://github.com/FAIR-DM/fairdm/issues/884), and neither does the API's `BaseViewSet.perform_destroy` (`fairdm/api/viewsets.py:107`; https://github.com/FAIR-DM/fairdm/issues/904).

## Rulings during the review of this specification

Ruled by the maintainer on 2026-12-16, on the questions this specification first recorded as open. None remains open. Each section gives the ruling, his reasoning, what had been weighed and what the code did when it was ruled.

### What release means for a dataset's samples and measurements, and publishing makes a dataset public

**Ruled: a sample or measurement is released to everyone once its own dataset is public and published. Publishing a dataset makes it public, and a published dataset cannot be made private again; only a granted takedown request (US-5) unpublishes it. A project's visibility has no bearing on whether its datasets or their records are visible. The portal-wide listings, their counts and filter choices follow the same rule as every other view.** The release rule is FS-008's, and FS-008's decisions.md records the ruling in full, with the maintainer's reasoning ("Whether a project is private should have no bearing except perhaps controlling the default state."). This specification states what publishing changes under it as US-7; the code change is https://github.com/FAIR-DM/fairdm/issues/913.

**The maintainer's reasoning, for publishing.** Once a dataset is published others may cite it, so publishing makes it public, and it cannot quietly return to private. The published-but-private state that the listings and `data_is_public` were written around then stops arising, and one rule serves every view.

**What the code did when it was ruled.** The question had been recorded here as pointing to FS-008's open question. As the code did it:

- Most views release a record when its own dataset is public and published and no private project hides that dataset: `released_to_everyone()` (`fairdm/core/managers.py:25-38`) and `RecordVisibilityMixin.visible_to` (`fairdm/core/managers.py:179`), read by the sample's and measurement's pages, a dataset's, project's and contributor's Samples and Measurements tabs, their counts, charts and maps, the record search, exports and the metadata formats; `Dataset.data_is_public` (`fairdm/core/dataset/models.py:391-398`) and `dataset_records_visible` (`fairdm/core/dataset/plugins.py:75-96`) on the dataset's page; `get_public_filter` and `FairDMVisibilityFilter` (`fairdm/api/filters.py:38`, `:71`) in the API.
- The portal-wide listings release a record when its own dataset is published and no private project hides it, and do not read the dataset's own visibility: `DataTableView.get_queryset` (`fairdm/contrib/collections/views.py:79-86`, `published().outside_private_projects()`), the sample column (`MeasurementTable.render_sample`, `fairdm/contrib/collections/tables.py:226-254`) and the filter choice lists (`published_related_queryset`, `fairdm/registry/factories.py:386-415`).
- Nothing makes a published dataset public. The administration interface saves a private dataset as published (`tests/test_core/test_dataset/test_admin.py:38`), and `data_is_public` checks both fields because, as its docstring says, "Publishing is meant to make a dataset public, so a published dataset should never be private. The two fields are still set separately, so both are checked." 018 assumed the same ("A published dataset is always public, because publishing makes it public. The code does not enforce that yet. Enforcing it belongs to the checked publication process (R22), not to these pages."), and its key entity Published says "a published dataset is never private".
- Every side agreed on the rest, and the ruling keeps it except for the private project: a dataset that is not published releases no sample or measurement to a visitor anywhere, a record's own dataset decides, and a dataset unpublished stops releasing its records at the next request. A private project hid what was beneath it, which the ruling reverses.

### A published dataset's samples and measurements cannot be deleted

**Ruled: the samples and measurements of a published dataset cannot be deleted anywhere: not on their delete pages, through the API, in the administration interface, or by undoing an import. They are removed only through a takedown request, as the dataset itself is (US-5).** US-8 states it; the code change is https://github.com/FAIR-DM/fairdm/issues/913.

**The maintainer's reasoning.** The reason a published dataset may not be deleted is that others cite it and reuse its data, and the data is its samples and measurements: deleting them one at a time would empty a cited dataset as surely as deleting it. So they are protected with the dataset, and one route, the takedown request, removes released data.

**What was weighed.** The question was recorded as open earlier the same day.

**The case.** The ruling above protects a published dataset from deletion. It says nothing of the samples and measurements the dataset holds. Deleting them one at a time removes the data a citation of the dataset refers to as surely as deleting the dataset would. Nothing refuses it today.

**One side: they are protected with their dataset.**

- 014's clarification on what stops a dataset being deleted, and its D2 (in FS-012's decisions.md): "A **published** dataset may not be deleted, because others may cite it and reuse its data." The reason given is the data, which is what the samples and measurements are.
- `CONTEXT.md`, standing principle 4: "**Publication constrains deletion.** Published datasets are protected, as are the links from samples to their measurements."
- The ruling of 2026-12-16, for the same reason, with removal through a takedown request reviewed by the portal's data assessors (US-5).

**The other side: they stay editable and deletable by those with the right to.**

- The edge case of the old shared editing pages specification (024, now FS-009): "A dataset is public. Its samples and measurements may still be edited and deleted by those with the right to, as they may be today." It speaks of a public dataset, written before a published state existed. Its FR-031 lists what protects a record from deletion: a project with a public dataset and a sample with measurements made on it, and nothing else.
- The ruling names the dataset only.

**What the code did when it was ruled.** Nothing reads `published` when a sample or measurement is deleted, by any route:

- The portal's delete page, `DeleteRecord` (`fairdm/core/editing.py:384`), reads no `published` flag. It refuses a project that holds a public dataset (`fairdm/core/editing.py:492-494`) and whatever the deletion collector finds restricted or protected, which for a sample is a measurement made on it (`Measurement.sample`, `on_delete=models.RESTRICT`, `fairdm/core/measurement/models.py:100-106`). A measurement's own rules refuse nothing.
- The API: every sample and measurement viewset is built on `BaseViewSet` (`generate_viewset`, `fairdm/api/viewsets.py:312`), whose `perform_destroy` (`fairdm/api/viewsets.py:107-129`) refuses only `PublicDatasetsProtect`, `ProtectedError` and `RestrictedError`.
- The administration interface: `SampleChildAdmin` and `SampleParentAdmin` (`fairdm/core/sample/admin.py:101`, `:176`), `MeasurementChildAdmin` and `MeasurementParentAdmin` (`fairdm/core/measurement/admin.py:75`, `:139`) do not override `has_delete_permission`, so Django's delete page and its delete-selected action apply.
- Undoing an import: `ImportUndo.undo` (`fairdm/contrib/import_export/undo.py:214-259`) calls `delete_created` (`undo.py:303-312`), which deletes the records the import added, and reads no `published` flag (the next question).
- Deleting the dataset itself cascades to its samples and measurements (`Sample.dataset` and `Measurement.dataset`, `on_delete=models.CASCADE`); that route is the dataset's and the ruling covers it (FS-012 US-13).

**Where the specifications stand.** FS-012 US-13 protects the dataset. FS-013 (US-9 and its Behaviour) and FS-014 (US-13 and its Behaviour: "Nothing in the code refuses deleting a measurement in a published dataset") describe the code and point here. FS-020 describes the API as the code does it.

### Importing into, or undoing an import of, a published dataset

**Ruled by the maintainer on 2026-12-16:** "published records can't be modified during import. Import should not even be offered for published datasets." On a published dataset the import action is not shown or offered anywhere, so an import can neither add to nor change a published dataset, and undoing an import cannot touch it either. Export stays available. FS-018 states it as its US-13, and its decisions.md records the ruling; the code change is https://github.com/FAIR-DM/fairdm/issues/913.

**His reasoning.** Released records are what others cite and reuse, so a file may not alter them, and offering an import only to refuse what it would do serves nobody. It completes the rulings above: a published dataset stays public, its records cannot be deleted, and they cannot be changed by an import.

**What was weighed.** The question was recorded as open earlier the same day.

**The case.** Importing into a dataset adds and changes its samples and measurements. Undoing an import deletes the records it added and restores the values it changed. On a published dataset both change released data. FS-018's decisions.md describes it under "Where the code differs" ("Undo asks for the dataset's import permission and nothing else"), and FS-018's Behaviour and Out of scope point here.

**One side: undo is refused wherever the portal would refuse the same change by hand, a published dataset included.** The old import specification (041, now FS-018): its US2 scenario 4 ("Given an undo of records the portal would not let the person delete or change by hand … refused as the portal refuses it by hand"), its FR-026 ("or when the portal would refuse the person that deletion or change by hand") and its D8 ("it is refused wherever the portal would refuse the same deletion or change by hand, for instance on a published dataset").

**The other side: undo needs only the import permission.** 041's D20, ruled on the maintainer's behalf on 2026-11-24: "undo needs only the dataset's import permission … The per-record permission check is dropped", reasoning that the portal holds no rule about a dataset's published state that blocks a change. FS-018 states D20 as its current intent.

**What later bears on it.** The ruling of 2026-12-16 protects a published dataset from deletion. A later ruling the same day protects its samples and measurements from deletion by any route, undoing an import included ("A published dataset's samples and measurements cannot be deleted", above), so an undo that would delete records an import added to a published dataset is refused. The ruling on import, above, then settled the rest.

**What the code did when it was ruled.** Neither side's published-dataset rule is checked. `ImportUndo` (`fairdm/contrib/import_export/undo.py:23`) checks no permission of its own and reads no `published` flag; a record is in its way only when it is missing, has changed since the import or has measurements (`ImportUndo.conflicts`, `undo.py:88`; `JobDetail.undo_blocked`, `fairdm/contrib/import_export/plugins.py:845`). The import pages need only `dataset.import_data` (`can_import`, `fairdm/contrib/import_export/plugins.py:51-63`), held at the edit level (`fairdm/contrib/contributors/access.py:26`). `RecordResource` and `ImportRun` read no `published` flag, so an import adds to and changes a published dataset like any other.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Marking a dataset published

- **The flag is shown on pages a researcher reaches** (015's FR-004, "No page a researcher can reach MUST offer to set, clear or display the flag"; its US1 scenario 3, "it behaves exactly as it did before the flag existed"; D14's "renders identically" tests). Later work (018, the overview pages) made the dataset's page name its state Published, Unpublished or Private (`get_access`, `fairdm/core/dataset/plugins.py:375-386`), a published dataset's card say so (`fairdm/core/dataset/templates/cotton/dataset/card.html`), and a public, unpublished dataset's page tell a visitor that its records open once it is published (FS-012 US-8 and US-9). No page offers to set or clear the flag, which still holds: `DatasetForm` and `DatasetCreateForm` leave it out (`TestPublishedFieldNotExposed`, `tests/test_core/test_dataset/test_forms.py:146`), and `DatasetSerializer` returns it read only (`fairdm/api/serializers.py:809`). D14's `TestNonCollectionPagesIgnorePublished` is no longer in the suite; FS-012's decisions.md (D11 under "The dataset's page") records the test that states the later rule.
- **The flag is read well beyond the listings** (015's FR-006, "Nothing outside the listings specified below MUST read the flag. In particular it MUST NOT alter the dataset listing, any dataset page, the API, or any permission check"; R1's and D9's reasoning, which rests on it). Later work (018's rules for who sees a dataset's samples and measurements, and the record list tabs of the old specification 023, now in FS-013 and FS-014) made the flag part of who may see a sample or measurement everywhere: `released_to_everyone()` and `RecordVisibilityMixin.visible_to` (`fairdm/core/managers.py:25-38`, `:179`), `Dataset.data_is_public` (`fairdm/core/dataset/models.py:391-398`), `dataset_records_visible` (`fairdm/core/dataset/plugins.py:75-96`), the API's filters (`fairdm/api/filters.py:38`, `:71`), the record search's badge (`DatasetRecordsAutocompleteView`, `fairdm/contrib/autocomplete/views.py:469-510`) and the filter choice lists (`fairdm/registry/factories.py:386-415`). Recent activity records a dataset being published (`record_published`, `fairdm/contrib/activity/receivers.py:70-73`; FS-009). D9's decision itself still holds: `Sample.objects` and `Measurement.objects` are not narrowed by default, and `published()` is called where it is wanted (`fairdm/core/managers.py:159-169`; `DatasetQuerySet.published`, `fairdm/core/dataset/models.py:171-181`).
- **The migration and its test** (D15: "`0012_dataset_published.py` is a bare `AddField`"; "`TestDatasetPublished.test_every_existing_dataset_reads_back_unpublished`"). The migration is `fairdm/core/dataset/migrations/0012_dataset_published_alter_dataset_name.py`, which also alters the name field. `TestDatasetPublished` is no longer in the suite. The administrator's half of 015's US1 is `TestDatasetAdminPublished.test_marking_published_persists_independently_of_visibility` (`tests/test_core/test_dataset/test_admin.py:38`), and `TestPublishedQuerySet` (`tests/test_core/test_dataset/test_models.py:341`) covers `published()`. No test now asserts that a dataset saved without the flag reads back unpublished; the field's default (`default=False`, `fairdm/core/dataset/models.py:296-305`) does it.

### Publishing from the dataset's page

- **Publish sits beneath "Ready to publish?" and does nothing yet** (018's clarification "Where does Publish sit on a dataset? → A: In its "Ready to publish?" panel"). It is drawn with `<c-actions.pending>`, disabled, for someone who may manage a dataset whose data is not public (`fairdm/core/dataset/templates/dataset/dataset_detail.html:35-45`), as FS-012 records. An older publish confirmation, `DatasetPublishConfirm` (`fairdm/contrib/import_export/views.py:20-61`), asks for `dataset.can_publish` and is routed nowhere (https://github.com/FAIR-DM/fairdm/issues/347); its Learn more link leads to a users' guide page that does not exist (https://github.com/FAIR-DM/fairdm/issues/616). `can_publish` is declared in `Dataset.Meta.permissions` (`fairdm/core/dataset/models.py:378`), held at the manage level (`fairdm/contrib/contributors/access.py:35`) and by the Data Curator across the portal (`fairdm/portal_roles.py:85`). A docstring in `PortalRoles._permissions_for` (`fairdm/portal_roles.py:282`) still says that no model declares it.

### The rulings of 2026-12-16

- **Publishing does not yet make a dataset public, and a published dataset's records can still be deleted** (the rulings above, US-7, US-8). Until https://github.com/FAIR-DM/fairdm/issues/913 is built, the administration interface saves a private dataset as published, nothing refuses making a published dataset private, and the delete pages, the API's `BaseViewSet.perform_destroy`, the administration interface and `ImportUndo.delete_created` delete a published dataset's samples and measurements, and the import pages and undo read no `published` flag, as the rulings' "What the code did when it was ruled" lists.
