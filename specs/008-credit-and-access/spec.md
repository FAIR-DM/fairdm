# FS-008: Credit and access on a record

**Serves**: G4 (Contributions can be recorded and revised against any object in the core model), G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup), G12 (Private and public data sit side by side, controlled per object)

A project, a dataset, a sample and a measurement each credit the people and organisations behind them, and each says who may open it, change it and manage it. One contribution joins a contributor to a record: it carries the contribution roles they played, which are credit and nothing else, their place in the order the record names its people, whether the record's citation names them, the organisation a person is credited from on that record, and, for a person, a level of access: view, edit or manage, each including the one before. A level on a project reaches its datasets, and a level on a dataset reaches its samples and measurements. A private record opens only to the people holding a level on it or above it and to portal staff whose role reaches every record; anyone else is told it does not exist. A dataset's own visibility decides who may read it: a project's visibility bears on nothing beneath it, so a team keeps a dataset private, under embargo for instance, by making the dataset private. A sample or measurement is released to everyone once its own dataset is public and published, and publishing a dataset makes it public (FS-016). A developer asks one question of a record, `has_perm`, and lists records with the same rule. On a portal, a record's team credits people and organisations on its Contributors tab, including someone the portal does not hold yet, found through ORCID or ROR or entered by name; lets a colleague into a private record by listing them; puts its people in the order the record is cited in; and can never leave a record without someone to manage it. A Data Curator steps in on any record. What a person or organisation is credited on is read from the same credits. Today a private project still hides the datasets beneath it, and the portal-wide listings test publication without visibility; both are to change (US-17, US-18).

## User stories

### US-1 — A developer credits a contributor on a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A credit is one entry per contributor per record, whatever they did, so a person who collected and analysed appears once.

**Acceptance scenarios**

1. **Given** a person or an organisation and a project, dataset, sample or measurement, **When** they are credited, **Then** one contribution records the pair, and its roles are drawn from the group the contributor roles vocabulary keeps for that record's type. A sample or measurement of a registered type is credited like its base record.
2. **Given** a contributor already credited on a record, **When** they are credited again under another role, **Then** the role is added to the credit already there. **When** a second contribution for the same pair is saved, **Then** it is refused.
3. **Given** a role from another record type's group, **When** it is saved on a credit, **Then** it is refused.
4. **Given** a person credited with no organisation named, **When** the credit is read, **Then** it names none, whatever their primary affiliation. **Given** an organisation named on the credit, **When** the person's affiliations later change, **Then** the credit keeps it. **When** that organisation is deleted, **Then** it is refused, because it stays listed on the record for as long as anyone there is credited from it.
5. **Given** a person credited on a record for the first time, **When** the credit is read, **Then** they hold the view level and are named in the record's citation. **Given** an organisation, **Then** it holds no level.
6. **Given** a superuser, **When** they are credited outside debug mode, or a credit is moved to them, **Then** it is refused. **Given** a person made a superuser after being credited, **Then** they keep the credit and it can still be edited.
7. **Given** a person holding a level through a credit, **When** the credit is deleted, on its own or with others in one deletion, **Then** the level goes with it.
8. **Given** a person or organisation who holds a credit, **When** they are deleted, **Then** the deletion is refused and the credit stays; their credits must be deleted or moved first, or the profile merged. **Given** one with no credit, **Then** it is deleted.
9. **Given** a script that credits a contributor with `add_to` or `add_contributor`, **When** the contributor is a superuser or the visitor account, or a role is not one the record's type offers, **Then** the credit is refused and nothing is saved. **Given** a credit already there, **Then** the roles are added and its level, organisation and place are kept.

### US-2 — A developer asks what a person may do on a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

**Acceptance scenarios**

1. **Given** a person at the view level on a record, **When** `has_perm` is asked for the record's view permission, **Then** it is granted. **Given** the edit level, **Then** the change, add, import and metadata permissions are granted too. **Given** the manage level, **Then** the delete, contributor, settings and publish permissions are granted as well.
2. **Given** a permission a core record declares that is mapped to no level, **When** it is asked, **Then** it is refused to everyone a portal role does not reach.
3. **Given** a level on a project, **When** a dataset in it is asked about, **Then** the level applies there. **Given** a level on a dataset, **Then** it applies to the dataset's samples and measurements. **Given** a measurement in a different dataset from its sample, **Then** a level on the sample's dataset gives nothing over the measurement.
4. **Given** a person holding one level on a record and another on a record above it, **When** they are asked about, **Then** the higher applies.
5. **Given** a person whose account is not active, **When** they are asked about, **Then** they hold nothing, and their stored level is kept.
6. **Given** a permission stored with django-guardian for a person on a project, dataset, sample or measurement, **When** it is asked, **Then** it grants nothing.
7. **Given** a person who holds a portal role, **When** they are asked about a record they are not credited on, **Then** they are answered by the role's rights (FS-003), which no level changes.
8. **Given** a person and a level, **When** `with_level(user, level)` is called on a record type's queryset, **Then** it returns the records they hold at least that level on, on the record or from above. **When** `accessible_to(user, level)` is called, **Then** it also returns every record for someone a portal-wide right reaches.

