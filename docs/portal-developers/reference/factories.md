# Test factories

FairDM ships factories that build valid projects, datasets, people and credits in one call, for tests and development data.

The factories are [factory_boy](https://factoryboy.readthedocs.io/) factories, so a portal's tests do not have to build projects, datasets, people and credits by hand. The sections below give each factory with what it fills in and the arguments it takes. [Developing and testing](../guides/developing-and-testing.md#tests) uses them in a test, and [Metadata when asked](../guides/developing-and-testing.md#metadata-when-asked) explains why metadata is opt-in.

Every factory on this page is imported from `fairdm.factories`. Each factory is a `DjangoModelFactory`. It takes any field of its model as a keyword argument, and it has the usual factory_boy methods: `create()`, `build()`, `create_batch(n)` and `build_batch(n)`. Calling the class creates a record and saves it.

## Arguments every record factory takes

`ProjectFactory`, `DatasetFactory`, `SampleFactory` and `MeasurementFactory` take these opt-in arguments. Nothing is created unless you pass one.

| Argument | Type | Creates |
|---|---|---|
| `descriptions` | `int` | That many descriptions on the record |
| `descriptions__types` | `list[str]` | The addresses of the types the descriptions take, in order |
| `dates` | `int` | That many key dates on the record |
| `dates__types` | `list[str]` | The addresses of the types the dates take, in order |

- Without `descriptions__types` or `dates__types`, the types are taken in order from the record kind's collection, so `descriptions=2` on a project creates an abstract and an introduction. The vocabularies must be loaded, as the test suite does once per session with `sync_vocabularies`. A portal's tests load them in the `conftest.py` that the [developing and testing guide](../guides/developing-and-testing.md#tests) writes.
- A value that is not an `int` raises `TypeError`.
- A type that is not in the record kind's collection raises `ValueError` listing the valid types.
- More descriptions or dates than there are types raises `ValueError`. Pass `descriptions__types` or `dates__types` with at least that many.
- A record holds one description and one date of each type, which is why the types differ.
- The factories do not create identifiers, keywords or credits. Use the metadata factories below, or `ContributionFactory`.

All four factories build these arguments with one function, `typed_rows(row_factory, name)` in `fairdm.factories.utils`. It returns the post-generation declaration for `name`, which is `"descriptions"` or `"dates"`, from the factory for the row model. A type's own factory needs nothing of it, because `SampleFactory` and `MeasurementFactory` already declare both arguments. Use `typed_rows` for a factory of your own that does not extend them, and that makes a record with typed rows:

```python
from fairdm.factories.utils import typed_rows

descriptions = typed_rows(ProjectDescriptionFactory, "descriptions")
```

The valid types for each record kind, by identifier, are:

| Record | `descriptions__types` | `dates__types` |
|---|---|---|
| Project | `abstract`, `introduction`, `background`, `objectives`, `expected-output`, `conclusions`, `other` | `start`, `end` |
| Dataset | `abstract`, `methods`, `series-information`, `technical-info`, `other` | `available`, `collection-start`, `collection-end`, `submitted`, `published`, `withdrawn` |
| Sample | `sample-collection`, `sample-preparation`, `sample-storage`, `sample-destruction`, `other` | `created`, `destroyed`, `collected`, `returned`, `prepared`, `archival`, `restored` |
| Measurement | `measurement-conditions`, `measurement-setup`, `measurement-tear-down`, `other` | `setup`, `tear-down` |

A type's address is its vocabulary's address, a slash and the identifier, as in `f"{DESCRIPTION_TYPES}/introduction"`. `ProjectDescription.get_type_concepts()` and the same method on the other description and date models give the concepts in code. Every factory that makes a row with a `type`, and `SampleFactory` for `status`, takes the concept's address as well as the concept.

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: descriptions and dates"
:end-before: "# Example: images"
```

## Images

`ProjectFactory`, `DatasetFactory`, `ContributorFactory`, `PersonFactory` and `OrganizationFactory` write no image unless you ask.

| Argument | Effect |
|---|---|
| `with_image=True` | Generates a placeholder image. 800 by 600 pixels for a project or dataset, 400 by 400 for a contributor |
| `image=<file>` | Uses that file |

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: images"
:end-before: "# Example: a dataset in a project"
```

## Core records

These factories build the four kinds of record. Each one called with no arguments builds a valid record and the records it belongs to:

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: a dataset in a project"
:end-before: "# Example: a person who may edit a dataset"
```

### {py:class}`~fairdm.factories.core.ProjectFactory`

- **Default**: `name` (a short sentence), `status` (a random project status), `funding` (one DataCite funding reference), `owner` (a new organization). `visibility` is the model's default, which is private.
- **Accepts**: Any field of `Project`, and the arguments [every record factory takes](#arguments-every-record-factory-takes) and the [image arguments](#images).
- **Returns**: A saved `Project`.

### {py:class}`~fairdm.factories.core.DatasetFactory`

- **Default**: `name` (a short sentence), `project` (a new project), `license` (the licence named by `FAIRDM_DEFAULT_LICENSE`, created if it does not exist). `visibility` is private.
- **Accepts**: Any field of `Dataset`, and the arguments every record factory takes and the image arguments.
- **Returns**: A saved `Dataset`.

The licence a dataset gets is the one named by the `FAIRDM_DEFAULT_LICENSE` setting, whose default is in [Settings](settings.md#fairdm_default_license).

### {py:class}`~fairdm.factories.core.SampleFactory`

- **Default**: `name`, `local_id` (`SAMPLE-` and four digits), `status` (`unknown`), `dataset` (a new dataset), `location` (`None`).
- **Accepts**: Any field of the concrete sample type, and the arguments every record factory takes.
- **Returns**: A saved sample of the subclass's model.

### {py:class}`~fairdm.factories.core.MeasurementFactory`

- **Default**: `name`, `dataset` (a new dataset). `sample` has no default.
- **Accepts**: Any field of the concrete measurement type, and the arguments every record factory takes. Pass a concrete sample as `sample`, or declare a `sample` in your subclass.
- **Returns**: A saved measurement of the subclass's model.

`SampleFactory` and `MeasurementFactory` are abstract. `Sample` and `Measurement` cannot be created directly, so you subclass the factory for each concrete type your portal defines. The framework ships no concrete sample or measurement factory. The [developing and testing guide](../guides/developing-and-testing.md#a-factory-for-each-type) writes one for each sediment type, and the sediment portal's measurement factory declares its `sample`:

```{literalinclude} ../example/sediments/factories.py
:language: python
:caption: sediments/factories.py
```

## Contributors and credits

These factories build people, organizations and the records that tie them to each other and to the portal's records. The example gives a new person the edit level on a dataset:

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: a person who may edit a dataset"
:end-before: "# Example: a description and a relation"
```

### {py:class}`~fairdm.factories.contributors.UserFactory`

- **Default**: `email` (`user0@example.com`, then `user1@example.com`), `first_name` (`Test`), `last_name` (`User`), `is_active` (`True`), `is_staff` and `is_superuser` (`False`), password `password123`.
- **Accepts**: Any field of the model, none required. Pass `password="..."` to set another.
- **Returns**: A saved user of the portal's user model, `Person`.

### {py:class}`~fairdm.factories.contributors.ContributorFactory`

- **Default**: `name` (`Contributor 0`, `Contributor 1`, and so on), `profile` (a paragraph of text).
- **Accepts**: Any field of the model, none required.
- **Returns**: A saved `Contributor`.

### {py:class}`~fairdm.factories.contributors.PersonFactory`

- **Default**: `email` (`person0@fakeuser.org`, and so on), `first_name`, `last_name` (random names), `is_active` (`True`), an unusable password.
- **Accepts**: Any field of the model, none required. Pass `password="..."` for a person who can sign in.
- **Returns**: A saved `Person`.

### {py:class}`~fairdm.factories.contributors.OrganizationFactory`

- **Default**: The fields of `ContributorFactory`.
- **Accepts**: Any field of the model, none required.
- **Returns**: A saved `Organization`.

### {py:class}`~fairdm.factories.contributors.ContributorIdentifierFactory`

- **Default**: `type` (`ORCID`), `value` (a unique sequence).
- **Accepts**: `related`, the contributor that holds it, which you must pass.
- **Returns**: A saved `ContributorIdentifier`.

### {py:class}`~fairdm.factories.contributors.AffiliationFactory`

- **Default**: `person` (a new person), `organization` (a new organization), `type` (the plain member level), `start_date` (`2020`), no end date.
- **Accepts**: Any field of the model, none required.
- **Returns**: A saved `Affiliation`.

### {py:class}`~fairdm.factories.contributors.OrganizationRequestFactory`

- **Default**: `person` (a new person), `organization` (a new organization), `evidence` (an email address at the organization), `evidence_detail` (a numbered address), `goes_to` (the organization's managers), `status` (pending).
- **Accepts**: Any field of the model, none required.
- **Returns**: A saved `OrganizationRequest`.

### {py:class}`~fairdm.factories.contributors.ContributionFactory`

- **Default**: `contributor` (a new person), the credited object (a new project). No `level`.
- **Accepts**: Any field of the model, none required. Pass `content_object=<record>` to credit another record, and `level=` to give the person a level on it.
- **Returns**: A saved `Contribution`.

### {py:class}`~fairdm.factories.onboarding.OnboardingFactory`

- **Default**: `person` (a new person). The record starts with no step done and nothing confirmed.
- **Accepts**: Any field of the model, none required. Pass `person=` for a person you made.
- **Returns**: A saved `Onboarding`.

### {py:class}`~fairdm.factories.onboarding.ProfileClaimFactory`

- **Default**: `claimant` (a new person), `profile` (a new person), `profile_name` (the profile's name), `evidence` (a claim by name alone), `status` (pending).
- **Accepts**: Any field of the model, none required.
- **Returns**: A saved `ProfileClaim`.

### {py:class}`~fairdm.factories.onboarding.InvitationFactory`

- **Default**: `profile` (a new person), `email` (a numbered address), `invited_by` (a new person). The invitation is unanswered and not reviewed.
- **Accepts**: Any field of the model, none required. Pass `answer=` for an answered one.
- **Returns**: A saved `Invitation`.

### What every contributor factory shares

These facts hold across the contributor factories above.

- `Person` has no username. A person signs in by email.
- `PersonFactory` builds a new person on each call because the email is a sequence. Passing an `email` that already exists returns that person instead of creating a second one.
- The unusable password of a `PersonFactory` person suits a contributor added for attribution. Use `force_login` or `force_authenticate` in a test, or pass a password.
- `ContributorIdentifierFactory` generates a unique `value` because an identifier's value is unique across every record that carries one, not only across contributors.
- `ContributionFactory` sets no `level`. Pass one when a test depends on what the person may do. The levels are `ContributionLevel.VIEW`, `EDIT` and `MANAGE`.

## Metadata and relations

These factories each create one row of a record's metadata. None picks the record for you, so pass `related`, or the fields named below.

| Factory | Model | Default `type` | Other defaults | Needs from you |
|---|---|---|---|---|
| {py:class}`~fairdm.factories.core.ProjectDescriptionFactory` | `ProjectDescription` | `Abstract` | `value` (text) | `related` |
| {py:class}`~fairdm.factories.core.ProjectDateFactory` | `ProjectDate` | `Start` | `value` (a year, a month or a day) | `related` |
| {py:class}`~fairdm.factories.core.ProjectIdentifierFactory` | `ProjectIdentifier` | `DOI` | `value` (a random DOI) | `related` |
| {py:class}`~fairdm.factories.core.DatasetDescriptionFactory` | `DatasetDescription` | `Abstract` | `value` (text) | `related` |
| {py:class}`~fairdm.factories.core.DatasetDateFactory` | `DatasetDate` | `Available` | `value` (a year, a month or a day) | `related` |
| {py:class}`~fairdm.factories.core.DatasetIdentifierFactory` | `DatasetIdentifier` | `DOI` | `value` (a unique sequence) | `related` |
| {py:class}`~fairdm.factories.core.SampleDescriptionFactory` | `SampleDescription` | `SampleCollection` | `value` (text) | `related` |
| {py:class}`~fairdm.factories.core.SampleDateFactory` | `SampleDate` | `Created` | `value` (a year, a month or a day) | `related` |
| {py:class}`~fairdm.factories.core.SampleIdentifierFactory` | `SampleIdentifier` | `DOI` | `value` (a unique sequence) | `related` |
| {py:class}`~fairdm.factories.core.SampleRelationFactory` | `SampleRelation` | `child_of` | | `source` and `target`, both concrete samples |
| {py:class}`~fairdm.factories.core.MeasurementDescriptionFactory` | `MeasurementDescription` | `MeasurementConditions` | `value` (text) | `related` |
| {py:class}`~fairdm.factories.core.MeasurementDateFactory` | `MeasurementDate` | `Setup` | `value` (a year, a month or a day) | `related` |
| {py:class}`~fairdm.factories.core.MeasurementIdentifierFactory` | `MeasurementIdentifier` | `DOI` | `value` (a unique sequence) | `related` |
| {py:class}`~fairdm.factories.core.LiteratureItemFactory` | `literature.Item` | `article-journal` | `citation_key` (a unique sequence), `title`. Also takes `doi`, `year` (the issued year) and `authors` (`(family, given)` pairs), and no other field | Nothing |
| {py:class}`~fairdm.factories.core.DatasetLiteratureRelationFactory` | `DatasetLiteratureRelation` | | `dataset` (a new dataset), `literature_item` (a new item), `relationship_type` (`IsCitedBy`) | Nothing |

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: a description and a relation"
:end-before: "# Example: the Faker generators"
```

## Faker provider

Importing `fairdm.factories` registers `FairDMProvider` with factory_boy's `Faker`, so a factory can ask for these generators by name.

| Generator | Returns |
|---|---|
| {py:meth}`~fairdm.factories.utils.FairDMProvider.geo_point` | A random point as a WKT string, `POINT(<latitude> <longitude>)`. Keyword arguments go to Faker's `latlng` |
| {py:meth}`~fairdm.factories.utils.FairDMProvider.html_paragraphs` | Paragraphs wrapped in `<p>` tags. `nb` is the number, or a function returning it |
| {py:meth}`~fairdm.factories.utils.FairDMProvider.multiline_text` | Paragraphs of plain text separated by blank lines. `nb` works as above |
| {py:meth}`~fairdm.factories.utils.FairDMProvider.partial_date` | A date written as a year, a year and month, or a full date, chosen at random |
| {py:meth}`~fairdm.factories.utils.FairDMProvider.random_instance` | A random existing record. Pass `model=` or `queryset=`, and it returns `None` if there are none |

{py:func}`fairdm.factories.utils.randint(min_value, max_value) <fairdm.factories.utils.randint>` returns a function that gives a random integer in the range, for use with `factory.LazyFunction`. This factory uses a generator and `randint`:

```{literalinclude} ../example/reference/factories.py
:language: python
:start-after: "# Example: the Faker generators"
```
