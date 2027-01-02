# FS-005: Organisations and affiliations

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup), G15 (External identifiers for people, organisations and samples are carried through the record), G21 (A portal supports the research community around it, not only its data)

An organisation is the contributor that stands for an institution, such as a university, an institute, a research group, a company or an agency. It has a type taken from ROR's list, may be part of another organisation, has a city, a country and a point on the map, and carries its ROR ID. A person belongs to an organisation through an affiliation, which has a start and an end, says whether it is the person's primary one, and holds the person's standing there: pending, member, administrator or owner. The owner and the administrators are the organisation's managers: they keep its page right, decide who belongs to it and make other managers. A developer gets organisations, affiliations and their ROR lookup and refresh from `fairdm.contrib.contributors`, with nothing to configure. On a portal a visitor reads an organisation's page and its members. A signed-in person says where they work, keeps that list up to date, asks to manage an organisation's page, or adds an organisation that ROR does not list. Managers edit the organisation and look after its people, and community managers can do both for any organisation.

## User stories

### US-1 — A developer relies on organisations and affiliations — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer reads organisations, their hierarchy and their members through the models and querysets of `fairdm.contrib.contributors`, and asks an organisation who manages it, who may edit it and what its email domains are, without writing those rules again.

**Acceptance scenarios**

1. **Given** an organisation, **When** its type is set, **Then** it must be one of ROR's nine organisation types, and any other value is refused.
2. **Given** a university and a department that names it as parent, **When** either is read, **Then** the department is among the university's `sub_organizations` and the university is the department's `parent`. **Given** the university is deleted, **Then** the department survives with no parent and its members and credits are untouched.
3. **Given** a person and an organisation, **When** a second affiliation of the same person to the same organisation is saved, **Then** it is refused.
4. **Given** an affiliation, **When** its start or end is recorded as a year, a year and month, or a full date, **Then** each is kept at that precision. **Given** it has no end, **Then** it is in `current()`, and with an end it is in `past()`.
5. **Given** a person with several affiliations, **When** one is saved as primary, **Then** it is the only primary one, and the other loses the mark in the same transaction.
6. **Given** an organisation with an owner and an administrator whose affiliations have not ended, **When** `is_managed_by()` is asked, **Then** both answer yes. **Given** either affiliation has ended, **Then** that person answers no. No permission row is stored or revoked for it.
7. **Given** an owner and another current, verified member who has joined the portal with an active account, **When** `transfer_ownership()` is called, **Then** the member becomes the owner and the former owner an administrator, in one transaction. **Given** a pending, ended, unclaimed or deactivated member, **Then** it is refused and nothing changes.
8. **Given** an organisation with a ROR ID, **When** `domains()` is asked, **Then** it answers ROR's domains for it. **Given** one with no ROR ID that is part of another, **Then** it answers its parent's.

### US-2 — A developer's portal keeps its organisations up to date from ROR — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

An organisation with a ROR ID fetches its record from ROR when the identifier is saved or changed, and again every week, and records whether the last fetch worked.

**Acceptance scenarios**

1. **Given** an organisation, **When** a ROR identifier is added to it or its value changes, **Then** a fetch of the ROR record is queued.
2. **Given** a fresh portal, **When** it is migrated, **Then** the periodic task "Refresh profiles from ORCID and ROR" exists, running Mondays at 03:00 in the portal's time zone. **Given** a portal that changed or disabled that task, **When** it is migrated again, **Then** the task is left as it is.
3. **Given** a fetch that works, **When** it is stored, **Then** the record is kept as the organisation's synced data, `last_synced` is that date and `sync_status` is `succeeded`, and the organisation's place and, when blank, its name are taken from the record.
4. **Given** ROR answers 429 with a wait, a server error or a timeout, **When** the fetch fails, **Then** it is retried after the wait or with a growing delay, at most three times, and `sync_status` is `failed` with `sync_error` saying why.

### US-3 — A developer adds a ROR lookup to a form — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer puts `RorChoiceField` on a form of their own, and a person searches ROR by name and chooses one entry.

**Acceptance scenarios**

