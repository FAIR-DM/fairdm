# FS-020: The REST API

**Serves**: G10 (Data and metadata are reachable by machines through a documented API), G2 (Registering a model is enough to get a working portal surface, with configuration needed only where a default is wrong), G12 (Private and public data sit side by side, controlled per object), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided), G15 (External identifiers for people, organisations and samples are carried through the record)

Every record a portal holds is reachable by a program, complete, with nothing for the portal developer to write. A script reads a whole project, dataset, sample or measurement with its descriptions, key dates, identifiers, keywords and credits, each credit carrying what DataCite asks of a creator, and pages through the people and the organizations a portal holds, each in a shape of its own. Records name each other by their portal ID and their address, and never by a database number. A person with the right level on a record creates, changes and deletes it through the API under the same rules as the portal's pages, with a token they create and revoke on their account pages. A portal developer who registers a sample or measurement type gets its endpoints with no more work, says which fields they carry, and adds endpoints of their own beside them. The API documents itself on one page a request can be tried from, and its limits and page sizes suit a research group running one small server.

## User stories

### US-1 — A developer's script reads a complete project, dataset, sample or measurement — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

Someone writing an analysis script asks for the list of datasets, picks one and receives it whole, follows the address of its samples and receives each with every field its type records, and follows on to the measurements with their measured values. They never sign in, because the dataset is public.

**Acceptance scenarios**

1. **Given** a public project, dataset, sample or measurement, **When** anyone requests it, **Then** the response carries its own fields, its parent, its descriptions, key dates, identifiers, keywords and its credits, a project its owner and a dataset its licence and whether its data is published.
2. **Given** a record, **When** it is returned, **Then** it carries its address in the API and the address of its page on the portal, so that anyone who republishes it can link back to the portal.
3. **Given** a record that sits under another, **When** it is returned, **Then** it names its parent by portal ID and by address, and requesting that address returns the parent.
4. **Given** a sample or measurement of a registered type, **When** it is returned, **Then** it carries the fields every sample or every measurement has, whatever its type declares, and every field its type declares for the API, a measurement's measured values included.
5. **Given** any response from the API, **When** it is read, **Then** it contains no database number, for the record or for anything it refers to.
6. **Given** a list, **When** it is requested, **Then** each record in it carries the same fields as the record's own address returns.
7. **Given** a request for a sample or measurement type the portal has not registered, or for a portal ID nothing has, **When** it is answered, **Then** it is answered as an address that does not exist.

### US-2 — A developer's script attributes a record from the one response — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

Someone writing a harvester requests a dataset and reads its credits in the order its team put them: each name, a person's given and family name, the ORCID iD with its scheme, the institution they are credited from with its ROR ID, and their roles. They write a citation and a metadata record without asking the API anything else, and do the same for a project, a sample and a measurement.

**Acceptance scenarios**

1. **Given** a record with credits, **When** it is returned, **Then** each credit carries the contributor's name, whether it is a person or an organization, a person's given and family name, every role held on it by name and label, and the contributor's address in the API, which returns them.
2. **Given** a credit whose contributor holds identifiers, **When** it is returned, **Then** it carries each identifier with its scheme and the scheme's address, and an identifier whose scheme has no web address with its scheme alone.
3. **Given** a credit that records the organization the contributor is credited from, **When** it is returned, **Then** it carries that organization's name, its address in the API and an identifier with its scheme, its ROR ID where it has one. **Given** a credit that records none, **Then** it shows no affiliation, whatever the person's profile says about where they work now.
4. **Given** a credit, **When** it is returned, **Then** it carries no biography, description, link, language, image, email address or access level.
5. **Given** a record with several credits, **When** it is returned, **Then** the credits are in the order the record keeps them, creators and other contributors in one list. **Given** a record with none, **Then** its list of credits is empty.
6. **Given** a credit held by an account the portal's people list leaves out, such as a superuser's, **When** the record is returned, **Then** the credit is there with its name, identifiers and roles and without an address.
7. **Given** a credit whose contributor or whose organization has been deleted, **When** the record is returned, **Then** a credit that names nobody is left out, and one whose organization is gone shows no affiliation.
8. **Given** a credit, **When** its fields are read, **Then** they are enough to fill a DataCite creator or contributor entry (name, name type, given and family name, name identifiers with their schemes, and the affiliation with its identifier and scheme) without a further request.

### US-3 — A developer's script walks, narrows and sorts a list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A script walks every sample of one type in a dataset, page by page, sorted by name, and the next night asks only for what changed since.

**Acceptance scenarios**

