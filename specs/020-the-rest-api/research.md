# FS-020 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/029-people-organizations-api/research.md (all of it)

Each section below keeps its own D-numbers. The old specifications are named by their numbers: 011 (the REST API: complete records, writing, registered types, tokens, limits and the generated documentation) and 029 (people, organizations and a record's credits in the API). Both are now FS-020, and each keeps its own series of numbers: a D-number, FR-number or story number in a section that opens "From 011." is 011's, and one in a section that opens "From 029." is 029's. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). Other specifications are named by their current numbers, among them FS-004 and FS-005 (a person's and an organization's pages), FS-008 (credit and access) and FS-009 (a record's pages).

## Reading and writing records

From 011. Written 2026-10-09 against `main` at `ffbfb69f`, which carries django-mvp 0.28 and
django-mvp-accounts 0.2.0.

The first section below answers one of the maintainer's planning notes ([planning-notes.md](planning-notes.md)); the others are what else the plan needed settled.

### orjson as the default renderer

**Already adopted, kept.** `drf-orjson-renderer` has been the default renderer and parser since
the April build (`fairdm/api/settings.py`). Its latest release is 1.8.0 of December 2025 and the
lock holds 1.7.5 or later. The package is a thin wrapper of about two hundred lines over `orjson`,
which is what does the work, so the maintenance risk is small. The browsable renderer stays second
for a person in a browser. Nothing to build. The parser is the reason an unparseable body must be
tested: orjson raises its own error type, which the wrapper turns into a 400.

### Why creating a sample fails

`build_model_serializer` in `fairdm/api/serializers.py` writes a new `Meta` with the type's field
list. A subclass's `Meta.fields` replaces its parent's, so `BaseSampleSerializer`'s common fields
vanish and `dataset` is not a field. The fix is to build the field list as the common fields
followed by the type's own.

### Why measurements have no values

`MeasurementConfig.serializer_fields` in `fairdm/core/measurement/config.py` is a fixed list, and a
component's own list wins over `fields`. Removing it lets the type's `fields` through, as
`BaseSampleConfiguration` already does by declaring only `fields`.

### Why sorting fails

The generated viewset's queryset is polymorphic. `OrderingFilter` with no `ordering_fields`
inspects the serializer, and the ordering then reaches django-polymorphic's field translation with
a model whose base has no primary key resolved. Each generated endpoint serves exactly one
concrete type, so its queryset has no need to be polymorphic. Using the concrete type's plain
queryset and naming `ordering_fields` removes the failure. This reading is to be confirmed by the
failing test before the fix is written.

### References between records

A `SlugRelatedField` on `uuid` accepts and returns the short identifier. The specification asks for
the address as well, so a small subclass returns `{"uuid": …, "url": …}` and accepts either a bare
identifier or that object. It keeps the queryset narrowing that `CreatorCreditMixin` applies today,
which is what makes an unknown parent and a forbidden one answer alike.

### Metadata read with the record

Descriptions, key dates and identifiers are rows with a `type` and a `value`
(`fairdm/core/abstract.py`). Keywords are controlled-vocabulary concepts and free tags.
Contributors are `Contribution` rows with a contributor, roles and an affiliation. Each gets a
small read-only serializer. They are declared on the base record serializer, so a developer's own
serializer inherits them.

### What stops a delete

Two things, both below the view. Foreign keys with `PROTECT` or `RESTRICT` raise from
`Model.delete()`, which covers a sample with measurements. A `pre_delete` receiver raises
`PublicDatasetsProtect` for a project with a public dataset. The API catches both and answers 409
with the reason. No rule is duplicated.

### Packages considered

| Package | Verdict |
|---|---|
| django-rest-knox | Adopted, through django-mvp-accounts' extra |
| dj-rest-auth | Removed |
| djangorestframework-guardian | Removed. Its one use was assigning stored permissions on models other than the four record types, and no such endpoint is generated |
| drf-orjson-renderer | Kept |
| django-cors-headers | Kept |
| drf-spectacular | Kept |
| django-filter | Kept |

## A registered type's endpoints

From 011. What the plan needed settled about building each registered type's endpoints.

### Two serializer builders

`fairdm/registry/factories.py::SerializerFactory` is what `config.get_serializer_class()` returns
and what the registry documents. `fairdm/api/serializers.py::build_model_serializer` is what the
API calls. The factory becomes the only builder and builds on the API's base serializers, and the
viewset asks the configuration for its serializer.

### Telling a developer at start-up

