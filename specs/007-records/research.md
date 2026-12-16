# FS-007 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/034-record-short-links/research.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/research.md (the opening and the sections on controlled vocabularies, the related-record abstracts, the creation record, tooling and the open questions; contributions are FS-008's, funding and querysets FS-011's, export FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/research.md (the opening, R2, R3 and R5; R1 and R4 are FS-012's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/research.md (the opening, R1 and R3; R2 is FS-008's and R4 FS-013's and FS-015's; R3 is also FS-013's for the sample status)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 003 (projects), 004 (datasets), 005 (samples), 006 (measurements) and 034 (record short links). A section one of them cites that is not in this file is now in FS-011, FS-012, FS-013 or FS-014 respectively, or in FS-008 where it is about credit and access and in FS-015 where it is about registering a type.

## The portal ID and its permalink

From 034. Done against main at `89385154`, after the sketch was approved.

### Planning notes

#### N1. Look samples and measurements up on the base table

**Adopted, in the record's page rather than the link.** The link itself looks nothing up: a lookup
there would answer a private record differently from an ID that belongs to no record, and reveal that
the private record exists (review). The link goes to the overview address for the ID's
letter, and the overview page does the lookup on the base table. `Sample.objects` and
`Measurement.objects` are `PolymorphicManager`s, and
`Contributor.objects` is one too, so `Sample.objects.get(uuid=...)` returns a `SoilSample` or a
`WaterSample` and `get_absolute_url()` gives that subtype's page. The sketch confirmed it on the
development data: a water sample and an ICP-MS measurement each reached their own type's page, and
a person and an organization reached theirs. The link itself runs no query.

### What the screens need, and what the sketch faked

| From `sketch.md` | Met by |
|---|---|
| The identifiers card shows the permalink beneath the portal ID, and copies the whole link | A `permalink` attribute on `<c-card.identifiers>`, the absolute link, given by the page. The card stays a pure renderer: it reverses nothing, so its existing tests, which pass made-up IDs, keep working |
| The copy button copies the absolute link | The anchor's `href` is the absolute link itself, so the button copies the string it was given, as the Portal ID button already does |
| Every citation with no DOI or IGSN uses the absolute permalink | `get_permalink(record, request)` in the dataset, sample and measurement plugins |
| The Share menu shares the absolute permalink | The same template tag gives `url` to `<c-mvp.addons.share-dropdown>` on the three overview templates |
| The DataCite export gives the permalink | `get_permalink(dataset, request)` in `datacite_xml` |
| The redirect, URL pattern and citation changes have no tests | Rebuilt test-first in the stories of the old specification |
| The absolute link is put together from `request.scheme` and `request.get_host` in three templates | One `permalink` simple tag that calls `request.build_absolute_uri`, which also honours `SECURE_PROXY_SSL_HEADER` and `USE_X_FORWARDED_HOST`, which the hand-built string did not |
| No documentation | User docs on each record page and identifiers, developer reference for the URL, and the glossary |

### Findings that shape the plan

- **The letters and the alphabet come from the fields, never a second copy.** Each model's `uuid`
  field carries its `prefix` and `length`, and `alphabet=None` means shortuuid's default alphabet,
  read as `ShortUUID(alphabet=field.alphabet).get_alphabet()`, the way the field itself generates.
  The pattern is built from those at import, so a portal ID's shape is defined in exactly one place.
- **Ordering decides precedence.** Django resolves patterns in order, so the permalink pattern
  appended after every other root pattern, addon routes included, can never shadow a declared page.
  `tests/test_conf/routed_addon` is an addon with a root route that the test can reuse.
- **No closing slash.** `APPEND_SLASH` with `CommonMiddleware` already turns `/<id>` into a
  permanent redirect to `/<id>/`. That 301 points at the permalink itself, which never moves, so it
  does not conflict with FR-006.
- **Private records.** The overview pages answer not-found both for a record the viewer may not open
  and for one that does not exist (`fairdm/contrib/plugins/mixins.py`). The link does no lookup, so
  it inherits that and reveals nothing (FR-005).
- **`register_converter` raises on a second registration** in Django 6.0, and three test modules
  reload `fairdm.conf.urls`. The pattern is a `re_path` with a named group.