1. **Given** a form with a `RorChoiceField`, **When** a person types three characters or more of an institution's name, **Then** at most ten active ROR organisations are offered, each with its kind and place.
2. **Given** a chosen entry, **When** the form is saved, **Then** its value is the ROR ID or address as chosen. **Given** a value that is not in the form of a ROR ID, **Then** it is refused.
3. **Given** ROR does not answer, **When** the person searches, **Then** the address answers 503, the field shows its standard failure message, and the form can still be saved.
4. **Given** one caller sending searches faster than anyone types, **When** they pass the limit, **Then** their searches are refused before ROR is asked.

### US-4 — A portal administrator maintains organisations in the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** an organisation open in the administration interface, **When** the page loads, **Then** its members are an editable list and its sub-organisations are listed.
2. **Given** organisations selected in the list, **When** **Sync from ROR** is run, **Then** a fetch is queued for each that has a ROR ID and follows ROR, and the administrator is told how many.
3. **Given** one organisation selected and a new owner chosen in the action bar, **When** **Transfer Ownership** is run by someone with `manage_organization` on it, **Then** the transfer happens. **Given** someone without it, **Then** it is refused.
4. **Given** an organisation that has synced data from ROR, **When** it is opened, **Then** the fields that came from ROR are read-only there.

### US-5 — A user reads an organisation's page and its members — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A visitor opens an organisation named as a project's owner or as someone's affiliation, and learns what it is, where it sits, who belongs to it and what research it is behind.

**Acceptance scenarios**

1. **Given** any organisation, **When** anyone opens its page, **Then** the header gives its logo or initials, its type, its name with a link to its ROR record when it has one, the organisation it is part of, its city and country, and its languages, and the figures give its projects, its datasets and its current members, each linking to its tab.
2. **Given** an organisation that owns some projects and is credited on others, **When** its page is opened, **Then** both are listed and counted once, the owned ones marked, and the public datasets inside its own projects count as its datasets. Its members' own credits are not counted, and private records are neither counted nor listed for any viewer.
3. **Given** current, pending and former members, **When** the page is opened, **Then** only the current members with a verified affiliation are listed and counted: the owner, then administrators, then the others, each group by name. The card has ten places, and with more members the tenth counts the rest and links to the Members tab.
4. **Given** an organisation with a parent and sub-organisations, **When** its page is opened, **Then** the hierarchy card shows the parent, this organisation among the parent's sub-organisations, then its own sub-organisations, each other one linking to its page. **Given** neither, **Then** the card says none is recorded.
5. **Given** an organisation with a point, **When** its page is opened, **Then** a map shows where it is based. **Given** none, **Then** no map card is shown.
6. **Given** an organisation with nothing recorded but its name, **When** a visitor opens it, **Then** every card but the map is shown and says what is missing, and the page head carries its schema.org description.
7. **Given** any organisation, **When** its Members tab is opened, by anyone the page opens for, **Then** it lists the same members in the same order on the People page's cards, comes right after the overview, and says nobody is listed when there is nobody. **Given** a person's page, **Then** it has no Members tab and the address answers "not found".
8. **Given** a signed-in person who is not a member, **When** they open the page, **Then** asking to join is shown as not available yet.

### US-6 — A user who manages an organisation edits its details — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The owner or an administrator sees what the organisation's record still lacks, and changes its logo, name, other names, type, parent, place, description, website and other links.

**Acceptance scenarios**

