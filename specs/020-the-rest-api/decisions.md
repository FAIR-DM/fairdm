# FS-020 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/029-people-organizations-api/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/029-people-organizations-api/spec.md (Clarifications, every question)

Each section below keeps its own D-numbers. The old specifications are named by their numbers: 011 (the REST API: complete records, writing, registered types, tokens, limits and the generated documentation) and 029 (people, organizations and a record's credits in the API). Both are now FS-020, and each keeps its own series of numbers: a D-number, FR-number or story number in a section that opens "From 011." is 011's, and one in a section that opens "From 029." is 029's. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). Other specifications are named by their current numbers, among them FS-004 and FS-005 (a person's and an organization's pages), FS-008 (credit and access) and FS-009 (a record's pages).

## Reading and writing records

From 011. This specification was first written on 2026-03-31 and built in April 2026. On 2026-10-08 it was
audited against the code and rewritten. This file records what the audit found, what was decided
about each difference and why, and what a person using or building on the API gets as a result.

The maintainer read the audit's summary on 2026-10-08 and approved it, adding three notes that are
kept in [planning-notes.md](planning-notes.md). Each decision below says whether it was put to him.

### How the audit was done

Every requirement of the earlier specification was checked against the code on `main` at
`ef5de5f7`, and the API was exercised against the demonstration portal's models with a throwaway
test: reading every endpoint, then creating, changing, sorting, filtering and deleting as a
superuser. Where the code differed from the specification, the history of the lines involved was
read to see whether the code had once matched and been changed on purpose.

The earlier task list had all 99 tasks ticked. Four test files it cited do not exist.

### Clarifications (011, session 2026-10-08)

These questions came out of the audit. Each was answered from the maintainer's reply to the audit's
reading, from the roadmap and from the specifications this one sits beside, without putting it to
the maintainer again. The reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 011 files linked above.

- Q: How does one record name another, such as a dataset naming its project? → A: By the short
  identifier that is already in the record's address, together with the address itself. Internal
  database numbers do not appear anywhere in the API, in what it returns or in what it accepts.
- Q: What does "the complete record" contain? → A: Everything a visitor who may see the record is
  shown on its overview page: its own fields, its parent, its descriptions, key dates, identifiers,
  keywords, licence, owner and credited contributors. A sample or measurement also carries every
  field its registered type declares for the API.
- Q: Which of those can be written here? → A: The record's own fields, its visibility and its
  parent. The rest are read-only in this feature and say so in the documentation.
- Q: Who may create, change and delete? → A: Whoever may do the same thing in the portal. The level
  a person holds on a record decides it, the creator is credited at the manage level, and changing
  visibility or moving a record needs the manage level. These rules are FS-008's and are not
  restated differently here.
- Q: What stops a record being deleted? → A: What stops it in the portal. A project with a public
  dataset is refused, and so is a sample with measurements made on it. The API refuses with a
  reason and deletes nothing.
- Q: Does the API accept replacing a whole record as well as changing part of one? → A: Both. A
  partial change leaves every field it does not name as it was.
- Q: Does the changed output need a new version in the address? → A: No. No release has carried the
  API, so `/api/v1/` is still the first version.

### D1. Writing is kept, and the code is made to do it

**Before.** The earlier specification required create, read, update and delete on projects,
datasets, samples and measurements. The code accepts all four on every one of them, and:

- Creating a sample of any registered type fails with a database error, because the type's field
  list replaces the base serializer's and the dataset is no longer a field.
- Creating a measurement fails the same way, because the measurement configuration fixes the API
  fields to a common list and the type's required values are not among them.
- Creating a dataset returns success and discards the project sent with it, because the dataset
  serializer has no project field.

The code never matched. It was built this way in the original run.

**Decided.** The requirement stands (FR-015, FR-022) and closing it is the main work of the build.

**Why.** The maintainer asked for full create, read, update and delete when he called the audit.
The API is read-only in practice only because writing does not work.

**What changes.** A caller can create and change every record type. No request is answered with a
server error.

**Ruled by.** The maintainer, when he called the audit.

**ADR:** none — restores a requirement the feature always had, nothing downstream inherits a new
decision.

### D2. The feature is split in two

**Before.** One specification covered the whole API. Reading returned five or six fields of a
project or dataset, and none of a record's descriptions, key dates, identifiers, keywords,
contributors, licence or owner.

**Decided.** This specification covers reading the complete record and writing its own fields, its
visibility and its parent (FR-003, FR-016). Writing descriptions, key dates, identifiers, keywords
and contributors through the API, and creating contributors, is a separate feature request, filed
when this specification is approved. The number 011 is kept.

**Why.** Five other specifications and roadmap item R11 refer to 011 for the API's representation
of their record. Writing nested metadata and crediting people who have no account are a different
piece of work with decisions of their own, and holding the repairs back for them would leave the
API broken for longer.

**What changes.** A caller reads everything a record's page shows. Until the second feature lands,
a record's metadata is edited in the portal.

**Ruled by.** Proposed by the audit, approved by the maintainer.

**ADR:** none — a scoping decision between two specifications, recorded in both.

### D3. Records name each other by short identifier

**Before.** The earlier specification settled that addresses use the short identifier. It said
nothing about how one record refers to another. The code returns a sample's dataset and a
measurement's sample as internal database numbers, and measurements also return their own.

**Decided.** A record refers to another by short identifier and address, and no database number
appears in the API (FR-005).

**Why.** A caller holding a dataset's number has no endpoint to look it up with. Database numbers
also differ between two portals holding the same data, which the short identifier does not.

**What changes.** The `id` field goes, and `dataset`, `sample` and `project` change from numbers to
identifiers. Nothing has been released that carried the old form.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** `docs/adr/0027-records-refer-to-each-other-by-short-identifier.md`

### D4. Every sample and measurement carries the common fields

**Before.** The earlier specification required a base serializer for samples and one for
measurements, each guaranteeing a set of fields. The classes exist. The guarantee has never held,
because a generated serializer's field list replaces the base's: a rock sample is returned without
its identifier or its dataset.

**Decided.** The requirement stands (FR-004). A type's own field list adds to the common fields.

**Why.** Without it a caller cannot tell which dataset a sample belongs to, and cannot create one.

**What changes.** Every sample and measurement has the same core, whatever its type declares.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** none — restores a requirement, local to this feature.

### D5. Measurements carry their measured values

**Before.** The earlier specification said a type's API fields come from its registration. The
measurement configuration sets a fixed API field list for every measurement, so no measurement
type returns the values it exists to record.

**Decided.** A measurement type's declared fields are in the API (FR-004, FR-023).

**Why.** The values are the data. An API for a research portal that omits them serves no one.

**What changes.** A measurement is returned with its values, and can be created with them.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** none — a defect put right, no decision for anything downstream to inherit.

### D6. Sorting works, and searching waits for R17

**Before.** The earlier specification required filtering and ordering on lists. Filtering by a
registered type's declared filters works. Ordering any list of samples or measurements fails with a
server error. Projects and datasets ignore a search term.

**Decided.** Ordering is required on every list and filtering where a type declares filters
(FR-008). Search is left to roadmap item R17.

**Why.** R17 delivers one search for the portal and the API together. Building a second one here
would be replaced by it.

**What changes.** Lists can be sorted. Nothing about search.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** none — a defect, and a boundary the roadmap already draws.

### D10. The write rules of FS-008 are stated here by reference

**Before.** The earlier specification predates FS-008. The code now credits the creator at the
manage level, requires that level to change visibility or move a record, limits the parents a
caller may name, and refuses a move that strands a record. These are tested.

