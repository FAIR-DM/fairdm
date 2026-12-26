# Contributor

{py:class}`~fairdm.contrib.contributors.models.Contributor` is the polymorphic base of {py:class}`~fairdm.contrib.contributors.models.Person` and {py:class}`~fairdm.contrib.contributors.models.Organization`. Query it to get everyone who can be credited on a record, each row returned as its own class.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def everyone(
:end-before: def identify(
```

The model has a table of its own and holds what a credit needs: a name, links, a profile text and the state of the last fetch from ORCID or ROR. Who is credited on what is {py:class}`~fairdm.contrib.contributors.models.Contribution`, and the guide to [contributors and credit](../guides/contributors-and-credit.md) teaches how the pieces fit together.

## Fields

Every contributor also carries `polymorphic_ctype`, the content type that tells a query which class to return. The table gives each field as the code declares it, with the help text verbatim.

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField`, prefix `c`, unique, not editable | Generated on first save | No, no | The contributor's public identifier. |
| `image` | `ThumbnailerImageField`, stored source resized to 1200 by 1200 pixels at most, as WebP | `None` | Yes, yes | A profile image for the contributor. This is displayed in the contributor's profile. |
| `name` | `CharField(max_length=512)` | None, required | No, no | The name by which the contributor is publicly known. |
| `alternative_names` | `JSONField` | `[]` | Yes, yes | Any other names by which the contributor is known. |
| `profile` | `TextField` | `None` | Yes, yes | A free-text description of the contributor. |
| `links` | `JSONField` | `[]` | Yes, yes | A list of online resources related to this contributor. |
| `lang` | `JSONField`, validated by `validate_iso_639_1_language_codes` | `[]` | Yes, yes | ISO 639-1 language codes (e.g., 'en', 'es', 'fr'). |
| `last_synced` | `DateField`, not editable | `None` | Yes, yes | The last time a record was fetched from the external provider (e.g. ORCID, ROR). |
| `synced_data` | `JSONField`, not editable | `{}` | Yes, yes | A JSON representation of the contributor's data from the external provider. |
| `sync_status` | `CharField(max_length=16)`, not editable, choices `succeeded` and `failed` | `""` | No, yes | Whether the last fetch from the external provider succeeded. Blank until one is tried. |
| `sync_error` | `TextField`, not editable | `""` | No, yes | Why the last fetch from the external provider failed. |
| `config` | `JSONField` | `{}` | No, yes | Extra settings for this contributor, stored as JSON. Leave it empty unless a site extension tells you what to put here. |
| `added` | `DateTimeField(auto_now_add=True)` | Set on creation | No, no | The date and time this record was added to the database. |
| `modified` | `DateTimeField(auto_now=True)`, indexed | Set on every save | No, no | The date and time this record was last modified. |

`Meta` orders rows by `name`, names the model "contributor" and sets `default_related_name` to `contributors`. The `choices` of `sync_status` are the members of `SyncStatus` in `fairdm.contrib.contributors.choices`.

`links` and `lang` are stored as given. `Person.clean()` and `Organization.clean()` check every link, and `lang` is checked by its validator when the model is validated.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def identify(
:end-before: def class_attributes(
```

## Class attributes

Four attributes tell a template, a view or the polymorphic machinery which class it holds. `Contributor` itself declares neither default identifier. A contributor read from the database is always a `Person` or an `Organization`, so both are always there.

### `is_organization`

- **Default**: `False` on `Contributor` and `Person`, `True` on `Organization`.
- **What it does**: Lets a template or a view branch on the concrete class without an `isinstance` check.

### `DEFAULT_IDENTIFIER`

- **Default**: Declared on the concrete classes: `ORCID` on `Person`, `ROR` on `Organization`.
- **What it does**: Holds the address of the identifier type that `get_default_identifier()` returns.

### `DEFAULT_IDENTIFIER_ICON`

- **Default**: `"ORCID"` on `Person`, `"ROR"` on `Organization`.
- **What it does**: Names the icon `get_identifier_icon()` draws.

### `type_of`

- **Signature**: `type_of`, a class property.
- **What it does**: Gives the base class the polymorphic machinery resolves from.
- **Returns**: `Contributor`.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def class_attributes(
:end-before: def addresses(
```

## Names and addresses

The members below name a contributor and say where its pages are.

### `__str__()`

- **Signature**: `__str__()`
- **Returns**: The `name`.

### `get_absolute_url()`

- **Signature**: `get_absolute_url()`
- **What it does**: Gives the address of the overview page, the URL name `contributor:overview` with the `uuid`.
- **Returns**: A `str`.

### `get_update_url()`

- **Signature**: `get_update_url()`
- **What it does**: Gives the address of the profile editing page, the URL name `contributor:overview-update`.
- **Returns**: A `str`.

### {py:meth}`~fairdm.contrib.contributors.models.Contributor.get_api_url`

- **Signature**: `get_api_url()`
- **What it does**: Gives the address in the REST API, the URL name `api:<model>-detail` of the concrete class.
- **Returns**: A `str`, or `None` for a class with no API route.

### `type()`

- **Signature**: `type()`
- **What it does**: Names the model of the concrete class, such as `person`. An `Organization` hides it behind its own `type` field.
- **Returns**: A `str`.

### `base_class()`

- **Signature**: `base_class()`, a static method.
- **What it does**: Gives the base the polymorphic machinery requires.
- **Returns**: `Contributor`.

### {py:meth}`~fairdm.contrib.contributors.models.Contributor.is_editable_by`

- **Signature**: `is_editable_by(user)`
- **What it does**: Answers whether `user` may open and save the profile editing page. `Contributor` answers `False`, and `Person` and `Organization` override it. The rules are in [Person](person.md#who-may-edit-a-profile) and [Organization](organization.md#management-of-an-organization).
- **Accepts**: A user or an `AnonymousUser`.
- **Returns**: A `bool`.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def addresses(
:end-before: def links_display(
```

## Display helpers

The helpers behind `get_links_display()` and `get_language_names()` are in [Profile helpers](profile-helpers.md).

### `profile_image()`

- **Signature**: `profile_image()`
- **What it does**: Gives the image address, or the portal's brand icon when there is no image.
- **Returns**: A `str`.

### `get_initials()`

- **Signature**: `get_initials()`
- **What it does**: Takes the first letters of the first two words of `name`, capitalised. One word gives one letter, and no name gives `""`. `Person` and `Organization` override it.
- **Returns**: A `str`.

### `get_links_display()`

- **Signature**: `get_links_display()`
- **What it does**: Gives one `{"url", "host"}` entry per link, in the stored order. A link that does not start with `http://` or `https://` is left out.
- **Returns**: A `list` of `dict`.

### `get_language_names()`

- **Signature**: `get_language_names()`
- **What it does**: Gives one name per code in `lang`, in the active language. An unknown code stays as written.
- **Returns**: A `list` of `str`.

### `get_identifier_icon()`

- **Signature**: `get_identifier_icon()`
- **What it does**: Draws the icon for `DEFAULT_IDENTIFIER_ICON`.
- **Returns**: A rendered icon.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def links_display(
:end-before: def default_identifier(
```

## Identifiers

Three members reach the identifiers a contributor holds.

### `get_default_identifier()`

- **Signature**: `get_default_identifier()`
- **What it does**: Finds the identifier whose type is `DEFAULT_IDENTIFIER`. It reads `identifiers.all()`, so a queryset that prefetches `identifiers` costs no query per contributor.
- **Returns**: A {py:class}`~fairdm.contrib.contributors.models.ContributorIdentifier` or `None`.

### `default_identifier`

- **Signature**: `default_identifier`, a property.
- **Returns**: The same value as `get_default_identifier()`.

### `primary_organization`

- **Signature**: `primary_organization`, a property.
- **What it does**: Gives the organisation a page shows with the contributor. `Person` overrides it.
- **Returns**: `None` on `Contributor`.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def default_identifier(
:end-before: def failed_fetch(
```

## Provider syncing

The two methods below record the outcome of a fetch from ORCID or ROR. How a sync is queued is in [ContributorIdentifier](contributor-identifier.md#syncing).

### `record_fetch()`

- **Signature**: `record_fetch(data)`
- **What it does**: Sets `synced_data`, dates `last_synced` today, sets `sync_status` to `succeeded` and clears `sync_error`. It does not save.
- **Accepts**: `data`, the record the provider sent.
- **Returns**: `None`.

### `record_failed_fetch()`

- **Signature**: `record_failed_fetch(reason)`
- **What it does**: Sets `sync_status` to `failed` and `sync_error` to `reason`, and writes those two columns alone, so nothing else held on the instance is saved.
- **Accepts**: `reason`, a sentence.
- **Returns**: `None`.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def failed_fetch(
:end-before: def credit_a_core(
```

## Credited records

The credit itself is made and changed by the [Crediting service](crediting.md). The members below read and add credits from the contributor's side. `Organization` overrides the last three.

### `projects`

- **Signature**: `projects`, a property.
- **What it does**: Lists the projects the contributor is credited on.
- **Returns**: A queryset.

### `datasets`

- **Signature**: `datasets`, a property.
- **What it does**: Lists the datasets the contributor is credited on.
- **Returns**: A queryset.

### `samples`

- **Signature**: `samples`, a property.
- **What it does**: Lists the samples the contributor is credited on, each as its registered type.
- **Returns**: A queryset.

### `measurements`

- **Signature**: `measurements`, a property.
- **What it does**: Lists the measurements the contributor is credited on, each as its registered type.
- **Returns**: A queryset.

### `credited_object_ids()`

- **Signature**: `credited_object_ids(base_model)`
- **What it does**: Gives the ids of the credits on `base_model` or a subclass of it. A credit on a sample is stored under the sample's concrete class, which this method matches.
- **Accepts**: `base_model`, a polymorphic base such as `Sample`.
- **Returns**: A values queryset.

### `has_contribution_to()`

- **Signature**: `has_contribution_to(obj)`
- **What it does**: Answers whether the contributor is credited on `obj`.
- **Accepts**: `obj`, a project, dataset, sample or measurement, loaded as any class.
- **Returns**: A `bool`.

### `add_to()`

- **Signature**: `add_to(obj, roles=None)`
- **Default**: `roles` is `None`.
- **What it does**: Credits the contributor through `Crediting.credit()`, adding the roles to a credit already there.
- **Accepts**: `obj`, and role addresses.
- **Returns**: A {py:class}`~fairdm.contrib.contributors.models.Contribution`.
- **Raises**: What `Crediting.credit()` raises: a `ValidationError` for a superuser, the account that stands for visitors, or a role the record's type does not offer.

### `get_public_projects()`

- **Signature**: `get_public_projects()`
- **What it does**: Lists the public projects the contributor is credited on. A project a private rule hides is left out.
- **Returns**: A queryset.

### `get_public_datasets()`

- **Signature**: `get_public_datasets()`
- **What it does**: Lists the public datasets the contributor is credited on, outside private projects.
- **Returns**: A queryset.

### `get_associated_records()`

- **Signature**: `get_associated_records(base_model)`
- **What it does**: Lists the records credited to the contributor, those in a dataset credited to them and those in a dataset of a project credited to them, none twice. Private datasets are included, so narrow the result with `visible_to()`.
- **Accepts**: `base_model`, `Sample` or `Measurement`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def credit_a_core(
:end-before: def credit_summaries(
```

## Credit summaries

The members below summarise a contributor's credits for a profile page.

### `get_visible_contributions()`

- **Signature**: `get_visible_contributions(user)`
- **What it does**: Lists the credits on records a profile may name. A project or dataset counts only when it is public. A sample or measurement counts when its own dataset is visible to `user` and its project, where it has one, is public. Each credit carries `kind` (`project`, `dataset`, `sample` or `measurement`), and projects and datasets also carry `record`.
- **Accepts**: `user`, a user or an `AnonymousUser`.
- **Returns**: A `list` of `Contribution`, newest first.

### `get_credit_totals()`

- **Signature**: `get_credit_totals()`
- **What it does**: Counts the visible credits, one entry per kind with at least one, in the order project, dataset, sample, measurement, each with `singular`, `plural` and `count`. It counts as a visitor, so a public page never shows that private work exists.
- **Returns**: A `list` of `dict`.

### `get_credit_counts()`

- **Signature**: `get_credit_counts()`
- **What it does**: Gives the same counts, keyed by the plural verbose name.
- **Returns**: A `dict`.

### `get_role_counts()`

- **Signature**: `get_role_counts(contributions=None)`
- **Default**: `contributions` is every credit.
- **What it does**: Counts how many credits each role label is held on.
- **Accepts**: `contributions`, the credits to count.
- **Returns**: A `Counter`.

### `get_recent_contributions()`

- **Signature**: `get_recent_contributions(limit=5)`
- **Default**: `limit` is `5`.
- **What it does**: Lists the `limit` newest credits, newest first.
- **Accepts**: `limit`, how many.
- **Returns**: A queryset.

### `get_contributions_by_type()`

- **Signature**: `get_contributions_by_type(model_name)`
- **What it does**: Lists the credits on one type of record.
- **Accepts**: `model_name`, `"project"`, `"dataset"` or `"app_label.ModelName"`.
- **Returns**: A queryset.

### `get_collaborators()`

- **Signature**: `get_collaborators(limit=None, contributions=None)`
- **Default**: `limit` is `None` and `contributions` is every credit.
- **What it does**: Lists the other contributors credited on the same records, most frequent first, each with `collaboration_count`.
- **Accepts**: `limit`, how many, and the credits to look at.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def credit_summaries(
:end-before: def public_schema_org(
```

:::{admonition} Samples are stored under their own type
:class: note
A credit on a `SedimentSample` is stored under the `sedimentsample` content type, so `get_contributions_by_type("sample")` finds none. Pass `"sediments.SedimentSample"` for the registered type, or use `samples` and `credited_object_ids()`, which match every subclass.
:::

## Metadata export

The transforms behind these methods are in [JSON-LD](jsonld.md) and [DataCite](datacite.md).

### {py:meth}`~fairdm.contrib.contributors.models.Contributor.to_datacite`

- **Signature**: `to_datacite()`
- **What it does**: Writes the contributor as a DataCite 4.4 creator or contributor object.
- **Returns**: A `dict`.

### `to_schema_org()`

- **Signature**: `to_schema_org()`
- **What it does**: Writes the contributor as a Schema.org `Person` or `Organization` in JSON-LD.
- **Returns**: A `dict`.

### {py:meth}`~fairdm.contrib.contributors.models.Contributor.to_public_schema_org`

- **Signature**: `to_public_schema_org()`
- **What it does**: Writes the same without the email address, safe to publish on a page.
- **Returns**: A `dict`.

```{literalinclude} ../example/reference/contributor.py
:language: python
:caption: reference/contributor.py
:start-at: def public_schema_org(
```
