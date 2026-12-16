# FS-011: Projects

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G12 (Private and public data sit side by side, controlled per object), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided)

A project is the outermost record a portal holds: the piece of research that its datasets, and through them its samples and measurements, were collected for. Beyond what every record carries (FS-007), a project has a lifecycle status, an optional owning organisation and the awards that funded it, held in the shape DataCite defines for a funding reference. A researcher finds projects in the projects list, registers one from three fields and becomes its manager, and fills in the rest through the editing pages every record shares (FS-009). A project's page is the landing page people are sent to from a grant report or a paper: who leads it, when it runs, what its datasets hold and how much of it the reader may see, with a checklist for its team of what the record still lacks. Deleting a project keeps its datasets, no longer in a project, unless the person deleting it chooses to delete them too. An administrator finds, corrects and exports projects in the administration interface, and a developer loads projects with all their metadata in a bounded number of queries.

## User stories

### US-1 — A developer relies on what a project carries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a project saved with a name and nothing else, **When** it is read, **Then** it is valid: its status is Concept, it is private, it has no owning organisation and no funding.
2. **Given** the project statuses, **When** each is read, **Then** its label names the stage it stands for: Concept, Planning, In progress, Complete and Searching for collaborators.
3. **Given** a project with no owning organisation, **When** it is validated, **Then** it is valid. **Given** one, **Then** it is an organisation in the portal.
4. **Given** projects changed at different times, **When** they are read with no ordering applied, **Then** the most recently changed comes first.
5. **Given** a project created outside the portal's pages, by an import, a fixture or the API, **When** no visibility is given, **Then** it is private. On the create page, public is chosen in advance (US-6).

### US-2 — A developer records who funded a project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A project carries the awards that funded it in the shape DataCite defines for a funding reference, so that a publication addon or a metadata format can hand them on without translating them.

**Acceptance scenarios**

1. **Given** a project, **When** funding is recorded as a list of awards, each with a funder name, a funder identifier and its scheme, an award number, an award title and an award address, **Then** every part is stored under its own name and read back individually.
2. **Given** a project with one award, **When** a second is added, **Then** both are kept.
3. **Given** an award that names only its funder, **When** it is saved, **Then** it is accepted. **Given** an award with no funder name, **Then** it is refused.
4. **Given** an award whose funder identifier scheme is not one DataCite defines, **When** it is saved, **Then** it is refused, and the message names the accepted schemes.
5. **Given** funding with a key outside the six a funding reference may carry, a part that is not text, or a value that is not a list of awards, **When** it is saved, **Then** it is refused, and a message about an unknown key names the accepted ones.

### US-3 — A developer loads projects with their metadata in a bounded number of queries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** projects carrying many descriptions, dates, identifiers, credits and keywords, **When** they are loaded with `with_metadata()` and all of those are read, **Then** the number of queries does not grow with the number of related records.
2. **Given** projects loaded for a list with `with_list_data()`, **When** each card's dataset count is read, **Then** it counts the project's datasets that are not private, with no query per project.
3. **Given** the projects list, **When** it draws a page of cards with their contributors, **Then** the number of queries does not grow with the number of projects.

### US-4 — An administrator finds, corrects and exports projects in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** the projects in the administration interface, **When** a search term matches a project's name, its portal ID, an external identifier it carries or the name of its owning organisation, **Then** the project is found.
2. **Given** the list, **When** it is narrowed by status, by visibility or by when projects were added, **Then** only the matching projects remain.
3. **Given** the list, **When** it is shown, **Then** each row says whether the project has an abstract and whether it has a start date, without a query per row.
4. **Given** a project open for editing, **When** a description, a date and an identifier are added on its page and saved, **Then** all three are kept. **Given** an end date before the start, **Then** nothing is saved and the message names both dates.
5. **Given** several projects selected, **When** a status action is run, **Then** every one ends in the status the action names: Concept, In progress or Complete.
6. **Given** several projects selected, **When** they are exported as JSON or as DataCite JSON, **Then** one file holds all of them, in the formats FS-019 describes.
7. **Given** a project open for editing, **When** its funding is changed, **Then** it is edited as JSON and refused as in US-2 when it is not a valid list of awards.

