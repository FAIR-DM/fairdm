# FS-021: Home pages

**Serves**: G3 (Addons and community-specific views attach to the core models without changes to the framework), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G12 (Private and public data sit side by side, controlled per object)

A portal's address `/` shows two pages. A visitor who has not signed in lands on a page that introduces the portal: what it is for, who runs it, how much public data it holds, its latest datasets and projects, the kinds of samples and measurements it records, the people and organisations behind it and how to join. A signed-in person lands on their dashboard: a welcome that links to their public profile, three ways to start new work, the datasets and projects they hold, the organisations they belong to, their tools and, while they are still setting up their profile, what is left of it. Both pages show what each reader may see and nothing more: the landing page only what anyone may open, the dashboard the person's own records whether public or private. A developer changes the landing page's words and picture with a setting, and changes either page by extending its template and filling the named places it is built from, or by subclassing the view that feeds them, without copying the rest of the page.

## User stories

### US-1 — A developer sets what the landing page says — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal names itself, says what it is for and chooses a picture for the top of its landing page without writing a template.

**Acceptance scenarios**

1. **Given** a portal that sets `HOME_PAGE_CONFIG` with an `eyebrow`, a `title`, a `lead` or an `image`, **When** a visitor opens `/`, **Then** the hero shows them, and a key the setting leaves out keeps its default: "Research data portal", "Welcome to {site_name}", a sentence about FAIR research data, and no picture.
2. **Given** a `title` or `lead` holding `{site_name}`, **When** the landing page renders, **Then** it is filled with the portal's saved name, or `SITE_NAME` when none is saved (FS-002).
3. **Given** a key set to `False`, **When** the landing page renders, **Then** that line is left out.
4. **Given** an `image` that is a path under the portal's static files, **When** the landing page renders, **Then** it is served from the static files. **Given** a path starting with `/` or a full address, **Then** it is used as given. **Given** none, **Then** the hero is drawn in the theme's colours.
5. **Given** a portal with no saved description, **When** the landing page renders, **Then** its about section shows `PORTAL_DESCRIPTION`. **Given** a saved description, **Then** the saved one is shown.
6. **Given** `ACCOUNT_ALLOW_REGISTRATION` on, **When** a visitor reads the landing page, **Then** it offers to create an account. **Given** it off, **Then** it offers to sign in only.

### US-2 — A developer adds, replaces or removes a section of the landing page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal adds a section of its own, such as a funder's acknowledgement or a notice that its records are examples, at the point of the landing page where it belongs.

**Acceptance scenarios**

1. **Given** a portal template `fairdm/landing.html` that extends FairDM's and fills a section's block keeping its content, **When** a visitor opens `/`, **Then** the portal's content appears before or after that section, as the template puts it, and every other section is unchanged.
2. **Given** a block filled without FairDM's content, **When** the page renders, **Then** that section is replaced by the portal's content. **Given** a block filled with nothing, **Then** the section is left out.
3. **Given** a portal template that fills the empty header block, **When** the page renders, **Then** the portal's navigation bar appears above the hero.
4. **Given** a developer writing a page of their own, **When** they draw a landing section's component and pass it its data, **Then** the section renders there as it does on the landing page.

### US-3 — A developer changes what a landing page section shows — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal lists more of its latest datasets, or features chosen ones, by subclassing the home view and routing `/` to it.

**Acceptance scenarios**

1. **Given** a subclass of the home view that sets a limit, such as how many datasets and projects are shown, **When** a visitor opens `/`, **Then** the section shows that many at most.
2. **Given** a subclass that overrides the method feeding a section, **When** a visitor opens `/`, **Then** the section shows what the method returns. **When** it returns nothing, **Then** the section is left out.
3. **Given** the methods FairDM provides, **When** each is called, **Then** it returns only records a visitor who has not signed in may open.

### US-4 — A developer adds, replaces or removes a panel on the dashboard — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal's developer adds a panel of the portal's own to the dashboard's wide or side column, such as a call for contributions or a funder's deadline, or replaces or removes one of the panels FairDM ships, by extending FairDM's dashboard template and filling a named place, without copying the rest of the page.