1. **Given** an owner or administrator on the page, **When** it is shown, **Then** they see a checklist (a ROR ID, a logo, the type, city and country, a description and a website, the logo and website marked optional) and a Manage menu with Edit details and Manage members, and Sync with ROR while the place does not follow ROR. Nobody else sees either.
2. **Given** an owner or administrator, **When** they follow Edit details, a checklist item or the prompt beside an empty description, **Then** they reach the editing page, at the field that fixes the item.
3. **Given** changes saved, **When** they return to the page, **Then** they are told the change was saved, the new values show, and a project the organisation owns and its members' profiles show the new name and logo.
4. **Given** the organisation itself or one beneath it chosen as parent, **When** it is saved, **Then** nothing is saved and the field says why. **Given** the parent cleared, **Then** the organisation is part of nothing and those beneath it are unchanged.
5. **Given** a cleared name, an invalid web address, or a file that is not an image or is larger than the portal accepts, **When** it is saved, **Then** nothing is saved, the field says what is wrong, and the rest of what was typed stays.
6. **Given** an ordinary member, a person with no affiliation, a Data Curator, a superuser, or an administrator whose affiliation has ended or whose account is inactive, **When** they request the editing page, **Then** no edit action is offered and the request is refused, on opening and on saving.
7. **Given** the editing page, **When** it is shown, **Then** it offers no way to change the ROR ID, the members or the owner.
8. **Given** an owner or administrator, **When** they search the parent field, **Then** it lists only the organisations they own or administer, and the parent already stored stays chosen under its name. **Given** another organisation posted as parent, **When** it is saved, **Then** nothing is saved and the field says why. A community manager may choose any organisation.

### US-7 — A community manager edits any organisation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a Community Manager, **When** they open any organisation, owned or not, **Then** Edit details is offered and leads to the same page with the same fields its managers get.
2. **Given** a Community Manager who saves an organisation they have no affiliation to, **When** the page is opened, **Then** it shows the new values, nothing marks the edit as theirs, and its owner, administrators and members are unchanged.
3. **Given** an organisation with no owner and no administrators, **When** anyone who is not a Community Manager requests its editing page, **Then** they are refused.

### US-8 — A user says where they work — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A signed-in person, while setting up their profile (FS-006, where saying they work at no organisation also answers the step) or afterwards from their editing page, finds the organisation they work at in their ORCID record, the portal or ROR, or types its name, and adds it with a department, Since and Until, and whether it is their primary affiliation.

**Acceptance scenarios**

1. **Given** the picker, **When** it opens, **Then** the organisations on the person's ORCID record that they do not have yet come first, then the portal's organisations, and none they already have is offered.
2. **Given** a typed name, **When** the search runs, **Then** the portal's organisations matching by name or other names are listed, then the active ones ROR finds that the portal does not hold, each marked new, and a name nobody holds is offered to add by name.
3. **Given** a picked organisation, **When** the details open, **Then** they ask for a department, Since and Until as partial dates, and whether it is primary, filled from the ORCID record when picked from there.
4. **Given** a Since or Until in the future, or an Until before Since at the precision each was given, **When** it is added, **Then** it is refused in place with what was typed kept.
5. **Given** an organisation only ROR holds, **When** it is added, **Then** the portal gains it with its ROR ID and ROR's details, and the person does not become its owner. **Given** a name nobody holds, **Then** its kind and city are asked as well, the portal gains it, the person becomes its owner, and an Until is refused.
6. **Given** the person has a verified email at one of the organisation's domains, or nobody else manages it, **When** they add it, **Then** they are a member at once. **Otherwise** the affiliation is pending: it shows in their own list and nowhere else until a manager confirms it.
7. **Given** a person with no current affiliation, **When** they add one that has not ended, **Then** it becomes primary. **Given** they choose primary, **Then** it is the only primary one.
8. **Given** ROR cannot be reached, **When** they search, **Then** the portal's organisations and adding by name are still offered, and picking one only ROR held asks them to try again.
9. **Given** a person who has finished setting up, **When** they open their editing page, **Then** it says where their organisations are managed and leads to Where you work, which works as it does while setting up and returns them to the editing page.

### US-9 — A user keeps their affiliations up to date — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a person with affiliations, **When** they open Where you work, **Then** each is a contributor row, primary first, then current before ended, pending and confirmed alike.
2. **Given** a current affiliation that is not primary, **When** they make it primary, **Then** it is the only primary one.
3. **Given** a current affiliation, **When** they mark it ended, **Then** its Until is the current year, it stops being primary, and no other becomes primary in its place. An ended one offers only removal.
4. **Given** any affiliation, **When** they remove it, **Then** it is gone and the organisation stays in the portal. Existing credits keep the organisation they were given.
5. **Given** an owner affiliation, **When** they try to end or remove it, **Then** it is refused and they are told to hand the organisation on first.
6. **Given** an action naming another person's affiliation, **When** it is sent, **Then** nothing changes.