Django's system checks are the place a framework reports a misconfigured project. One check walks
the registry, builds each type's serializer and compares the model's required fields with the
serializer's writable ones. The router stops catching exceptions around registration, so a type
that fails to build stops the portal with the traceback.

## People, organizations and credits

From 029. Written 2026-10-12 against `origin/main` at `5201beed`.

### The maintainer's planning notes

#### Mirror DataCite for credits

**Adopted.** DataCite 4.6 describes a creator and a contributor with the same sub-properties
(https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/creator/):

| DataCite | Occurs | What it holds |
|---|---|---|
| `name` with `nameType` | 1 | The full name, written "Family, Given" for a person. `nameType` is `Personal` or `Organizational` |
| `givenName`, `familyName` | 0-1 | A person's two names |
| `nameIdentifiers` | 0-n | `nameIdentifier`, `nameIdentifierScheme` (required with it), `schemeUri` |
| `affiliation` | 0-n | `name`, `affiliationIdentifier`, `affiliationIdentifierScheme`, `schemeUri` |
| `contributorType` | 1, contributors only | One of a fixed list |

A credit in the API carries the same properties, with the names in the API's snake case:
`name`, `type`, `given_name`, `family_name`, `name_identifiers` and `affiliation`. Everything
DataCite asks of a creator can be read from one credit without a second request.

Two things differ, both on the maintainer's instruction:

- There is no `contributorType`. A credit carries `roles`, from the portal's own contribution role
  vocabulary, and creators are not separated from contributors.
- A credit adds `uuid` and `url`, the contributor's short identifier and address in the API, and
  each affiliation entry does the same for its organization.

`affiliation` is one organization or nothing, because a contribution stores one. DataCite allows
several, so an export writes it as a list of one.

#### Credits are for attribution only

**Adopted.** A credit carries nothing from the profile beyond the properties above: no biography,
links, languages, image or other names.

#### Lists stay light

**Adopted.** `PersonListSerializer` and `OrganizationListSerializer` hold the identifying fields.
`PersonSerializer` and `OrganizationSerializer` extend them for the single record.

#### Privacy is a later feature, and nothing private gets out before it

**Adopted.** Every field served is one the public overview page shows a signed-out visitor
(`fairdm/contrib/contributors/plugins/overview.py` and its templates). Affiliations are read
through `Person.get_affiliation_history()`, which already keeps only verified ones, and members
through the same rule `Organization.get_current_memberships()` applies. #246 is not started here.

### What exists

- `fairdm/api/serializers.py`: `ContributorSerializer` (one shape for both kinds),
  `ContributionSerializer` (three fields: two references and the roles), `RecordReferenceField`
  with `route_name()` returning `api:contributor-detail` for any contributor, and
  `RecordSerializer.load_related()`, which prefetches credits with `contributor`, `affiliation`
  and `roles`.
- `fairdm/api/viewsets.py`: `ContributorViewSet`, read-only, over the polymorphic base. It
  prefetches affiliations and parents after the real types are known, because a queryset over the
  base cannot.
- `fairdm/api/filters.py`: `FairDMVisibilityFilter.hidden_contributors()` selects superusers and
  the anonymous account. `ChangedSinceFilterSet` and `FairDMFilterBackend` give every list its
  changed-since filters. Projects and datasets have no filter set of their own.
- `fairdm/contrib/contributors/models.py`: `Person.first_name` and `last_name`,
  `get_full_name_display("family_given")`, `get_affiliation_history()`, `primary_affiliation()`.
  `Organization.type`, `city`, `country`, `parent`, `sub_organizations`,
  `get_current_memberships()`. `Contributor.get_public_projects()` and `get_public_datasets()`,
  which an organization overrides to add the projects it owns.
  `ContributorIdentifier.type`, `value`, `get_root_url()` and `resolver_url`.
- `fairdm/contrib/contributors/plugins/overview.py:117` links a profile page to
  `api:contributor-detail`.
- Tests in `tests/test_api/` use the route names `api:contributor-list` and
  `api:contributor-detail` in about twenty places.
- `docs/portal-development/restful-api.md` and `docs/user-guide/reading-records-with-a-script.md`
  describe the mixed endpoint and the old shape of a credit.

### What the plan needs settled

**Two querysets, not one polymorphic one.** `Person.objects` and `Organization.objects` are plain
querysets over the concrete models, so each viewset can prefetch what its kind has. The
after-the-fact prefetch in `ContributorViewSet.get_serializer` goes away with the mixed list.

**Hidden accounts.** `Person.objects.real()` already leaves out superusers and the anonymous
account. The people viewset uses it. An organization's members are filtered by the same rule.