### US-3 — A developer shows each viewer only the records they may see — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A developer writing a page, a list or an export asks the record type for what a viewer may see, and gets the rule every other surface applies.

**Acceptance scenarios**

1. **Given** a private project or dataset, **When** someone who holds no level on it or above it, and no portal-wide right, requests it through a page built on the shared page classes, **Then** the page answers "not found", as for a record that does not exist.
2. **Given** a private dataset, **When** datasets are read through `get_visible()`, **Then** it is left out. Where a public dataset sits in a private project is US-17.
3. **Given** a sample or measurement whose own dataset is private and not published, **When** `visible_to(user)` is read for a visitor or a person holding no level on it, **Then** the record is left out. **Given** one whose dataset is public and published and in no private project, **Then** it is returned for everyone.
4. **Given** a person holding the view level on a dataset or its project, **When** `visible_to(user)` is read, **Then** the dataset's samples and measurements are returned whatever the dataset's flags. **Given** a person listed on one sample only, **Then** that sample is returned and its siblings are not.
5. **Given** a superuser or a Data Curator, **When** `visible_to(user)` is read, **Then** every record is returned.
6. **Given** a sample or measurement of a registered type, **When** its page asks whether the viewer may see it, **Then** the base record's rule answers, whatever manager the type declares.

### US-4 — A developer reads what a contributor is credited on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

**Acceptance scenarios**

1. **Given** a contributor credited on a project, a dataset, a sample and a measurement, the last two of registered types, **When** their credits are read, **Then** each of the four is reported, with counts by kind.
2. **Given** contributors credited alongside one another, **When** a contributor's collaborators are read, **Then** they are the others credited on the same records, most often first.
3. **Given** credits under several roles, **When** the credits under one role are asked for, **Then** only those are returned.
4. **Given** a person credited on a public project, a private project and a private dataset, **When** the projects and datasets a profile may name are read, **Then** only the public project is returned, for every viewer. Where a public dataset sits in a private project is US-17. **Given** an organisation, **Then** the projects it owns and the datasets in them count too, none twice.
5. **Given** a contributor, **When** the samples or measurements associated with them are read, **Then** they are those credited to them, those in a dataset credited to them and those in a dataset of a project credited to them, unfiltered by who is looking, for the caller to narrow.

### US-5 — A developer brings a portal up to date without anyone losing access — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

**Acceptance scenarios**

1. **Given** a portal whose people hold rights over core records stored with django-guardian, **When** it is migrated, **Then** each person is credited on each such record at the lowest level that covers every right they held, and is listed on it.
2. **Given** rights stored for a group, **When** it is migrated, **Then** each current member of the group gets the level those rights map to.
3. **Given** a person already credited who held no rights over the record, **When** it is migrated, **Then** they hold the view level.
4. **Given** a person's credit that already names an organisation, **When** it is migrated, **Then** the organisation stays the one they are credited from and is listed on the record. **Given** one that names none, **Then** it still names none.
5. **Given** a person who could change a dataset and not delete its samples by a right of their own, **When** it is migrated, **Then** they can still change them, and deleting a sample needs the manage level.
6. **Given** stored rights held by a superuser, by the placeholder for anonymous visitors, or for a permission no level covers, **When** it is migrated, **Then** none of them becomes a credit. **Given** a person who cannot sign in, **Then** they are listed all the same.

### US-6 — A user credits the people and organisations behind a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A data manager credits the colleagues and the funder behind a dataset, then the person who collected one of its samples and the one who made one of its measurements, each with the roles that describe what they did.

**Acceptance scenarios**

1. **Given** a project, dataset, sample or measurement, **When** someone who may open it views its page, **Then** a Contributors tab is offered beside the overview. It lists the people credited on the record, each with their roles and the organisation they are credited from there, and separately the organisations on the record, each list with its count.
2. **Given** someone who may manage the record, **When** they open the tab, **Then** an Add button is offered with each list, and each opens its own sheet over the tab.
3. **Given** a manager, **When** they add a person or an organisation the portal holds, **Then** it is listed on the record and named wherever the record names its contributors, the lists redraw and a short notice says so.
4. **Given** a manager editing a contributor, **When** the roles are offered, **Then** they are those the roles vocabulary groups for the record's type, Project Member is ticked and locked where the record offers it, and the roles field links to a page that explains each role.
5. **Given** a manager who changes a contributor's roles and saves, **When** the record is read, **Then** it shows the new roles, and the contributor's level is unchanged unless it was changed in the same edit.
6. **Given** a contributor already on the record, **When** the portal is searched to add them again, **Then** they are not offered, and a second entry cannot be made.
7. **Given** a manager who removes a contributor, **When** they choose Remove, **Then** the contributor is removed at once, with no confirmation step, and a notice offers Undo. **When** Undo is used within five minutes on the same record, **Then** they return with the same roles, level, organisation, citation setting and place in the order. An Undo sent to another record is refused. After that they must be added again, and start at the view level.
8. **Given** a contributor added without a role, **When** the tab is read, **Then** they are listed with none.
9. **Given** an organisation on the record, **When** anyone who may open the record reads the tab, **Then** it is shown by its logo, or its initials when it has none, and its name, and leads to its own page.
10. **Given** someone who may open the record and may not manage it, signed in or not, **When** they read the tab, **Then** they see both lists and no control for adding, editing, removing or reordering, and nobody's level. **When** they request any of those changes directly, **Then** they are refused and nothing changes; a visitor who is not signed in is sent to sign in first.
11. **Given** a sample or measurement of a type the portal registered, **When** its page is opened, **Then** the tab works as on any other, with no work by the portal's developer.
12. **Given** a record with no contributors, **When** a manager opens the tab, **Then** both lists say they are empty and both Add buttons are offered.