1. **Given** a list of more records than one page holds, **When** it is requested, **Then** the response says how many there are in all and gives the addresses of the next and previous pages.
2. **Given** a list of samples or measurements, **When** it is requested for a dataset, or measurements for a sample, named by portal ID, **Then** only that parent's records are returned. **When** a database number is sent instead, **Then** it is refused.
3. **Given** a registered type that declares filters, **When** its list is requested with one of them, **Then** only matching records are returned.
4. **Given** any list, **When** it is requested in a named order, ascending or descending, on one of the fields its records carry, **Then** the records come back in that order.
5. **Given** any list, **When** it is requested for the records changed after a moment, before a moment, or both, **Then** only those are returned. **When** the moment cannot be read, **Then** the request is refused and names the parameter.
6. **Given** a record deleted while a script pages through its list, **When** the next page is requested, **Then** it is still answered, and may be one record short.

### US-4 — A developer's script is shown only what its caller may see — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a private record, **When** a visitor, or a signed-in person who may not see it, requests the list it would be in, **Then** it is not in the list and not counted. **When** they request it directly, **Then** they are answered as for a record that does not exist.
2. **Given** a private record, **When** someone who may see it (FS-008) requests it, **Then** they receive it.
3. **Given** a private dataset in a public project, **When** someone who holds no level on the dataset or the project requests it, **Then** they are answered as for a record that does not exist, and it is in no list they receive. A public dataset in a private project is FS-008 US-18.
4. **Given** a public dataset whose data is not published, **When** anyone requests it, **Then** its own record is returned. **When** someone who may not see its records requests its samples or measurements, **Then** none is listed, none is counted, and each is answered as a record that does not exist.
5. **Given** a record whose parent the caller may not see, such as a measurement made on a sample of a private dataset, **When** it is returned, **Then** that reference is empty. **Given** someone who may see the parent, **Then** it is named.
6. **Given** a person's level on a record removed while their token is in use, **When** their next request reaches the API, **Then** it is judged by the level they hold then.

### US-5 — A developer's script pages through the people a portal holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer building a directory asks for people: each page gives every person's name, identifiers and the organization they mainly belong to. They narrow the list to one institute, look one person up by ORCID iD, and request one person in full.

**Acceptance scenarios**

1. **Given** a portal holding people and organizations, **When** the list of people is requested, **Then** it holds people only, each with their name, given and family name, identifiers with their schemes, their current primary affiliation's organization where they have one, and their addresses in the API and on the portal, and nothing more.
2. **Given** a single person, **When** they are requested, **Then** the response carries everything their list entry does, together with their other names, biography, links, languages, image, every verified affiliation (its organization by name and address, its kind, when it began, when it ended if it has, and whether it is the primary one), and the addresses at which their projects and their datasets are listed.
3. **Given** a person with an affiliation that has not been verified, **When** they are requested, **Then** that affiliation is not in the response. **Given** a person whose primary affiliation has ended, **Then** their list entry names no organization and the ended affiliation is still among their affiliations.
4. **Given** any response about a person, **When** it is read, **Then** it carries no email address, credential, account detail, portal role or preference.
5. **Given** the list of people, **When** it is requested for one organization, **Then** it holds the people with a verified affiliation to it that has not ended. **When** it is requested for an identifier, given as the value or as the address it resolves to, **Then** it holds the person who holds it.
6. **Given** the list of people, **When** it is requested in a named order, **Then** the people come back in that order, and with no order named they come by name.
7. **Given** an account the portal's own people list leaves out, such as a superuser, **When** the list is requested, **Then** it is absent, and requesting it directly is answered as for a person that does not exist.
8. **Given** a profile nobody has claimed, **When** it is requested, **Then** it is returned as any other person is.

### US-6 — A developer's script pages through the organizations a portal holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

The same developer asks for organizations, narrows the list to one country and then to the departments of one university, and requests one organization with its parent, its parts and its current members.

**Acceptance scenarios**

1. **Given** a portal holding people and organizations, **When** the list of organizations is requested, **Then** it holds organizations only, each with its name, type, country, location, identifiers with their schemes, and its addresses in the API and on the portal, and nothing more.
2. **Given** a single organization, **When** it is requested, **Then** the response carries everything its list entry does, together with its other names, description, city, links, image, the organization it is part of, the organizations that are part of it, its current members, each named by name and address with the kind of affiliation they hold, and the addresses at which its projects and its datasets are listed.
3. **Given** a person whose affiliation to the organization is unverified or has ended, or who is an account the people list leaves out, **When** the organization is requested, **Then** that person is not among its members.
4. **Given** the list of organizations, **When** it is requested for a type, a country, a parent organization, those that are part of no other, or an identifier, **Then** only matching organizations are returned.
5. **Given** an organization with several hundred members, **When** it is requested, **Then** the number of database queries does not grow with the number of members.

### US-7 — A developer's script finds what a person or an organization is credited on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

Having found a researcher, the directory's developer asks the dataset list for that person's datasets, and the project list for an institute's projects.

**Acceptance scenarios**