### US-5 — A user finds a project in the projects list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** projects of both visibilities, **When** anyone opens the projects list, signed in or not, **Then** it shows the public projects only.
2. **Given** a project in the list, **When** its card is read, **Then** it shows the project's image or icon, its status, how many public datasets it has, its first contributors, its owning organisation, the start of its abstract, its keywords, when it was last updated and its portal ID with a way to copy it, and the whole card leads to the project's page.
3. **Given** the list, **When** a visitor searches, sorts and filters it, **Then** the search finds a project by its name, its portal ID or an identifier it carries, the sort is by name or by date created, and the filters are status, owning organisation, contributor, tag and keywords, working as FS-010 describes.
4. **Given** a signed-in person, **When** they open the list, **Then** it offers a way to create a project. **Given** a visitor who is not signed in, **Then** it does not.

### US-6 — A user registers a project — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher starting work registers it from its name, its stage and who may see it, and fills in the rest from the project's page.

**Acceptance scenarios**

1. **Given** a visitor who is not signed in, **When** they open the create page, **Then** they are sent to sign in.
2. **Given** a signed-in researcher, **When** they open the create page, **Then** it asks for a name, a status and a visibility and for nothing else, and visibility is a visible choice with Public chosen in advance.
3. **Given** the form submitted with no name, **When** it is checked, **Then** the name is reported missing and no project is created.
4. **Given** a valid submission, **When** the project is created, **Then** the person who created it is credited on it as Creator, ProjectMember and ContactPerson at the manage level, so they may change and delete it (FS-008), and the project records who created it (FS-007).
5. **Given** a valid submission, **When** the form is accepted, **Then** the researcher arrives at the new project's page.

### US-7 — A user on a project's team edits its details — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** someone who may manage a project, **When** they open its details page (FS-009), **Then** it offers its image, name, status, visibility and owning organisation, and no descriptions, keywords, tags, contributors, funding, dates or identifiers.
2. **Given** someone who may change a project and may not manage it, **When** they open its details page, **Then** it offers its image, name and status, and not its visibility or owning organisation.
3. **Given** a change to any of those fields, **When** it is saved, **Then** the project's page shows the new value. **Given** the name cleared, **Then** nothing is saved and the name is reported missing.
4. **Given** a private project, **When** someone who may manage it opens its page, **Then** the notice saying it is private offers Change visibility, which leads to its details page.

### US-8 — A user reads a project's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

Someone arrives at a project from a grant report or a paper. In one band across the top they read what it is, its status, who leads it, where and when it runs, and how many datasets, samples, measurements and contributors it has. Below are its descriptions, its most recently updated datasets, what it holds and how it grew; beside them, the fact sheet a reuser checks before going further.

**Acceptance scenarios**

1. **Given** any project, **When** its page opens, **Then** its header carries the Project badge, its status, and Private when it is private; names its leaders, project leaders first and then project managers; gives its owning organisation, when it runs (from its start to its end, or ongoing) and its first identifier that has a resolver, such as its DOI, as key facts; and has as figures its datasets, samples, measurements and contributors, each leading to its tab.
2. **Given** a public project with public and private datasets, **When** a visitor opens it, **Then** its figures, its charts and its licence summary count only the datasets the visitor may see, and the samples and measurements in them.
3. **Given** the same project, **When** someone who may see its private datasets opens it, **Then** the figures count those too, and for its team the datasets figure says how many are public and how many private.
4. **Given** a project with datasets, **When** its page opens, **Then** it lists the five most recently updated datasets the viewer may see, each saying whether it is published, its licence, when it was last updated and how many samples and measurements it holds, with a link to the rest when there are more.
5. **Given** a project whose datasets hold samples or measurements, **When** its page opens, **Then** it draws its records by type as bars in each type's colour, samples and measurements apart, and a chart of the running total of samples and measurements by the month each was added.
6. **Given** any project, **When** its fact sheet is read, **Then** its details are its owning organisation, its status, the licences of its public datasets with how many carry each and how many carry none, when it was added and last updated, and its timeline.
7. **Given** a project with a start and an end date, **When** it is opened before, during and after that period, **Then** its timeline says it has not started yet, which year of how many it is in, with a bar of how far through it is, or that it has finished.
8. **Given** a project whose status is Searching for collaborators, **When** anyone opens it, **Then** a notice says the project is looking for collaborators and names whom to contact, its contact person or else its first leader, with a link to their page.
9. **Given** a private project, **When** someone on its team opens it, **Then** a notice says it is private. What it says of the project's datasets is US-12.
10. **Given** a project with no datasets, **When** someone on its team opens it, **Then** the datasets panel says what datasets are for and offers Add dataset, and no empty chart is drawn. **When** anyone else opens it, **Then** the panel says no datasets have been shared from it yet.
11. **Given** someone on a project's team, **When** they use Add dataset, **Then** it leads to the create page for a dataset (FS-012), with the project named in its address.
12. **Given** any project, **When** its page is rendered, **Then** its schema.org description is in the page head.
13. **Given** any project, **When** its tabs are read, **Then** they are its overview, its datasets, its contributors (FS-008), its samples (FS-013) and its measurements (FS-014). **Given** the datasets tab, **Then** it lists the project's datasets the viewer may see.