### US-7 — A user credits a person from where they were at the time — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A researcher did the fieldwork at one institute and has since moved. The dataset's manager credits them from the first institute, and the dataset keeps saying so when they move again.

**Acceptance scenarios**

1. **Given** a manager adding a person who has affiliations, **When** the person is chosen, **Then** the manager is asked which organisation the person is credited from on this record: the organisations from the person's ORCID record first when they came from ORCID, then their own affiliations, current and earlier, then every other organisation in the portal, searchable by name, or none. Their primary affiliation is chosen to begin with.
2. **Given** an organisation the portal does not hold, **When** it is wanted, **Then** a New row makes it, from ROR or by name alone.
3. **Given** a person added with an organisation, **When** the tab is read, **Then** the person is shown with it, and it is among the record's organisations, once.
4. **Given** a person credited from one organisation, **When** their primary affiliation later changes, **Then** the record still shows the one chosen for it. **Given** a person credited from none, **Then** they are shown with none, whatever their profile says.
5. **Given** a person on the record, **When** a manager opens their Edit sheet, **Then** the same choice is offered with the current one selected, and saving another changes the record and nothing else. Choosing an organisation never adds an affiliation to the person.
6. **Given** an organisation that people on the record are credited from, **When** a manager looks at it, **Then** removing it is not offered and the reason is given. **When** its removal is requested directly, **Then** it is refused, nothing changes, and those people are named.
7. **Given** an organisation nobody on the record is credited from, **When** a manager removes it, **Then** it goes and a notice offers Undo. **Given** one that was listed through a person who is then removed or credited from elsewhere, **Then** it stays on the record and can now be removed.
8. **Given** an organisation picked from a person's ORCID affiliations, **When** the portal holds one with the same ROR ID, **Then** that one is used. **When** the affiliation carries a Funder Registry, Ringgold or GRID ID instead, **Then** it is resolved to a ROR ID through ROR and matched by it. **When** nothing matches by ROR ID or by name, **Then** an organisation is made.

### US-8 — A user credits someone who is not in the portal yet — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A dataset's manager credits a collaborator who has never used the portal, found through ORCID, and a retired technician with no ORCID iD, by name.

**Acceptance scenarios**

1. **Given** the sheet for adding a person, **When** it opens, **Then** it searches the portal's people not yet on the record by name or ORCID iD, and a name or iD nobody in the portal has appears as a New row. The sheet for adding an organisation searches the portal's organisations the same way, by name.
2. **Given** either sheet, **When** the manager goes back a step, **Then** the sheet returns one step with what was entered still there. **When** the sheet is closed, **Then** nobody is added.
3. **Given** a New row for a person, **When** it is chosen, **Then** ORCID is asked who it knows under that name, typing in the name and affiliation boxes narrows the matches, and each match shows enough to tell namesakes apart. **When** there are none, **Then** the step says so and the person can be added by name alone. **Given** a New row for an organisation, **Then** ROR is asked the same way.
4. **Given** a match chosen from ORCID or ROR, **When** it is added, **Then** a profile is made with its name and its identifier, a person with no account, unless the portal already holds one under that identifier, which is used instead.
5. **Given** a person added by name alone, **When** the given names and family name are confirmed, **Then** a profile is made with no account and no email address, and none is asked for. **When** the family name is missing, **Then** nothing is made and the field says what is needed.
6. **Given** a name that matches a person the portal holds, **When** the manager confirms, **Then** the matching profiles are offered before anything is made, and the new one can still be made. **Given** an organisation's name the portal already holds, **Then** the existing organisation is offered and no second one is made.
7. **Given** a person being added, **When** the affiliation step is passed, **Then** the roles step follows, and Add closes the sheet with the person at the view level.
8. **Given** a registry that cannot be reached, or a manager past 60 registry searches in a minute, **When** they search it, **Then** the step says so and nothing is added from it, while the portal search and adding by name alone keep working. **Given** the same search repeated within five minutes, **Then** it is answered without asking the registry again.
9. **Given** an ORCID record with no public name, or a ROR record that is withdrawn, **When** it is found, **Then** it cannot be chosen. **Given** a search matching many entries, **Then** the step shows the first ones and says there are more.

### US-9 — A user lets a colleague into a private record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A principal investigator lets a new postdoc into a private dataset, raises them a week later so they can change it, and removes a visiting student when their stay ends, without asking a portal administrator.

**Acceptance scenarios**