**A credit held by a hidden account.** FS-020 returned `null` for the contributor. The
specification now asks for the credit to be shown, without an address. The credit serializer reads
the name and identifiers from the contributor and sets `uuid` and `url` to `null` when the
contributor is in the hidden set, which `RecordReferenceField.visible_pks()` loads once for a
request into the serializer context.

**Identifiers on credits cost one prefetch.** `load_related()` adds
`contributor__identifiers` and `affiliation__identifiers` to the credit prefetch. Given and family
names live on the `Person` table, while the prefetch selects the `Contributor` base, so the credit
queryset cannot read them from it. `Contribution.contributor` is a foreign key to a polymorphic
model, and `select_related` on it yields base instances. The credit queryset annotates the two
names through `contributor__person` in the same query, and the test for the query ceiling proves
the count.

**No new package.** django-filter, DRF and drf-spectacular are already used for everything this
needs.

**No migration.** Nothing is stored that is not stored today.

**Name identifier form.** DataCite's examples give the identifier as its full address. The API
gives `name_identifier` as the resolver address where the scheme has one and as the bare value
otherwise, with the scheme's own address in `scheme_uri`.

**An identifier filter must accept both forms.** The value is stored bare. The filter strips a
known scheme address from the front of what it is given before comparing.

**A contributor's records.** The `contributor` filter on the project and dataset lists returns the
public records the contributor is credited on, which is `contributor.projects.get_visible()` and
`contributor.datasets.get_visible()`.

## Tokens and sessions

From 011. The answer to one of the maintainer's planning notes ([planning-notes.md](planning-notes.md)).

### Tokens through django-mvp-accounts

**Adopted.** django-mvp-accounts 0.2.0 is installed. Its `api` extra is not, so django-rest-knox
and the token pages are absent today. The package's README gives four steps and this feature takes
all four:

1. Depend on `django-mvp-accounts[api]`, which brings django-rest-knox 5.
2. Add `knox` to `INSTALLED_APPS`. `rest_framework` is already there.
3. Include `mvp_accounts.tokens.urls` at `account/tokens/`.
4. Put `knox.auth.TokenAuthentication` in `DEFAULT_AUTHENTICATION_CLASSES`.

The package adds no system check and no default, so the tests of this feature are what prove the
pages resolve and the API accepts their tokens.

What knox gives over the tokens used until now: several tokens per person, a lifetime chosen when
each is created, storage as a digest, and revoking one at a time. The request header keeps the
form `Authorization: Token <token>`, so the documentation for callers barely changes.

Two knox settings are set here. `TOKEN_LIMIT_PER_USER` is 10, because knox sets no limit and the
package's README tells a project to set one. `AUTO_REFRESH` stays off, so a token ends when the
person said it would.

`dj-rest-auth` and `rest_framework.authtoken` are removed. Nothing else in the code imports
either. The old token table is left in place by Django when the app is removed, and no release
carried it, so no data migration is written.

drf-spectacular does not know knox's authentication class and would warn and leave it out of the
schema. Its documented answer is a small `OpenApiAuthenticationExtension` subclass, which goes in
`fairdm/api/schema.py`.

## Limits, paging and other websites

From 011. The answer to one of the maintainer's planning notes ([planning-notes.md](planning-notes.md)).

### Limits, access and paging for a small server

**Decided as follows.**

| | Anonymous | Token or session |
|---|---|---|
| Per minute | 30 | 120 |
| Per day | 2,000 | 20,000 |

Django REST Framework's throttles count in the cache. Production already requires Redis
(`fairdm.E200`), so a single server with several workers counts correctly. A throttle holds one
rate, so each cell is a small subclass with its own scope, and the four rates sit in
`REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` where an operator already looks.

Paging stays by page number with a total. Cursor paging was considered and not taken: it drops the
total and the page links callers expect, and its gain appears on tables far larger than a
single-server portal holds. The default page is 100 records and the ceiling 1,000, each a setting.
With those, a dataset of ten thousand samples is 100 requests at the default and 10 at the ceiling,
which an anonymous caller completes in under four minutes without meeting the daily limit.

Larger pages make the cost of each record matter, so every list prefetches what its serializer
reads and a test holds the query count level as the page grows.

Access from other websites: `django-cors-headers` is already installed and limited to `/api/`.
Setting `CORS_ALLOW_ALL_ORIGINS = True` and leaving `CORS_ALLOW_CREDENTIALS` off lets any page
read, and write with a token it sends itself. A browser will not hand a response to a
cross-origin page that sent cookies unless credentials are allowed, and Django REST Framework's
session authentication also demands a CSRF token, which another origin cannot read.
