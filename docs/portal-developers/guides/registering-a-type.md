# Registering a type

A registration is a short class that names a model and the fields that matter for it. From it, FairDM builds the type's form, table, filters, API and admin page, and adds the type to the portal's menus and listings.

This guide builds on the [sample types](sample-types.md) and [measurement types](measurement-types.md) guides, which register the sediment sample and the grain size measurement with a list of fields and nothing else. It explains what that registration produces, and adds the options a portal reaches for next: a table with its own columns, a wider search and a description of the type.

## A registration

A registration lives in a module named `config.py` in the app. FairDM imports the module of that name from every installed app when the portal starts, so the name is what makes it found:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: from fairdm.core.measurement.config
:end-before: search_fields
```

FairDM imports the `config` modules when its own app is ready, in the order of `INSTALLED_APPS`, and then each app's `plugins` module. The portal's apps come before FairDM's in that list, so every app's models are loaded and the portal's own apps are ready before the first `config` module is imported.

The class extends the base configuration for its kind, `BaseSampleConfiguration` or `BaseMeasurementConfiguration`, and `@register` builds one instance of it and adds it to the registry. `model` names the type, and `fields` the fields every generated part is built from. Starting from the base list keeps the fields every sample has, such as its name, dataset and location.

The registry checks the class as it is built. A field name that does not exist, a model registered twice or `Sample` registered by itself stops the portal at start-up, with a message that names the model, the option and what is wrong:

```text
Invalid field 'core_numbr' in SedimentSample.fields: no such field on SedimentSample. Did you mean: core_number?
```

## What it produces

From one registration the registry builds five parts, each with the library that already does that job:

| Part | Built with | Used by |
|---|---|---|
| Form | Django forms and crispy-forms | The page that adds a sample or a measurement, and the **Edit details** page of a record |
| Table | django-tables2 | The type's listing |
| Filter set | django-filter | The listing and the API |
| Serializer | Django REST Framework | The API and its documentation |
| Admin | Django's admin | The administration pages |

The portal then adds the type to the pages around those parts. For the sediment sample it has:

- a listing at `/collections/samples/sedimentsample/`, under **Samples** in the menu, with a tab for each other sample type
- API endpoints at `/api/v1/samples/sediment-samples/`, named after the model's `verbose_name_plural`
- an administration page in the group named after the app
- a page on each dataset for adding one sediment sample, with the form the registration builds and the dataset already set
- a page on each dataset and each sample for adding one measurement of a measurement type, with the form the registration builds
- a page on each dataset for importing a file of sediment samples, and the columns that file holds
- a row in the list of types on the landing page, with the number of records a visitor can see

A listing shows only records in published datasets, to everyone alike. A portal with a registered type and no published dataset has an empty listing, and signing in changes nothing. A sample is added on its dataset's page, through the administration pages, through the API or by a file imported into a dataset. A measurement is added on its dataset's Measurements tab or its sample's page, through the administration pages, through the API or by a file.

:::{admonition} The plural name is an address
:class: warning

The API address is built from `verbose_name_plural`, and nothing redirects from an old address. Renaming the plural breaks every script that reads the type's API, unless you [change the address on purpose](the-api.md#the-types-address).
:::

### How each part is chosen

Each part looks at the fields it is given and picks what suits each one. The form gives a date a date input and a long text a text area. The table leaves out text fields, `CharField`s longer than 200 characters and geometry, so one long value cannot push the other columns off the page, and it shows the latitude and longitude of every record. The filter set gives numbers and dates a range and text a match that ignores case. A relation to a project, dataset or sample becomes a search box over the records the viewer may see, in the form and the filters alike.

## Field lists for each part

`fields` is the list every part uses unless the part has its own. The sediment sample's table shows a few columns, while its form, filters and API carry every field:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: table_fields
:end-at: table_fields
:dedent: 4
```

The part lists are `form_fields`, `table_fields`, `filterset_fields`, `serializer_fields`, `resource_fields` for the import and export file, and `admin_list_display` for the admin changelist. An empty list is a list of no fields, while `None` means "use `fields`".

`BaseMeasurementConfiguration` starts a generated form, table and filter set from the fields every measurement has, and adds a type's own `fields` to each. That is why a measurement type lists only its own fields beside the base ones and still gets them in its form, table and filters. A type that supplies one component's class replaces that component only.

## Searching more fields

The search box above a listing matches samples and measurements by name, local ID and UUID. Sediment cores are known by the number on the tube, so the sediment sample adds it:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: search_fields
:end-at: search_fields
:dedent: 4
```

`search_fields` adds to the default paths and never replaces them. Each entry is a path to a `CharField` or a `TextField`, and a path across a relation, such as `"dataset__name"`, works too. A path that ends anywhere else stops the portal at start-up with a `FieldValidationError`. A search keeps every record in which a word of the term starts like, or is close to, a word in one of the paths, ignoring case, and lists the closest first, so `C-14` lists the samples cut from core C-14 ahead of those from core C-15.

:::{admonition} An index is yours to add
:class: note

FairDM [indexes](../../adr/0016-the-framework-indexes-the-fields-it-searches-by-default.md) the name, local ID and UUID that every sample and measurement is searched by, and no other field. On a large table, a search over a field you add reads every row unless you give the field a trigram index in your model's `Meta`. A plain `db_index=True` does not help, because a search for part of a word cannot use it.

```{literalinclude} ../example/guides/registering_a_type.py
:language: python
:start-at: from fairdm.db.indexes
:end-before: from sediments.models
```

List the index in the model's `Meta`, as `indexes = [CORE_NUMBER_INDEX]`.

The index needs PostgreSQL's `pg_trgm` extension, which FairDM's own migrations install. The migration `makemigrations` writes for your model depends on FairDM's latest sample or measurement migration, which runs after the one that installs the extension. A migration you write by hand must list a dependency on one of those too.
:::

## Describing the type

A type can say what it is, who maintains it and how to cite its protocol. The portal shows this on each record's page and in the API documentation:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: from fairdm.core.measurement.config
:end-before: form_class
```

Every attribute is optional. `display_name` and `description` on the configuration are shorter alternatives when there is no more to say. Each of the [attributes](../reference/model-configuration.md#modelmetadata) is shown in a place of its own, and a protocol's citation is one of them.

## Taking over a part

Registration is where a portal starts, not a limit. When a field list can't say what you need, a part can be replaced with a class of your own in `form_class`, `table_class`, `filterset_class`, `serializer_class` or `admin_class`, and the other parts stay generated. The [forms, tables, filters and admin guide](forms-tables-filters-and-the-admin.md) writes a form, a filter set and an admin class for the example app.

Each part is reached through an accessor, such as `get_form_class()`, which every page and endpoint calls. An accessor builds the class again on each call and nothing is cached, so overriding one changes what the whole portal receives:

```{literalinclude} ../example/guides/registering_a_type.py
:language: python
:start-at: from sediments.models
```

A part can't have both its own field list and its own class, because the list would never take effect. The registry refuses the pair at start-up, as it refuses every [configuration it cannot build](../reference/model-configuration.md).