1. **Given** a private record, **When** a person is added to it, **Then** they can open it and not change it.
2. **Given** a manager editing a person, **When** the Edit sheet opens, **Then** it sets their level, view, edit or manage, each with a hint, in the same place as their roles and their organisation, saved together. A level the person holds from a record above is the lowest offered, lower ones are disabled, and a refused save saves nothing.
3. **Given** a person at the edit level, **When** they use the record's editing pages, **Then** they succeed, and changing its contributors, its visibility, the record it sits under or deleting it is refused.
4. **Given** a person at the manage level, **When** they change the record's contributors or its visibility, move it or delete it, **Then** they succeed.
5. **Given** a person whose level is lowered or who is removed, **When** they next try what they may no longer do, **Then** they are refused, unless they hold it from a record above.
6. **Given** an organisation on a private record, **When** one of its members who is not a contributor requests the record, **Then** they are refused. **When** a manager edits the organisation's entry, **Then** no level is offered, only its roles.
7. **Given** a person holding a level on a dataset, **When** they open one of its samples or measurements, **Then** they hold the same level there without being listed on it. The same holds for a project and its datasets.
8. **Given** a person holding a level from a record above, **When** a manager opens the tab, **Then** they are shown under "Access from other records" with the level and where it comes from, without actions.
9. **Given** a person listed on a dataset in a private project they hold nothing on, **When** they open the dataset, **Then** it opens, and the project stays closed to them.
10. **Given** a signed-in person who holds no level on a private record or above it and no portal role that reaches it, **When** they request the record, any of its tabs or any of its editing pages, **Then** they get the same answer as for a record that does not exist.
11. **Given** a public project, or a public dataset in no private project, **When** anyone opens it, **Then** it opens whatever level they hold, and levels still decide who may change and manage it. A public dataset in a private project is US-18.

### US-10 — A user managing a record sees that a level has not taken effect yet

Issue: https://github.com/FAIR-DM/fairdm/issues/910

A manager raises someone who has not claimed their profile yet. The tab tells them the level is kept and will apply once that person can sign in.

**Acceptance scenarios**

1. **Given** a person credited on a record who has no active account, **When** a manager sets their level, **Then** it is kept, and the Edit sheet and the person's row tell the manager that it has not taken effect yet.
2. **Given** that person once their account is active, **When** the manager reads the tab, **Then** nothing says so any longer, and the level applies.
3. **Given** a viewer who may not manage the record, **When** they read the tab, **Then** nothing about it is shown.

### US-11 — A user's record always has someone who can manage it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A researcher creates a project and a dataset and finds themself listed on both as a manager. They cannot remove themself until a colleague can manage the dataset too.

**Acceptance scenarios**

1. **Given** a signed-in person who creates a project or a dataset on its create page, **When** it is saved, **Then** they are listed on it at the manage level as Creator, ProjectMember and ContactPerson. **Given** a person who creates any record through the REST API, **Then** they are listed on it at the manage level. **Given** a superuser, **Then** the record is created and they are not listed.
2. **Given** a record with one person who counts as able to manage it, **When** anyone tries to remove that person or lower their level, **Then** it is refused with the reason and nothing changes. A person counts when they have an active account and hold the manage level on the record or above it; holders of portal roles do not count.
3. **Given** a record with two people who count, **When** one of them is removed or lowered, by themself or by the other, **Then** it is saved. **Given** a sample whose only listed manager is removed while someone manages its dataset, **Then** it is saved.
4. **Given** two managers who each remove the other at the same moment, **When** both requests arrive, **Then** at most one is saved.
5. **Given** a record whose only manager has no active account, **When** a second person is raised to manage, **Then** the second counts and the first does not, so the second cannot then be removed or lowered.
6. **Given** a dataset, sample or measurement, **When** it is moved to another project or dataset and that would leave nobody who counts, **Then** the move is refused. **When** it is moved otherwise, **Then** it loses what people held through the old parent and gains what the new one gives.
7. **Given** a manager who loses the manage level while a change to the contributors is half made, **When** they save, **Then** it is refused and nothing changes.

### US-12 — A user who adds a sample or a measurement from the portal's pages manages it

Issue: https://github.com/FAIR-DM/fairdm/issues/911

A researcher adds a sample to a dataset they may change (FS-013) and is listed on it as its manager, as on a project or dataset they create.

**Acceptance scenarios**

1. **Given** a signed-in person who adds a sample or a measurement from the portal's pages, **When** it is saved, **Then** they are listed on it at the manage level.
2. **Given** a superuser who adds one, **When** it is saved, **Then** it is added and they are not listed.

### US-13 — A user puts a record's people in the order it is cited in — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A dataset is about to be cited in a paper. Its manager drags the lead author to the top, the supervisor to the end, and leaves a technician credited but out of the citation.

**Acceptance scenarios**

1. **Given** a record with several people, **When** a manager chooses Reorder, **Then** a sheet lists them with a drag handle each. **When** they move one, with the pointer or with the arrow keys on its handle, and choose Save order, **Then** every viewer sees the new order. **When** they close the sheet without saving, **Then** nothing changes.
2. **Given** a record whose people are reordered, **When** its overview or its citation names people, **Then** they appear in that order. **When** it names organisations too, **Then** they follow the people.
3. **Given** a record with several organisations, **When** the tab is read, **Then** they are in a fixed order: the affiliations of the people who lead the record, then organisations that lead it themselves, then those credited directly in their order, then those that are only an affiliation, by name. No control moves one.
4. **Given** people in a set order, **When** a person is added, **Then** they go last and nobody else moves. **When** one is removed or edited, **Then** the others keep their order, and an Undo returns the removed person to their place.
5. **Given** the Reorder sheet, **When** a manager switches a person's eye off and saves, **Then** the person stays credited and listed on the tab, and the record's citation, its citation downloads and the creator lists of its metadata leave them out. **When** it is switched on again and saved, **Then** they are named again. A person newly credited is named.
6. **Given** a record whose people are all switched off, **When** its citation is written, **Then** it names the organisations.
7. **Given** someone who may not manage the record, **When** they request a change of order, **Then** it is refused and nothing changes.