**Acceptance scenarios**

1. **Given** a portal template that extends FairDM's dashboard and fills a named place in the wide column, **When** a signed-in person opens `/`, **Then** the portal's panel appears at that place and every other panel is where it was.
2. **Given** the same for a place in the side column, **When** a signed-in person opens `/`, **Then** the portal's panel appears at that place in the side column.
3. **Given** a portal template that fills the place of one of FairDM's panels and keeps FairDM's content in it, **When** the page renders, **Then** the portal's content appears beside FairDM's panel, before or after it as the template puts it.
4. **Given** a portal template that fills the place of one of FairDM's panels with something else, or with nothing, **When** the page renders, **Then** FairDM's panel is replaced, or left out.
5. **Given** a place no template fills, **When** the page renders, **Then** it adds nothing a reader can see or a screen reader announces: no heading, no empty card and no space.
6. **Given** a portal's own panels, **When** they are added after the last panel of either column, **Then** they go in the place at the end of that column, whichever FairDM panel is last.
7. **Given** a developer reading the documentation, **When** they look up the dashboard, **Then** every named place is listed in page order, with which column it is in and what fills it by default.

### US-5 — A developer replaces or removes the setting-up panel — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal developer changes or removes what a person is told about setting up their profile, the same way as every other panel of the dashboard.

**Acceptance scenarios**

1. **Given** a portal template that fills both places holding the setting-up panel, `dashboard.setting_up` and `dashboard.setting_up_narrow`, with content of its own and without the panel, **When** a person with setting up left opens the home page, **Then** the portal's content shows where the panel was and the panel does not, at every screen width.
2. **Given** a portal template that fills both places with nothing, **When** a person with setting up left opens the home page, **Then** no panel is shown at any width.
3. **Given** a portal template that keeps the panel and adds content of its own beside it, **When** a person with setting up left opens the home page, **Then** both show.
4. **Given** a portal that has filled the dashboard's `getting_started` place, **When** a person with setting up left opens the home page, **Then** the portal's content and the panel both show, each in its own place.

### US-6 — A developer gives the dashboard data of the portal's own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal shows its people something only it knows, such as their reporting deadlines, by subclassing the home view and adding data for a panel to read.

**Acceptance scenarios**

1. **Given** a subclass of the home view that adds a key to the dashboard's data and a portal template that reads it in a place, **When** `/` is routed to the subclass and a signed-in person opens it, **Then** the panel shows the portal's data, and FairDM's panels are unchanged.
2. **Given** a subclass that sets how many datasets and projects the work panels list, **When** a signed-in person opens `/`, **Then** each panel lists that many at most and still counts every record the person holds.
3. **Given** a developer drawing one of FairDM's dashboard panels on a page of their own, **When** they pass its component the data the home view gives it, **Then** the panel renders there as on the dashboard.

### US-7 — A visitor learns what a portal holds from its landing page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A visitor who has not signed in opens a portal and learns, from one page, what it is for, who runs it, how much it holds, what was added lately, what kinds of samples and measurements it records and who is behind it, and finds their way in.

**Acceptance scenarios**