### US-10 — A user asks to manage an organisation's page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A signed-in person opens Manage an organisation from the Community menu, finds their institute with the organisation picker, and asks to manage it, giving their position and a note.

**Acceptance scenarios**

1. **Given** a signed-in person on the page, **When** they type, **Then** the portal's organisations and the ones ROR finds that the portal does not hold are offered, each row leading to that organisation's page for taking control. **Given** a visitor who is not signed in, **Then** they are sent to sign in.
2. **Given** a ROR organisation the portal does not hold, **When** it is chosen, **Then** it is added with its ROR ID first.
3. **Given** an organisation with managers, **When** the person asks, **Then** the request waits for them, who see the person's position, note and any verified email at the organisation's domains. The email does not decide it.
4. **Given** an organisation nobody manages, **When** the person asks, **Then** it is decided as FS-006 describes.
5. **Given** a request already waiting, **When** the person opens the organisation again, **Then** they are told when they asked and who it is with, and cannot send a second. **Given** they already manage it, **Then** they are told so and led to its people.
6. **Given** a person who manages organisations or has asked, **When** they open the page, **Then** it lists each organisation they manage with their standing and what waits for them, and each request with its status and who it is with or when it was decided.

### US-11 — A user who manages an organisation looks after its people — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a manager, **When** they follow Manage members, **Then** the people page lists first who waits: people who say they work there, each with whether they have a verified email at its domains, and requests to manage the page, with position and note. Then the managers, the members, and the groups within it, each leading to its own page.
2. **Given** a waiting person, **When** a manager lists them as a member, **Then** the affiliation is current and verified. **When** declined, **Then** it is removed.
3. **Given** a waiting request to manage, **When** approved, **Then** the person becomes owner if there is none and an administrator otherwise, an existing affiliation being raised rather than a second added, and the request records who decided and when. **When** declined, **Then** it is recorded as declined.
4. **Given** a member who has joined the portal, **When** a manager makes them a manager, **Then** they become an administrator. A member who has not joined cannot be. **Given** an administrator, **When** made a member, **Then** they keep the affiliation and lose the right to manage. A manager removing a member removes the affiliation.
5. **Given** any manager, **When** they look at their own row or the owner's, **Then** they cannot change it or remove it.
6. **Given** the owner and another manager, **When** the owner hands ownership on, **Then** the other becomes owner and the former owner an administrator, in one step.
7. **Given** a Community Manager, **When** they open any people page, **Then** they can do what a manager does except hand ownership on. **Given** anyone else, **Then** they are refused.

### US-12 — A user adds an organisation that ROR does not list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

**Acceptance scenarios**

1. **Given** a search for a name nobody holds, **When** the person chooses to add it, **Then** the form opens with that name, and points to ROR as the place for a university, institute or company.
2. **Given** a name and a kind, and optionally a parent chosen with the picker, a city, a website and a description, **When** saved, **Then** the organisation exists, the person is its owner, and they land on its people page.
3. **Given** a parent that only ROR holds, **When** saved, **Then** the parent is added with its ROR ID and the new organisation is part of it. **Given** ROR does not answer, **Then** the form returns with an error.
4. **Given** no name, no kind, an invalid website, or a name the portal already holds in any case, **When** submitted, **Then** nothing is saved and the error is beside the field. A website typed without a scheme is stored with `https://`.

### US-13 — A user who manages an organisation chooses whether its place follows ROR — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1090

Issue: https://github.com/FAIR-DM/fairdm/issues/879

The owner or an administrator corrects the organisation's city, country or map point, and the weekly refresh stops overwriting it. When they want ROR's values back, one action puts them back and the refresh starts again.

**Acceptance scenarios**