### US-14 — A Data Curator steps in on any record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

A team's only manager has left. A Data Curator raises a remaining contributor to manage, without being listed on the dataset.

**Acceptance scenarios**

1. **Given** a person holding the Data Curator role, **When** they open any record, private or public, **Then** they can view it, change it and manage its contributors without being credited on it.
2. **Given** a Data Curator who changes a record's contributors, **When** the record is read, **Then** they are not listed and nothing marks the change as theirs.
3. **Given** a record with nobody who counts as able to manage it, **When** a Data Curator raises a contributor to manage, **Then** it is saved.
4. **Given** a Data Curator, **When** they try to remove or lower the last person who counts, or remove an organisation people on the record are credited from, **Then** they are refused like anyone else.
5. **Given** a person holding only the Community Manager or the Developer role, or removed from the Data Curator role, **When** they request a private record they are not credited on, **Then** they are refused.

### US-15 — A visitor never learns that a private record exists — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

**Acceptance scenarios**

1. **Given** a private project or dataset, **When** a visitor or a person holding nothing on it requests its page, any of its tabs, its Contributors tab, its editing pages, its citation and metadata addresses or its record in the REST API, **Then** each answers as for a record that does not exist. A private project reached from a public dataset in it is FS-011 US-12.
2. **Given** a sample or measurement of a private dataset that is not published, **When** such a viewer requests its page or its record in the REST API, **Then** it answers as for one that does not exist.
3. **Given** a private record, **When** its address is requested by such a viewer, **Then** nothing in the answer differs from the answer for an address nothing was ever stored at.

### US-16 — A user sees what a person or organisation is credited on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/912

**Acceptance scenarios**

1. **Given** a person credited on public and private projects and datasets, **When** anyone reads their page, the person included, **Then** its figures, cards and Projects and Datasets tabs count and list the public projects and the public datasets, and no private one. Where a public dataset sits in a private project is US-18.
2. **Given** an organisation, **When** its page is read, **Then** the projects and datasets it is credited on, those it owns and those in its projects are counted and listed by the same rule, none twice.
3. **Given** a person's collaborators, **When** they are listed on their page, **Then** they come only from credits on records the page may name: public projects, public datasets, and samples and measurements the viewer may see. A collaborator met only on a private record is not shown. Where a record sits in a private project is US-18.

### US-17 — A developer releases a dataset and its records by the dataset's own visibility

Issue: https://github.com/FAIR-DM/fairdm/issues/913

A developer writing a page, a list, a picker or an export asks the record type what a viewer may see and gets one rule, in which a project's visibility plays no part.

**Acceptance scenarios**

1. **Given** a public dataset in a private project, **When** datasets are read through `get_visible()`, or a dataset is asked whether it opens to everyone, **Then** it is included. **Given** a private dataset in a public project, **Then** it is left out.
2. **Given** a sample or measurement whose own dataset is public and published, **When** `released_to_everyone()` or `visible_to(user)` is read for a visitor, **Then** it is returned whatever the visibility of the dataset's project. **Given** one whose dataset is private, or public and not published, **Then** it is left out.
3. **Given** a dataset that is published and private, **When** its samples and measurements are read for a visitor by any of these methods, **Then** none is returned.
4. **Given** a person credited on a public dataset in a private project, **When** the projects and datasets a profile may name are read, **Then** the dataset is returned and the project is not.
5. **Given** every queryset method, filter and permission check a page, list, export, picker or the REST API reads to decide what a viewer may see, **When** it is read, **Then** none of them reads a project's visibility for a dataset, a sample or a measurement.

### US-18 — A user keeps a dataset private, or opens it, whatever its project

Issue: https://github.com/FAIR-DM/fairdm/issues/913

A team works in a private project. One of its datasets is published and public, so anyone can read and reuse it; another is under embargo, so the team keeps that dataset private until the embargo ends.

**Acceptance scenarios**

1. **Given** a public dataset in a private project, **When** a visitor opens it, finds it in the datasets list, the site search or the home page, or reads it through the REST API, **Then** it is there as any public dataset is. **When** it is published, **Then** its samples and measurements are shown, counted and offered wherever the portal shows them.
2. **Given** a private dataset, **When** a visitor or a person who holds nothing on it or above it looks for it or its records anywhere, **Then** none is shown, whatever the visibility of its project.
3. **Given** a dataset that is published and private, **When** a visitor opens the portal-wide listings of samples and measurements, **Then** its records are not listed, counted or offered among a filter's choices, as on every other page.
4. **Given** a person or organisation credited on a public dataset in a private project, **When** anyone reads their page, **Then** the dataset is counted and listed, and so are its samples and measurements once it is published. The private project is not.
5. **Given** a public dataset in a private project, **When** a visitor opens its page, **Then** it names and links its project, and following the link tells them only that the project is private (FS-011 US-12).
6. **Given** a private project, **When** someone holding nothing on it requests the project itself, its tabs or its editing pages, **Then** it stays closed to them as US-15 describes.