1. **Given** a visitor who has not signed in, **When** they open `/`, **Then** the landing page opens with no sidebar, no dock and no navigation bar, and its sections come in this order: the hero, the figures, about the portal, the latest datasets, samples and measurements, the community, the new projects, the API, an invitation to join and the footer.
2. **Given** the hero, **When** it is read, **Then** it offers to browse datasets and to explore projects, and to sign in.
3. **Given** a portal holding public records, **When** the figures are read, **Then** they count the public datasets, the samples and measurements a visitor may open (FS-008), the people the portal lists and its organisations. A figure that is zero is left out, and when every figure is zero the band is not drawn.
4. **Given** the about section, **When** it is read, **Then** it shows the portal's name, its description and keywords where it has them, and the organisation that runs it, linked to its website where it has one (FS-002).
5. **Given** datasets of both visibilities, some in private projects, **When** the latest datasets are read, **Then** they are at most three public datasets, the most recently changed first, each as the datasets list draws it (FS-012), with a way to browse the rest. **Given** no public dataset, **Then** the section is not drawn. Where a public dataset sits in a private project is FS-008 US-18.
6. **Given** registered sample and measurement types, **When** that section is read, **Then** each list names the five types with the most records a visitor may open, each with its description, its count and a link to its listing (FS-013, FS-014), and says how many other types there are. **Given** no registered type, **Then** the section is not drawn.
7. **Given** a portal with people and organisations, **When** the community section is read, **Then** it shows up to eight faces of the people credited on the most records a visitor may open, superusers, deactivated accounts and profiles whose name is withheld left out, with how many people the portal lists and a link to them, and up to six organisations credited on the most records a visitor may open, each linked. **Given** a portal with no people and no organisation, **Then** the section is not drawn.
8. **Given** public projects, **When** the new projects are read, **Then** they are at most three, the most recently added first, each as the projects list draws it (FS-011). **Given** none, **Then** the section is not drawn.
9. **Given** the API section, **When** it is read, **Then** it shows an example request to the portal's datasets endpoint and links to the API documentation (FS-020).
10. **Given** a portal that lets people register, **When** the closing section is read, **Then** it invites the visitor to add their data, with ways to create an account and to sign in. **Given** one that does not, **Then** it invites them to sign in and says that administrators create the accounts.
11. **Given** a portal holding more datasets, projects or people, **When** the landing page renders, **Then** it makes no more database queries than it did with fewer.
12. **Given** a signed-in person, **When** they open `/`, **Then** they get their dashboard instead, and nothing of the landing page.

### US-8 — A user returns to their own work from the dashboard — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A signed-in person opens the portal's home page and finds their own datasets and projects, each with its state and what they may do with it, and goes from there to the record they want.

**Acceptance scenarios**

1. **Given** a signed-in person, **When** they open `/`, **Then** the page is named "Dashboard", and its heading welcomes them by name, with one link beside it to their public profile.
2. **Given** a person with no first name, **When** they open `/`, **Then** the welcome names them by their full name, or by their email address when they have no name at all. **Given** a person who holds a dataset or a project, **Then** it welcomes them back.
3. **Given** a person who holds a level on datasets, **When** they open `/`, **Then** their datasets are listed most recently changed first, each linking to its page and showing one state (published, public or private), what they may do with it (view, edit or manage), when it last changed, and how many samples and measurements it holds.
4. **Given** a dataset that is flagged published and is private, **When** it is listed, **Then** it is marked private: a dataset is marked published only when it is both published and public.
5. **Given** a person who holds a level on projects, **When** they open `/`, **Then** their projects are listed the same way, each showing its state (public or private), what they may do with it, when it last changed, and how many datasets it holds.
6. **Given** a person who holds a level on a private dataset, on a dataset in a private project, or on a dataset through its project, **When** they open `/`, **Then** that dataset is listed. **And** a dataset they hold no level on is not listed, whatever its visibility.
7. **Given** a superuser, **When** they open `/`, **Then** their panels list only the records they hold a level on, not every record in the portal.
8. **Given** a person who holds a level on more datasets than the panel lists, **When** they open `/`, **Then** the panel lists a fixed number, most recently changed first, and says how many they hold in all, private ones included. **And** it offers no link to their public profile's tabs as the rest of the list. The same holds for projects.
9. **Given** a record changed by someone else since the person last looked, **When** they open `/`, **Then** it moves up its list: the order is by when the record last changed.
10. **Given** a person holding no dataset, **When** they open `/`, **Then** the datasets panel says what a dataset is and offers to create one. **And** a person holding no project is told what a project is, that they need none to share a dataset, and is offered to start one.
11. **Given** a person reading the page on a phone, **When** they open `/`, **Then** everything in the wide column comes before the side column.
12. **Given** a person holding one record and one holding a hundred, **When** each opens `/`, **Then** the page makes the same number of database queries.