- **The Share menu's Copy link** in django-mvp 0.33.0 copies `window.location.href` and ignores
  `url`. It is fixed in django-mvp and the dependency is raised.
- **The schema.org description on a dataset page keeps its page address as `url`.** It describes the
  page, and the spec does not cover it.

### What already exists

- The redirect: Django's `RedirectView`, with `permanent = False` and `query_string = True`.
- The pattern: Django's `re_path`.
- The absolute address: `HttpRequest.build_absolute_uri`.
- The Share menu's address: django-mvp's `share-dropdown` already takes `url`.
- The copy button: the identifiers card's existing inline `navigator.clipboard.writeText` pattern.
- New code: the view and its URL-name map, the pattern constant, `get_permalink`, and the `permalink`
  template tag. Each one is small, and nothing in the repository or its packages does the same job.

## Descriptions, dates and identifiers

From 003. What the surrounding machinery already provides, and what it constrains. Every claim here was read
out of the repository on 2026-08-18 and carries its citation.

### The related-record abstracts

All three inherit `GenericModel` (`fairdm/core/abstract.py:220`), which is a plain Django model with
`added` and `modified` explicitly removed.

| Abstract | Fields | Constraint |
|---|---|---|
| `AbstractDescription` (`:278`) | `type` char(50), `value` text | unique `(related, type)` |
| `AbstractDate` (`:295`) | `type` char(50), `value` `PartialDateField` | unique `(related, type)` |
| `AbstractIdentifier` (`:313`) | `type` char(50), `value` char(255) **globally unique** | unique `(related, type)` |

The decisive fact for the date work: **`AbstractDate` carries `type` and `value` and nothing else.**
There is no `end_date` and no `date`. So a project's start and end are two separate rows, and any
comparison between them is across records rather than within one. `ProjectDate.clean()` compares
`self.date` to `self.end_date` (`fairdm/core/project/models.py:168`), which is why it raises an
attribute error.

`value` is a `PartialDateField` (`fairdm/db/fields.py`), so a date may carry year-only, year-month or
full precision. Any comparison has to tolerate that.

An identifier's value is already unique across every row of a concrete subclass
(`fairdm/core/abstract.py:315`), so nothing is needed for the uniqueness requirement beyond a test.

From 004. Five questions the plan could not answer from the specification alone. Each was settled by reading
the code or the framework, not by preference.

### R2 — How the collection-period check is written

**Question.** FR-011 refuses a collection end earlier than the collection start. Is there a pattern
to follow?

**Finding.** Yes, and it is recent and tested. `ProjectDate.clean()`
(`fairdm/core/project/models.py:196-250`) compares against the sibling record rather than within one
instance, because the two dates are two rows. It handles the awkward part: `PartialDate` mixes
precision into its ordering, so two values of different precision cannot be compared directly. Its
`_precedes()` compares at the coarser of the two precisions — years only if either is
year-precision, year and month if either is month-precision, the full date only when both carry day
precision.

**Decision.** `DatasetDate` follows it with `START_TYPE = "CollectionStart"` and
`END_TYPE = "CollectionEnd"`. The comparison helpers are duplicated rather than lifted to
`AbstractDate`: Article III forbids an abstraction without a present second use, and this is the
second use of the *pattern*, not of a shared implementation — samples and measurements carry
different date vocabularies and no equivalent pair. Lifting it becomes right at the third.

### R3 — What the dataset identifier collection contains, and how a collection is declared

**Question.** FR-012 requires an identifier set that applies to datasets. What goes in it and how is
it declared?

**Finding.** `FairDMIdentifiers` (`fairdm/core/vocabularies.py:6`) is a `VocabularyBuilder` whose
`Meta.collections` maps a name to a `Collection` listing member attribute names. the project record (003, in this file)
added a `Project` collection with `DOI`, `GRANT_NUMBER` and `PROPOSAL_ID`. Binding is
`FairDMIdentifiers.from_collection("Dataset")`, matching how `DatasetDate` and `DatasetDescription`
already bind theirs.

`DOI` is already a member, defined with a definition that reads "a persistent, resolvable link to a
project record" — written for projects and now shared, so its wording needs generalising.