## Behaviour

### Credit

- `Contribution` (`fairdm/contrib/contributors/models.py`) is an `OrderedModel` joining a `Contributor` (a person or an organisation, FS-004 and FS-005, held with `PROTECT` so one with credits cannot be deleted) to a project, dataset, sample or measurement through a generic relation, unique per record and contributor. It carries `roles` (contributor role concepts), `affiliation` (the organisation a person is credited from, `SET_NULL`), `level` (a `ContributionLevel`, empty for an organisation), `in_citation` (default on) and `order`. Each record's `contributors` relation reads its credits; `people()` and `organizations()` on its queryset split them.
- The roles offered on a record are the group its model names in `CONTRIBUTOR_ROLES` (`fairdm/core/vocabularies.py`, from the vocabularies FS-007 loads). A role from another group is refused when saved. A role confers no right.
- Credits are made through `Crediting(record)` (`fairdm/contrib/contributors/services/crediting.py`): `add`, `credit` (adds roles to a credit already there, or makes one through `add` and then adds them), `update` (roles, level and organisation, with `UNCHANGED` leaving the organisation as it is), `remove`, `make_creator`, `would_leave_no_manager` and `credited_from`, each inside a transaction that locks the record's row. `Contribution.add_to`, `Contributor.add_to` and `BaseModel.add_contributor` (`fairdm/core/abstract.py`) delegate to `credit`, so they refuse a superuser, the visitor account and a role the record's type does not offer, and start a person at the view level. A superuser cannot be saved as a contributor outside debug mode, whichever way the credit is made.
- Nothing fills a credit's organisation from the person's profile. Choosing one for a record never adds an affiliation to the person. An organisation a person is credited from is listed on the record and cannot be removed while anyone is credited from it; it stays when they leave.

### The Contributors tab

- `ContributionList` (`fairdm/contrib/contributors/plugins/tab.py`) is registered on `Project`, `Dataset`, `Sample` and `Measurement` as the Contributors tab (`contributors/`), so every registered type has it. Its pages are `AddPerson` and `AddPersonStep` (`plugins/tab_people.py`), `AddOrganization` (`plugins/tab_organizations.py`), and `EditCredit`, `CreditOrganization`, `RemoveCredit`, `UndoRemove` and `Reorder` (`plugins/tab_credits.py`), all on `ContributorsBase` (`plugins/tab_base.py`). Each change is made in a sheet over the tab; the region redraws with a short notice. The tab opens to whoever may open the record and answers like its overview otherwise; its changing pages need the manage level and answer 403 to someone who may open the record and not manage it.
- People are listed in their order, organisations in the fixed order of US-13. People who hold a level from above without being listed appear to a manager under "Access from other records". A person's level shows only in their Edit sheet. Where the record offers Project Member, it is ticked and locked for anyone being added and for anyone who holds it (`locked_roles`).
- Removing acts at once. `UndoRemove` restores the credit from a signed token valid for `UNDO_SECONDS` (300). The token carries the contributor, roles, organisation, level, place, citation setting and the record's content type and id, and is refused on any other record. The tab prefetches what its rows read, so its query count does not grow with the number of people.
- Managing contributors happens on the tab alone: not in the Manage menu, not as a page action or an overview card, and there is no separate page for access. An overview's link to its people leads to the tab (FS-009).

### Adding someone the portal does not hold

- `Orcid` and `Ror` (`fairdm/contrib/contributors/services/registries.py`) search ORCID's expanded search and ROR's organisations endpoint and fetch one record by identifier, returning at most `RESULTS_SHOWN` (10) matches, keeping each answer for `KEPT` seconds (300) and allowing `SEARCHES_PER_MINUTE` (60) searches a person. A registry that cannot answer raises `RegistryUnavailable` (`SearchLimitReached` past the limit); an identifier with no record, an ORCID record with no public name and a ROR record that is not active are no match. Identifiers are matched with `ORCID_PATTERN` and `ROR_PATTERN`; a ROR ID is stored bare and found in either form.
- The registry is asked only on its own step. A profile made from a match takes the name and the identifier and nothing more; keeping it in step is FS-004's and FS-005's. A person made by name has no account, no email address and an unusable password, and can later be claimed (FS-006).

### Levels