**Decided.** This specification requires them (FR-017 to FR-019) and points to FS-008 as their
source.

**Why.** They are part of how the API behaves and a reader of this specification should find them.
Defining them twice would let the two drift.

**What changes.** Nothing in behaviour.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** none — FS-008 owns the decision.

### D12. Deleting follows the portal's refusals

**Before.** Not covered. The code deletes whatever the caller has the right to delete.

**Decided.** Where the portal refuses a delete because of the record's state, the API refuses it
too (FR-020).

**Why.** FS-009 keeps a project with a public dataset and a sample with measurements from being
deleted. The API would otherwise be a way round both.

**What changes.** Those two deletes are refused through the API with a reason.

**Ruled by.** The audit. For the maintainer to veto.

**ADR:** none — applies an existing rule to a second surface.

### D15. Smaller defects taken in without a ruling each

Each is a requirement of the rewritten specification:

- A catalogue's count of records included private records for a signed-in caller (FR-036).
- A catalogue listed a type's fields in nested groups as the registration wrote them (FR-036).
- A catalogue built each type's address from a fixed string and not from the route (FR-036).
- The generated description told callers to log in with a username at an endpoint that took an
  email address (FR-035, and the endpoint goes under D8).
- A type that failed to get its endpoints was logged as a warning and the portal started without it
  (FR-026).
- A registration whose API fields left out a required field was found only when a caller tried to
  create a record (FR-026).
- The contributor endpoint returned an identifier and a name, empty for some people (FR-006).

**ADR:** none — defects put right, no decision for anything downstream to inherit.

### Removed from the specification directory

The earlier plan, task list, research notes, data model, quick-start, contract and bug note were
deleted in the same change. They described the April build and its 99 ticked tasks. The plan and
task list are written again from this specification, and the history keeps the old ones.

**ADR:** none — housekeeping.

### D16. What the review changed

One reviewer read the plan, the task list and the code they name before anything was built, and
reported 17 findings. The four that changed the design:

- **A reference never names a record the caller may not see.** A public dataset can sit in a
  private project, and a measurement's sample can be in another dataset. Such a reference is
  returned as null (decision D1 of the implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/plan.md). The portal's own pages already leave a hidden project unnamed.
- **Lists filter by the parent's short identifier.** With database numbers gone from the output,
  the existing filters, which match on them, would have been unusable, and a type that declares
  its own filters had no dataset filter at all (decision D3 of the implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/plan.md).
- **The check that a developer's serializer builds on the base stays where the endpoint is
  built.** Both ways of supplying a serializer bypass the factory, and the base is what carries
  the access rules for writing (decision D3 of the implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/plan.md).
- **The old serializer builder is deleted in the second story.** Tests for the write rules still
  import it until their replacements on the real routes exist.

The reviewer also checked each of the seven tasks marked as already done. None was overturned.
Two were found to rest on tests that miss one clause each, and the missing cases were added to
open tasks in the same test files.

**ADR:** none — a record of review, the decisions it led to are in the plan.

### D17. Choices made while building the first story

**A reference works out its own address.** The plan gave `RecordReferenceField` a `view_name` for
each use. A measurement's sample can be of any registered type, and each type has its own route, so
one route name per field cannot be right. The field takes the route from the record it is given
and has no `view_name` argument.
*Revisit if:* the sample routes collapse into one.

**A page of references is checked in one query.** `RecordListSerializer` hands the whole page to
each reference field before any record is written out, so deciding what a caller may see costs one
query per reference field and not one per record. A reference outside a list is checked on its own.
*Revisit if:* a reference field is used inside a nested list, which is not primed.

**The dataset and sample filters are the API's own.** The filter sets the registry generates match
`dataset` and `sample` on database numbers and are shared with the portal's pages. The API builds a
subclass of the type's filter set with those two filters matching `uuid`, offering only records the
caller may see, and drops the content-type filter, which also takes a number and means nothing on
an endpoint that serves one type. The portal's pages are untouched.
*Revisit if:* the portal's pages move to identifiers, when the API's copies can go.

**Sorting failed in the ordering filter, not in the queryset.** With no `ordering_fields`, Django
REST Framework reads every property of the model class, and django-polymorphic's
`polymorphic_primary_key_name` raises on a sample or measurement subclass. Each generated endpoint
now names its sortable fields: the stored, non-relational fields its serializer returns.
*Revisit if:* django-polymorphic stops raising.

**A profile shows no account state.** A contributor is returned with what the profile page shows:
name, image, biography, identifiers, links, languages, primary organization and location. The
page also shows portal roles, whether the profile is claimed and when the person joined. Those
describe the account, so the API leaves them out.
*Revisit if:* the maintainer wants any of them public.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

### D18. The hand-built write tests go with the first story

Seventeen tests of the write rules built an endpoint by hand from a stand-in configuration and
sent parents as database numbers. With references by short identifier and the registry as the one
builder, they cannot pass, and making them pass would mean accepting database numbers again. They
are deleted in the first story. The second story tests the same rules on the real routes, so the
rules are untested for the span of one story on a branch that is not released.

The plan had the deletion in the second story. This entry was made by the maintainer's side of
the build and not by the person building the story, who reported the conflict and stopped.

**ADR:** none — a sequencing choice inside this feature.

### D19. Choices made while building the second story

**A parent is compared by primary key.** The sample field of a measurement offers the base `Sample`
class, and the stored sample is the type's own class. Django does not call a model instance equal
to one of its subclass's, so a request that repeated the current sample was read as a move and
needed the manage level. `CreatorCreditMixin.differs` compares a related record by primary key.
*Revisit if:* the field offers the sample as its own type.

**A refused delete is a 409 with a sentence the API writes.** `perform_destroy` turns
`PublicDatasetsProtect` into one sentence and `ProtectedError` and `RestrictedError` into another,
raised as `DeleteRefused`. The sentences name no record, because the caller may not be allowed to
see the ones that block the delete, and the exceptions' own text counts them.
*Revisit if:* the portal gives each refusal a user-facing reason of its own to reuse.

**Creating needed no new code.** The create tests passed when first run.
The first story's serializers carry the parents and the creator credit. They stay as the proof
that every registered type can be created through its route, and each was checked by breaking the
mechanism it covers.
*Revisit if:* the way a type's serializer is built changes.

**A dependency goes with the builder.** Nothing under `fairdm/` imports `djangorestframework-guardian`
once `build_model_serializer` is gone, so it is removed from `pyproject.toml` and the lock file.
*Revisit if:* a portal needs stored object permissions on a model served by the API.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

### D24. Choices made while fixing the findings of the code review

**A sample's or measurement's records are public when their dataset is public and published.**
The portal's own pages decide this with the dataset's `data_is_public`, and the API now asks the
same question in the list filter and in the object permission. The dataset's own record is judged
by its visibility alone and stays readable. The test fixtures that built a public dataset to hold
records now also set `published=True`, because the dataset factory leaves it unset.
*Revisit if:* publishing and visibility are merged into one flag.

**The contributors a list leaves out are named once, and a reference reads that list.**
`FairDMVisibilityFilter.hidden_contributors` selects the superusers and the anonymous account. The
contributor list excludes them with it, and `RecordReferenceField` reads the same selection, once
per request, keeping the result on the serializer context. Asking once matters because a record
can carry many credits and each reference is checked on its own.
*Revisit if:* the contributor list gains a rule of its own that is not about accounts.

**A many-to-many to a record type is checked for the whole page.** A serializer FairDM builds gives
such a relation a `RecordReferenceField(many=True)`. The list serializer primes the child field
with the related records of the page, which the viewset has prefetched, so the check is one query as
it is for a foreign key.
*Revisit if:* none.