**Decision.** The collection contains `DOI` alone. The old model docstring named "DOI, ARK,
Handle, etc."; both were considered and neither is added, because nothing in the repository or the
roadmap uses them and an unused member is a wrong choice offered to every user. A second scheme is a
three-line addition when one is asked for.

`Dataset.IDENTIFIER_TYPES` moves from `FairDMIdentifiers().choices` to the collection, so the class
attribute and the related model agree.

**The trap this closes.** `GenericModel.__init_subclass__` assigns `cls.type.field.choices` from the
`VOCABULARY`, and Django does not validate `choices` on save. So a row written through
`objects.create()` with any string at all persists silently, which is why the existing suite has
tests using `"Created"` and `"ARK"` as valid values when neither is a member. Tests for this
requirement assert the collection's members **by name**; a test that iterates `VOCABULARY.choices`
proves nothing, since it passes over an empty collection.

### R5 — Whether the second names on the related records can be removed

**Question.** FR-014 removes the property aliases (`description_type` for `type`, `date` for
`value`, and the rest). Their docstrings claim "API compatibility". Is anything relying on them?

**Finding.** No. Grepping the package, the demo and the templates finds no reader outside the
dataset app itself. The REST API exposes five scalar fields on a dataset (`fairdm/api/viewsets.py:128`)
and none of these related records, so the compatibility they are named for does not exist. No other
core model has them — `ProjectDate`, `SampleDate` and their siblings carry the field names alone.

Two things do write through them: `DatasetDescriptionFactory` and `DatasetDate` in
`fairdm/factories/core.py`, and `DatasetFilter.date_type`, which uses one as an ORM path
(`field_name="dates__date_type"`) and raises `FieldError` on every application because a property is
not a column.

**Decision.** Removed. The factories move to the real field names. The broken filter is not repaired
here — it belongs to the filter set, which this specification does not own, and it is filed as #186
with the alias removal named as its cause.

From 005. Four questions the specification deferred, settled against primary sources and against the code
rather than assumed. Dates are 2026-08-18/19.

### R1 — What format should a stored IGSN be validated against?

**Answer: there is no stable IGSN pattern. Validate as a DOI, case-insensitively, and accept the
legacy Handle form.**