- `ContributionLevel` (`fairdm/contrib/contributors/choices.py`) is view (1), edit (2) and manage (3). `REQUIRED_LEVEL` (`fairdm/contrib/contributors/access.py`) maps every permission the four record types declare to a level: `view_<model>` to view; `add_<model>`, `change_<model>` and `import_data` to edit; `delete_<model>` to manage. A permission it lacks is refused.
- `RecordLevelBackend` (`fairdm/contrib/contributors/permissions.py`) answers `has_perm` on a core record from `RecordAccess(record)` (`access.py`): the highest level the person holds on the record, its dataset and that dataset's project, read with the record's base type. An inactive person holds nothing. It is registered after `PolymorphicObjectPermissionBackend` and `OrganizationPermissionBackend` and before `PortalRolePermissionBackend` (`fairdm/conf/settings/auth.py`), which answers portal roles (FS-003). Rows django-guardian stores for core records are not read; guardian still serves organisations and a portal's own models.
- `RecordLevelMixin` (`fairdm/core/managers.py`) gives every core queryset `with_level(user, level)` and `accessible_to(user, level)`, the latter adding every record for someone `PortalRoles.reaches_every_record` admits. Choice lists, filters and the REST API's lists read them.
- The visibility field and the parent field (a dataset's project, a sample's or measurement's dataset, a project's owner) are offered only to a manager: `ManagerOnlyFieldsMixin.withhold_manager_only_fields` (`fairdm/core/forms.py`) leaves them out of a form for an existing record, and `CreatorCreditMixin` (`fairdm/api/serializers.py`) refuses a changed one through the API and offers as parents only records the caller may edit.

### Who may see a record

- A project's and a dataset's `visibility` has two values, private and public (`Visibility`, `fairdm/utils/choices.py`); a sample and a measurement have none of their own.
- **The release rule.** A project opens to everyone when it is public, a dataset when it is public, whatever its project. A sample or measurement follows its own dataset and is released to everyone once that dataset is public and published. Publishing a dataset makes it public and it cannot be made private again (FS-016 US-7). A project's visibility decides nothing about its datasets or their records; the most it may ever do is set the visibility a new dataset in it starts with, and today every new dataset starts private (FS-012). Every page, tab, list, count, filter choice, map, search, export, picker and the REST API applies the rule, the portal-wide listings included. A public dataset's page links its project even when the project is private (FS-011 US-12).
- **What the code does today, until https://github.com/FAIR-DM/fairdm/issues/913.** A project opens to everyone when it is public (`Project.open_to_everyone`), a dataset when it is public and its project public or absent (`Dataset.open_to_everyone`); otherwise each needs `project.view_project` or `dataset.view_dataset` (`project_is_visible` in `fairdm/core/project/plugins.py`, `dataset_is_visible` in `fairdm/core/dataset/plugins.py`). `get_visible()` lists the public datasets no private project hides (`no_private_project`, `outside_private_projects()`). `Dataset.objects` leaves private datasets out (FS-012). `released_to_everyone()` (`fairdm/core/managers.py`) gives the samples and measurements anyone may see: its dataset public and published, and no private project above it. `visible_to(user)` adds what the user holds a level on and every record for a superuser or Data Curator. The portal-wide listings of each type read `published()` and `outside_private_projects()` instead, so a published and private dataset's records are listed there (FS-013, FS-014). decisions.md, "Rulings during the review of this specification", lists every place the code reads a project's visibility.
- A refusal never confirms a private record: `PrivateRecordNotFoundMixin` (`fairdm/contrib/plugins/mixins.py`) answers 404 for a project or dataset that is not `open_to_everyone`, and the typed overview of a sample or measurement answers 404 for a record `visible_to` leaves out (FS-009, FS-015). How the editing pages refuse is FS-009's.

### A record always has a manager

- `Crediting.make_creator` lists the creator at the manage level with the roles the create page gives (FS-011, FS-012 and the REST API, FS-020); it does nothing for a superuser. Records made by import, in the administration interface or in code are not given one; their samples and measurements are managed through their dataset.
- `RecordAccess.managers()` counts people with an active account at the manage level on the record or above. `Crediting.update` and `Crediting.remove` refuse, under the row lock, a change that leaves none (`last_manager`), and `RecordAccess.refuse_move_without_manager` refuses a move in `Dataset.clean()`, `Sample.clean()` and `Measurement.clean()`.

### What a contributor is credited on

- `Contributor.credited_object_ids`, `projects`, `datasets`, `samples` and `measurements` read a contributor's credits, registered types included; `get_collaborators` lists the others on the same records, most shared first; `ContributionQuerySet.by_role` narrows credits by role (`fairdm/contrib/contributors/models.py`, `managers.py`).
- `get_public_projects` and `get_public_datasets` are the source of a contributor's page and its Projects and Datasets tabs: public, for every viewer, and today also in no private project (US-17); an organisation's include what it owns. `get_visible_contributions(user)` gives the credits a page may name, and the collaborators are drawn from them. `get_associated_records` gives a contributor's samples and measurements, unfiltered, for the tabs to narrow (FS-013, FS-014).

### A person claims the credits

- A profile claimed through an address that somebody on the community team typed onto it keeps its credits and loses the level on each (`Contribution.level` becomes empty), so the records' managers grant access again. An address the person confirmed themselves, or one the profile already held, carries its levels (FS-006).
- The right to change a contribution that a portal role holds does not reach the role holder's own credit (`PortalRolePermissionBackend`), so a role holder cannot raise their own level. A superuser holds everything.

### Upgrading