**The sample description and date filters use the measurement filter set's date filter.** A sample's
key date is a partial date, which a plain date filter cannot compare against, so the sample filter
set imports `PartialDateFilter` from the measurement filter set instead of defining a second one.
*Revisit if:* a third filter set needs it, when it moves to a shared module.

**The proxy check has the id `fairdm.E601` and stops a production start.** It sits in the API
range and is in the production-critical subset, because a portal that ships with the limits open
gives no sign of it and its operator may never run `check --deploy`. It passes only a whole number
of zero or more: `None` is Django REST framework's default and reads the whole header, so it fails
open like an absent key. The count comes from the `NUM_PROXIES` environment variable, with no
default, since the right number depends on the deployment.
*Revisit if:* a default number of proxies can be chosen safely.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

### D27. How the changed-since filters reach every list

**Decision.** `modified_after` and `modified_before` are declared once, on
`ChangedSinceFilterSet`, and `FairDMFilterBackend` mixes that class into the filter set it builds
for every list. The backend takes the place of django-filter's own in
`REST_FRAMEWORK["DEFAULT_FILTER_BACKENDS"]`, so projects, datasets and contributors, which have no
filter set of their own, get it too. The generated sample and measurement lists already name the
backend. The cache of built filter sets is keyed by the model as well, since a list with no filter
set of its own and no parent filter would otherwise share one class with every other such list.
A viewset that has its own filter set and no parent filter keeps matching relations by database
number, as before; only the two new filters are added to it.

**Why.** One declaration, one place the lists go through, and the filter sets the portal's pages use
are not touched, because the backend builds a new class.

**Revisit if.** A portal replaces `DEFAULT_FILTER_BACKENDS` and lists a viewset of its own that
does not name the backend; that list then lacks the filters.

**`modified` and indexes.** Every served model has a `modified` field. Only the contributor's has
`db_index=True`. Project, dataset, sample and measurement have none, and no migration is added
for it in this change.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

## A registered type's endpoints

From 011. How a registered type gets its endpoints, and what they are named.

### D9. One way to build a serializer

**Before.** Nothing in the earlier specification covered it. The registry builds a serializer for
each registered type, and its documentation tells a developer to override that to supply their own.
The API ignores it and builds a second serializer by another route.

**Decided.** The API uses what the registry gives it, and there is one builder (FR-024).

**Why.** A documented override that has no effect is a trap for the developer who follows it.

**What changes.** A developer who overrides how the configuration obtains its serializer sees the
result in the API.

**Ruled by.** The audit, approved by the maintainer.

**ADR:** none — removes a duplicate, no new decision.

### D11. Route names keep their sample and measurement prefix

**Before.** The earlier specification said a generated route is named from the type's plural name
alone. The code has always prefixed it with `samples-` or `measurements-`.

**Decided.** The specification follows the code (FR-027).

**Why.** Without the prefix a sample type and a measurement type with the same plural name would
take the same route name.

**What changes.** Nothing.

**Ruled by.** The audit. Not put to the maintainer separately, being an internal name.

**ADR:** none — local to this feature.

### D20. Choices made while building the third story

**The API's defaults are the shared defaults minus two names.** A type with no field list takes
the framework's default fields, which include `options` and `tags`. The API returned `options`, an
internal JSON field, and `tags` as null whatever the record holds. `Component.default_exclude`
names them for the serializer alone, and only when nothing is declared, so a field list a portal
writes (including `options`) is always honoured and the forms, tables and filters keep the full
defaults.
*Revisit if:* `tags` is serialised as a list, when it can come back in.

**Relation filters change in two places.** The API's copy of a type's filter set rewrites every
relation filter whose model has a `uuid` to match it, on the class, so the generated schema
describes the identifier. A relation filter whose model has no `uuid` is removed when the filter
set is built for a request, not on the class, because the type's own filter set (the sample
mixin's `__init__`) reads `polymorphic_ctype` while it is built. A multiple-choice filter also has
`__uuid` added to its field name, since django-filter filters on the field name as given.
*Revisit if:* the sample mixin stops reading `polymorphic_ctype`, when the removal can move to the
class and out of the schema.

**The start-up check is a plain system check.** `fairdm.E600` is registered under the `models`
tag from the API app's `ready()`, so `manage.py check`, `runserver` and `migrate` report it. It is
not in the production-critical set, because the registrations are written by the developer and
reported long before a deploy. It compares the writable fields of the type's own serializer with
the model's required fields, so a serializer the developer names is held to the same rule.
*Revisit if:* a portal wants a registration mistake to stop a production boot.

**Registering the types is a router method.** `FairDMAPIRouter.register_types` replaces the two
module-level loops and their `try`/`except`, so a type whose endpoints cannot be built stops the
import with the real error and a test can call it on a fresh router. The router's addresses are
read once, when `fairdm.api.urls` is first imported, so a viewset registered after that is served
only once the module is loaded again. The tests do exactly that, and the module's docstring says
where to register.
*Revisit if:* the URL configuration reads the router on every request.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

## People, organizations and credits

From 029. Questions the specification answered without putting them to the maintainer, with the reasoning
that is too long for the specification itself. Each says what would reopen it.

### Clarifications (029, session 2026-10-12)

Each question was answered from the maintainer's replies while the feature was agreed, and from the
specifications this one sits beside, without putting it to the maintainer again. The longer reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 029 files linked above.

- Q: One endpoint for contributors, or one each for people and organizations? → A: One each, and
  the mixed endpoint is removed. Each endpoint then has one shape, every person and every
  organization has one address, and the question the mixed list answered, who is credited on this
  record, is answered by the record.
- Q: Does a list entry carry the whole profile? → A: No. A list entry carries what identifies the
  person or organization. The biography or description, links, languages and the related people
  and organizations come with the single record.
- Q: DataCite keeps creators apart from contributors. Does a record? → A: No. A record has one list
  of credits, and each credit carries its roles.
- Q: Which roles does a credit show? → A: The portal's own contribution roles, by name and label.
- Q: Which affiliation does a credit show? → A: The organization recorded on that credit. Where
  the credit records none, it shows none. It does not fall back to where the person works today,
  because a credit says where they worked when they did the work.
- Q: What may the API say about a person? → A: What their public page says to every visitor. No
  email address, nothing about their account, no portal roles, no preferences, and only
  affiliations that are verified.
- Q: A credit is held by an account the people list leaves out, such as a superuser's. What does
  the record show? → A: The credit, with the name and identifiers the record's own page shows, and
  no address to follow, since no profile is served for that account.
- Q: How does a script find what a person or organization is credited on? → A: By asking the
  project list or the dataset list for that contributor. The answer holds public records only, for
  every caller, as the contributor's page does.
- Q: May a portal developer replace the person and organization serializers? → A: Not in this
  feature. Nothing has asked for it.

### D1. Two endpoints, and the mixed one is removed

The maintainer asked for this to be thought through and agreed with the outcome.

A single contributors endpoint keeps the API's root short, and a caller can narrow it to one kind
with a filter. Against that:

- A mixed list has two shapes. The generated documentation has to describe each entry as one of
  two, and every client written against it branches on a type field before reading anything.
- Keeping the mixed list beside two typed ones gives every person two addresses. Each reference to
  a person then has to choose one, and callers cannot tell whether two addresses are the same
  person without requesting both.
- The one question only a mixed list answers is who is credited on a record, people and
  organizations together. The record now answers that itself, through its nested credits.

DataCite draws the same line with its personal and organizational name types. No release has
carried the API, so removing the mixed endpoint breaks nobody.

