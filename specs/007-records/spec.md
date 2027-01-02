# FS-007: Records: what every project, dataset, sample and measurement carries

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided), G15 (External identifiers for people, organisations and samples are carried through the record)

A portal holds four kinds of record, one inside the other: a project holds datasets, a dataset holds samples, and a sample is what measurements are made on. Whatever its kind, a record carries a portal ID that the portal generates and that opens the record at a short, permanent link, a name and an image, descriptions and key dates of the types its kind uses, identifiers issued outside the portal, keywords from controlled vocabularies and free keywords of its own, and the dates it was added and last changed. A project and a dataset also record who created them. A developer gets all of this from `fairdm.core` and builds a portal's own sample and measurement types on it. A visitor opens any record from its portal ID, shares and cites it by its permalink, and follows its identifiers to the registries that issued them.

## User stories

### US-1 — A developer builds on the record hierarchy — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer reads a project's datasets, a dataset's samples and measurements, and a measurement's sample through the relations the records carry, and relies on what happens to the records below when one above is deleted.

**Acceptance scenarios**

1. **Given** a dataset, **When** it is saved with or without a project, **Then** both are valid, and a dataset with a project is among that project's `datasets`.
2. **Given** a sample or a measurement, **When** it is saved, **Then** it belongs to exactly one dataset and is among that dataset's `samples` or `measurements`.
3. **Given** a measurement, **When** it is saved, **Then** it names exactly one sample, which may belong to the same dataset or to another (FS-014).
4. **Given** samples and measurements of several registered types, **When** a dataset's `samples` or `measurements` are read, **Then** each comes back as the type it was created as.
5. **Given** a dataset, **When** it is deleted, **Then** its samples and measurements are deleted with it. **Given** a project, **When** it is deleted, **Then** what becomes of its datasets is FS-011's.
6. **Given** a sample that a measurement names, **When** the sample is deleted on its own, **Then** it is refused while the measurement remains. **When** the measurement is deleted in the same operation, **Then** both go.
7. **Given** a record's datasets, samples or measurements, **When** a dataset that is private is reached through a relation or a deletion, **Then** it is reached, whatever the default way of reading datasets hides.

### US-2 — A developer relies on what every record carries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a new project, dataset, sample or measurement, **When** it is saved, **Then** it carries a portal ID the portal generated: `p`, `d`, `s` or `m` for its kind, then 22 characters. The ID is unique, and nothing offers a way to change it.
2. **Given** a record, **When** it is saved with no name, or with a name longer than 300 characters, **Then** it is refused. **Given** two records with the same name, **Then** both are valid: the portal ID tells them apart.
3. **Given** a record, **When** it is saved with no image, **Then** it is valid. **Given** a large image, **Then** it is stored no larger than 2400 by 1600 pixels, keeping its proportions.
4. **Given** a record, **When** it is created and when it is changed later, **Then** `added` records when it was created and `modified` advances on each save.
5. **Given** a record, **When** a portal stores settings of its own on it in `options`, **Then** they are kept with the record and nothing in FairDM reads them.
6. **Given** names, descriptions and keywords in any script, **When** they are saved, **Then** they are stored unchanged.

### US-3 — A user opens any record from its portal ID — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor has a record's portal ID, from a sample label, a paper or a colleague, and opens `<portal>/<portal ID>/`. They land on the record's page, wherever the portal keeps it.

**Acceptance scenarios**

