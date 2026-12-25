# Contributor

{py:class}`~fairdm.contrib.contributors.models.Contributor` is the polymorphic base of {py:class}`~fairdm.contrib.contributors.models.Person` and {py:class}`~fairdm.contrib.contributors.models.Organization`. Query it to get everyone who can be credited on a record, each row returned as its own class.

```python
from fairdm.contrib.contributors.models import Contributor

Contributor.objects.get(name="Ada Lovelace")  # <Person: Ada Lovelace>
Contributor.objects.get(name="GFZ Helmholtz Centre")  # <Organization: GFZ Helmholtz Centre>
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

```python
from fairdm.contrib.contributors.models import Contributor

ada = Contributor.objects.get(name="Ada Lovelace")
ada.uuid  # "c" followed by 22 characters
ada.sync_status  # "" until a fetch is tried
```

## Class attributes

| Attribute | Value | What it does |
|---|---|---|
| `is_organization` | `False` on `Contributor` and `Person`, `True` on `Organization` | Lets a template or a view branch on the concrete class without an `isinstance` check |
| `DEFAULT_IDENTIFIER` | Declared on the concrete classes: `ORCID` on `Person`, `ROR` on `Organization` | The address of the identifier type that `get_default_identifier()` returns |
| `DEFAULT_IDENTIFIER_ICON` | `"ORCID"` on `Person`, `"ROR"` on `Organization` | The icon name `get_identifier_icon()` draws |
| `type_of` | Class property, `Contributor` | The base class the polymorphic machinery resolves from |

`Contributor` itself declares neither default identifier. A contributor you read from the database is always a `Person` or an `Organization`, so both are always there.

```python
from fairdm.contrib.contributors.models import Organization, Person

Person.is_organization  # False
Organization.DEFAULT_IDENTIFIER_ICON  # "ROR"
```

## Names and addresses

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `__str__()` | | `str` | The `name` |
| `get_absolute_url()` | | `str` | The address of the overview page, the URL name `contributor:overview` with the `uuid` |
| `get_update_url()` | | `str` | The address of the profile editing page, the URL name `contributor:overview-update` |
| `get_api_url()` | | `str` or `None` | The address in the REST API, the URL name `api:<model>-detail` of the concrete class. `None` for a class with no API route |
| `type()` | | `str` | The model name of the concrete class, such as `person`. An `Organization` hides it behind its own `type` field |
| `base_class()` | | `type` | `Contributor`. A static method the polymorphic base requires |
| `is_editable_by(user)` | `user`, a user or an `AnonymousUser` | `bool` | Whether `user` may open and save the profile editing page. `False` on `Contributor`, overridden by `Person` and `Organization` |

```python
from fairdm.contrib.contributors.models import Contributor

ada = Contributor.objects.get(name="Ada Lovelace")
ada.get_absolute_url()  # "/contributor/<uuid>/"
ada.type()  # "person"
ada.is_editable_by(ada)  # True: it is her own active account
```

The editing rules are in [Person](person.md#who-may-edit-a-profile) and [Organization](organization.md#management-of-an-organization). The generated entries are {py:meth}`~fairdm.contrib.contributors.models.Contributor.get_api_url` and {py:meth}`~fairdm.contrib.contributors.models.Contributor.is_editable_by`.

## Display helpers

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `profile_image()` | | `str` | The image address, or the portal's brand icon when there is no image |
| `get_initials()` | | `str` | The first letters of the first two words of `name`, capitalised. One word gives one letter, and no name gives `""` |
| `get_links_display()` | | `list` of `dict` | One `{"url", "host"}` entry per link, in the stored order. A link that does not start with `http://` or `https://` is left out |
| `get_language_names()` | | `list` of `str` | One name per code in `lang`, in the active language. An unknown code stays as written |
| `get_identifier_icon()` | | Rendered icon | The icon for `DEFAULT_IDENTIFIER_ICON` |

`Person` and `Organization` override `get_initials()`. The helpers behind `get_links_display()` and `get_language_names()` are in [Profile helpers](profile-helpers.md).

```python
from fairdm.contrib.contributors.models import Contributor

ada = Contributor.objects.get(name="Ada Lovelace")
ada.links = ["https://www.github.com/ada", "javascript:alert(1)"]
ada.get_links_display()
# [{"url": "https://www.github.com/ada", "host": "github.com"}]
```

## Identifiers

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `get_default_identifier()` | | {py:class}`~fairdm.contrib.contributors.models.ContributorIdentifier` or `None` | The identifier whose type is `DEFAULT_IDENTIFIER`. It reads `identifiers.all()`, so a queryset that prefetches `identifiers` costs no query per contributor |
| `default_identifier` | | Property | The same value |
| `primary_organization` | | Property, `None` | The organisation a page shows with the contributor. `Person` overrides it |

```python
from fairdm.contrib.contributors.models import Person

person = Person.objects.prefetch_related("identifiers").get(name="Ada Lovelace")
person.default_identifier  # her ORCID identifier, or None
```

## Provider syncing

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `record_fetch(data)` | `data`, the record the provider sent | `None` | Sets `synced_data`, dates `last_synced` today, sets `sync_status` to `succeeded` and clears `sync_error`. It does not save |
| `record_failed_fetch(reason)` | `reason`, a sentence | `None` | Sets `sync_status` to `failed` and `sync_error` to `reason`, and writes those two columns alone, so nothing else held on the instance is saved |