1. **Given** an organisation with a ROR ID, **When** it is added or given its ROR ID, **Then** it is synchronised with ROR. **Given** an organisation without a ROR ID, **Then** it has no synchronisation, no symbol and no action.
2. **Given** a synchronised organisation, **When** a changed city, country or map point is saved on its editing page, **Then** synchronisation turns off. **When** only something else is changed (logo, name, other names, type, parent, description, website or other links), **Then** it stays on.
3. **Given** an organisation whose synchronisation is off, **When** the weekly refresh runs, **Then** the organisation is left untouched.
4. **Given** a manager of the organisation on its page, **When** it is shown, **Then** a small symbol next to the place shows whether it is synchronised, with at most a short tooltip. **Given** anyone else, visitors and members included, **Then** no symbol is shown.
5. **Given** an organisation whose synchronisation is off, **When** a manager uses **Sync with ROR**, **Then** ROR's city, country and map point are put back, synchronisation is on, and the weekly refresh includes the organisation again.


### US-14 — A user reads an organisation's statistics

Issue: https://github.com/FAIR-DM/fairdm/issues/406

A reader wants to see what an organisation's members have produced over time, and which organisations it works with.

**Acceptance scenarios**

1. **Given** an organisation, **When** anyone opens its Statistics tab, **Then** it shows the output of its members over time, and which organisations it works with.
2. **Given** records the viewer may not see, **When** they read the tab, **Then** every figure is taken only over records they may see.
3. **Given** a reader who wants one field plotted against another, or views, downloads or citations, **When** they read the tab, **Then** none is offered: those are left to an addon.

## Behaviour

### The records

- `Organization` is a `Contributor` (FS-004 owns the shared base): name, other names, description, image (its logo), links, languages, identifiers, synced data. It adds `type` (`OrganizationType`, ROR schema 2.1: education, funder, healthcare, company, archive, nonprofit, government, facility, other; one per organisation, may be empty), `parent` (`SET_NULL`, reverse `sub_organizations`), `city`, `country`, `location` (a WGS 84 point). Its default identifier is ROR.
- A parent that would make an organisation part of itself, directly or through others, is refused in `Organization.clean` (`parent_loop`). A stored ROR value validates with or without `https://ror.org/`.
- `Affiliation`: person, organisation, `type` (`MembershipType`: PENDING 0, MEMBER 1, ADMIN 2, OWNER 3), `is_primary`, `start_date` and `end_date` (`PartialDateField`), `department` (for this person at this organisation only). One per person and organisation, one primary per person, both database constraints. Deleting an organisation or a person deletes their affiliations.
- A **member** has a current affiliation of member type or above. A **manager** has a current owner or administrator affiliation. An ended affiliation confers nothing. A pending one, or a primary one that is pending or ended, names no organisation anywhere a reader sees it except the person's own Where you work list.
- `AffiliationQuerySet`: `current()`, `past()`, `owners()`, `managers()`, `primary()`. `Organization`: `domains()`, `has_email_at()`, `has_member()`, `is_managed_by()`, `is_editable_by()`, `owner()`, `transfer_ownership()`, `get_hierarchy()`, `get_descendant_ids()`, `get_current_memberships()`, `get_public_projects()`, `get_public_datasets()`, `get_record_completeness()`.
- **Domains** come from ROR's record, kept in `synced_data` (fetched once when missing). An email is at an organisation when its host is a domain or a subdomain of one. Only addresses allauth has verified count.
- `OrganizationRequest`: person, organisation, `evidence` (`email-domain`, `word`) and its detail, `goes_to` (`managers`, `community`, `domain`), position, note, `status` (`pending`, `approved`, `declined`), `decided_by`, `decided`, `decision_note`. One pending request per person and organisation, a database constraint.

### Rights

- Editing an organisation: `is_editable_by(user)`, an active account that manages it or holds the Community Manager role. Checked on opening and on saving. No superuser or other role term. Someone who both manages it and is a Community Manager sees one edit action. When two editors save at once, the later save wins.
- An organisation with no owner gives nobody a right by membership, and no member is ever made owner automatically.
- The people page: the same people. Handing ownership on: the owner only, and only to another manager.
- In the administration interface, writing an administrator or owner affiliation and transferring ownership need `manage_organization`, which `OrganizationPermissionBackend` derives at check time from a current owner affiliation (and superusers hold).

### Services