- `0033_delete_credits_with_no_contributor` deletes credits that name no contributor and `0034_protect_contributors_with_credits` makes the contributor required and protected. `0022_contribution_level` adds the level and makes a credit's organisation `SET_NULL`; `0023_levels_from_stored_permissions` (`convert_stored_permissions`) converts stored user and group rights on the four record types and their registered types into levels, lists the people they belonged to, gives existing credits with no rights the view level, and lists each organisation a person is credited from. `merge_persons` (`fairdm/contrib/contributors/services/merge.py`) keeps the higher of two levels when two people are merged (FS-006).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Three ordered levels, view, edit and manage, on the contribution**, not separate permissions, and one backend answers every question about a core record from them (ADR 0025). Every declared permission is mapped to a level, and an unmapped one is refused.
- **A contribution role is credit and confers no right.** A colleague let in only for access is listed with no role.
- **Rights flow downward** from a project to its datasets and from a dataset to its samples and measurements; a record's own tab can raise and never lower what is held from above. A measurement follows its own dataset.
- **Everything on the Contributors tab needs the manage level**, because adding or removing a person changes who gets in. Visibility, moving a record and deleting it are manage-level too.
- **An organisation is credited and gets no access.** Only people hold levels.
- **The organisation a person is credited from is kept with the record**, chosen for it and never read from the profile afterwards, so old work keeps its institute.
- **A record always has a manager**: its creator, and nobody can remove or lower the last one; portal staff do not count, and a Data Curator can always raise someone.
- **People are ordered by hand and cited first; organisations follow in a fixed order.** A person can be credited and left out of the citation.
- **A registry being down never stops a team crediting someone**, and a person made on the tab has no email address, so an unclaimed profile cannot be taken over through a password reset.
- **Upgrading keeps every right anyone held**, by listing people at the lowest level that covers it. Deleting a sample now needs the manage level.
- **What a person or organisation is credited on shows public records only**, the same for every viewer.
- **A dataset's own visibility decides; a project's visibility has no bearing on its datasets or their records** (ruled 2026-12-16). A team keeps a dataset private by making the dataset private. A sample or measurement is released to everyone once its dataset is public and published, and publishing makes a dataset public.
- **The portal-wide listings, their counts and filter choices follow the same rule as every other view** (ruled 2026-12-16). A published dataset cannot be made private again; only a granted takedown request unpublishes it (FS-016).

## Out of scope

- The contributor records themselves, a person's and an organisation's pages and editing them, and affiliations: FS-004, FS-005. Claiming a profile and merging people: FS-006. The four portal roles and their rights: FS-003.
- What every record carries, and the contributor roles vocabulary's loading: FS-007. The shared overview, editing and delete pages: FS-009. How lists search, sort and filter: FS-010.
- Each record's own create page, page and lists: FS-011 to FS-014, including the portal-wide listings of samples and measurements and adding a sample or measurement from the portal's pages. Publishing a dataset, keeping a published dataset public, deleting a published dataset's records and the takedown request: FS-016. What a private project shows a visitor who follows a public dataset's link to it: FS-011.
- A record's citation and metadata formats, which read the order and `in_citation`: FS-019. The REST API's credits and endpoints: FS-020. Development data and accounts: FS-024.
- Telling a person they were added, asking a record's team for access (#407), inviting a person by email, editing a person's affiliations from the tab, leaving a record one cannot manage, giving a manager to records created by import or in the administration interface, rights for a whole group, merging organisations, and a visibility between private and public (#168).

## Code

- `fairdm/contrib/contributors/models.py` (`Contribution`, `Contributor.credited_object_ids`, `get_collaborators`, `get_public_projects`, `get_public_datasets`, `get_associated_records`, `get_visible_contributions`, `ORCID_PATTERN`, `ROR_PATTERN`), `managers.py` (`ContributionQuerySet`), `choices.py` (`ContributionLevel`)
- `fairdm/contrib/contributors/access.py` (`RecordAccess`, `REQUIRED_LEVEL`), `permissions.py` (`RecordLevelBackend`), `services/crediting.py` (`Crediting`), `services/registries.py` (`Orcid`, `Ror`), `services/merge.py`
- `fairdm/contrib/contributors/plugins/tab.py`, `tab_base.py`, `tab_people.py`, `tab_organizations.py`, `tab_credits.py`; templates under `fairdm/contrib/contributors/templates/contributors/tab/` and `templates/cotton/contributor/tab/`
- `fairdm/contrib/contributors/migrations/0022_contribution_level.py`, `0023_levels_from_stored_permissions.py`
- `fairdm/core/managers.py` (`RecordLevelMixin`, `RecordVisibilityMixin`, `released_to_everyone`, `no_private_project`), `fairdm/core/forms.py` (`ManagerOnlyFieldsMixin`), `fairdm/contrib/plugins/mixins.py` (`PrivateRecordNotFoundMixin`), `fairdm/core/plugins.py` (`TypedOverviewPlugin`), `fairdm/portal_roles.py` (`PortalRoles`), `fairdm/conf/settings/auth.py`
- Docs: `docs/users/contributors/`, `docs/users/explanation/record-access.md`, `docs/users/explanation/contributor-credit.md`, `docs/framework/reference/contribution-levels-and-record-access.md`, `docs/framework/reference/contribution.md`, `docs/framework/guides/contributors-and-credit.md`, and `docs/adr/0012-every-page-states-its-own-access-rules.md`, `0013-a-listing-shows-published-records-only-for-everyone.md`, `0014-publication-is-a-separate-flag-from-visibility.md`, `0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md`, `0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md`, `0030-a-credit-carries-what-datacite-asks-of-a-creator.md`