```python
from fairdm.contrib.contributors.models import Person

person = Person.objects.get(name="Ada Lovelace")
person.record_failed_fetch("ORCID did not answer.")
person.refresh_from_db()
person.sync_status  # "failed"
```

How a sync is queued is in [ContributorIdentifier](contributor-identifier.md#syncing).

## Credited records

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `projects` | | Property, queryset | The projects the contributor is credited on |
| `datasets` | | Property, queryset | The datasets the contributor is credited on |
| `samples` | | Property, queryset | The samples the contributor is credited on, each as its registered type |
| `measurements` | | Property, queryset | The measurements the contributor is credited on, each as its registered type |
| `credited_object_ids(base_model)` | `base_model`, a polymorphic base such as `Sample` | Values queryset | The ids of the credits on `base_model` or a subclass of it. A credit on a sample is stored under the sample's concrete class, which this method matches |
| `has_contribution_to(obj)` | `obj`, a project, dataset, sample or measurement, loaded as any class | `bool` | Whether the contributor is credited on `obj` |
| `add_to(obj, roles=None)` | `obj`, and role addresses | {py:class}`~fairdm.contrib.contributors.models.Contribution` | Credits the contributor through `Crediting.credit()`, adding the roles to a credit already there. It raises what `Crediting.credit()` raises: a `ValidationError` for a superuser, the account that stands for visitors, or a role the record's type does not offer |
| `get_public_projects()` | | Queryset | The public projects the contributor is credited on. A project a private rule hides is left out |
| `get_public_datasets()` | | Queryset | The public datasets the contributor is credited on, outside private projects |
| `get_associated_records(base_model)` | `base_model`, `Sample` or `Measurement` | Queryset | The records credited to the contributor, those in a dataset credited to them and those in a dataset of a project credited to them, none twice. Private datasets are included, so narrow the result with `visible_to()` |

`Organization` overrides the last three. The credit itself is made and changed by the [Crediting service](crediting.md).

```python
from fairdm.contrib.contributors.models import Person
from sediments.models import SedimentSample

ada = Person.objects.get(name="Ada Lovelace")
core = SedimentSample.objects.get(core_number="C-14")
ada.add_to(core, roles=["https://w3id.org/fairdm/vocabularies/contributor-roles/collection"])
ada.has_contribution_to(core)  # True
ada.samples  # a queryset holding the core
```

## Credit summaries

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `get_visible_contributions(user)` | `user`, a user or an `AnonymousUser` | `list` of `Contribution`, newest first | The credits on records a profile may name. A project or dataset counts only when it is public. A sample or measurement counts when its own dataset is visible to `user` and its project, where it has one, is public. Each credit carries `kind` (`project`, `dataset`, `sample` or `measurement`), and projects and datasets also carry `record` |
| `get_credit_totals()` | | `list` of `dict` | One entry per kind with at least one visible credit, in the order project, dataset, sample, measurement, each with `singular`, `plural` and `count`. It counts as a visitor, so a public page never shows that private work exists |
| `get_credit_counts()` | | `dict` | The same counts, keyed by the plural verbose name |
| `get_role_counts(contributions=None)` | `contributions`, the credits to count, every credit by default | `Counter` | How many credits each role label is held on |
| `get_recent_contributions(limit=5)` | `limit`, how many | Queryset | The `limit` newest credits, newest first |
| `get_contributions_by_type(model_name)` | `model_name`, `"project"`, `"dataset"` or `"app_label.ModelName"` | Queryset | The credits on one type of record |
| `get_collaborators(limit=None, contributions=None)` | `limit`, how many, and the credits to look at | Queryset | The other contributors credited on the same records, most frequent first, each with `collaboration_count` |

```python
from django.contrib.auth.models import AnonymousUser

from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
ada.get_credit_totals()
# [{"singular": "sample", "plural": "samples", "count": 1}]
ada.get_role_counts()  # Counter({"Collector": 1})
ada.get_visible_contributions(AnonymousUser())[0].kind  # "sample"
```

:::{admonition} Samples are stored under their own type
:class: note
A credit on a `SedimentSample` is stored under the `sedimentsample` content type, so `get_contributions_by_type("sample")` finds none. Pass `"sediments.SedimentSample"` for the registered type, or use `samples` and `credited_object_ids()`, which match every subclass.
:::

## Metadata export

| Member | Returns | What it does |
|---|---|---|
| `to_datacite()` | `dict` | The contributor as a DataCite 4.4 creator or contributor object |
| `to_schema_org()` | `dict` | The contributor as a Schema.org `Person` or `Organization` in JSON-LD |
| `to_public_schema_org()` | `dict` | The same without the email address, safe to publish on a page |

The transforms are in [JSON-LD](jsonld.md) and [DataCite](datacite.md). The generated entries are {py:meth}`~fairdm.contrib.contributors.models.Contributor.to_datacite` and {py:meth}`~fairdm.contrib.contributors.models.Contributor.to_public_schema_org`.

```python
from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
"email" in ada.to_public_schema_org()  # False
```