### US-9 — A user reaches their organisations and tools from the dashboard — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a person who is a current member of organisations, **When** they open `/`, **Then** each organisation is listed with its picture or initial, a link to its page, the kind of their membership, and which one is their primary affiliation, the primary one first.
2. **Given** a person whose only affiliations are pending requests or have ended, or who has none, **When** they open `/`, **Then** the panel asks them to name the organisation they work for and links to the list of organisations (FS-005).
3. **Given** a signed-in person, **When** they open `/`, **Then** Tools links to their API tokens, the API documentation and their account settings, each with a line on what it is for. **And** a superuser also gets a link to the control room (FS-023), which nobody else is offered.
4. **Given** a portal that does not route one of the tools' pages, **When** a person opens `/`, **Then** that tool is left out, and the page still renders.

### US-10 — A user starts something new from the dashboard — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

From the home page a signed-in person starts a new project, starts a new dataset, or imports a file into one of the datasets they may import into, chosen from a dialog.

**Acceptance scenarios**

1. **Given** a signed-in person, **When** they choose to start a new project, **Then** the project creation page opens. **And** choosing to start a new dataset opens the dataset creation page.
2. **Given** a person who may import into at least one dataset, **When** they choose to import a file, **Then** a dialog opens listing every dataset they may import into, most recently changed first, each with its project when it has one, including datasets they may edit through their project.
3. **Given** the import dialog, **When** the person chooses a dataset, **Then** that dataset's import page opens (FS-018).
4. **Given** the import dialog, **When** the person types part of a dataset's name or of its project's name, **Then** only the datasets that match are listed. **And** a text that matches none says that nothing matches.
5. **Given** a dataset whose name holds quotes or script, **When** the dialog is drawn and narrowed, **Then** the name is shown as text and never runs as script.
6. **Given** a person who may view a dataset but not edit it, **When** they open the import dialog, **Then** that dataset is not offered.
7. **Given** a person who may import into no dataset, **When** they choose to import a file, **Then** they are told that a file is imported into a dataset and are taken to create one, with no dialog.
8. **Given** a person using only a keyboard, **When** they reach the import choice and activate it, **Then** the dialog opens with focus inside it, the datasets can be reached and chosen from the keyboard, and the dialog closes back to the page.

### US-11 — A user picks up setting up their profile from the dashboard — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A person who chose to finish setting up their profile later (FS-006) sees on the home page what is left of it and how far they have come, and opens the step that is left from there.

**Acceptance scenarios**

1. **Given** a person who has started setting up and not confirmed, **When** they open the home page, **Then** a panel lists each part of setting up that is left, each linking to its step with a line on why it matters, with a bar and a line saying how many parts are done out of how many.
2. **Given** the panel, **When** its parts are read, **Then** they are the parts that make the person citable that are still left, giving their name, saying where they work and linking an ORCID iD (FS-006), and confirming. About you is never listed. **When** a part is done, **Then** it is no longer listed.
3. **Given** a wide screen, **When** the home page opens, **Then** the panel is the first thing in the side column. **Given** a narrow screen, **When** the home page opens, **Then** the panel comes before everything else on the page. Either way it is shown once.
4. **Given** a person who has confirmed, **When** they open the home page, **Then** they are not asked to confirm again, and the panel lists only what still makes them less citable: an ORCID iD while none is linked, where they work while they have no organisation and have not said they work at none, and a citable step they skipped.
5. **Given** a person who said a profile is theirs and whose claim waits for a community manager (FS-006), **When** they open the home page, **Then** a note apart from what is left says that a community manager is checking it and they will be emailed, whether or not anything else is left.
6. **Given** a person who has confirmed with nothing left and no claim waiting, or an account that never started setting up, **When** they open the home page, **Then** there is no panel and no space where it would be.
7. **Given** a person using only a keyboard, **When** they reach the panel, **Then** each part's link can be reached and followed.

## Behaviour

### The address `/`