1. **Given** a public project, **When** a visitor opens the link made from its portal ID, **Then** they arrive at the project's page. The same holds for a public dataset, sample, measurement, person and organisation.
2. **Given** a sample of a portal's own sample type, **When** a visitor opens its link, **Then** they arrive at the page for that sample type. The same holds for a measurement of a portal's own measurement type, and for a person or an organisation.
3. **Given** an address shaped like a portal ID that belongs to no record, including the ID of a deleted record and an ID that differs from a real one only in case, **When** a visitor opens it, **Then** they get the portal's not-found page.
4. **Given** a private record, **When** a visitor who may not see it opens its link, **Then** the answer is the same as if they had opened the record's page directly. **When** someone who may see it opens the link, **Then** they arrive at its page.
5. **Given** a visitor who has opened a record's link before, **When** the portal has since moved that kind of record's pages to new addresses, **Then** opening the same link takes them to the new page.
6. **Given** a link written without its closing slash, or with a query string or fragment attached, **When** a visitor opens it, **Then** they arrive at the record's page.
7. **Given** a person who has not claimed their profile, or whose account is deactivated, **When** a visitor opens their link, **Then** they arrive at the person's page.
8. **Given** any address at the portal's root that is not shaped like a portal ID, including one of the right length whose first letter no kind of record uses, or a page the portal or an addon declares at the root, **When** a visitor opens it, **Then** it behaves as it would if the link did not exist.

### US-4 — A user shares or cites a record by its permalink — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

A visitor reading a record's page wants a link to it that will keep working: to print on a label, put in a paper or send to someone. They take it from the record's page or its Share menu, and the portal's own citations and metadata use it too.

**Acceptance scenarios**

1. **Given** a record's page, **When** a visitor reads its identifiers, **Then** the record's portal ID and its permalink are there on separate rows, and opening the permalink reaches the record.
2. **Given** a record's page, **When** a visitor copies the permalink, **Then** what they copied is the whole link, which opens the record when pasted into a browser.
3. **Given** a record's page, **When** a visitor shares it from the Share menu, by any of its choices, **Then** what is shared is the record's permalink.
4. **Given** a dataset or project with no DOI, a sample with no IGSN, or a measurement with no DOI, **When** the portal writes its citation (FS-019), **Then** the citation points at the record's permalink.
5. **Given** a dataset with a DOI, or a sample with an IGSN, **When** the portal writes its citation, **Then** the citation points at the DOI or IGSN.
6. **Given** a record with no DOI, **When** its metadata is read in the DataCite format (FS-019), **Then** it names the record by its permalink.

### US-5 — A developer records typed descriptions on a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer attaches an abstract, a statement of methods or any other description to a record, each under its own type, so that a reader or another system can ask for the abstract alone.

**Acceptance scenarios**

1. **Given** a record with no descriptions, **When** a description of a type in its kind's collection is attached, **Then** it is stored under that type and can be read back by type.
2. **Given** a record that already has a description of a type, **When** a second of that type is attached, **Then** it is refused, in validation and at the database. A project's or a dataset's message names the type already used.
3. **Given** a record, **When** a description is attached whose type is not in its kind's collection, **Then** validation refuses it and names the type. A measurement's description is refused on a direct save too.
4. **Given** a dataset, **When** a methods description is attached, **Then** it is accepted. **Given** a project, **Then** methods is not among the types it offers: methods describe how data was produced, and the dataset carries them.
5. **Given** a description, **When** it is written in Markdown and is no longer than 20,000 characters, **Then** it is stored as written. A longer one is refused.
6. **Given** a record carrying descriptions, **When** it is deleted, **Then** its descriptions are deleted with it.

### US-6 — A developer records a record's key dates — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer records when a project ran, when a dataset's data was collected and released, when a sample was collected, prepared or destroyed, and when a measurement was set up, each as a date of its own type and as precise as it is known.

**Acceptance scenarios**

1. **Given** a record, **When** a date of a type in its kind's collection is attached, **Then** it is stored under that type. **Given** a type outside the collection, **Then** validation refuses it and names the type.
2. **Given** a record that already has a date of a type, **When** a second of that type is attached, **Then** it is refused.
3. **Given** a date, **When** it is recorded as a year, a year and a month, or a full date, **Then** it is kept at that precision. **Given** no date at all, **Then** it is refused.
4. **Given** a project with a start date, **When** an end date before that start is attached, **Then** the save is refused and the message names both dates. **Given** a start changed to fall after the existing end, **Then** it is refused for the same reason.
5. **Given** a dataset with a collection start, **When** a collection end before it is attached, or the start is moved after the end, **Then** the save is refused and the message names both dates.
6. **Given** a project with an end date and no start, or a dataset with a collection end and no start, **When** the end is saved, **Then** it is accepted.