*Revisit if:* a caller needs one request that returns people and organizations together for a
reason a record's credits do not cover.
**ADR:** docs/adr/0029-people-and-organizations-have-their-own-api-endpoints.md

### D2. A list entry is compact and a single record is complete

FS-020 returns a project, dataset, sample or measurement in full in a list, because a script
walking a dataset wants every value. A directory of people is different. A biography, a set of
links and a history of affiliations for every person on a page makes the page large for a caller
who wants names and identifiers. The maintainer said the list should not carry the whole profile.
The list entry therefore holds what identifies someone, and it is a subset of the single record,
so a caller reading both never meets a field that means two things.

*Revisit if:* callers routinely request every person one by one after listing them.
**ADR:** docs/adr/0029-people-and-organizations-have-their-own-api-endpoints.md

### D3. One list of credits, with the portal's own roles

The maintainer ruled that creators and contributors are not separated. A record holds one ordered
list of contributions, each with its roles from the portal's contribution role vocabulary. Deciding
which roles make someone a DataCite creator, and which DataCite contributor type each other role
becomes, is a mapping an export owns. Putting it in the API would freeze it into every response.
**ADR:** docs/adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md

### D4. The affiliation on a credit never falls back to the profile

A contribution stores the organization the person is credited from, and that value is kept with
the record. It does not follow the person when they change institution. Filling an empty one from
the person's current primary affiliation would attribute old work to an institution that had no
part in it, and the answer would change over time without the record changing.

*Revisit if:* portals report that most credits are entered without an organization.
**ADR:** docs/adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md

### D5. A credit held by a hidden account is still shown

The people list leaves out superusers and the anonymous account, as the portal's own lists do. A
superuser can still be an author. The record's page shows that credit to every visitor, so the API
shows it too, with the name, identifiers and roles. It gives no address, because no profile is
served at one. The alternative, dropping the credit, would make a record's attribution wrong.
**ADR:** docs/adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md

### D6. A contributor's records are public only, for every caller

FS-004 and FS-005 ruled that a contributor's page lists public projects and datasets only, even to the person
themself, so that a profile reads the same to everyone. The lists narrowed to a contributor follow
that rule and not the usual one, under which a caller also sees private records they hold a level
on. A caller who wants their own private records asks the ordinary lists.
**ADR:** none — it applies a rule the contributor pages already set, and adds none.

### D7. Samples and measurements are not listed by contributor

A contributor's page has tabs for projects and datasets and none for samples or measurements. The
API offers the same two. Samples and measurements have one endpoint per registered type, so a list
of everything a person is credited on would be a new kind of endpoint spanning types, which is more
than this feature needs.

*Revisit if:* a contributor's page gains samples or measurements.
**ADR:** none — a boundary of this feature that the next one may move.

### Review of the plan, 2026-10-12

One reviewer read the plan through three lenses before any code was written: one high finding,
six medium and seven low. Each was applied as an edit to the plan or the task list, except the two
below.

### D8. Review of the plan: a contributor's records are the ones they are credited on

**A contributor's records are the ones they are credited on, and nothing else.** The plan first
used the methods behind an organization's page, which add the projects the organization owns. The
specification asks for the records a contributor is credited on, so the filter narrows by credit
alone and an owned project with no credit is left out.
*Revisit if:* the maintainer wants the API's list to match the organization page's tabs.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D9. Review of the plan: other names and the kind of affiliation are returned

**Other names and the kind of affiliation are returned although a person's page does not show
them.** The specification asks for a person's other names and for the kind of each affiliation.
Neither is on the person's own page today. Other names are entered under the label "Other names
you publish under", so they are public by intent, and the kind of affiliation is shown on the
organization's page, where owners and administrators are named. Both stay, as the approved
specification lists them. The maintainer is told before the work is merged so that either can be removed.
*Revisit if:* #246 gives a person control over what is shared.
**ADR:** none — a reading of this feature's own requirements.

### D10. Review of the plan: neither list returns added or modified

**Neither list returns `added` or `modified`.** The specification's lists of fields do not name
them, and the endpoint being replaced returned neither. Both remain usable for ordering and for the
changed-since filters.
**ADR:** none — local to this feature.

### D11. Review of the plan: type and country are stored codes only

**An organization's type and country are returned as stored codes only.** Labels beside them would
go beyond what the specification lists, and the codes are what the filters take.
**ADR:** none — local to this feature.

### D12. Review of the plan: names on a credit come from an annotation

**Given and family name on a credit come from an annotation.** `Contribution.contributor` points at
the polymorphic base, so the credit queryset annotates the two names through `contributor__person`
in the same query. The reviewer's probe confirmed one query for a page of credits.
**ADR:** none — a detail of how one serializer is fed.

### D13. While building US1: a list serializer holds the credits

**The credits of a record go through `ContributionListSerializer`.** The plan names the two small
serializers for an identifier and an affiliation and the rewritten credit serializer. A credit
whose contributor was deleted has to be absent on every path, and the body that answers a create or
an update reads the record's credits from the database with no annotation on them. A list
serializer can drop the credit that names nobody and fill the given and family name of the
credits that arrive without them with one query for the whole list, so the credit serializer reads
one attribute whichever way the record was loaded.
*Revisit if:* the credit queryset gains a second path that makes the annotation unnecessary.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D14. While building US1: assertions the new shapes leave with nothing to read

**Two moved tests lose assertions about keys the list shape does not carry.** The person test no
longer asserts `type`, `profile` and `links`, and the organization test no longer asserts `type`
and the parent. The instructions for this story serve the list shape for a single record, so the keys are
not there to assert. The assertions that remain are the ones the new shape supports, and the fuller
record serializers carry the rest. Two other pre-existing tests read the old credit keys and read
the new ones. Each change is named in the story's completion report.
*Revisit if:* the fuller serializers do not arrive with the assertions on those keys.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D15. While building US1: stable order for the two lists

**Both viewsets order by name and then by primary key.** The people queryset had no default
ordering of its own, and the old mixed list was ordered by name. Name is not unique, and pages cut
from an order with ties can repeat or skip an entry.
*Revisit if:* a caller needs another default order.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D16. While building US2: the people filters and the moved profile test