- `FairDMHomeView` (`fairdm/views/generic.py`), a django-mvp `MVPHomeView`, is routed at `/` as `home` in `fairdm/conf/urls.py`. A visitor gets `landing_template_name` (`fairdm/landing.html`) with the data `get_landing_context` adds; a signed-in person gets `dashboard_template_name` (`fairdm/dashboard.html`) with the data `get_dashboard_context` adds. `get_page_title` names a signed-in person's page "Dashboard", and `get_page_lead` leaves its lead empty because the welcome is the heading.

### The landing page

- `fairdm/landing.html` extends the shell's `base.html` and is built from daisy-cotton-ext page blocks. It empties the shell's `app.sidebar` and `app.dock`, and fills `app.header` with an empty `landing.header` block, so the page has no navigation bar and no site search (FS-010) until a portal fills it. `landing.footer` sits in the shell's `app.footer`.
- Each section is a block holding a component, in this order: `landing.hero` (`c-landing.hero`, from `hero` and `allow_registration`), `landing.stats` (`c-landing.stats`, `portal_counts`), `landing.about` (`c-landing.about`, `about`), `landing.datasets` (`c-landing.datasets`, `latest_datasets`), `landing.types` (`c-landing.types`, `sample_types` and `measurement_types`), `landing.community` (`c-landing.community`, `people`, `people_count` and `organizations`), `landing.projects` (`c-landing.projects`, `latest_projects`), `landing.api` (`c-landing.api`, built from the address of `api:dataset-list`), `landing.join` (`c-landing.join`) and `landing.footer` (`c-landing.footer`). A component with nothing to show draws nothing.
- Each section's data comes from one method: `get_hero()` (`HOME_PAGE_CONFIG` over `hero_defaults`, `{site_name}` filled from `get_portal_name()`, which reads the saved portal identity, else `SITE_NAME`), `get_about()` (the saved description, else `PORTAL_DESCRIPTION`, the keywords and the authority), `get_counts()`, `get_latest_datasets()` (`Dataset.objects.get_visible().with_list_data()`, most recently changed first), `get_latest_projects()` (`Project.objects.get_visible().with_list_data().with_contributors()`, most recently added first), `get_record_types()`, `get_people()` (`Person.objects.real()`, most credited first) and `get_organizations()` (most credited first). `allow_registration` is `ACCOUNT_ALLOW_REGISTRATION`. The limits are the attributes `latest_limit` (3), `record_type_limit` (5), `people_limit` (8) and `organization_limit` (6).
- Every method returns only what a visitor who has not signed in may open: each kind through `released()`, or `all_objects.visible_to(None)`, which is the same.
- The demo portal's `demo/templates/fairdm/landing.html` fills `landing.stats`, keeping the figures, to add a notice after them that its records are examples.

### The dashboard