### US-7 — A developer gives a record identifiers the outside world recognises — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

The developer attaches a DOI to a dataset so it can be cited, an IGSN to a sample so it can be resolved outside the portal, a grant number to a project so the funder's records can be matched to it.

**Acceptance scenarios**

1. **Given** a record, **When** an identifier is attached, **Then** its type comes from its kind's collection: DOI, grant number or proposal identifier for a project, DOI for a dataset, IGSN or DOI for a sample, DOI for a measurement. None of them identifies a person or an organisation.
2. **Given** a record that already has an identifier of a type, **When** a second of that type is attached, **Then** it is refused.
3. **Given** an identifier value held by any project, dataset, sample or measurement, **When** the same value is attached to any other record, of the same kind or another, **Then** validation refuses it and says the identifier is already in use.
4. **Given** a sample, **When** an IGSN is attached as `https://doi.org/…`, `https://igsn.org/…`, `doi:…` or `igsn:…`, **Then** the prefix is removed before the value is checked and stored. **Given** a value that is neither a DataCite DOI nor a legacy IGSN handle (`10273/…`), **Then** it is refused, and the message names the expected forms.
5. **Given** an identifier of a type that has a resolver, **When** its address is asked for, **Then** it is the resolver's address followed by the value, and for a type without one there is none.
6. **Given** a record carrying identifiers, **When** it is deleted, **Then** its identifiers are deleted with it.

### US-8 — A user's identifiers stay meaningful — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1025 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/880

A researcher enters a record's DOI or IGSN in the portal, and a mistyped one is caught when they enter it rather than being stored as readily as a real one. A reader of the record follows each identifier to the registry that issued it.

**Acceptance scenarios**

1. **Given** a person entering a record's identifier in the portal, **When** the value does not have the form its scheme defines, **Then** it is refused, and they are told what form was expected.
2. **Given** an identifier that has the right form but does not resolve at its registry, **When** it is entered, **Then** the person who entered it is told.
3. **Given** a record page showing a DOI, or an IGSN in its DOI form, **When** a reader follows it, **Then** it opens at `https://doi.org/`. **Given** a legacy IGSN handle, **Then** it is shown without a link.
4. **Given** an identifier of any type, **When** a reader copies it from the record's page, **Then** they copy its link where it has one and its value otherwise.

### US-9 — A developer loads the vocabularies a portal uses and keywords records from them — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a portal being set up, **When** its setup runs `sync_vocabularies` after `migrate`, **Then** every vocabulary a concept field names is loaded, FairDM's own five included, each kind of record's description, date and identifier types offer the members of its collection, and a record of any of the four kinds can be created.
2. **Given** a portal that declares a vocabulary's source in `CONTROLLED_VOCABULARIES`, **When** `sync_vocabularies` runs, **Then** it reads the vocabulary from there. **Given** none declared, **Then** it reads it from its published address.
3. **Given** a new release of a vocabulary, **When** `sync_vocabularies` runs again, **Then** its new terms are offered, with no migration.
4. **Given** FairDM's models, **When** the code is imported or a record is saved, **Then** nothing is fetched over the network.
5. **Given** a vocabulary that is not loaded, **When** a description, date or identifier type is asked for with `get_type_concepts()`, **Then** the answer is empty. **Given** a portal on which `migrate` has run and `sync_vocabularies` has not, **When** a sample is saved, **Then** it is refused, because the sample status vocabulary is not loaded.
6. **Given** a record, **When** concepts from any loaded vocabulary are added as keywords and words of the researcher's own as free keywords, **Then** both are stored, the keywords as references to their concepts, and the two stay apart.
7. **Given** a portal whose records hold terms by their old stored names, **When** `upgrade_vocabularies` runs after the vocabularies are loaded, **Then** every term is stored by its address, or, if any has no match, each unmatched value is listed and nothing changes.

### US-10 — A developer knows who added a record and when — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/883

**Acceptance scenarios**