1. **Given** a person or an organization credited on public projects and datasets, **When** the project list or the dataset list is requested for them, **Then** exactly those records are returned.
2. **Given** a contributor credited on a private project or a private dataset, **When** either list is requested for them, **Then** that record is not returned and not counted, whoever asks, the contributor and the record's team included.
3. **Given** an organization that owns a project it is not credited on, **When** the project list is requested for it, **Then** that project is not returned.
4. **Given** a contributor who does not exist, or an account the people list leaves out, **When** either list is requested for them, **Then** the list is empty.

### US-8 — A member of a record's team creates, changes and deletes records through the API — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A laboratory's instrument software holds a token belonging to a researcher on a dataset's team. After each run it creates a sample in that dataset, then a measurement on the sample with its measured values. When a value is corrected it changes that one field, and when a run is thrown out it deletes the measurement. A colleague who may only view the dataset tries the same and is refused each time.

**Acceptance scenarios**

1. **Given** someone who may add to a dataset, **When** they create a sample of a registered type naming that dataset, or a measurement with its measured values naming that dataset and a sample in it they may add to, **Then** it exists there with the values sent, and the response is the complete new record.
2. **Given** someone who may add to a project, **When** they create a dataset naming that project, **Then** the dataset exists in that project. **Given** any signed-in person, **When** they create a project, **Then** it exists.
3. **Given** a record created through the API, **When** it is read, **Then** the person who created it is credited on it at the manage level (FS-008), and a value sent to name someone else as its creator is ignored. **Given** a project or dataset created with no visibility sent, **Then** it is private (FS-011, FS-012).
4. **Given** a record a person may change, **When** they send a change to one field, **Then** that field changes and every other field is as it was. **When** they send a full replacement, **Then** the record's writable fields take the values sent.
5. **Given** a request that sets a field the API only reads, such as a description, the date a record was added, a dataset's licence or whether it is published, **When** it is processed, **Then** the request succeeds and that field is left as it was.
6. **Given** someone who may change a record and not manage it, **When** they try to change its visibility or move it to another parent, **Then** they are refused and nothing changes. **When** they send the parent it already has, **Then** that is not a move.
7. **Given** a move that would leave the record with nobody able to manage it, **When** it is sent, **Then** it is refused and the response says why.
8. **Given** a request that names a parent the person may not add to, or one that does not exist, **When** it is processed, **Then** nothing is saved and the response says the parent is not one they can choose, in the same way for both.
9. **Given** a request with a required field missing, a value the field does not accept, or a body that cannot be parsed, **When** it is processed, **Then** nothing is saved and the response names each field at fault and says why.
10. **Given** a record a person may delete, **When** they delete it, **Then** it is gone and a later request for it is answered as for a record that does not exist.
11. **Given** a record the portal refuses to delete in its present state, such as a sample a measurement was made on (FS-013), **When** someone who may otherwise delete it tries through the API, **Then** it is refused with the reason, the reason names no other record, and nothing is deleted. **Given** a project with datasets, **Then** it is deleted as the portal deletes it (FS-011).
12. **Given** a request to create, change or delete with no token and no session, **When** it is processed, **Then** it is refused as unauthenticated.
13. **Given** a public record and a signed-in person who may not change it, **When** they try to change or delete it, **Then** they are refused. **Given** a private record they cannot see, **Then** they are answered as for a record that does not exist.
14. **Given** two changes reaching the same record at once, **When** both are applied, **Then** the later one wins.
15. **Given** any valid or invalid write request, **When** it is processed, **Then** the response is never a server error.

### US-9 — A member of a dataset's team cannot delete a published dataset through the API — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1009

Issue: https://github.com/FAIR-DM/fairdm/issues/904

A published dataset may be cited and its data reused, so the API refuses to delete it, as the dataset's delete page does (FS-012).

**Acceptance scenarios**

1. **Given** a published dataset and someone who may otherwise delete it, **When** they delete it through the API, **Then** it is refused with a reason saying that a published dataset cannot be deleted, and nothing is deleted.
2. **Given** an unpublished dataset, public or private, **When** someone who may delete it deletes it through the API, **Then** it is deleted as in US-8.

### US-10 — A portal developer gets an API for a registered type and decides what it carries — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A portal developer registers a new sample type and, without writing anything else, it has a list address and a record address, appears in the API's root and its documentation, and can be read and written. Later they say in the registration which fields the API carries, then name a serializer of their own for a computed field. A colleague adds a viewset of their own for something the registry does not cover.

**Acceptance scenarios**