### US-9 — A user on a project's team sees what the project's record still lacks — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** someone who may change a project, **When** they open its page, **Then** its readiness checklist lists ten items, each marked done or not, and says how many of the ten are in place: an abstract, at least one creator credited, someone named as the contact, a start date, keywords, funding acknowledged, a DOI, at least one public dataset, a licence on every public dataset, and the project being public.
2. **Given** an item not yet done, **When** it is read, **Then** it leads to the page where that part of the project is edited: the descriptions, contributors, key dates, keywords, identifiers or details page, or the project's datasets. Funding has no such page in the portal, so its item leads nowhere.
3. **Given** a visitor or anyone else not on the project's team, **When** they open its page, **Then** the checklist is not shown.

### US-10 — A user on a project's team deletes it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher who registered a project twice deletes the empty copy from its page.

**Acceptance scenarios**

1. **Given** a project with no datasets, **When** someone who may delete it confirms the deletion on the shared delete page (FS-009), **Then** the project is deleted.
2. **Given** a project whose own rules refuse its deletion, **When** its deletion is attempted on the delete page, through the API (FS-020) or in code, **Then** nothing is deleted, the delete page says what stops it and offers no way to confirm, and the API answers with the reason.
3. **Given** a project deleted, **When** the deletion completes, **Then** the person lands on the projects list and is told it was deleted.

### US-11 — A user deletes a project and keeps its datasets, or deletes them too

Issue: https://github.com/FAIR-DM/fairdm/issues/297

A research group closes a project it registered for a grant that was never awarded. Two of its datasets belong to other work, so the group deletes the project and keeps them. Another time, the group deletes a project together with the draft datasets it set up for it.

**Acceptance scenarios**

1. **Given** a project with datasets, **When** someone who may delete it confirms the deletion without asking for its datasets to be deleted, **Then** the project is deleted, and each of its datasets stays, with its samples and measurements, no longer in any project.
2. **Given** a project with datasets, **When** its delete page is shown, **Then** it says that its datasets will be kept, and offers an option to delete its datasets too.
3. **Given** that option chosen, **When** the deletion is confirmed, **Then** the datasets the person may delete are deleted with the project, with their samples and measurements, and any dataset of the project they may not delete stays, no longer in any project. The page has said which datasets go and which stay.
4. **Given** that option chosen and a published dataset among the project's datasets, **When** the deletion is confirmed, **Then** it is refused as a whole: nothing is deleted, nothing is detached, and the page says that a published dataset cannot be deleted (FS-012) and names it as far as the viewer may see it.
5. **Given** that option chosen and a dataset of the project published after the delete page was opened, **When** the deletion is confirmed, **Then** nothing is deleted and the page says why.
6. **Given** a project with datasets, **When** it is deleted through the API (FS-020) or in code, **Then** its datasets are kept, no longer in any project.

### US-12 — A visitor who follows a public dataset's link to its private project is told the project is private

Issue: https://github.com/FAIR-DM/fairdm/issues/913

A visitor reads a public dataset and wants to know what project it came from. The project is private, so they are told so, marked with a lock, and shown nothing else of it. A project's privacy hides only the project, never the public datasets in it (FS-008).

**Acceptance scenarios**

1. **Given** a public dataset in a private project, **When** a visitor who may not see the project opens the dataset's page, **Then** the page names its project and links to it.
2. **Given** that link, **When** the visitor follows it, **Then** instead of the project's page they are shown that the project is private, marked with a lock symbol, and nothing else of the project: no description, figures, team, tabs or other datasets.
3. **Given** someone who may see the project, **When** they follow the same link, **Then** the project's page opens as usual.
4. **Given** a private project, **When** someone on its team opens it, **Then** its notice says that it is private and that each of its datasets is seen according to the dataset's own visibility, and no longer that its datasets cannot be found by anyone else.