- `Affiliating(person)`: `affiliate()`, `end()`, `remove()`, `make_primary()`, `create_organization()` (organisation and owner affiliation together; primary when chosen or the person has no current affiliation; an `end` is refused), `has_confirmed_email_at()`. Each refuses an affiliation that is not the person's. A new affiliation is a member's when the person has a verified email at the organisation or nobody else manages it, pending otherwise.
- `Managing(organization, by)`: `route_for()` (already a manager, then managers, then a verified email at its domains, then the community), `take_control()`, `people_waiting()`, `list_as_member()`, `decline()`, `approve_request()`, `decline_request()`, `make_manager()`, `make_member()`, `remove()`, `hand_over()`. Each write locks the organisation's row. Refusals raise `ManagingRefused` with a sentence to show. No email is sent when a request is decided.
- `Ror`: `search()` (by name, or by ID when the term is one; active organisations only, at most ten), `fetch()`, `data()`, `known()`, `profile()` (the held organisation or a new one made from ROR's whole record by `RORTransform().import_data`). Registry searches are cached for five minutes and counted per person, refused past the limit a minute. The picker asks ROR from three characters.

### Synchronisation from ROR

- Saving or changing a ROR identifier queues `sync_contributor_identifier`. `refresh_all_contributors` queues up to 100 identifiers unsynced or older than seven days. The task stores the record through `record_fetch()` or the reason through `record_failed_fetch()`, the only writers of `sync_status`, `sync_error` and `last_synced`. It fills the organisation's `city`, `country` and `location` from the record's first location, and its name only when blank.
- **Synchronisation is on or off for the whole organisation.** It is on by default for an organisation with a ROR ID. The weekly refresh writes only the place (`city`, `country`, `location`) and a blank name, so saving a changed city, country or map point on the editing page turns synchronisation off, and saving anything else leaves it on. While it is off, the refresh leaves the organisation untouched.
- Only the organisation's managers see the state: a small synchronised or not-synchronised symbol next to the place on its page, with at most a short tooltip. While it is off, a manager is offered **Sync with ROR**, which puts back ROR's values for the place, turns synchronisation on and returns the organisation to the weekly refresh. It is the one entry the Manage menu offers beyond Edit details and Manage members. `Organization.ror_sync` holds the switch, and `follows_ror` is true when the organisation has a ROR ID and the switch is on. The weekly refresh does not queue an organisation whose switch is off, and a sync that reaches one changes nothing. Sync with ROR asks ROR for the record again: when ROR does not answer, nothing changes and the manager is told.

### Pages and addresses

| Address | Name | What |
|---|---|---|
| `community/organizations/` | `organization-list` | The organisations list, filtered by city and country in toolbar dropdowns. Each card counts current members (`get_current_memberships`) and credits on records anyone may see (`get_credit_totals`, the visitor's rule of `get_visible_contributions`) |
| `contributor/<uuid>/` | `contributor:overview` | The organisation's page |
| `contributor/<uuid>/members/` | `OrganizationMembers` plugin | The Members tab, organisations only |
| `contributor/<uuid>/update/` | `contributor:overview-update` | Editing; the form is `FAIRDM_PROFILE_FORMS["organization"]` |
| `welcome/where-you-work/` | `onboarding:affiliations` | Where you work; `?next=profile` returns to the editing page |
| `manage/organizations/` | `onboarding:organization-manage` | Manage an organisation, Community menu, signed-in people |
| `manage/organizations/pick/` | `onboarding:organization-pick` | A picked row, htmx only |
| `manage/organizations/new/` | `onboarding:organization-new` | Add an organisation |
| `manage/organizations/<uuid>/` | `onboarding:organization-take-control` | Take control |
| `manage/organizations/<uuid>/people/` | `onboarding:organization-people` | The people page |
| `autocomplete/ror/` | `autocomplete:ror` | `RorAutocompleteView` behind `RorChoiceField` |

- The page uses the record overview anatomy (FS-009): notices, header, figures, then a wide content column beside a narrow side column, with blocks under the `overview.` prefix. Its first tab is the overview; there are no Statistics or Network tabs. A Statistics tab is US-14, not built (https://github.com/FAIR-DM/fairdm/issues/406). An organisation that does not exist answers "not found".
- The page's side column, in order: checklist, identifiers, links, map (only with a point), hierarchy, recent activity (not yet available). The content column: description, members, projects and datasets (five each, in progress first, then most recently updated), a map of where members work (not yet available). Request to join is shown as not available yet; Sync with ROR is described under Synchronisation from ROR. An identifier whose type has no resolver is listed without a link, and a link or language the portal cannot name is shown as recorded. If the map library fails to load, the page still reads and the header still gives the city and country. The Members tab's queries do not grow with the number of members.
- The editing form (`OrganizationProfileForm`) has sections: logo, name, other names, type and parent; Location (city and country, coordinates); About (description); Online (website, other links). Lists are one per line; empty and repeated entries are dropped. The website is stored as the first link. Removing the logo leaves the initials. The parent is chosen with the organisation picker (FS-002).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Rights are derived from affiliations, never stored.** A demotion takes effect on the next check, and there is no permission row to forget.
- **"Manager" is the owner or an administrator with a current affiliation.** No new membership type. Any manager makes managers; only the owner hands ownership on, and only to another manager.
- **An affiliation carries a membership type, not a position.** "Role" already means what a contributor did on a record.
- **Deleting a parent leaves its sub-organisations with no parent.** Cascading would lose departments and their affiliations for good.
- **Domains come from ROR; a part without a ROR ID takes its parent's**, and only a verified email counts.
- **The organisation page counts its own work**: what it owns and is credited on, public only, for every viewer. Its members' own credits are not its.
- **The checklist and Manage menu follow the affiliation, not the portal role.** Community managers get the edit action alone.
- **An owner cannot end or remove their own affiliation**, so an organisation is never left without one by that route.
- **Declining or removing a person removes their affiliation** rather than putting a false end date on it.
- **The admin keeps its owner-only rule** for writing administrator affiliations; the portal follows the managers rule.
- **The ROR ID is never typed into an editing page**; it comes from ROR when an organisation is added.
- **Synchronisation with ROR is on or off for the whole organisation** (ruled 2026-12-16): "either you want to sync the record or you don't". Editing the place by hand turns it off, and Sync with ROR turns it back on.

## Out of scope

- The shared contributor base, people, their pages and their editing: FS-004.
- The setting-up steps that Where you work sits in, taking control of an organisation nobody manages, and the community manager's review page: FS-006.
- The organisation picker and other searchable fields: FS-002. The four portal roles: FS-003.
- Crediting an organisation or a person under one on a record, and the credits lists: FS-008. Filtering records by an organisation: FS-010.
- Organisation metadata formats and citations: FS-019. People and organisations in the API: FS-020. The home page's "Your organizations" panel: FS-021.
- Emailing a person when a request is decided, and a person's position at an organisation.

## Code

- `fairdm/contrib/contributors/models.py` (`Organization`, `Affiliation`, `OrganizationRequest`), `managers.py`, `choices.py` (`OrganizationType`), `permissions.py`, `admin.py` (`OrganizationAdmin`, `MemberInline`, `SubOrganizationInline`, `AffiliationAdmin`)
- `fairdm/contrib/contributors/services/affiliating.py`, `managing.py`, `registries.py` (`Ror`); `tasks.py`, `receivers.py` (`seed_refresh_task`); `utils/transforms.py` (`RORTransform`)
- `fairdm/contrib/contributors/plugins/overview.py`, `organisation.py`, `update.py`; `forms/profile.py` (`OrganizationProfileForm`); `views/organization.py`; `filters.py`
- `fairdm/contrib/contributors/templates/contributors/overview/organization.html`
- `fairdm/contrib/onboarding/organization_views.py`, `organization_forms.py`, `picker.py`, `urls.py`, `templates/onboarding/organizations/`, `templates/onboarding/welcome/affiliations.html`; `views.py` (`AffiliationsStepView`)
- `fairdm/contrib/autocomplete/fields.py` (`RorChoiceField`), `views.py` (`RorAutocompleteView`)
- `fairdm/menus.py`; `demo/seed/organization_management.py`
- Docs: `docs/users/community/organizations.md`, `docs/users/set-up-your-profile.md`, `docs/framework/reference/record-fields.md`