1. **Given** a sample or measurement type registered with no API configuration, **When** the portal starts, **Then** the type has working list and record endpoints, reading and writing, with a default set of fields that leaves out the framework's internal ones.
2. **Given** a registration that names the fields for the API, **When** a record is returned, **Then** it carries those fields, together with the fields every sample or every measurement has. **Given** a registration that names only the type's general field list, **Then** the API uses that list.
3. **Given** a registration that names a serializer of the developer's own, or a configuration that overrides how its serializer is obtained, **When** a record is returned, **Then** the API uses it.
4. **Given** a developer's own serializer that does not build on the framework's base for samples or for measurements, **When** the portal starts, **Then** it refuses to start and says which base to build on.
5. **Given** a registration whose API fields leave out a field the type requires, **When** the portal's checks run, **Then** the developer is told before any caller meets a failure. **Given** a type whose endpoints cannot be built, **When** the portal starts, **Then** the failure is reported and not swallowed.
6. **Given** two registered types, **When** their endpoints are built, **Then** each has its own address taken from its plural name, under `samples/` or `measurements/`, and a sample type and a measurement type with the same plural name do not collide, in their addresses or their route names.
7. **Given** a type's plural name changed between releases of a portal, **When** the portal starts, **Then** its address and route names change with it, the old address answers as one that does not exist, and the documentation for portal developers says so before the name is changed.
8. **Given** a developer who registers a viewset of their own on the framework's router before the API's addresses are loaded, **When** the portal starts, **Then** it is served beside the generated endpoints and appears in the documentation.
9. **Given** a type with a quantity field, **When** a record is returned, **Then** the quantity is an object holding its value in the field's base units and that unit, and **When** a record is sent with a quantity in any unit the field allows, **Then** it is stored in the base units.

### US-11 — A user creates and revokes API tokens on their account pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A researcher signs in as usual, with their second factor, opens their account pages and creates a token that lasts ninety days for a script. When the laptop is lost they revoke it, and the script's next request is refused.

**Acceptance scenarios**

1. **Given** a signed-in person, **When** they open their account pages, **Then** they can create an API token with a lifetime they choose, see the tokens they hold and revoke any of them.
2. **Given** a person who turned on two-factor sign-in, **When** they want a token, **Then** they get one only after signing in with it: no address of the API exchanges a password for a token, signs a caller out, resets or changes a password, or edits an account.
3. **Given** a token revoked, expired or never issued, **When** a request carries it, **Then** it is refused as unauthenticated.
4. **Given** a portal that limits tokens to some people, **When** a person it leaves out opens their account pages, **Then** they are offered no token pages, and they can still read public records without a token.

### US-12 — A developer's script calls the API with a token, a session or from another website — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a request carrying a current token, **When** it is processed, **Then** it is treated as coming from the person who holds the token, with that person's levels.
2. **Given** a person signed in to the portal in a browser, **When** a page of the portal calls the API, **Then** the call is made as them, and a write must carry the portal's protection against forged requests.
3. **Given** a page on another website, **When** it calls the API, **Then** it can read public records and can write with a token, and a portal sign-in cookie it carries is not accepted.
4. **Given** a single record's address, **When** it is asked for another metadata format its kind of record has, **Then** it answers in that format (FS-019). **Given** a list, **Then** it answers in JSON only, and a format no list has is not found.

### US-13 — A developer finds out what the API offers and tries it in the browser — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer who has never seen the portal opens its API documentation from the sidebar. It lists every endpoint the portal has, the sample and measurement types this portal registered included, with the fields each accepts and returns, and they try a request from the page.

**Acceptance scenarios**

1. **Given** a running portal, **When** anyone follows the sidebar's API link, **Then** they reach one documentation page, generated from the running endpoints, that lists every endpoint under the headings Projects, Datasets, People, Organizations, Samples and Measurements.
2. **Given** a registered type, **When** its entry is read, **Then** it shows the fields the type accepts and returns, which are required and which are read-only, and the filters its list takes.
3. **Given** registered sample and measurement types, **When** the page is read, **Then** each operation of a type is titled with its plural name, and a type's list operation carries the description from its registration and, where the registration gives them, the authority behind the type, how to cite it, its keywords and a link to its repository, and never a maintainer's name or email address.
4. **Given** a registered type, **When** the description of its records is read, **Then** it is the type's own description and never text written for the framework's developers.
5. **Given** the people and organizations endpoints, **When** their entries are read, **Then** they show the fields of a list entry and of a single record, their filters, and the shape of a credit on each kind of record.
6. **Given** the documentation page, **When** a request is tried from it, **Then** a real request is sent and its response shown, made as the person signed in to the portal, or with a token they enter.
7. **Given** the documentation, **When** it describes how to authenticate, the limits and paging, **Then** it names the ways of authenticating in plain words, without the name of the package that provides tokens, and what it says is what the portal does.
8. **Given** the address of the API's root, **When** it is requested, **Then** the response links to every list endpoint.

### US-14 — A portal operator keeps the API within what one small server can carry — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A research group runs its portal on one modest server. Out of the box a crawler that hammers the API is slowed down within a minute and cut off for the day soon after, while a colleague's nightly harvest with a token runs to completion. When a partner institute needs to pull the whole portal weekly, the operator raises the limit for signed-in callers in the settings and restarts.

**Acceptance scenarios**

