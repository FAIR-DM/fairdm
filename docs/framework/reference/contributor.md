# Contributor

`Contributor` is the polymorphic base of `Person` and `Organization`. It has a table of its own, and a query on `Contributor` returns each row as its concrete class.

## Import

Import `Contributor` from `fairdm.contrib.contributors.models`.

## Fields

| Field | Type | Default | What it holds | What it accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField`, prefix `c` | Generated on first save | The public identifier. Unique across both concrete types and never changed. Not editable | Not set by hand |
| `image` | `ThumbnailerImageField` | `None` | The profile image. The stored source is resized to at most 1200 by 1200 pixels as WebP | An image file |
| `name` | `CharField(max_length=512)` | None, required | The name the contributor is publicly known by | Text |
| `alternative_names` | `JSONField` | `[]` | Other names the contributor is known by | A list of strings |
| `profile` | `TextField` | `None` | A free-text description | Text |
| `links` | `JSONField` | `[]` | Online resources about the contributor | A list of web addresses. `Person.clean()` and `Organization.clean()` check each with Django's `URLValidator` |
| `lang` | `JSONField` | `[]` | The contributor's languages | A list of ISO 639-1 codes, checked by `validate_iso_639_1_language_codes` |
| `last_synced` | `DateField` | `None` | The date a record was last fetched from the external provider. Not editable | Not set by hand |
| `synced_data` | `JSONField` | `{}` | The raw record from the external provider. Not editable | Not set by hand |
| `sync_status` | `CharField`, choices `SyncStatus` | `""` | Whether the last fetch succeeded (`succeeded`) or failed (`failed`). Blank until one is tried. Not editable | Not set by hand |
| `sync_error` | `TextField` | `""` | Why the last fetch failed. Blank after a success. Not editable | Not set by hand |
| `config` | `JSONField` | `{}` | A general-purpose store. Nothing in FairDM reads it or enforces anything from it | Any JSON value |
| `added` | `DateTimeField` | Set once, on creation | When the row was created | Not set by hand |
| `modified` | `DateTimeField` | Set on every save | When the row was last saved. Indexed | Not set by hand |

`Contributor.Meta` orders rows by `name` and sets `default_related_name` to `contributors`.

## Attributes

| Attribute | Value | What it does |
|---|---|---|
| `is_organization` | `False` on `Contributor` and `Person`, `True` on `Organization` | Lets a template branch on the concrete type |
| `DEFAULT_IDENTIFIER` | `"ORCID"` on `Person`, `"ROR"` on `Organization` | The identifier type that `get_default_identifier()` returns |

## Members

| Member | Returns | What it does |
|---|---|---|
| `get_absolute_url()` | `str` | The address of the overview page |
| `get_update_url()` | `str` | The address of the profile editing page |
| `is_editable_by(user)` | `bool` | Whether `user` may edit the profile. `False` on `Contributor`, overridden by `Person` and `Organization`. See [Who may edit a profile](person.md#who-may-edit-a-profile) |
| `record_fetch(data)` | `None` | Holds a record fetched from the external provider: sets `synced_data`, dates `last_synced` today, sets `sync_status` to `succeeded` and clears `sync_error`. Does not save |
| `record_failed_fetch(reason)` | `None` | Saves `sync_status` as `failed` and `sync_error` as `reason`, and nothing else on the instance |
| `get_default_identifier()` | `ContributorIdentifier` or `None` | The identifier of type `DEFAULT_IDENTIFIER`. Reads `identifiers.all()`, so a queryset that prefetches `identifiers` costs no query per contributor |
| `default_identifier` | Property, same as above | |
| `get_identifier_icon()` | The rendered icon | The icon for the default identifier type |
| `primary_organization` | Property, `None` | Overridden by `Person` |
| `profile_image()` | `str` | The image address, or the portal's brand icon when there is no image |
| `get_initials()` | `str` | The first letters of the first two words of `name`, or `""` without a name |
| `type_of` | Class property, `Contributor` | The polymorphic base type |
| `projects`, `datasets` | Properties, querysets | The projects and datasets the contributor is credited on |
| `samples`, `measurements` | Properties, querysets | The samples and measurements the contributor is credited on, whatever their registered type |
| `credited_object_ids(base_model)` | A values queryset of ids | The ids of the contributor's credits on `base_model` or one of its subclasses |
| `get_public_projects()` | Queryset | The public projects the contributor is credited on. `Organization` adds the ones it owns |
| `get_public_datasets()` | Queryset | The public datasets the contributor is credited on, outside private projects. `Organization` adds the ones in its projects |
| `get_associated_records(base_model)` | Queryset | The samples or measurements that belong on the contributor's page: those credited to it, those in a dataset credited to it and those in a dataset of a project credited to it, none twice. Private datasets are included, so the caller narrows the list with `visible_to`. `Organization` adds the records of datasets in the projects it owns, and not its members' records |
| `get_credit_totals()` | `list` of `dict` | The number of credits for each credited model, each with the model's `singular` and `plural` verbose names and the `count` |
| `get_credit_counts()` | `dict` | The number of credits for each credited model, keyed by the model's plural verbose name |
| `get_visible_contributions(user)` | `list` of `Contribution` | The credits a profile may name, newest first. A project or dataset counts when it is one of the two public lists above. A sample or measurement counts when `visible_to(user)` lets the user see it and its dataset's project, if it has one, is public. Each credit carries `kind` (`project`, `dataset`, `sample` or `measurement`). Projects and datasets also carry `record` |
| `get_role_counts(contributions=None)` | `Counter` | The number of credits each contribution role is held on, keyed by label. Counts every credit when `contributions` is omitted |
| `get_recent_contributions(limit=5)` | Queryset slice | The newest credits |
| `get_contributions_by_type(model_name)` | Queryset | The credits on one model, such as `"project"` |
| `has_contribution_to(obj)` | `bool` | Whether the contributor is credited on `obj`, whichever class `obj` was loaded as |
| `get_collaborators(limit=None, contributions=None)` | Queryset | The other contributors credited on the same records, most frequent first and ties by name. Each carries `collaboration_count` |
| `add_to(obj, roles=None)` | `Contribution` | Credits the contributor on `obj`, adding `roles` (addresses of contributor roles) to any credit already there. A person credited for the first time starts at the view level. An organization has no level. Refuses what `Crediting.credit` refuses: a superuser, the visitor account, and a role the record's type does not offer |
| `get_links_display()` | `list` of `{"url", "host"}` | One entry for each `http` or `https` link, in the order recorded. Other links are left out |
| `get_language_names()` | `list` of `str` | The names of the recorded languages in the active language. An unknown code is kept as written |
| `to_datacite()` | `dict` | The contributor as a DataCite creator or contributor object |
| `to_schema_org()` | `dict` | The contributor as a Schema.org `Person` or `Organization` |
| `to_public_schema_org()` | `dict` | `to_schema_org()` without the email address |

## Language codes

`fairdm.contrib.contributors.validators` holds the checks behind `lang`:

| Name | Type | What it does |
|---|---|---|
| `ISO_639_1_CODES` | `frozenset` | The accepted codes |
| `validate_iso_639_1_language_code(value)` | Validator | Refuses a value outside `ISO_639_1_CODES`, naming the value |
| `validate_iso_639_1_language_codes(value)` | Validator | Applies the single-code check to each element of a list. An empty value passes |

Attach `validate_iso_639_1_language_codes` to a field of your own that holds a list of language codes.
