# Registering a type

A registration is a short class that names a model and the fields that matter for it. From it, FairDM builds the type's form, table, filters, API and admin page, and adds the type to the portal's menus and listings.

The [sample types](sample-types.md) and [measurement types](measurement-types.md) guides register the sediment sample and the grain size measurement with a list of fields and nothing else. This guide explains what that registration produces, and adds the options a portal reaches for next: a table with its own columns, a wider search and a description of the type.

## A registration

A registration lives in a module named `config.py` in the app. FairDM imports the module of that name from every installed app when the portal starts, so the name is what makes it found:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:pyobject: SedimentSampleConfig
:end-before: search_fields
```

The class extends the base configuration for its kind, `BaseSampleConfiguration` or `BaseMeasurementConfiguration`, and `@register` builds one instance of it and adds it to the registry. `model` names the type, and `fields` the fields every generated part is built from. Starting from the base list keeps the fields every sample has, such as its name, dataset and location.

The registry checks the class as it is built. A field name that does not exist, a model registered twice or `Sample` registered by itself stops the portal at start-up, with a message that names the model, the option and what is wrong:

```text
Invalid field 'core_numbr' in SedimentSample.fields: no such field on SedimentSample. Did you mean: core_number?
```

## What it produces

From one registration the registry builds five parts, each with the library that already does that job:

| Part | Built with | Used by |
|---|---|---|
| Form | Django forms and crispy-forms | The **Edit details** page of a record |
| Table | django-tables2 | The type's listing |
| Filter set | django-filter | The listing and the API |
| Serializer | Django REST Framework | The API and its documentation |
| Admin | Django's admin | The administration pages |

The portal then adds the type to the pages around those parts. For the sediment sample it has:

- a listing at `/collections/samples/sedimentsample/`, under **Samples** in the menu, with a tab for each other sample type
- API endpoints at `/api/v1/samples/sediment-samples/`, named after the model's `verbose_name_plural`
- an administration page in the group named after the app
- a page on each dataset for importing a file of sediment samples, and the columns that file holds
- a row in the list of types on the landing page, with the number of records a visitor can see

A listing shows only records in published datasets, to everyone alike. A portal with a registered type and no published dataset has an empty listing, and signing in changes nothing. Records arrive through the administration pages, the API or a file imported into a dataset, because the portal has no page that creates one sample at a time.

:::{admonition} The plural name is an address
:class: warning

The API address is built from `verbose_name_plural`, and nothing redirects from an old address. Renaming the plural breaks every script that reads the type's API. The [API guide](the-api.md#the-types-address) shows how to change the address on purpose.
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

`BaseMeasurementConfiguration` declares lists of its own for the form, table and filter set, and adds a type's own `fields` to each. That is why a measurement type lists only its own fields beside the base ones and still gets them in its form, table and filters.

## Searching more fields

The search box above a listing matches samples and measurements by name, local ID and UUID. Sediment cores are known by the number on the tube, so the sediment sample adds it:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: search_fields
:end-at: search_fields
:dedent: 4
```

`search_fields` adds to the default paths and never replaces them. Each entry is a path to a `CharField` or a `TextField`, and a path across a relation, such as `"dataset__name"`, works too. A path that ends anywhere else stops the portal at start-up with a `FieldValidationError`. A search keeps every record in which any word of the term appears in any of the paths, ignoring case, so `C-14` finds the samples cut from core C-14.

:::{admonition} An index is yours to add
:class: note

FairDM indexes the name, local ID and UUID that every sample and measurement is searched by, and no other field. On a large table, a search over a field you add reads every row unless you give the field a trigram index in your model's `Meta`. A plain `db_index=True` does not help, because a search for part of a word cannot use it.

```python
from fairdm.db.indexes import trigram_index


class SedimentSample(Sample):
    core_number = models.CharField(max_length=50)

    class Meta:
        indexes = [trigram_index("core_number", "sediment_core_trgm_idx")]
```

The index needs PostgreSQL's `pg_trgm` extension, which FairDM's own migrations install. The migration `makemigrations` writes for your model depends on FairDM's latest sample or measurement migration, which runs after the one that installs the extension; a migration you write by hand must list a dependency on one of those too. [ADR 0016](../../adr/0016-the-framework-indexes-the-fields-it-searches-by-default.md) records which fields FairDM indexes and why.
:::

## Describing the type

A type can say what it is, who maintains it and how to cite its protocol. The portal shows this on each record's page and in the API documentation:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: metadata = ModelMetadata
:end-before: form_class
:dedent: 4
```

`ModelMetadata` and `Authority` come from `fairdm.registry`, as does `Citation`, which takes a `text` and a `doi`. Every attribute is optional. `display_name` and `description` on the configuration are shorter alternatives when there is no more to say. The [model configuration reference](../reference/model-configuration.md#modelmetadata) lists each attribute and where it is shown.

## Taking over a part

Registration is where a portal starts, not a limit. When a field list can't say what you need, a part can be replaced with a class of your own in `form_class`, `table_class`, `filterset_class`, `serializer_class` or `admin_class`, and the other parts stay generated. The [forms, tables, filters and admin guide](forms-tables-filters-and-the-admin.md) writes a form, a filter set and an admin class for the example app.

Each part is reached through an accessor, such as `get_form_class()`, which every page and endpoint calls. An accessor builds the class again on each call and nothing is cached, so overriding one changes what the whole portal receives:

```python
from fairdm.registry import registry

config = registry.get_for_model(SedimentSample)
config.get_table_class()  # the table the listing draws
config.resolve_fields("table")  # ["name", "core_number", "depth", "texture", "dataset"]
```

A part can't have both its own field list and its own class, because the list would never take effect. The registry refuses the pair at start-up. Every option, accessor and refused configuration is in the [model configuration reference](../reference/model-configuration.md).