1. **Given** an anonymous caller, **When** they exceed the limit over a minute or over a day, **Then** further requests are refused as too many, and the refusal says when to try again.
2. **Given** a caller with a token or a session, **When** they make the number of requests that would stop an anonymous caller, **Then** they are not stopped, and they are stopped at a higher limit of their own.
3. **Given** a list requested with no page size, **When** it is answered, **Then** it holds the default number of records. **When** a larger size is asked for, **Then** it is honoured up to the ceiling and no further. **Given** a caller who is not signed in, **Then** the ceiling is the lower one set for visitors.
4. **Given** an operator who changes a limit, the default page size or the ceiling in the portal's settings, **When** the portal restarts, **Then** the API follows the new value.
5. **Given** a list of several hundred records with their descriptions, dates, identifiers, keywords and credits, or a page of people or organizations, **When** it is requested, **Then** the number of database queries does not grow with the number of records on the page.
6. **Given** a portal checked for deployment whose settings do not say how many proxies stand in front of it, **When** the deployment checks run, **Then** the operator is warned that the limits may count callers wrongly, and the portal still starts.

### US-15 — A developer's script searches a list through the API — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1014

Issue: https://github.com/FAIR-DM/fairdm/issues/905

A script looks for the datasets about one subject with the same search a visitor types on the datasets list, and gets the closest matches first.

**Acceptance scenarios**

1. **Given** a project, dataset, sample or measurement list, **When** it is requested with a search term, **Then** it returns the records the same list in the portal returns for that term, closest matches first (FS-010).
2. **Given** a search term and a caller, **When** the list is answered, **Then** it holds only records the caller may see, as every list does, and can be narrowed, sorted and paged as any list can.
3. **Given** a list's entry in the documentation, **When** it is read, **Then** it names the search parameter and the fields it matches.

## Behaviour

### Addresses

- Every address is under `/api/v1/` and every route name in the `api` namespace, so none clashes with a page of the portal (`fairdm/api/urls.py`). `fairdm_api_router`, a `FairDMAPIRouter`, serves projects (`api:project-list`, `api:project-detail`), datasets, people (`api:person-…`) and organizations (`api:organization-…`), and `register_types` adds each registered sample type at `samples/<plural name>/` (`api:samples-<plural name>-list`) and each measurement type at `measurements/<plural name>/`, the plural name lower-cased with hyphens for spaces (`model_to_slug`). `/api/v1/` links to every list. `/api/v1/schema/` serves the OpenAPI schema (`api:api-schema`) and `/api/v1/docs/` the documentation page (`api:api-docs`).
- A single record is addressed by its portal ID (`lookup_field = "uuid"`). No release has carried the API, so `/api/v1/` is its first version.
- A developer adds a viewset of their own with `fairdm_api_router.register(...)` from an app's `ready()` or any module imported before `fairdm.api.urls`, which reads the router's addresses once.

### What a record carries

- `RecordSerializer` gives every project, dataset, sample and measurement `url` (`RecordURLField`, its API address), `html_url` (`PortalPageField`, its page on the portal, not its permalink), and its `descriptions`, `dates`, `identifiers`, `keywords` and `contributors`, all read only. `ProjectSerializer` adds `name`, `image`, `status`, `visibility`, `funding` and `owner`; `DatasetSerializer` adds `name`, `image`, `project`, `visibility`, `published` and `license` (FS-012). `BaseSampleSerializer` and `BaseMeasurementSerializer` hold each kind's `common_fields`, to which a type's declared fields are added. Every record carries `uuid`, `added` and `modified`, and no `id`.
- A reference to another record is a `RecordReferenceField`: `{"uuid", "url"}` on the way out, and a bare portal ID or that object on the way in. It is `null` when the caller may not see the record it would name, and for a contributor the people list leaves out. `RecordListSerializer` checks a page's references in one query per field.
- A record's `location` is a GeoJSON point and read only, and an organization's is a point too; locations are FS-017's. A sample's `status` is the address of its vocabulary concept (FS-013). A quantity field is a `QuantityValueField`: `{"value", "unit"}`, the value a JSON number in the field's base units and the unit spelled as the field declares it, `null` when empty; `RecordSerializer.build_standard_field` gives it to every quantity field a serializer built on it carries. A single record's address also answers in its kind's metadata formats through `FormatsViewSetMixin` (FS-019); a list answers JSON only. JSON goes through `drf-orjson-renderer`, with the browsable renderer for a person in a browser.

### Credits