- `fairdm/dashboard.html` extends `page_view.html`. `page.heading` holds the welcome and `page.actions` one button, "Your public profile". The body is a wide column (`ov-main`) of the person's work and a side column (`ov-side`, labelled "The community"); below `lg` they stack, the wide column first.
- Every place is a block named `dashboard.<place>`. The wide column, in order: `setting_up_narrow`, `getting_started`, `start`, `pick_up`, `attention`, `roles`, `work`, `in_use`, `main_end`. The side column: `setting_up`, `news`, `this_month`, `organizations`, `people`, `tools`, `side_end`. FairDM fills `setting_up_narrow`, `setting_up`, `start`, `work`, `organizations` and `tools`; the others are empty, and `main_end` and `side_end` are for a portal's own panels. A place with nothing in it draws nothing, not even a wrapper. A portal fills places by adding its own `fairdm/dashboard.html` that extends FairDM's: `{{ block.super }}` keeps a panel, and a block filled without it replaces the panel.
- Each panel is a Cotton component in `fairdm/templates/cotton/dashboard/` that takes its data as attributes: `c-dashboard.start`, `c-dashboard.work`, `c-dashboard.organizations`, `c-dashboard.tools` and `c-dashboard.setting-up`. Each carries a `data-card` naming it (`start`, `datasets`, `projects`, `organizations`, `tools`, `setting_up`, `setting_up_narrow`). Rows are `c-overview.row` and panels `c-overview.panel`, as on the record pages.
- `get_dashboard_context` adds one entry, `dash`, holding `welcome` (`get_welcome`), `start` (`get_start`), `work` (`get_work`), `organizations` (`get_memberships`), `tools` (`get_tools`) and, only while `get_setting_up` returns something, `setting_up`.
- `get_work` reads the datasets (`Dataset.all_objects`) and projects the person holds a level on through `with_level(person, ContributionLevel.VIEW)`, which reads contributions only, from the record or the project above, so a superuser's rights do not add records. Each list is at most `dashboard_work_limit` (5) records, ordered by `-modified`, with the full counts beside it. `label_access` sets each record's `access` to the highest level held with two queries per list. A dataset's `state` is `published` when `data_is_public`, else its visibility. Nothing is cached.
- `get_start` gives the addresses of `project-create` and `dataset-create`, and `importable`: every dataset the person holds the edit level on, most recently changed first, each with its name, its project's name, the address of `dataset:imports` and `search`, the two names lower-cased. Importing needs the edit level (FS-008). The dialog, `c-modal` with the id `dash-import`, is opened by a button with `aria-haspopup="dialog"`; it narrows with Alpine, each row carrying its names as a `data-search` attribute that the filter reads, and lists every dataset when scripts do not run.
- `get_memberships` lists `current_affiliations()`, primary first, then by kind and name, each with its organisation, its kind as text and whether it is primary. Pending and ended affiliations are not current (FS-005).
- `get_tools` reverses `account_api_tokens`, `api:api-docs`, `account-center` and, for a superuser only, the control room (`admin:dj_control_room_djcontrolroomdashboard_changelist`) through `safe_reverse`, which gives `None` for a page the portal does not route.

### The setting-up panel