**`organization` does not use `distinct()`, `identifier` does.** A person has at most one
affiliation to an organization (the model's uniqueness constraint), and the three conditions are
applied in one `filter()` call so they hold on the same row, so the join cannot repeat a person.
An identifier is matched on its value and on the value with its spaces removed, and a person
holding both forms would be listed twice without it.
*Revisit if:* an organization can hold a person through more than one affiliation.

**The assertions on `profile` and `links` that D14 took out of the moved person test are in
`TestPerson`, and the moved test is untouched.** The instructions for the story name the single record as where they return. They sit in new tests of the new class, so no pre-existing test changed in this story.
*Revisit if:* the moved test should carry them as well.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D17. While building US3: members, the affiliation type and the organization filters

**The serializer decides who is a member, and the viewset's prefetch only bounds what is
loaded.** `OrganizationSerializer.get_members()` keeps affiliations of at least the member level
with no end date whose person is not a superuser or the anonymous account, whatever was
prefetched. The single-record queryset prefetches only the current verified affiliations with
their people, so the query count is constant, and a serializer used on a queryset with no prefetch
still leaves a pending or ended member out. The hidden accounts come from
`RecordReferenceField.hidden_contributor_pks()`, one query per request.
*Revisit if:* a second consumer of the serializer needs the members loaded another way.

**The kind of an affiliation is one field class, `AffiliationTypeField`.** A person's affiliation
and an organization's member give it the same wording, so the method that wrote it moved out of
`AffiliationSerializer` into a field both use. The values a person's affiliation returns are
unchanged.
*Revisit if:* an affiliation level other than member, admin or owner is exposed.

**`sub_organizations` follow the model's default order, by name; `type` is a choice filter and
`country` an exact match on the two-letter code.** The type filter documents its values in the
generated schema. An unknown type is therefore answered 400, which the specification does not
describe and no test pins. A lower-case country code finds nothing.
*Revisit if:* callers send country codes in lower case.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D18. While building US4: the contributor filter and the two addresses

**`contributor` is a `CharFilter` with a method, and the lookup is two queries.** The identifier
is looked up among `Person.objects.real()` and then `Organization.objects`, and a miss returns
`queryset.none()`, so an unknown identifier, a superuser's, the anonymous account's and a database
number all answer 200 with an empty list. A `ModelChoiceFilter` would have answered 400.
*Revisit if:* a caller needs to tell "no such contributor" from "no records".

**The narrowing is by primary key through `projects.get_visible()` or `datasets.get_visible()`,
never `get_public_projects()`.** `Organization` overrides the latter to add the projects it owns,
which the specification does not call credit. `FairDMVisibilityFilter` still runs first, so the
result is the public credited records for every caller, including a member of a private record's
team.
*Revisit if:* the specification widens the list to what the caller may see.

**The two addresses come from one mixin, `ContributorRecordsMixin`, not from each serializer.**
`PersonSerializer` and `OrganizationSerializer` have different list bases and need identical
fields, so the two method fields and the helper that builds the address are written once. The
mixin is a `Serializer`, so the declared fields are collected.
*Revisit if:* a third serializer needs the addresses with different routes.
**ADR:** none — local to this feature, nothing outside it inherits the choice.

### D19. Review by the maintainer: field names, one affiliation, no test of the removed address

**Four names changed at the maintainer's request.** On a credit, `name_type` is `type` and
`affiliation` is one object or `null`, because a contribution stores one organization. On a person,
`primary_organization` is `primary_affiliation`. On an organization, `parent` is
`parent_organization`, and the filter of the same name follows it. DataCite's affiliation is a
list, so an export writes the one object as a list of one.

**The two tests that asserted the removed contributors address answers as not existing, and is
absent from the API root, are deleted.** The project does not test that a removal stays removed.
*Revisit if:* a contribution comes to store more than one organization.
**ADR:** docs/adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md

## Tokens and sessions

From 011. How a caller is identified.

### Clarifications (011, session 2026-10-08)

These questions came out of the audit. Each was answered from the maintainer's reply to the audit's
reading, from the roadmap and from the specifications this one sits beside, without putting it to
the maintainer again. The reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 011 files linked above.

- Q: How does a person get a token? → A: On their account pages, after signing in the way the
  portal requires, two-factor included. The API has no endpoint that exchanges a password for a
  token and none for resetting or changing a password.
- Q: Can a browser session use the API? → A: Yes, for a person signed in to the portal, which is
  what lets the documentation page try a request. A script uses a token.

### D8. Tokens come from the account pages

**Before.** The earlier specification chose one permanent token per person, obtained by posting a
username and password to the API. The code mounts that login endpoint together with endpoints for
resetting and changing a password and editing the account. The login takes an email address and a
password and nothing else, and the portal has two-factor sign-in installed.

**Decided.** The API has no login, password or account endpoints (FR-031). A person creates a token
on their account pages after signing in normally (FR-029, FR-030). The pages are the ones
django-mvp-accounts provides from version 0.2.0, which uses django-rest-knox.

**Why.** A token that can be had for a password alone undoes two-factor sign-in for anyone who
turned it on. Tokens from the account pages can be several per person, expire, are stored hashed
and can be revoked one at a time. The maintainer named django-mvp-accounts for this.

**What changes.** A script can no longer sign in with a password. A person holds as many tokens as
they need, each with a lifetime they choose, and revokes one without disturbing the others. Tokens
issued the old way stop working.

**Ruled by.** The audit proposed removing the login endpoint. The maintainer approved and named the
package.

**ADR:** `docs/adr/0028-api-tokens-are-created-on-the-account-pages.md`

### D21. Choices made while building the fourth story

**No schema extension of our own.** The plan called for a small drf-spectacular extension so the
schema describes knox's header. drf-spectacular 0.30 already ships one for knox
(`drf_spectacular.contrib.knox_auth_token`), so the generated schema carries a `knoxApiToken` header
scheme and raises no warning about an unknown authenticator. A test generates the schema and fails
on such a warning, and was seen to fail with an authenticator drf-spectacular does not know. No
`fairdm/api/schema.py` was added.
*Revisit if:* drf-spectacular drops its knox extension.

**The token pages sit at `account/tokens/`, outside the Account Center prefix.** The address is the
one in django-mvp-accounts' guide. The pages' route names (`account_api_tokens` and the two beside
it) are what the Account Center's menu entry and card reverse, so they do not depend on the prefix.
*Revisit if:* the Account Center moves and the tokens pages should follow it.

**Tests build tokens through knox's manager.** `AuthToken.objects.create` returns the record and the
secret together, so the tests need no endpoint to get a token. Revoking is deleting the record and
expiring is moving its expiry into the past, the same two things the pages and knox do.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

## Limits, paging and other websites

From 011. What a portal on one small server allows, and who may call it.

### Clarifications (011, session 2026-10-08)

These questions came out of the audit. Each was answered from the maintainer's reply to the audit's
reading, from the roadmap and from the specifications this one sits beside, without putting it to
the maintainer again. The reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 011 files linked above.

- Q: May a page on another website call the API? → A: Yes, to read, and to write with a token. A
  portal's sign-in cookie is never accepted from another website.
- Q: What are the limits on use? → A: Two for each kind of caller, one over a short window to stop
  a burst and one over a day. A caller with a token is allowed several times what an anonymous
  caller is. A page of results is large enough that walking a whole dataset takes few requests, and
  a caller may ask for larger pages up to a stated ceiling. The figures are chosen at planning for a
  single small server and every one of them is a setting.

### D13. Other websites may call the API

**Before.** Not covered. The code refuses every cross-origin request unless the operator lists the
origin.

**Decided.** Any origin may read and may write with a token. A sign-in cookie is never accepted
from another origin (FR-033).

**Why.** The maintainer asked for sensible decisions on access. The data is open by design, and a
dashboard or notebook hosted elsewhere is an ordinary way to use it. A token is sent deliberately
by the caller, so accepting it from anywhere exposes nothing a script could not already do.

**What changes.** A browser application on another site can use a portal's API with no change to
the portal's settings.

**Ruled by.** The audit, under the maintainer's instruction to decide. For him to veto.

**ADR:** none — a default an operator can change.

### D14. Limits and page sizes

**Before.** The earlier specification required separate limits for anonymous and signed-in callers
and a configurable page size. The code allows an anonymous caller 100 requests an hour and a
signed-in caller 1,000, with 25 records to a page and at most 100.

**Decided.** Each kind of caller has a short-window limit and a daily one, pages are larger, and
all of it is settable (FR-040, FR-042, SC-007). The figures proposed to planning are:

| | Anonymous | With a token or session |
|---|---|---|
| Short window | 30 a minute | 120 a minute |
| Daily | 2,000 | 20,000 |

Pages hold 100 records by default and at most 1,000.

**Why.** At 25 to a page and 100 requests an hour, an anonymous caller needs four hours to read a
dataset of ten thousand samples, which pushes people towards scraping the pages instead. Fewer,
larger responses cost a small server less than many small ones. A per-minute limit is what stops a
burst from taking the server down, and a daily one is what bounds a slow crawler. Paging stays by
page number with a total, which is what callers expect and is cheap at the sizes a single-server
portal holds.

**What changes.** A harvest that took hours takes minutes. A burst is cut off sooner than before.

**Ruled by.** The audit, under the maintainer's instruction to decide. Planning may adjust the
figures on evidence.

**ADR:** none — defaults, each a setting.

### D23. Choices made while building the sixth story

**The two signed-in throttles count only signed-in callers.** Django REST framework's
`UserRateThrottle` also counts an anonymous caller, by address. With it unchanged, every
anonymous request would also count against the signed-in rates, and an operator who set a signed-in
rate below the anonymous one would stop anonymous callers early. `fairdm.api.throttling` has a
small shared parent, `SignedInThrottle`, whose only change is to return no key for a caller who is
not signed in, so the two anonymous throttles are the only ones that count anonymous callers. This is
three more lines than the two-line subclasses D14 describes.
*Revisit if:* Django REST framework adds an option to count only signed-in callers.

**The rates are read from the dict the settings hold.** Django REST framework reads
`DEFAULT_THROTTLE_RATES` once, when its throttling module is first imported, and keeps that dict.
A portal changes a rate by assigning into that dict (`REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = ...`)
in its settings, which is read before the module is imported. The tests change entries in the same
dict, and one test proves the two are the same object.
*Revisit if:* a rate needs to change while the portal runs.

**The page sizes are properties read from the settings.** `FairDMPagination.page_size` returns
`REST_FRAMEWORK["PAGE_SIZE"]` and `max_page_size` returns `FAIRDM_API_MAX_PAGE_SIZE` each time they
are read, so a changed setting is followed with no restart of the class. The schema's description
reads the same two properties from an instance.
*Revisit if:* none.

**Contributors load their affiliations and parents once the real types are known.** The list is a
queryset over the base contributor type, which cannot prefetch what only a person (affiliations) or
only an organisation (parent) has. `ContributorViewSet.get_serializer` prefetches those two for
the records about to be described, with Django's `prefetch_related_objects`, in a list, a detail
and an unpaged list alike. To make the prefetch count, `Person.get_affiliation_history` reads
`affiliations.all()` like the model's other affiliation readers do and selects the organisation
itself only when the affiliations were not prefetched; its result is unchanged.
*Revisit if:* django-polymorphic can prefetch a relation of a subtype from the base queryset.

**The catalogues' response serializers describe the response and do not render it.** The two
serializers are given to the schema generator with `extend_schema`. A test compares the keys the
schema lists with the keys a catalogue answers, so the two cannot drift apart unnoticed.
*Revisit if:* the catalogue view becomes a generic view.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

## The generated documentation

From 011. The documentation page, the sidebar link and what the documentation says about each type.

### Clarifications (011, session 2026-10-08)

These questions came out of the audit. Each was answered from the maintainer's reply to the audit's
reading, from the roadmap and from the specifications this one sits beside, without putting it to
the maintainer again. The reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 011 files linked above.

- Q: The earlier specification asked for a group of three API links in the sidebar and a setting
  for a documentation link. Are they kept? → A: No. The maintainer reduced the sidebar to one link
  to the API documentation in August 2026, and that stands. The setting has nothing left to read it
  and is removed.

### D7. The sidebar keeps one API link

**Before.** The earlier specification required a group of three links in the sidebar and a setting
for the address of an external guide. The code was built that way on 2026-04-02 (`2d460b1e`). The
maintainer reduced it to one link under the documentation group on 2026-08-06 (`2a6106f3`). The
setting is still defined and nothing reads it.

**Decided.** The specification follows the code (FR-038). The setting is removed.

**Why.** The code matched the specification and was changed on purpose.

**What changes.** Nothing a visitor sees. A portal that set the removed setting loses nothing,
because it had no effect.

**Ruled by.** The audit, on the history. Approved by the maintainer.

**ADR:** none — follows a change already made.

### D22. Choices made while building the fifth story

**The schema leaves out a filter through an extension, not by removing it from the class.** The
schema reads a filter set's filters from the class, while the API removes a relation filter that
does not match on the short identifier when it builds the filter set for a request, because the
type's own filter set still reads `polymorphic_ctype` while it is built. `fairdm.api.schema` has a
small extension of drf-spectacular's django-filter extension, ahead of it in priority, that asks
the filter set whether it drops a filter (`DatasetFilterSet.drops`, the same test the request-time
removal uses) and describes only the rest. The portal's own pages, which share the type's filter
set, are untouched.
*Revisit if:* the sample mixin stops reading `polymorphic_ctype`, when the filter can leave the
class and the extension can go.

**A catalogue entry takes everything from the type's list route.** Its address is the list route
made absolute, the viewset found by resolving that route supplies the serializer, the queryset and
the filter set, and the count runs that queryset through the visibility filter for the caller. The
entry's keys are `name`, `verbose_name`, `verbose_name_plural`, `app_label`, `endpoint`, `fields`,
`filters` and `count`. `filterable_fields`, which listed a registration setting the API does not
read, is replaced by `filters`. `fields` was the registration's list, which could hold nested groups
and left out what the base serializer adds; it is now the serializer's flat list.
*Revisit if:* a portal replaces a type's list route with a viewset that has no class-level queryset.

**The description reads the limits and page sizes when the schema is generated.** The hook lists
whichever rates are configured under whatever names they carry, and reads the default and largest
page size and the size parameter's name from an instance of the configured pagination class, so
the story that renames the rates and moves the page sizes into settings needs no change here.
*Revisit if:* a rate needs words of its own beside its number.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

### D25. Three changes the maintainer asked for when he read the finished work

**The token scheme has a plain name.** The documentation page's authorisation dialog showed
`knoxApiToken`, the name drf-spectacular gives django-rest-knox's scheme. It is `tokenAuth` now.

**Every record links to its page on the portal.** A record and a contributor carry `html_url`
beside `url`. Someone who harvests records and shows them on another website then has a link back
to the portal, which makes the portal's page the canonical one. The name follows the convention
of APIs that return both an API address and a web address. References to other records stay as
they are, an identifier and an API address.

**The catalogues are short.** An entry had the type's fields and filters, which the generated
documentation already gives for every type, in a form tools can read. Keeping them in two places
means two things to keep true. An entry is now the type's name, its display names, the address of
its records and a count. `app_label` goes too, since it is a name from the portal's code and tells
a caller nothing.

The specification is changed to match: FR-003, FR-036, a new FR-044 and the fifth scenario of the
fifth story.

**Ruled by.** The maintainer, at review. The field name and what stays in an entry were chosen
here.

**ADR:** none — small changes to this feature's own output, made before any release.

### D26. The catalogues go, lists can be asked for what changed, and the documentation carries each type's own words

Decided with the maintainer at review, after the catalogues had been trimmed (D25).

**The two catalogues of registered types are removed.** Once their fields and filters were gone an
entry held a name, an address and a count. The API's root already links every list, and every
list's first page already carries its count. What is left did not justify two endpoints to keep
true.

**Every list takes `modified_after` and `modified_before`.** The case for a catalogue was telling a
harvester whether anything is new. APIs answer that on the list: the caller remembers when it last
read and asks for what changed since. Sorting by `modified` already worked. The filters did not
exist, and an unknown parameter was silently ignored.

**The generated documentation uses each type's own name and description.** All sample types were
grouped under one heading, a type's display name appeared nowhere, and the description shown for a
type's record was a docstring written for the framework's developers. Each registered type now has
a section under its plural name, with the description, authority, citation, keywords and
repository link from its registration. A maintainer's name and email address are left out, since
the documentation is public and those are a person's details. The description in a registration's
metadata is used before the registration's own `description`, because the base configuration for
measurements carries a `description` that stands for every measurement type and would otherwise
hide what each type says about itself.

Left for later, each as work of its own: figures about a type over time, an `ETag` or
`Last-Modified` on responses, and a record of what was deleted.

The specification is changed to match: the fifth story's narrative and scenarios, FR-036, FR-037,
a new FR-045, and the catalogue is no longer among the key entities.

**Ruled by.** The maintainer, at review, on a recommendation made there.

**ADR:** none — changes to this feature's own output, made before any release.

### D28. How each type's own words reach the generated documentation

**Decision.** `fairdm.api.schema.TypeDescription` reads a registration once and answers for the
three places the documentation names the type: `summary()` (the registration's description, else
the one in its metadata, else the model's docstring, else a plain sentence) for the operations and
the type's record, and `tag()` for the section, which adds the authority, citation, keywords and a
repository link and never the maintainer's name or address. `generate_viewset` sets the operation
description and tags the six actions with `extend_schema_view`. The top-level `tags` and the
record descriptions are written by the existing `describe_api` postprocessing hook, so a portal
that keeps that hook keeps them. A record's component is found from its serializer's `Meta.ref_name`
or class name, the way drf-spectacular names it. The operation tag is the lazy plural name and is
turned into text by drf-spectacular when the schema is built.

**Why.** One function answers for the description, so the operations, the section and the record
cannot disagree, and no new setting or hook is needed.

**Revisit if.** Two registered types share one plural name: a tag name must be unique in the
schema, so they would share a section. Also revisit if a serializer is shared by two types, since
one component then carries one type's words.

**ADR:** none — choices local to how this feature is built, nothing outside it inherits them.

### D29. Sample types and measurement types stay under two headings

D26 gave each registered type a heading of its own on the documentation page. The maintainer had
not asked for the two existing headings to go and wanted them back, with everything a
registration says about a type kept.

The interactive page cannot nest headings. So every sample type's operations are again under one
heading and every measurement type's under another, each operation's title begins with its type's
plural name, and the type's description, authority, citation, keywords and repository link are on
its list operation.

The second documentation page can nest headings. It is given a schema of its own, built by one
more step when the schema is generated, in which each type has a heading inside the group for its
kind. Both schemas describe the same addresses and records.

**Ruled by.** The maintainer, at review.

**ADR:** none — how this feature's generated documentation is laid out.

### D30. How the second documentation page's schema is built

**Decision.** `/api/v1/schema/nested/` is the same `SpectacularAPIView` with one more
postprocessing hook, `fairdm.api.schema.nest_types`, added after the hooks named in
`SPECTACULAR_SETTINGS` through the view's `custom_settings`. The list is read from the settings when
the URL configuration loads. The hook finds a type's operations by the router prefix in the path
(`/samples/rock-samples/`), retags them with the type's plural name, drops the plural name from
their summary, appends the type's tag, and writes `x-tagGroups` with the core lists, `Samples` and
`Measurements`, leaving out a group that holds nothing. The group of core lists is named
"Core records". The first schema's two kind tags stay in the second schema's `tags`; no operation
uses them and ReDoc shows only the tags a group lists. A sample type and a measurement type with the
same plural name both get their kind in brackets after it (`Cores (samples)`). Two types of one kind
cannot share a plural name, since their addresses would collide.

**Why.** The tag collision can only come from two kinds, so adding the kind to both keeps the rule
one line long and the two names recognisable.

**Revisit if.** A portal changes `SPECTACULAR_SETTINGS["POSTPROCESSING_HOOKS"]` after the URL
configuration loads; the nested schema keeps the list it saw at load.

**ADR:** none — how this feature's generated documentation is laid out.

### D31. One documentation page

The portal served two documentation pages, Swagger UI and ReDoc, and D29 gave ReDoc a schema of
its own so that it could nest each type under its kind. The maintainer saw both and chose one.
FairDM is an opinionated framework and offers one way: Swagger UI, because it is the page a request
can be tried from with the caller's own token, which ReDoc cannot do.

ReDoc, the second schema address and the step that built it are removed. The change that added them is undone.

**Ruled by.** The maintainer, at review.

**ADR:** none — the removal of something this feature added and never released.

### D32. Tests that only recorded a decision are removed

Twelve tests added during the review asserted that something removed stays removed, that
something is unchanged, or how the documentation page is laid out: which heading an operation is
under, how it is titled, which operation carries a type's details, what a scheme is called. By
section 1 of the testing standards none of them is a test. Each could fail only when someone
deliberately changes the thing it asserts, and how the documentation page is arranged is judged by
a person looking at it.

They are deleted. The tasks that asked for them keep their code changes
and the tests that check behaviour: that a type's description, authority, citation and keywords
come from its registration, that a maintainer's details are never published, and that no
description is a docstring of a base class.

**ADR:** none — a correction to this feature's own tests.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Reading and writing records

- **The state the audit found is repaired** (D1 to D6, "Before."; 011 research, "Why creating a sample fails", "Why measurements have no values", "Why sorting fails"). Every registered sample and measurement type is created through its own address with its common fields and its declared values (`BaseSampleSerializer.common_fields`, `BaseMeasurementSerializer.common_fields`), a dataset keeps the project it is sent with, records name each other by short identifier (`RecordReferenceField`) and no response carries an `id`, and lists of samples and measurements sort (`sortable_fields` and a `non_polymorphic()` queryset in `generate_viewset`). The "Before." paragraphs describe the code of October 2026, before 011 was built.
- **The writing of a record's metadata and of contributors was filed as two issues, both open** (D2: "a separate feature request, filed when this specification is approved"). Writing a record's descriptions, key dates, identifiers, keywords and contributors through the API is https://github.com/FAIR-DM/fairdm/issues/462, and creating and changing people and organizations is https://github.com/FAIR-DM/fairdm/issues/468. Through the API a record's metadata is still read only.
- **A contributor is no longer served at one mixed address** (D15: "The contributor endpoint returned an identifier and a name"; D17: "A profile shows no account state. A contributor is returned with what the profile page shows: name, image, biography, identifiers, links, languages, primary organization and location"; D23: "Contributors load their affiliations and parents once the real types are known", `ContributorViewSet.get_serializer`; D24: "The contributor list excludes them"). 029 replaced `/api/v1/contributors/` and `ContributorViewSet` with `PersonViewSet` at `/api/v1/people/` and `OrganizationViewSet` at `/api/v1/organizations/`, each over its own model, so nothing prefetches after the real types are known. A person carries no `location`; an organization carries a `location` point (from the locations work, FS-017). Account state is still left out, as D17 decided.
- **The page address a record carries is `html_url`, and `url` is its API address** (011's FR-003 asked for "the address of its own page on the portal's website beside its address in the API"; D25: "A record and a contributor carry `html_url` beside `url`"). `RecordSerializer`, `PersonListSerializer` and `OrganizationListSerializer` carry `url` (a `RecordURLField`, the API address) and `html_url` (a `PortalPageField`, the record's page). `docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md` says "the API's `url` field stays the address of the record's page"; it is `html_url` that does, and it stays the page's address rather than the permalink.
- **A dataset's samples and measurements are read by the released rule, and a private project hides what is in it** (D16: "A public dataset can sit in a private project … Such a reference is returned as null"; D24: "A sample's or measurement's records are public when their dataset is public and published"). `get_public_filter` in `fairdm/api/filters.py` keeps a public dataset only outside a private project (`no_private_project()`), and a sample or measurement only when it is released to everyone (`released_to_everyone()`). Why: "Hide every dataset and record inside a private project" (#629), after 011 was built. Who may see what is FS-008's.
- **A proxy of a registered type is read by the concrete type's rules** (D10, D24). `FairDMObjectPermissions` asks for the concrete model's permissions on the read and write paths. Why: "Read proxy records by the concrete type's rules, type record addresses and name API enums" (#639), which also typed `url` and `html_url` as addresses in the schema and named the `status` and `type` enums.
- **What stops a delete will change with two rulings of 2026-12-16** (the clarification "What stops a record being deleted? → A: What stops it in the portal. A project with a public dataset is refused, and so is a sample with measurements made on it"; D12). `BaseViewSet.perform_destroy` answers `409` through `DeleteRefused` for `PublicDatasetsProtect` (a project with a public dataset) and for `ProtectedError` and `RestrictedError` (a sample a measurement names). The maintainer ruled that deleting a project keeps its datasets, detached from it (FS-011 US-11, https://github.com/FAIR-DM/fairdm/issues/297, which the API follows: a project deleted through the API keeps its datasets), and that a published dataset cannot be deleted (FS-012 US-13, https://github.com/FAIR-DM/fairdm/issues/884). Neither is built: the API refuses a project with a public dataset and deletes a published dataset.
- **A dataset carries its `published` flag, read only** (the clarification on the complete record, which names licence and owner and not publication). `DatasetSerializer` returns `published` and lists it in `read_only_fields`; only the administration interface sets it (FS-012, FS-016).
- **A single record's address also answers in its kind's metadata formats** (011 research: "JSON is the only format"; D1 to D32 say nothing of other formats). `FormatsViewSetMixin` (`fairdm/contrib/formats/rendering.py`) is on `BaseViewSet`, `PersonViewSet` and `OrganizationViewSet`, so a record's address answers `?format=<key>` or an `Accept` media type in each format its kind has, and a list answers JSON alone. Why: "Read a record's metadata in other formats" (#856, after 011 and 029). The formats are FS-019's.
- **`modified` still carries no index on the four records** (D27: "Only the contributor's has `db_index=True` … no migration is added"). `modified` is declared on the shared base in `fairdm/db/models.py` without `db_index`.
- **Searching a list through the API is still not offered** (D6: "Search is left to roadmap item R17"). No API list accepts a search term; the lists' filter backends are `FairDMVisibilityFilter`, `FairDMFilterBackend` and `OrderingFilter`. R17 lists "The same search, sort and filter available through the API" among its deliverables; the portal's half is FS-010 US-8.

### A registered type's endpoints

- **The registry is the only builder, as D9 decided** (011 research, "Two serializer builders": "`fairdm/api/serializers.py::build_model_serializer` is what the API calls"). `generate_viewset` uses `config.get_serializer_class()` and `config.get_filterset_class()`; `build_model_serializer` no longer exists. `djangorestframework-guardian` is not a dependency (D19); `django-guardian` still is, for the portal's other permissions.
- **The start-up check and the router method are as D20 describes**: `check_registered_types` reports `fairdm.E600`, registered under the `models` tag in `FairDMApiConfig.ready()`, and `FairDMAPIRouter.register_types` registers each type at `samples/<plural name>/` or `measurements/<plural name>/` with the route name prefixed `samples-` or `measurements-` (D11). `Component.default_exclude` names `options` and `tags`.

### People, organizations and credits

- **A credit's affiliation carries one identifier of its organization** (029's FR-014: "with that organization's name, identifiers and address in the API"; US1 scenario 4: "its identifiers with their schemes"). `CreditAffiliationSerializer` gives one: the organization's ROR ID where it has one, and otherwise the first it holds (`identifier_of`), as `affiliation_identifier`, `affiliation_identifier_scheme` and `scheme_uri`, which is the shape a DataCite affiliation takes (D19, 029 research, "Mirror DataCite for credits"). The choice was recorded in 029's implementation plan only.
- **The field names D19 set are the names the code uses**: `type` (not `name_type`), `affiliation` (one object or `null`), `primary_affiliation` (not `primary_organization`) and `parent_organization` (not `parent`), as field and as filter. 029's stories and requirements use the earlier words.
- **Other names and the kind of an affiliation are returned** (D9), as `alternative_names` and `type` (`AffiliationTypeField`) on a person's affiliations and an organization's members. Who may choose what the API shares about them is still https://github.com/FAIR-DM/fairdm/issues/246, open.
- **The files and route names 029's research lists under "What exists" have moved.** The profile page reads its API address from `Contributor.get_api_url()`, which reverses `api:person-detail` or `api:organization-detail`; the developer reference is `docs/framework/reference/rest-api.md` and the guides for people using a portal are under `docs/users/api/`.

### Tokens and sessions

- **The token pages come from a later django-mvp-accounts** (011 research: "django-mvp-accounts 0.2.0 is installed"). The portal depends on `django-mvp-accounts[api]` 0.6.3 or later, below 0.7, which brings django-rest-knox; the pages are mounted at `account/tokens/` in `fairdm/conf/urls.py`, and `REST_KNOX` sets `TOKEN_LIMIT_PER_USER` to 10 and `AUTO_REFRESH` off, as the research decided. A portal may limit who holds tokens with `MVP_ACCOUNTS_API_TOKEN_ACCESS`, which the package reads.
- **The schema has an extension for the token scheme after all** (011 research: "a small `OpenApiAuthenticationExtension` subclass, which goes in `fairdm/api/schema.py`"; D21: "No `fairdm/api/schema.py` was added"). `fairdm/api/schema.py` exists (D22 added it), and `TokenSchemeExtension` subclasses drf-spectacular's own knox scheme only to name it `tokenAuth` and describe it in plain words (D25).

### Limits, paging and other websites

- **The limits, page sizes and other websites are as D13, D14 and D23 describe**: `AnonBurstThrottle` (30 a minute), `AnonDailyThrottle` (2,000 a day), `UserBurstThrottle` (120 a minute) and `UserDailyThrottle` (20,000 a day), the last two through `SignedInThrottle`; `FairDMPagination` reads `REST_FRAMEWORK["PAGE_SIZE"]` (100) and `FAIRDM_API_MAX_PAGE_SIZE` (1,000) when it answers; `CORS_ALLOW_ALL_ORIGINS` is on, credentials are not allowed, and `CORS_URLS_REGEX` limits it to `/api/`. `fairdm.E601` (D24) is in `fairdm/conf/checks.py`.

### The generated documentation

- **The setting D7 removed is gone** (D7: "The setting is still defined and nothing reads it"). `FAIRDM_API_DOCS_URL`, added with the three sidebar links in 2d460b1ef, is defined nowhere. The sidebar's **Documentation** group carries one **API** entry, to `api:api-docs` (`fairdm/menus.py`).
- **The catalogues, the second schema and ReDoc are gone** (D22, D25, D29, D30, which describe them; D26 and D31, which removed them). No route serves a catalogue of types, `nest_types` and `/api/v1/schema/nested/` do not exist, and `/api/v1/docs/` is Swagger UI.
- **`TypeDescription` answers through `heading`, `action_title`, `list_description`, `repository`, `summary` and `details`, and the sections are written by `TypeDocumentation.tags()`** (D28: "`summary()` … for the operations and the type's record, and `tag()` for the section"). D29 brought back the two headings, Samples and Measurements (`SAMPLES_HEADING`, `MEASUREMENTS_HEADING`), and a type's details moved onto its list operation, so no section per type is written and `tag()` went.