- A record's `contributors` is one list of credits in the order the record keeps them (`ContributionListSerializer`), which drops a credit that names nobody. `ContributionSerializer` gives each `uuid` and `url` (`null` for an account `FairDMVisibilityFilter.hidden_contributors` selects: superusers and the anonymous account), `name`, `type` (`Personal` or `Organizational`), `given_name` and `family_name` (annotated in the credit query), `name_identifiers` (`NameIdentifierSerializer`: `name_identifier`, the resolver address where the scheme has one, `name_identifier_scheme` and `scheme_uri`), `affiliation` (`CreditAffiliationSerializer`, one object or `null`: the organization recorded on the credit, never the person's current one) and `roles` (the portal's contribution roles, by name and label). Which role makes someone a DataCite creator, and DataCite's contributor types, belong to the export (FS-019).

### People and organizations

- `PersonViewSet` and `OrganizationViewSet` are read only and need no authentication. A list serves `PersonListSerializer` or `OrganizationListSerializer` and a single record `PersonSerializer` or `OrganizationSerializer`, each a superset of its list entry. Both are ordered by name and then by primary key. People are read from `Person.objects.real()`, which leaves out superusers and the anonymous account.
- A person's affiliations are the verified ones from `get_affiliation_history()`, each with `organization`, `type` (`AffiliationTypeField`), `start`, `end` and `is_primary`; `primary_affiliation` names the organization of a current primary one. An organization's `members` are its current affiliations of at least the member level whose people are not hidden accounts; `sub_organizations` follow the model's order. `type` and `country` are the stored codes, and neither list returns `added` or `modified`.
- `PersonFilterSet` offers `organization` (a portal ID) and `identifier`; `OrganizationFilterSet` offers `type`, `country` (the two-letter code), `parent_organization`, `top_level` and `identifier`. `IdentifierFilter` takes an identifier or the address it resolves to, and matches it with its spaces removed as well.
- `ContributorRecordsFilterSet` gives the project and dataset lists a `contributor` filter: the public records the person or organization is credited on, read through `get_visible()` and never through an organization's owned projects, for every caller. `ContributorRecordsMixin` gives a single person or organization the addresses of those two lists (`projects`, `datasets`). Samples and measurements are not listed by contributor.

### Who may read

- `FairDMVisibilityFilter` keeps a list to what the caller may see: public projects, public datasets (today only those outside a private project, which FS-008 US-17 removes, https://github.com/FAIR-DM/fairdm/issues/913), samples and measurements released to everyone (`get_public_filter`, `released_to_everyone()`), and the records a signed-in caller holds at least the view level on, directly or from above (`accessible_to`). Organizations have no visibility of their own and are all listed. `DatasetViewSet` reads `Dataset.all_objects`, so the filter, not the default manager, decides (FS-012). A record the caller may not see is answered `404`, as a record that does not exist is. Who may see what is FS-008's.
- `FairDMObjectPermissions` decides a single record by the concrete type's permissions, so a proxy of a registered type is judged as the type itself.

### Writing

- `BaseViewSet` accepts `POST`, `PUT`, `PATCH` and `DELETE` on projects, datasets and every generated type, and refuses each to a caller with no token and no session (`401`). A change or delete the caller may not make is `403` on a record they can see and `404` on one they cannot.
- `CreatorCreditMixin` offers as a parent (`project`, `dataset`, `sample`) only the records the caller holds the edit level on, plus a record's current parent, so an unknown parent and a forbidden one are refused alike (`400`). Its `manager_only_fields` (`visibility`, `owner`, `project`, `dataset`, `sample`) need the manage level to change; a value equal to the stored one is not a change (`differs` compares a parent by primary key). A move that would leave nobody able to manage the record is refused with the code `no_manager`. `create` lists the caller at the manage level through `Crediting.make_creator`, which lists no superuser (FS-008). `ProjectViewSet` and `DatasetViewSet` also record `created_by`.
- A quantity is sent as `{"value", "unit"}` in any unit of the field's `unit_choices`, and converted to the base units before the field's limits and validators apply; anything else is a `400`.
- Writable: a record's own fields, its visibility and its parent. Read only and ignored when sent: `image`, `url`, `html_url`, `uuid`, `added`, `modified`, the metadata, a dataset's `published` and `license`, and a sample's or measurement's location fields. A project or dataset created with no visibility sent is private.
- `BaseViewSet.perform_destroy` turns `PublicDatasetsProtect` and `ProtectedError` or `RestrictedError` into `DeleteRefused` (`409`), with a sentence that names no other record. On `main` the API refuses a project with a public dataset; once FS-011 US-11 is built a project deleted through the API keeps its datasets, detached from it. It does not read a dataset's `published` flag, so a published dataset is deleted like any other (https://github.com/FAIR-DM/fairdm/issues/884, FS-012 US-13).
- No request is answered with a server error because of what it contains; a body the parser cannot read is a `400`. Two writes to the same record are applied in turn and the later one wins; detecting the conflict is not offered.

### Lists

- Every list is paged by `FairDMPagination` (page number, `page_size` up to the ceiling, and `count`, `next`, `previous`, `results`). `OrderingFilter` sorts on the fields each viewset names; a generated type's are its stored, non-relational fields among those its serializer returns (`sortable_fields`), and its queryset is not polymorphic.
- `FairDMFilterBackend` builds every list's filter set with `ChangedSinceFilterSet` mixed in (`modified_after`, `modified_before`). For a generated type it builds the type's own filter set, with `DatasetFilterSet` (samples) or `SampleFilterSet` (measurements) matching the parent by portal ID and offering only records the caller may see, relation filters rewritten to match `uuid`, and any filter that would take a database number removed (`DatasetFilterSet.drops`). How a record filter is turned into one the API matches by portal ID is FS-010's.
- Each list loads what its serializer reads (`RecordSerializer.load_related`, `load_relations`), so its query count does not grow with the page.

### A registered type's endpoints

- `generate_viewset` builds each type's viewset from its registration: the serializer `config.get_serializer_class()` returns (the one the registration names, or one the registry builds from `serializer_fields`, else `fields`, else the defaults less `Component.default_exclude`, which names `options` and `tags`), and the filter set `config.get_filterset_class()` returns. It refuses a sample or measurement serializer that does not build on `BaseSampleSerializer` or `BaseMeasurementSerializer` (`ImproperlyConfigured`). A type whose endpoints cannot be built stops the import of the router with the real error.
- `check_registered_types` reports `fairdm.E600` for each required field a type's API serializer cannot accept. It is a system check under the `models` tag, so `check`, `runserver` and `migrate` report it.

### Tokens, sessions and other websites

- The portal installs `django-mvp-accounts[api]`, whose token pages are mounted at `account/tokens/` (`account_api_tokens`) and whose tokens are django-rest-knox's: several per person, each with a lifetime chosen when it is made, stored as a digest, revoked one at a time. `REST_KNOX` allows ten per person and does not extend a token when it is used. `MVP_ACCOUNTS_API_TOKEN_ACCESS` names a function that decides who may reach the token pages.
- `REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]` is `knox.auth.TokenAuthentication`, then session authentication; a request sends `Authorization: Token <token>`. The API has no login, logout, password or account address.
- `CORS_ALLOW_ALL_ORIGINS` lets any site call `/api/` (`CORS_URLS_REGEX`), with credentials not allowed, so another site's page must send a token. An operator narrows the sites with `django-cors-headers`' own settings.

### Limits

- `AnonBurstThrottle` and `AnonDailyThrottle` (30 a minute, 2,000 a day) count anonymous callers; `UserBurstThrottle` and `UserDailyThrottle` (120 a minute, 20,000 a day) count signed-in callers only, through `SignedInThrottle`. The rates are read from `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`, and a refusal is `429` with `Retry-After`. Throttles count in the cache, which production requires to be shared.
- `REST_FRAMEWORK["PAGE_SIZE"]` (100), `FAIRDM_API_MAX_PAGE_SIZE` (1,000) and `FAIRDM_API_ANON_MAX_PAGE_SIZE` (100, the ceiling for a caller who is not signed in; the lower of it and `FAIRDM_API_MAX_PAGE_SIZE` applies) are read each time a list is answered.
- `REST_FRAMEWORK["NUM_PROXIES"]` is read from the `NUM_PROXIES` environment variable and has no default. `fairdm.E601` is production-critical: a production portal whose count is absent, `None` or not a whole number of zero or more refuses to start (FS-001 US-3).

### The documentation

- `/api/v1/docs/` is Swagger UI over the schema drf-spectacular generates from the running routes, with its assets bundled. The sidebar's **Documentation** group carries one **API** entry (`fairdm/menus.py`). `SPECTACULAR_SETTINGS["TITLE"]` and `["DESCRIPTION"]` start from `FAIRDM_API_TITLE` and `FAIRDM_API_DESCRIPTION` and a portal assigns its own.
- `QuantityValueFieldExtension` describes a quantity as an object whose `unit` lists the field's `unit_choices` in a request and its base unit in a response. `describe_api` ends the description with sections on authentication, limits and paging written from the settings (`ApiDescription`), writes the headings (`TypeDocumentation.tags()`) and gives each type's record its own description. `TypeDescription` takes a type's words from its registration: the description in its metadata, else its `description`, else the model's docstring; the authority, citation, keywords and repository link; never a maintainer's name or address. `TokenSchemeExtension` names the token scheme `tokenAuth`, and `FairDMFilterExtension` leaves out of the schema the filters the API removes.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). The maintainer's planning notes: [planning-notes.md](planning-notes.md).

- **The API reads the complete record and writes its own fields, its visibility and its parent.** Writing a record's metadata and its contributors through the API, and creating people and organizations, are later work.
- **Records name each other by portal ID and address, never by database number**, which differs between portals holding the same data (ADR 0027).
- **The API follows the portal's rules**: the level a person holds decides what they may do, the creator is credited at the manage level, visibility and moves need the manage level, and what the portal refuses to delete the API refuses too (FS-008).
- **Every sample and measurement carries the common fields of its kind**, and its type's own fields are added to them.
- **A quantity carries its unit**: `{"value", "unit"}` in the field's base units, so a harvester needs nothing else to interpret it, and the schema lists the units each direction carries.
- **People and organizations have an endpoint each, and the mixed contributors endpoint is gone** (ADR 0029). A list entry identifies someone; the single record is complete.
- **A record has one list of credits, shaped as DataCite describes a creator, with the portal's own roles**, and a credit's affiliation is the organization recorded on it, never the person's current one (ADR 0030).
- **A contributor's records through the API are the public ones they are credited on, for every caller**, as their page lists them.
- **Tokens are created on the account pages after a normal sign-in**, two-factor included, and the API exchanges no password for a token (ADR 0028).
- **Any website may read the API and may write with a token**; a sign-in cookie is never accepted from another site.
- **Two limits for each kind of caller, one over a minute and one over a day, and pages of 100 up to 1,000**, every figure a setting, chosen for one small server.
- **One documentation page, the one a request can be tried from**, with sample types under one heading and measurement types under another, each in its own words.
- **Every list takes `q`, the search the portal's lists run**, so a script and a visitor find the same records in the same order. Results pass through the caller's visibility first.

## Out of scope

- Who may see, change, manage and delete a record, the levels and credit themselves: FS-008. What a record carries and its permalink: FS-007. How the portal's lists search, sort and filter, and how a record filter is matched by portal ID in the API: FS-010.
- The project's, dataset's, sample's and measurement's own rules, including what stops a deletion: FS-011 to FS-014. A type's registration options: FS-015. Publishing a dataset, and versions of a dataset in the API (R23): FS-016.
- Storing locations and finding records by area: FS-017. Importing and exporting spreadsheets: FS-018. A record's citations and metadata formats, DataCite among them, and the Metadata viewer: FS-019. The API section of the home page and the dashboard's links to API tokens and the API documentation: FS-021.
- Writing a record's descriptions, key dates, identifiers, keywords and contributors through the API (#462), creating and changing people and organizations through the API (#468), letting each person choose what the API shares about them (#246), and showing a record's API address and code snippets on its page (#432).
- Bulk operations in one request, file upload and download, detecting conflicting writes, figures about a type over time, an `ETag` or `Last-Modified` on responses, a record of what was deleted, and replacing the person and organization serializers.
- Exchanging data between portals (R29).

## Code

- `fairdm/api/urls.py`, `fairdm/api/router.py` (`FairDMAPIRouter`, `fairdm_api_router`), `fairdm/api/viewsets.py` (`BaseViewSet`, `ProjectViewSet`, `DatasetViewSet`, `PersonViewSet`, `OrganizationViewSet`, `DeleteRefused`), `fairdm/api/endpoints.py` (`generate_viewset`, `require_base_serializer`, `sortable_fields`, `load_relations`, `model_to_slug`)
- `fairdm/api/serializers.py` (`RecordSerializer`, `ProjectSerializer`, `DatasetSerializer`, `BaseSampleSerializer`, `BaseMeasurementSerializer`, `CreatorCreditMixin`, `RecordReferenceField`, `RecordListSerializer`, `PortalPageField`, `QuantityValueField`, `ContributionSerializer`, `ContributionListSerializer`, `CreditAffiliationSerializer`, `PersonListSerializer`, `PersonSerializer`, `OrganizationListSerializer`, `OrganizationSerializer`, `ContributorDetailMixin`, `ContributorReferenceSerializer`)
- `fairdm/api/filters.py` (`FairDMVisibilityFilter`, `get_public_filter`, `FairDMFilterBackend`, `ChangedSinceFilterSet`, `DatasetFilterSet`, `SampleFilterSet`, `PersonFilterSet`, `OrganizationFilterSet`, `ContributorRecordsFilterSet`, `IdentifierFilter`), `fairdm/api/permissions.py` (`FairDMObjectPermissions`)
- `fairdm/api/settings.py` (`REST_FRAMEWORK`, `SPECTACULAR_SETTINGS`, `FAIRDM_API_MAX_PAGE_SIZE`, `FAIRDM_API_ANON_MAX_PAGE_SIZE`, the CORS settings, `REST_KNOX`), `fairdm/api/pagination.py` (`FairDMPagination`), `fairdm/throttling.py`
- `fairdm/api/schema.py` (`describe_api`, `TypeDescription`, `TypeDocumentation`, `TokenSchemeExtension`, `FairDMFilterExtension`, `QuantityValueFieldExtension`), `fairdm/api/checks.py` (`check_registered_types`), `fairdm/api/apps.py`; `fairdm.E601` in `fairdm/conf/checks.py`; the token pages in `fairdm/conf/urls.py`; the sidebar entry in `fairdm/menus.py`
- Docs: `docs/framework/reference/rest-api.md`, `docs/framework/how-to/rest-api/`, `docs/portal-developers/guides/the-api.md`, `docs/users/api/`, `docs/users/account/api-tokens.md`, and `docs/adr/0027-records-refer-to-each-other-by-short-identifier.md`, `0028-api-tokens-are-created-on-the-account-pages.md`, `0029-people-and-organizations-have-their-own-api-endpoints.md`, `0030-a-credit-carries-what-datacite-asks-of-a-creator.md`