- `get_setting_up` returns `None` for a visitor, and otherwise `Onboarding.objects.status_for(person)`: `None` for a person who never started setting up, or who has confirmed with nothing left and no claim waiting; else `parts` (each a `label`, a `why` and the `url_name` of its step), `done`, `total` and `waiting`. The parts are the steps marked `citable` in `STEPS` (FS-006) that are left, then confirming; a step's `task` is its label here ("Tell us your name", "Add where you work", "Link your ORCID iD") and its `why` the line under it. Linking an ORCID iD is listed right after the name until one is linked. `waiting` counts the person's pending `ProfileClaim`s.
- `c-dashboard.setting-up` draws "Finish onboarding" with a `c-progress` bar, "N of M done" and a link to each part, and, while a claim waits, "Your profile is in review" as a panel of its own. It is drawn in two places: `dashboard.setting_up_narrow`, the first place of the wide column, hidden from `lg` up, and `dashboard.setting_up`, the first place of the side column, hidden below `lg`. A template that replaces or removes the panel fills both places the same way; filling only `dashboard.setting_up` leaves FairDM's panel showing below `lg`.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Every landing section shows only what a visitor may open**, and a section with nothing to show is left out, so a new portal with no records still reads as complete.
- **"Their own work" is the records the person holds a level on**, private ones included and whatever the visibility above them, read from contributions alone, so a superuser's page lists their own records and not the whole portal.
- **A dataset is marked published only when it is published and public**, the test the portal uses to release its data.
- **The work panels list a fixed number and count everything**, with no link to the rest until a page lists every record a person holds (https://github.com/FAIR-DM/fairdm/issues/775). A person's public profile lists public records only, so it is never the link.
- **The import dialog lists every dataset the person may edit and narrows as they type.** A dataset's name reaches the filter as an attribute, never as part of a script expression, because anyone who may edit a record sets its name.
- **No caching.** Each panel makes a fixed number of queries, so a record just created is never missing from the page.
- **The organisations panel lists current memberships only**, with no count of requests to join: a pending request is not a member.
- **Every place is a template block, and an empty one draws nothing**, so later panels and a portal's own fill places without changing the layout. Each column ends with a place for a portal's own panels.
- **The panels are Cotton components whose data are `get_*` methods on the home view**, as the landing page's sections are, so a portal overrides a method rather than patching a module.
- **The setting-up panel has a place at the top of each column**, `dashboard.setting_up` in the side column and `dashboard.setting_up_narrow` in the wide one, and the stylesheet shows one per width, so a person sees it first wherever the page starts. A developer fills or empties both. This supersedes ADR 0051's single place before the columns, as `docs/adr/0057-the-setting-up-panel-has-a-place-in-each-column.md` records.
- **The setting-up panel lists what makes a person citable, and confirming.** About you improves a profile but credits nobody, so it is never listed. A claim waiting for a community manager is noted apart from what is left.

## Out of scope

- The interface shell, its navigation, sidebar and dock, the portal's identity and authority, and the entrance pages: FS-002. The site search in the header: FS-010.
- Setting up a profile: the steps, the hold at the name step, finishing later and confirming: FS-006. A person's public profile and linking an ORCID iD: FS-004. Affiliations and the organisations list: FS-005.
- Who holds a level on a record and what each level allows, importing included: FS-008.
- Creating a project or a dataset, and their cards: FS-011, FS-012. A sample or measurement type's listing: FS-013, FS-014. Importing a file into a dataset: FS-018. API tokens, the API and its documentation: FS-020. The control room: FS-023. The development accounts the screens are compared with: FS-024.
- Plugins, addons and the base views records are drawn with: FS-022.
- Dashboard panels not specified yet, each with an empty place: what needs the person, including requests to join an organisation they run (https://github.com/FAIR-DM/fairdm/issues/768); getting started, walking a new person to a public dataset (https://github.com/FAIR-DM/fairdm/issues/769); their data in use (https://github.com/FAIR-DM/fairdm/issues/770); a panel for each portal role (https://github.com/FAIR-DM/fairdm/issues/771); latest news, this month and the people the person works with (https://github.com/FAIR-DM/fairdm/issues/772); picking up where they left off (https://github.com/FAIR-DM/fairdm/issues/773). A list of every record a person holds a level on (https://github.com/FAIR-DM/fairdm/issues/775).

## Code

- `fairdm/views/generic.py` (`FairDMHomeView`), `fairdm/conf/urls.py` (`home`)
- `fairdm/templates/fairdm/landing.html`, `fairdm/templates/cotton/landing/` (`hero.html`, `stats.html`, `about.html`, `datasets.html`, `types.html`, `type_list.html`, `community.html`, `projects.html`, `api.html`, `join.html`, `footer.html`)
- `fairdm/templates/fairdm/dashboard.html`, `fairdm/templates/cotton/dashboard/` (`start.html`, `tile_title.html`, `work.html`, `organizations.html`, `tools.html`, `setting_up.html`), `fairdm/templates/cotton/overview/row.html`, `fairdm/templates/cotton/overview/panel.html`; the signed-in dashboard's block of `fairdm/static/css/fairdm.css`
- `fairdm/contrib/onboarding/models.py` (`Onboarding.objects.status_for`), `fairdm/contrib/onboarding/steps.py` (`Step`, `STEPS`)
- `fairdm/core/managers.py` (`with_level`), `fairdm/core/overview.py` (`safe_reverse`)
- Settings: `HOME_PAGE_CONFIG`, `PORTAL_DESCRIPTION`, `ACCOUNT_ALLOW_REGISTRATION`
- `demo/templates/fairdm/landing.html`
- Docs: `docs/portal-developers/reference/home-page.md`, `dashboard-page.md`, `components.md`, `docs/framework/guides/templates-and-components.md`, `docs/portal-developers/guides/home-page-and-look.md`, `change-what-a-home-page-section-shows.md`, `docs/users/home.md`, and `docs/adr/0004-portal-apps-precede-framework-apps.md`, `0043-the-operations-dashboard-is-for-superusers-only.md`, `0051-the-setting-up-place-holds-one-element.md`