1. **Given** a project or a dataset created on its portal create page or through the API, **When** it is read, **Then** `created_by` names the person who created it.
2. **Given** a project or a dataset, **When** any field is changed later, **Then** `modified` advances and `created_by` is unchanged. No form, administration page or API field writes `created_by`.
3. **Given** a project or a dataset whose creator's account has been removed, **When** it is read, **Then** it survives and its creator reads as unknown.
4. **Given** a sample or a measurement, **When** it is read, **Then** it records when it was added and last changed, and not who added it.

## Behaviour

### The hierarchy

- `Project` → `Dataset.project` (optional, reverse `datasets`; `CASCADE` on `main`, where FS-011 has a project's datasets kept when it is deleted) → `Sample.dataset` (required, `CASCADE`, reverse `samples`) and `Measurement.dataset` (required, `CASCADE`, reverse `measurements`). `Measurement.sample` is required and `RESTRICT`, reverse `measurements`, and may name a sample of another dataset (FS-014). `Sample` and `Measurement` are polymorphic bases a portal's own types inherit (FS-015).
- On `main` deleting a project is refused while any of its datasets is published (`PublishedDatasetProtect`, FS-016); FS-011 has its datasets kept instead. Deleting a dataset whose samples another dataset's measurements name is refused by the `RESTRICT`. Following a relation to a dataset, or deleting a record a dataset depends on, sees every dataset whatever its visibility (FS-012).
- A sample may come from another sample (FS-013). That relation is between samples and is not part of this hierarchy.

### What every record carries

- `BaseModel` (`fairdm/core/abstract.py`) gives every record `name` (required, at most 300 characters, indexed, not unique), `image` (optional; `ThumbnailerImageField`, stored at most 2400 by 1600 pixels, thumbnails through `fairdm/core/image_utils.py`), `keywords`, `tags` and `options` (a JSON store for the portal's own use). `BasePolymorphicModel` adds the polymorphic base for samples and measurements.
- `fairdm.db.models.Model` gives every record `added` and `modified`.
- Each record carries `uuid`, a `ShortUUIDField` with `prefix` `p`, `d`, `s` or `m` (`c` for people and organisations, FS-004), `editable=False` and `unique=True`. This is the **portal ID**. Records refer to each other by it in the API, never by a database number (ADR 0027).

### The portal ID and its permalink

- `<portal>/<portal ID>/` is the record's **permalink**. It is not stored. `PermalinkView` (`fairdm/views/permalink.py`) answers it with a temporary redirect, keeping any query string, to the overview address for the ID's first letter (`OVERVIEW_URL_NAMES`: `project:overview`, `dataset:overview`, `sample:overview`, `measurement:overview`, `contributor:overview`). It looks nothing up: the overview page serves the record's own type, and answers "not found" alike for a record the visitor may not open and for one that does not exist.
- `PORTAL_ID_PATTERN` is built at import from the `uuid` fields' prefixes, alphabet and length, so a portal ID's shape is defined in one place. The `permalink` pattern is the last one in `fairdm/conf/urls.py`, after every addon's, so a page the portal or an addon declares always wins. A link without its closing slash reaches it through `APPEND_SLASH`.
- `get_permalink(record, request=None)` gives the path, or the absolute link for a request. The `{% permalink record as permalink %}` tag gives the absolute link in templates. The record page's fact sheet (`<c-overview.sheet>`) and the person and organisation pages' identifiers card (`<c-card.identifiers>`) show the portal ID and the permalink, each with a copy button. The Share menu (`<c-mvp.addons.share-dropdown>`) shares the permalink.
- A citation of a record with no DOI or IGSN points at its permalink (the citation plugins of each record, FS-019), as do DataCite metadata and the `Link` header's `cite-as` entry on a record's page (FS-019). The API gives a record's page address as `html_url` and its address in the API as `url`; neither is the permalink (FS-020).
- The API reads a record's identifiers and does not write them; writing them through the API is https://github.com/FAIR-DM/fairdm/issues/462 (FS-020). Once it does, an identifier entered through the API is checked as one entered in the portal is (US-8).

### Descriptions, dates and identifiers

- `AbstractDescription`, `AbstractDate` and `AbstractIdentifier` (`fairdm/core/abstract.py`) are typed rows attached to a record through `related`, reverse `descriptions`, `dates` and `identifiers`. `type` is a `ConceptField` limited to the collection for the record's kind. Each has a unique `(related, type)` constraint: one row of each type per record. Each is deleted with its record.
- A description's `value` is text or Markdown, at most 20,000 characters. A date's `value` is a `PartialDateField` (year, year and month, or full date; FS-002 owns the input). An identifier's `value` is at most 255 characters and unique across the four identifier tables, checked in `AbstractIdentifier.clean()` and, with the value normalised first, on every save (`CheckedIdentifierSave`), so an import, the API and a script are held to it too.
- `AbstractDate.clean()` refuses an end before the start for a subclass that names `START_TYPE`, `END_TYPE` and `END_BEFORE_START_MESSAGE`: `ProjectDate` (start, end) and `DatasetDate` (collection start, collection end).
- `AbstractIdentifier.clean()` normalises a DOI or an IGSN, removing the display prefixes in `DISPLAY_PREFIXES` (`fairdm/core/identifiers.py`), and refuses a value that is not in the form its scheme defines, with a message that names the form: a DOI is `10.<registrant>/<suffix>`, an IGSN is a DOI in that form or a legacy handle `10273/<suffix>`. The model, the editing page's forms and any serializer that writes an identifier share `validate_identifier()`. No other identifier type is checked for its form.
- When a DOI, or an IGSN in its DOI form, is entered or changed on the editing page, `does_not_resolve()` asks `https://doi.org/` with a three-second timeout. Only a not-found answer produces a warning message; the identifier is kept, and a network failure or any other answer says nothing.
- `AbstractIdentifier.get_absolute_url()` is the resolver from `IdentifierLookup` followed by the value, with an ISNI's spaces removed. On a record's page, `get_identifiers()` (`fairdm/core/plugins.py`) links a DOI or an IGSN in its DOI form to `https://doi.org/`, and each identifier's copy button copies its link where it has one and its value otherwise.
- The descriptions, dates and identifiers of all four record kinds refuse a type outside their collection on a plain `save()` as well as in `full_clean()` (`VocabularyGuardedSave`).
- The published collections hold, at the time of writing:

| Kind | Description types | Date types | Identifier types |
|---|---|---|---|
| Project | abstract, introduction, background, objectives, expected output, conclusions, other | start, end | DOI, grant number, proposal identifier |
| Dataset | abstract, methods, series information, technical info, other | available, collection start, collection end, submitted, published, withdrawn | DOI |
| Sample | collection, preparation, storage, destruction, other | created, destroyed, collected, returned, prepared, archival, restored | IGSN, DOI |
| Measurement | conditions, setup, tear-down, other | setup, tear-down | DOI |

### Vocabularies and keywords

- FairDM's fields draw on five vocabularies published at https://github.com/FAIR-DM/fairdm-vocabularies: description types, date types, identifier types, contributor roles (FS-008) and sample status (FS-013). `fairdm/core/vocabularies.py` holds their addresses and the addresses of the terms FairDM's code names, and `collection_members()` reads a collection's members in its order. A term is stored by its address.
- `sync_vocabularies` (from django-controlled-vocabularies) loads every vocabulary a concept field on an installed model names, from the source a portal declares in `CONTROLLED_VOCABULARIES` or else from the vocabulary's address. Running it is a required step of every portal's setup, after `migrate`, and a portal runs it again to take a new release. Neither `migrate` nor the base image's start sequence runs it, so getting a portal running takes several commands. Until it has run, every collection is empty and a sample has no status to default to.
- `upgrade_vocabularies` converts a portal whose records stored terms by name, before `migrate`, once the vocabularies are loaded.
- `keywords` is a `MultiConceptField` that takes concepts from any loaded vocabulary. `tags` are free keywords (`TaggableManager` through `fairdm.models.TaggedItem`). Which vocabularies a project list filters on is `FAIRDM_PROJECT["keywords"]` (FS-010).

### The creation record

- `Project.created_by` and `Dataset.created_by`: a person, `SET_NULL`, `editable=False`. Written from the request user by `ProjectCreateView`, `DatasetCreateView` and the API's `perform_create`, never through a form, the administration interface or a serializer field. Samples and measurements have no creator field. Who did what on a record is its credit (FS-008) and its recent activity (FS-009).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The permalink sits at the portal's root**, tried after every declared page, so it is as short as the ID and never shadows a page (ADR 0042).
- **The permalink is a temporary redirect** that looks nothing up: a browser asks again on every visit, so moving a kind of record's pages never strands a link, and access stays the record page's decision.
- **The address is called the permalink**, not a persistent identifier: DOIs and IGSNs outlive the portal, and the permalink does not. A record with a DOI or IGSN is cited by it.
- **Each kind of record has its own collection of types.** A project carries no methods description and no collection dates: data collection is something a dataset does.
- **An identifier names one thing**: its value is unique across every kind of record, and a record holds one of each type.
- **An IGSN is validated as a DataCite DOI**, or a legacy handle, because IGSNs moved to DataCite across many prefixes. A stricter check rejects real identifiers.
- **A project and a dataset record their creator** on the record itself, because a credit can be removed and the fact of creating it cannot. Full revision history is not kept.
- **Names are not unique.** The portal ID names a record unambiguously.
- **`migrate` does not load the vocabularies** (ruled 2026-12-16). `sync_vocabularies` is a required step of every portal's setup. Tooling that automates setting up and redeploying a portal is future work for FS-023 and FS-024.

## Out of scope

- People and organisations, whose portal IDs and permalinks work the same way: FS-004 and FS-005.
- Credit, contributors, roles and access levels on a record: FS-008.
- A record's pages, the editing pages for its descriptions, dates, identifiers and keywords, deleting from the portal, and recent activity: FS-009. Lists, search and filters: FS-010.
- What is specific to one kind of record (a project's status, funding and owner; a dataset's licence, literature and visibility; a sample's status, provenance and local ID; a measurement's value), each record's administration pages and how many queries loading one takes: FS-011, FS-012, FS-013 and FS-014. Loading the recommended licences: FS-012.
- Registering sample and measurement types: FS-015. Publishing a dataset and its deletion protection: FS-016.
- Citations and metadata formats: FS-019. The REST API: FS-020.
- Minting DOIs or IGSNs, which needs an agreement with an issuing agency, and giving a permalink to anything without a portal ID.

## Code

- `fairdm/core/abstract.py` (`BaseModel`, `BasePolymorphicModel`, `GenericModel`, `AbstractDescription`, `AbstractDate`, `AbstractIdentifier`), `fairdm/db/models.py`, `fairdm/db/fields.py` (`PartialDateField`), `fairdm/core/image_utils.py`, `fairdm/models.py` (`TaggedItem`)
- `fairdm/core/project/models.py`, `fairdm/core/dataset/models.py`, `fairdm/core/sample/models.py`, `fairdm/core/measurement/models.py` (the records and their description, date and identifier models)
- `fairdm/core/vocabularies.py`; `fairdm/management/commands/upgrade_vocabularies.py`; `fairdm/contrib/contributors/choices.py` (`IdentifierLookup`)
- `fairdm/views/permalink.py` (`PermalinkView`, `get_permalink`, `PORTAL_ID_PATTERN`), `fairdm/conf/urls.py`, `fairdm/templatetags/fairdm.py` (`permalink`)
- `fairdm/core/plugins.py` (`get_identifiers`), `fairdm/templates/overview/page.html`, `fairdm/templates/cotton/overview/sheet.html`, `fairdm/templates/cotton/card/identifiers.html`
- `fairdm/core/project/views.py`, `fairdm/core/dataset/views.py`, `fairdm/api/viewsets.py` (`created_by`)
- ADRs: `docs/adr/0027-records-refer-to-each-other-by-short-identifier.md`, `docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md`