IGSN allocation moved to DataCite. IGSN e.V. announced the migration complete on 2023-09-27
(https://ev.igsn.org/news): "All new IGSN IDs will be registered in the DOI system through
DataCite", with legacy Handles resolvable "for the foreseeable future". DataCite's own announcement
(https://datacite.org/blog/igsn-and-datacite-partnership/, 2021-10-28) says existing Handles were
"aliased to the DOIs to ensure that these continue to resolve". Confirmed live against the Handle
API: `10273/BGRB5054RX05201` returns an `HS_ALIAS` record pointing at `10.60510/BGRB5054RX05201`.

**An IGSN is now an ordinary DataCite DOI, and they are spread across many prefixes.** Querying the
DataCite API for repositories of type `igsnCatalog` returns 38 repositories, 38 distinct DOI
prefixes and about 13.9 million registered IGSN DOIs. `10273` is not among them. DataCite expects
the count to grow — its registration guide requires a separate catalog repository, and therefore a
separate prefix, per IGSN registry, and its setup guidance says one organisation may hold several.

So a prefix-anchored regex is structurally wrong, not merely out of date. Sampling 687 real IGSN
DOIs across all 38 catalogs shows the shipped pattern `^10273/[A-Z0-9]{9,}$` fails on every clause:

| Clause | Verdict |
|---|---|
| `10273/` prefix | rejects every IGSN currently in circulation |
| `[A-Z0-9]` only | 25.5% of suffixes carry a hyphen, a dot or a forward slash |
| `{9,}` | observed suffix lengths run 7–23; `10.60516/AU1101` has six |
| case-sensitive | DOIs are case-insensitive; DataCite's API lowercases and doi.org uppercases the same identifier |

Real values, each retrieved from a source page: `10.58052/SSH000SUA` (SESAR),
`10.60510/BGRB5054RX05201` (GFZ), `10.58108/CSRWA275` (CSIRO), `10.71928/M-202600319-N00325`,
`10.25706/DIGITALCSIC-IGSN/622135` — the last carrying a slash inside its suffix, so parsing must
not split on `/` more than once.

**Rule adopted.** Normalise away `https://doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:`
and `igsn:`; then accept `^10\.\d{4,9}/\S+$` case-insensitively, or the legacy `^10273/\S+$`. Do
not constrain the suffix. A regex cannot distinguish an IGSN from any other DOI — only resolving
against `api.datacite.org` and checking `resourceTypeGeneral == "PhysicalObject"` can, and that is
a network call this record does not make.

Not established: whether any IGSN was issued under `10273` and never migrated. Both organisations
call the migration complete; neither publishes a reconciliation count.

## Controlled vocabularies

From 003.

### Controlled vocabularies

Vocabularies are `VocabularyBuilder` subclasses in `fairdm/core/vocabularies.py`, backed by
`django-research-vocabs`. A term is a class attribute — either a `Concept(prefLabel=…)` or a raw
dict with fully qualified SKOS keys — and its URI is derived from `Meta.namespace` plus the attribute
name rather than being written out. `Meta.name` is the registry key that `Concept` rows are stored
under.

A model binds to a vocabulary by setting `VOCABULARY`, and `GenericModel.__init_subclass__` pushes
`VOCABULARY.choices` onto the `type` field at class construction
(`fairdm/core/abstract.py:247`). The stored value is the attribute name — `"Abstract"`, `"Start"`,
`"ORCID"` — not a URI. `from_collection("Project")` returns a subclass scoped to one collection
(`research_vocabs/core.py:389`).

Two facts shape the identifier work:

- `FairDMIdentifiers` has no `Project` collection. Its two collections are `Person` and
  `Organization`, and its terms are ORCID, ResearcherID, ROR, Wikidata, ISNI and Crossref Funder ID
  (`fairdm/core/vocabularies.py:6`). There is no DOI term anywhere in it.
- `ProjectIdentifier` binds the whole unscoped vocabulary — `VOCABULARY = FairDMIdentifiers()`
  (`fairdm/core/project/models.py:177`) — where descriptions and dates both scope themselves with
  `from_collection("Project")`. That inconsistency is why the wrong terms are offered.

`FairDMIdentifiers.Meta.name` is `"fairdm-descriptions"` (`fairdm/core/vocabularies.py:65`), the same
registry key `FairDMDescriptions` uses (`:208`). Two vocabularies sharing one key is a collision in
the `Concept` table, whose uniqueness is `("vocabulary", "name")`
(`research_vocabs/models.py:126`).

From 005.

### R3 — Vocabularies: enumeration, the identifier collection, and the status replacement

**Why the validators raise.** `VocabularyBase.__iter__` returns `self.choices`, which is a list, not
an iterator, so `for item in self.VOCABULARY` raises `TypeError: iter() returned non-iterator of
type 'list'` before the loop body runs. The subscript `item["id"]` was wrong too — `choices` holds
`(name, label)` tuples — but it never executes. The repo's own idiom is `VOCABULARY.values`, used at
nine sites including `fairdm/factories/core.py:498` and `:528` for these very models.

Projects and datasets do not perform this check at all. Membership there is enforced by the choices
Django attaches in `GenericModel.__init_subclass__` (`fairdm/core/abstract.py:248`). That makes the
three `clean()` bodies partly redundant with the field-level validator — worth noting, but the
specification requires a validation verdict with a message naming the type, which the field-level
validator alone does not give.

**Adding IGSN and a sample collection.** A member is declared as a dict attribute on
`FairDMIdentifiers`; the attribute name becomes the stored database value. A `Sample` collection
with members `["IGSN", "DOI"]` goes in `Meta.collections`, and `SampleIdentifier.VOCABULARY` becomes
`FairDMIdentifiers.from_collection("Sample")`. The single-member `choices` workaround already in
that file does not apply to a two-member collection and stays only for the `Dataset` one.

Loose end: `IdentifierLookup` (`fairdm/contrib/contributors/choices.py:39`) has no IGSN or DOI key,
so `get_root_url()` returns `None` for both. Adding IGSN without an entry leaves a specimen's
identifier unlinked.

**What a `ConceptField` stores.** The concept's local name, as plain text in a `CharField`, with
`max_length` derived from the longest member name — which is why the column is `max_length=8` today
and becomes 9 once `destroyed` is a member. Reading a row whose stored value is absent from the
field's vocabulary raises `ValueError` from `from_db_value`, including through `values_list`.

**Consequences for the status change.** The data migration is mandatory, not tidiness: leaving
`complete`, `ongoing` or `planned` in the column makes every subsequent read of those samples throw.
It must rewrite through `QuerySet.update()` or raw SQL, never by iterating instances, because
iterating invokes the very conversion that raises. The column exists only on the base table, so one
statement covers every specimen type.

The replacement is a `VocabularyBuilder` in `fairdm/core/vocabularies.py`, matching the other four,
rather than an `IntegerChoices` — the field is already a `ConceptField`, and SKOS gives each custody
state a definition, which is what makes the vocabulary readable. Two mechanical points the current
class gets wrong: `Meta.name` is unset, which is why the status filter queries an empty vocabulary
name and is permanently blank; and the "unknown" member must keep its lowercase name for the
existing default to survive.

**The remote fetch is a startup cost, not a lazy one.** `ConceptField.__init__` instantiates the
vocabulary in the `Sample` class body, so the ODM2 graph is fetched while Django loads apps, and
again during `makemigrations` and `migrate`. It is cached in Redis with no expiry, so a warm cache
hides it. There is no timeout on the fetch and only `HTTPError` is handled — a hung socket takes app
loading with it. This is the repository's only `RemoteVocabulary`; removing it removes the surface
entirely.

**Four incompatible status vocabularies are live in the tree at once**: what the code fetches
(complete, ongoing, planned, unknown), what the form and two tests assert (`available`), what the
administrator documentation describes (Available, Used, Archived, Destroyed, Loan), and what this
specification requires. Two tests contradict each other directly and both pass, because an unsaved
instance holds a plain string while a loaded one holds a concept, and concepts define no equality.

## The creation record

From 003.

### The user model and the creation record

`AUTH_USER_MODEL` is `contributors.Person` (`fairdm/conf/settings/auth.py:19`), a polymorphic,
email-keyed subclass of `AbstractUser`.

No model in the package records who created it. The nearest established pattern for a nullable
person reference is `ClaimingAuditLog.initiated_by` — `SET_NULL`, `null=True`, `blank=True`
(`fairdm/contrib/contributors/models.py:1290`). Core models use `fairdm.db.models.ForeignKey`, which
re-exports `auto_prefetch.ForeignKey` (`fairdm/db/models.py:3`).

Nothing in the model layer can observe the request user, so the creator has to be written where a
project is created. There are two such places: the portal create view
(`fairdm/core/project/views.py:98`) and the API viewset (`fairdm/api/viewsets.py:72`).

## Conventions and open questions

From 003. These bear on the whole of the project record, and so on FS-011 as well.

### Tooling and conventions

- Python 3.13, Django 5.1–5.2, Poetry, the shared development tooling pinned at `v0.2.0`.
- pytest with `--no-migrations`, so **migrations are never exercised by the suite**. A migration's
  correctness has to be reasoned about rather than tested, which argues for keeping data migrations
  simple and reversible.
- Ruff at the default line length, with `E501` ignored; mypy with the Django plugin over `fairdm/`,
  excluding `fairdm/contrib/*`.
- No coverage floor is configured in `pyproject.toml`.
- Factories live in the package at `fairdm/factories/`, not under `tests/`. There is no identifier
  factory for projects, and `ProjectDateFactory` defaults to `type = "Created"`
  (`fairdm/factories/core.py:121`), which is not a member of the project date collection.
- Tests use `@pytest.mark.django_db` on the class, `Test<Subject>` class names, plain `assert`, and
  docstrings citing the requirement they cover.
- `tests/conftest.py` preloads vocabulary concepts once per session
  (`tests/conftest.py:12`), which is what makes role and type lookups resolve in tests.

### Open questions carried into the plan

1. How `PartialDateField` values compare when their precisions differ. The comparison in the date
   check has to be defined at the coarser of the two precisions, or a year-only end date will appear
   to precede a full-precision start in the same year.
2. Whether the funding migration should preserve the factory's `amount`. DataCite has nowhere to put
   it, and no real portal data is known to exist.