### US-13 — A user reads a project's statistics

Issue: https://github.com/FAIR-DM/fairdm/issues/406

A reader wants a project in numbers: what its datasets hold, field by field, and how the project has grown.

**Acceptance scenarios**

1. **Given** a project, **When** anyone who may open it opens its Statistics tab, **Then** it gives per-field summaries of the samples and measurements across its datasets, such as count, range, mean, share missing and distribution, and how the project has grown over time.
2. **Given** a project with records the viewer may not see, **When** they read the tab, **Then** every figure is taken only over records they may see.
3. **Given** a reader who wants one field plotted against another, or the project's views, downloads or citations, **When** they read the tab, **Then** none is offered: those are left to an addon.

## Behaviour

### The project record

- `Project` (`fairdm/core/project/models.py`) is a `BaseModel` (FS-007) with portal ID prefix `p`. Its own fields: `status`, an integer from `ProjectStatus` (`fairdm/core/choices.py`: Concept, Planning, In progress, Complete, Searching for collaborators; default Concept); `visibility`, from `Visibility` (private or public, default private; what it means is FS-008's); `owner`, an optional `Organization` (`PROTECT`, reverse `owned_projects`), so an organisation that owns a project cannot be deleted while it does; `funding`; and `created_by` (FS-007). `Meta.ordering` is `-modified`.
- `STATUS_BADGE_VARIANTS` gives each status its badge colour; only Searching for collaborators has an attention colour. `open_to_everyone` and `is_active` read the visibility and the status.
- `change_project_metadata` and `change_project_settings` are declared beside the standard permissions; the access rules answer them from a credit's level, and no page asks for them. Which rights a credit gives is FS-008's.
- A project's descriptions, dates and identifiers are `ProjectDescription`, `ProjectDate` and `ProjectIdentifier`, described with every record's in FS-007: its description types include no methods, its date types are start and end, and its identifier types are DOI, grant number and proposal identifier.

### Funding

- `funding` is a `JSONField`, empty or a list of funding references, validated by `validate_funding` (`fairdm/core/project/validators.py`). A reference carries only the keys in `FUNDING_REFERENCE_KEYS` (`funderName`, `funderIdentifier`, `funderIdentifierType`, `awardNumber`, `awardTitle`, `awardURI`); `funderName` is required; every value is a string; and `funderIdentifierType` is one of `FUNDER_IDENTIFIER_TYPES` (ISNI, GRID, Crossref Funder ID, ROR, Other). The errors carry the codes `funding_not_list`, `funding_unknown_key`, `funding_missing_funder_name`, `funding_invalid_type` and `funding_invalid_identifier_type`.
- No portal page edits funding: `ProjectForm` has no funding field. The administration interface edits it as JSON. The project's fact sheet lists each award (FS-009), and the metadata formats hand it on (FS-019). Funding as a model of its own, shared with datasets and naming the funder as an organisation, is https://github.com/FAIR-DM/fairdm/issues/175.

### Loading projects

- `ProjectQuerySet` (the manager `Project.objects`): `get_visible()` keeps public projects; `with_metadata()` loads the owner, descriptions, dates, identifiers, credits and keywords; `with_list_data()` loads the owner, keywords and descriptions and annotates `dataset_count`, the project's datasets that are not private, counted in the query rather than through the dataset manager; `with_contributors()` loads each credit's contributor.
- `spatial_coverage(user)` gives the box around the located records a viewer may see in the project; it is FS-017's.

### The projects list and the create page

- `fairdm/core/project/urls.py`: `projects/` is `ProjectListView` (`project-list`), `projects/create/` is `ProjectCreateView` (`project-create`), and `projects/<uuid>/` holds every page registered on `Project` under the `project` namespace.
- `ProjectListView` lists `get_visible().with_list_data().with_contributors()` as cards (`project/project_card.html`, drawing `<c-project.card>`), with `ProjectFilter` (`fairdm/core/project/filters.py`). The filter's search, sort, keyword filters and record filters are described in FS-010; which keyword vocabularies get a filter of their own is the `FAIRDM_PROJECT["keywords"]` setting. The create link is offered to a signed-in person.
- `ProjectCreateView` (`LoginRequiredMixin`) uses `ProjectCreateForm`: name, status and visibility, with visibility drawn as inline radio buttons and `Visibility.PUBLIC` as its initial value. The model's own default stays private, for records made where nobody is choosing (`docs/adr/0009-a-form-default-and-a-model-default-may-differ.md`). On success it sets `created_by`, credits the creator through `Crediting(...).make_creator` with the roles Creator, ProjectMember and ContactPerson, and goes to the project's page.
- `ProjectForm` is the details form the shared Edit details page uses for a project (FS-009): image, name, status, visibility and owner. `ManagerOnlyFieldsMixin` (`fairdm/core/forms.py`) leaves out `visibility` and `owner` for someone who cannot manage the project; `owner` is chosen with `OrganizationChoiceField`.

### The project's page

- `Overview` in `fairdm/core/project/plugins.py` is the project's overview plugin (`RecordOverviewPlugin`, FS-009) with `template_name = "project/project_detail.html"`. Its `check` is `project_is_visible`, and `PrivateRecordNotFoundMixin` makes a private project answer a stranger with "not found"; who may see it is FS-008's. A private project reached from a public dataset in it is to show that it is private, with a lock symbol, instead (US-12, https://github.com/FAIR-DM/fairdm/issues/913); today it answers "not found", and a public dataset in a private project is itself hidden. The team's notice still says none of the project's datasets can be found by anyone else. A project has no Statistics tab (US-13, https://github.com/FAIR-DM/fairdm/issues/406). `DatasetList` is the Datasets tab (`order=100`), listing `Dataset.all_objects.filter(project=…).visible_to(user)`. The Contributors tab is FS-008's, and the Samples and Measurements tabs are FS-013's and FS-014's.
- What the page counts is read through `visible_to(user)`: the datasets, samples and measurements the viewer may see, so the figures equal the tabs. `get_counts` gives the figures and their descriptions; `get_team` the leads (`lead_roles`: project leader, then project manager), the contact person and everyone else; `get_datasets_preview` the `dataset_preview` (5) most recently updated datasets; `get_licenses` the licences of the public datasets the viewer may see; `get_progress` the timeline; `get_details` the fact sheet's details; `get_citation_details` the citation, pointing at the project's DOI or else its permalink (FS-007, FS-019); `get_readiness(page)` the checklist, for someone who may change the project only. The keywords item counts keywords drawn from a vocabulary, while the keywords page edits free keywords only (FS-009), so following it does not yet complete the item; choosing keywords from a vocabulary is #298. `get_type_mix` and `get_growth_chart` are shared (FS-009); the sample map is FS-017's and recent activity FS-009's.
- `project/project_detail.html` extends `overview/page.html` and fills `overview.badges`, `overview.facts`, `overview.notices`, `overview.figures`, `overview.main` (with the project's own `overview.about`, `overview.datasets`, `overview.charts`, `overview.map` and `overview.activity`) and `overview.details_extra` (the timeline row). The charts panel is drawn only when there is something to chart.
- Projects have no subtypes, so a project's page does not look for a type's own template; a portal that wants a different project page overrides `project/project_detail.html` or one of its blocks.

### Deleting a project

- Deleting a project keeps its datasets: each dataset's `project` is set to none, and the dataset keeps its samples, measurements, credits and visibility. Deleting the datasets as well is a choice on the project's delete page; it deletes only the datasets the person may delete (FS-008), keeps the rest, and is refused as a whole if any of the project's datasets is published, because a published dataset cannot be deleted (FS-012). Ruled 2026-12-16 (https://github.com/FAIR-DM/fairdm/issues/297).
- On `main` this is not built: `Dataset.project` is `on_delete=CASCADE`, so a project's datasets are deleted with it, and `prevent_project_deletion_with_datasets`, a `pre_delete` receiver in `fairdm/core/project/models.py`, raises `PublicDatasetsProtect` (carrying the blocking datasets) when the project has a public dataset, however the deletion is attempted.
- On `main` the shared delete page (`DeleteRecord`, FS-009) lists a project's public datasets as what stops it before anyone confirms, and catches `PublicDatasetsProtect` on confirmation to draw the page again in that state. The API's delete answers with `DeleteRefused` (`fairdm/api/viewsets.py`).
- A private dataset whose samples another dataset's measurements were made on also stops the deletion, through `Measurement.sample` (`on_delete=RESTRICT`, FS-013).
- On `main` a published dataset that is private is deleted with its project, because the receiver checks only `visibility`.

### Administration

- `ProjectAdmin` (`fairdm/core/project/admin.py`): search over `uuid`, `name`, `owner__name` and `identifiers__value`; filters on status, visibility and `added`; columns for name, status, visibility, owner, `has_abstract`, `has_start_date` and `added`, the two flags annotated on the queryset. Descriptions, dates and identifiers are inlines, the dates checked by `date_ordering_formset` (`DateInlineFormSet`). Funding and keywords are fields of their own fieldsets.
- Its actions set Concept (`make_concept`), In progress (`make_active`) and Complete (`make_completed`), each described by `status_action_description` in the status's own words, and export the selection as JSON-LD (`export_json`) or DataCite JSON (`export_datacite`) with what they need loaded first.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A project keeps the statuses portals use**: Concept, Planning, In progress, Complete and Searching for collaborators. On Hold and Cancelled were never asked for.
- **An owning organisation is optional.** Creating a project is cheap, and many researchers have no single organisation to name.
- **Funding is held in DataCite's shape and validated**, because handing it on is the only reason to hold it. It stays a JSON field until it becomes a model shared with datasets (#175), so no portal page edits it yet.
- **The create page asks for three things and chooses Public; the model defaults to private.** A person choosing is encouraged to share; a record nobody chose for is not exposed (ADR 0009).
- **Visibility and the owning organisation are offered only to someone who may manage the project**, because they decide who holds rights over it.
- **The page counts only what the viewer may see**, so a visitor's figures match the tabs they can open.
- **Projects do not choose a page template by type**: they have a fixed schema, and a portal overrides the template or its blocks.
- **Deleting a project keeps its datasets unless the person chooses to delete them too** (ruled 2026-12-16, #297). A dataset is cited and credited on its own, so it outlives the project it was filed under; deleting datasets is never a side effect. The choice to delete them deletes only what the person may delete, and is refused whole if any is published (FS-012).
- **Bulk status actions set the status their label names**, and an administrator sees at a glance which projects lack an abstract or a start date.

## Out of scope

- What every record carries, including a project's descriptions, dates, identifiers, keywords, portal ID and creator: FS-007.
- Credit and access: who leads, manages or may see a project, the roles a creator is given and what they allow, and an organisation-scoped visibility (#168): FS-008.
- The overview page's shared anatomy, the six editing pages, the shared delete page and recent activity: FS-009. Lists, search, sorting and filters in general: FS-010.
- Datasets, their create page and their delete rules: FS-012. A project's samples and measurements tabs: FS-013 and FS-014. Publishing a dataset: FS-016.
- The sample map and the area a project covers: FS-017. Citations and metadata formats, including a project's DataCite and JSON-LD: FS-019. The project endpoints of the REST API: FS-020.
- Editing funding through the portal's pages, and funding as a model of its own (#175); a revision history of projects (#170).

## Code

- `fairdm/core/project/models.py` (`Project`, `ProjectQuerySet`, `ProjectDescription`, `ProjectDate`, `ProjectIdentifier`, `PublicDatasetsProtect`, `prevent_project_deletion_with_datasets`), `fairdm/core/project/validators.py` (`validate_funding`), `fairdm/core/choices.py` (`ProjectStatus`)
- `fairdm/core/project/views.py` (`ProjectListView`, `ProjectCreateView`), `fairdm/core/project/urls.py`, `fairdm/core/project/forms.py` (`ProjectForm`, `ProjectCreateForm`), `fairdm/core/project/filters.py` (`ProjectFilter`)
- `fairdm/core/project/plugins.py` (`Overview`, `DatasetList`, `project_is_visible`), `fairdm/core/project/templates/project/project_detail.html`, `project/project_card.html`, `cotton/project/card.html`
- `fairdm/core/project/admin.py` (`ProjectAdmin`), `fairdm/core/project/transforms.py` (`to_datacite`)
- `fairdm/core/editing.py` (`DeleteRecord`, for the protected state), `fairdm/api/viewsets.py` (the delete refusal)
- Docs: `docs/framework/reference/data-model/project.md`, `docs/users/projects/project.md`, `docs/administrators/reference/projects.md`, `docs/administrators/how-to/change-the-status-of-several-projects.md`, `docs/administrators/how-to/export-projects.md`, `docs/framework/how-to/forms-and-lists-in-code/filter-projects-by-vocabulary-keywords.md`, and `docs/adr/0009-a-form-default-and-a-model-default-may-differ.md`
