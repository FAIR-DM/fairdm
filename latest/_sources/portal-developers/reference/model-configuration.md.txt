# Model configuration

A registration is a `ModelConfiguration` subclass that names a model and how its parts are built.

`ModelConfiguration` is the class a portal writes to register a sample or measurement type. The sections below give every option it takes, its methods, the classes that hold a type's metadata and what the registry refuses. [Registering a type](../guides/registering-a-type.md) registers the sediment types, and [The registry](../../framework/reference/registry.md) stores the configurations.

## Import

`ModelConfiguration`, `SampleConfig`, `MeasurementConfig`, `ModelMetadata`, `Authority`, `Citation` and `register` are imported from `fairdm.registry`. The two base configurations are imported from the modules [their table](#base-configurations) gives.

## Declaring a configuration

A configuration is a subclass that sets class attributes, the way `Meta` and `ModelAdmin` are written. The `register` decorator builds one instance of it.

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```

The examples on this page are the registrations of the sediment portal's types and configurations built on the same models.

### {py:class}`~fairdm.registry.config.ModelConfiguration`

- **Signature**: `ModelConfiguration(model=None, **overrides)`
- **Default**: `model` is `None`, which leaves the class attribute `model` in place.
- **What it does**: Builds one configuration. The `register` decorator calls it without arguments. Building one by hand gives a configuration that is not registered, such as one a test compares. An instance gets its own copy of `fields` and `exclude`, so changing one instance's list never changes another's.
- **Accepts**: `model`, the model, and in `overrides` a keyword for each option to set on that instance. The options that can be set this way are `metadata`, `fields`, `exclude`, `search_fields`, the field lists of the five components and of the import and export columns (`resource_fields`), the five component classes, `display_name` and `description`.
- **Raises**: `TypeError` for any other keyword, and the errors under [refused configurations](#refused-configurations).

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: an instance built by hand"
:end-before: "# Example: the options"
```

## Options

Each option is a class attribute of a configuration, and each can also be passed as a keyword of `overrides`. This configuration of the sediment sample sets each of them:

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: the options"
:end-before: "# Example: the component field lists"
```

### {py:attr}`~fairdm.registry.config.ModelConfiguration.model`

- **Type**: `type[Model]`
- **Default**: none, the option is required.
- **What it does**: Names the model the configuration describes.
- **Accepts**: A concrete subclass of `Sample` or of `Measurement`. A configuration built without a model raises `ConfigurationError`. The registry refuses any other model when it registers the configuration, and [refused configurations](#refused-configurations) lists what it refuses.

### {py:attr}`~fairdm.registry.config.ModelConfiguration.metadata`

- **Type**: `ModelMetadata | None`
- **Default**: `None`, which becomes an empty `ModelMetadata()` when the instance is built.
- **What it does**: Describes the type for people and for other systems. The API documentation and the page of each record of the type show it, and the home page shows its description. What it holds is listed under [`ModelMetadata`](#modelmetadata).
- **Accepts**: A `ModelMetadata` instance.

### {py:attr}`~fairdm.registry.config.ModelConfiguration.fields`

- **Type**: `list[str | tuple[str, ...]]`
- **Default**: `[]`
- **What it does**: Gives the field list that every component uses when it has none of its own. An empty list leaves the choice to the framework. The order the registry tries the lists in is under [resolving a field list](#resolving-a-field-list). The generated form leaves out a field with `editable=False` that it inherits from this list, and the other components keep it. The same field listed in `form_fields` raises `FieldError` when the form is built.
- **Accepts**: Field names of the model. A name may be a double-underscore path, such as `dataset__name`. The registry checks each segment and refuses the configuration when one does not resolve. A tuple groups names for layout and gives the same fields as writing them one by one.

### {py:attr}`~fairdm.registry.config.ModelConfiguration.exclude`

- **Type**: `list[str]`
- **Default**: `[]`
- **What it does**: Names fields that are left out of every component, including the lists you declared.
- **Accepts**: Any names. The registry does not check them, and a name that is not in a list has no effect.

(search_fields)=

### {py:attr}`~fairdm.registry.config.ModelConfiguration.search_fields`

- **Type**: `list[str] | None`
- **Default**: `None`, which adds nothing.
- **What it does**: Names the paths that the listing's search box matches besides the ones every record of the kind is searched by, through the `q` filter of the generated filter set. Every sample and every measurement is searched by its name, local ID and UUID. A path you list is searched as well, in the listing and in the field that chooses a record of the type, and listing one that is already searched changes nothing. A record is kept when any word of the search term appears, ignoring case, in any of the paths. The option does not change the search of the administration interface, which takes its own from the field list in `admin_list_display`.
- **Accepts**: Paths that end in a `CharField` or a `TextField`, including their subclasses. A path that names no field, or ends in a number, a boolean, a date or a geometry, is refused. The [registering guide](../guides/registering-a-type.md#searching-more-fields) adds the sediment sample's core number.

### {py:attr}`~fairdm.registry.config.ModelConfiguration.display_name`

- **Type**: `str`
- **Default**: `""`, which makes `get_display_name()` return the model's `verbose_name`.
- **What it does**: Gives a human-readable name for the type. `get_display_name()` returns it. The portal's own pages name a type by the model's `verbose_name` and `verbose_name_plural`, not by this option.
- **Accepts**: Any string.

### {py:attr}`~fairdm.registry.config.ModelConfiguration.description`

- **Type**: `str`
- **Default**: `""`
- **What it does**: Gives a sentence about the type. The portal shows it where it describes the type, unless `metadata.description` is set, which takes its place. `get_description()` returns `metadata.description` first, then this option, then the model's `verbose_name`.
- **Accepts**: Any string.

## Component field lists

Each of these gives one component a field list of its own. Each has the type `list[str | tuple[str, ...]] | None` and the default `None`, which means the component uses `fields`. Each accepts what `fields` accepts. An empty list is a list of no fields and is not the same as `None`.

| Name | Component | What it lists |
|---|---|---|
| {py:attr}`~fairdm.registry.config.ModelConfiguration.form_fields` | form | The fields of the form on a record's **Edit details** page. |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.table_fields` | table | The columns of the listing table. |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.filterset_fields` | filter set | The filters of the listing. |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.serializer_fields` | serializer | The fields the API adds to those every sample or measurement carries. |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.resource_fields` | import and export | The columns of the type's import and export file. |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.admin_list_display` | admin | The fields the administration changelist draws its columns, search and filters from. The add and change forms show every field of the model. |

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: the component field lists"
:end-before: "# Example: the component classes"
```

## Component classes

Each of these replaces one generated component. Each has the type `type | str | None` and the default `None`, which means the registry generates the component.

| Name | Component | The class must subclass |
|---|---|---|
| {py:attr}`~fairdm.registry.config.ModelConfiguration.form_class` | form | `django.forms.ModelForm` |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.table_class` | table | `django_tables2.Table` |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.filterset_class` | filter set | `django_filters.FilterSet` |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.serializer_class` | serializer | `rest_framework.serializers.BaseSerializer`, and the base serializer of the type's kind when the API loads: `BaseSampleSerializer` or `BaseMeasurementSerializer` |
| {py:attr}`~fairdm.registry.config.ModelConfiguration.admin_class` | admin | `django.contrib.admin.ModelAdmin`, and `SampleChildAdmin` or `MeasurementChildAdmin` for the type's kind |

A class option accepts the class or its dotted path. A path is imported when the instance is built, so a wrong path fails at start-up. A component whose class is set cannot also have a field list, whether declared on the configuration or inherited from its base. The registry refuses the configuration. A portal takes a generated part over in the ways the [Templates and components guide](../../framework/guides/templates-and-components.md#replace-a-generated-part) gives. This configuration of the grain size measurement gives its form as a class and its table as a dotted path:

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: the component classes"
:end-before: "# Example: the methods"
```

## Components

The five components are the rows of `fairdm.registry.config.COMPONENTS`. A factory in `fairdm.registry.factories` builds each one when its class option is not set. `ComponentFactory` takes `model` and `fields`, `FormFactory` also takes `declared`, the names of `form_fields`, `FilterFactory` also takes `search_fields`, and each has a `generate()` method that returns the class.

| Component | Field list | Class | Factory | Left out of the framework's own choice |
|---|---|---|---|---|
| form | `form_fields` | `form_class` | `FormFactory` | |
| table | `table_fields` | `table_class` | `TableFactory` | |
| filter set | `filterset_fields` | `filterset_class` | `FilterFactory` | |
| serializer | `serializer_fields` | `serializer_class` | `SerializerFactory` | `options`, `tags` |
| admin | `admin_list_display` | `admin_class` | `AdminFactory` | |

What each factory chooses is in [What registering a type produces](../guides/registering-a-type.md#what-it-produces).

## Resolving a field list

`resolve_fields(component)` decides which fields a component is built from. It takes the first of these that applies:

1. The component's own list, when it is not `None`.
2. `fields`, when it is not empty.
3. The framework's own choice for the model.

It then flattens tuples and removes every name in `exclude`.

The framework's own choice is every field of the model that can be edited, except the primary key, the polymorphic type columns, the inheritance pointers that end in `_ptr`, a field named `password`, fields that fill themselves in with `auto_now` or `auto_now_add`, and many-to-many fields that use an explicit through model. Reverse relations are not fields of the model and are never part of it. A portal that wants a field from this list to be absent says so in `exclude`, and one that wants it present says so in a list.

The measurement base configuration changes the rule for three components. The [measurement base configuration](measurement.md#base-configuration) adds a type's own fields to its form, table and filter set lists.

## Methods

The framework reaches every part of a type through these methods. No accessor caches its result. Each call resolves or builds the class again, so overriding an accessor changes what every part of the framework receives. This module calls each of them on the sediment sample's registration:

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: the methods"
:end-before: "# Example: the metadata"
```

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_form_class`

- **Signature**: `get_form_class()`
- **Returns**: The form class: the one in `form_class`, or one generated from `resolve_fields("form")`.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_table_class`

- **Signature**: `get_table_class()`
- **Returns**: The table class: the one in `table_class`, or one generated from `resolve_fields("table")`.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_filterset_class`

- **Signature**: `get_filterset_class()`
- **Returns**: The filter set class: the one in `filterset_class`, or one generated with `get_search_fields()` as its search paths.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_serializer_class`

- **Signature**: `get_serializer_class()`
- **Returns**: The serializer class.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_admin_class`

- **Signature**: `get_admin_class()`
- **Returns**: The admin class.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.resolve_fields`

- **Signature**: `resolve_fields(component)`
- **Accepts**: `"form"`, `"table"`, `"filterset"`, `"serializer"` or `"admin"`.
- **Returns**: The flat list of field names for the component, chosen in the order under [resolving a field list](#resolving-a-field-list).

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_search_fields`

- **Signature**: `get_search_fields()`
- **Returns**: The paths every record of the kind is searched by (`["name", "local_id", "uuid"]` for a sample and for a measurement), then those of `search_fields` that are not among them.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_default_fields`

- **Signature**: `get_default_fields(model)`, a class method.
- **Returns**: The framework's own choice of field names for a model.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_display_name`

- **Signature**: `get_display_name()`
- **Returns**: `display_name`, or the model's `verbose_name`.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_description`

- **Signature**: `get_description()`
- **Returns**: `metadata.description` when it is set, then the `description` option, then the model's `verbose_name`.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_slug`

- **Signature**: `get_slug()`
- **Returns**: The model's lower-case name. The listing address and the listing's URL name use it.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_verbose_name`

- **Signature**: `get_verbose_name()`
- **Returns**: The model's `verbose_name`.

### {py:meth}`~fairdm.registry.config.ModelConfiguration.get_verbose_name_plural`

- **Signature**: `get_verbose_name_plural()`
- **Returns**: The model's `verbose_name_plural`. The menu entries and the listing headings use it.

## ModelMetadata

{py:class}`~fairdm.registry.config.ModelMetadata` holds what a registered type says about itself. It takes its attributes as arguments, all optional.

| Attribute | Type | Default | What it holds |
|---|---|---|---|
| `description` | `str` | `""` | What the type is. Wins over `description` on the configuration. |
| `authority` | `Authority \| None` | `None` | The body that maintains the type. |
| `keywords` | `list[str]` | `[]` | Words that describe the type. |
| `repository_url` | `str` | `""` | Where the type's code lives. The API documentation links to it. |
| `citation` | `Citation \| None` | `None` | How to cite the type's protocol. |
| `maintainer` | `str` | `""` | A person who maintains the type. |
| `maintainer_email` | `str` | `""` | The maintainer's address. |

The API documentation shows `description`, `authority`, `citation` and `keywords` in the description of the type's list operation, and `repository_url` as a link. The page of a record shows `description`, `authority`, `citation` and `keywords` too. `maintainer` and `maintainer_email` are not shown anywhere.

{py:class}`~fairdm.registry.config.Authority` and {py:class}`~fairdm.registry.config.Citation` take keyword arguments only.

| Class | Attribute | Type | Default | What it holds |
|---|---|---|---|---|
| `Authority` | `name` | `str` or a lazy translation | none, required | The authority's full name. |
| `Authority` | `short_name` | `str` | `""` | An abbreviation. |
| `Authority` | `website` | `str` | `""` | The authority's website. |
| `Citation` | `text` | `str` | `""` | The full citation. |
| `Citation` | `doi` | `str` | `""` | The DOI. A record's page shows a DOI without `https://` as `https://doi.org/` followed by the DOI. |

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: the metadata"
:end-before: "# Example: a configuration of the sample kind"
```

## Base configurations

{py:class}`~fairdm.registry.config.SampleConfig` and {py:class}`~fairdm.registry.config.MeasurementConfig` are subclasses of `ModelConfiguration` that add nothing. They say at the call site which kind of type is registered, and they set no fields, so every component of this configuration comes from the framework's own choice:

```{literalinclude} ../example/reference/model_configuration.py
:language: python
:start-after: "# Example: a configuration of the sample kind"
```

`BaseSampleConfiguration` and `BaseMeasurementConfiguration` do set fields. A type extends the one for its kind, as `sediments/config.py` does, and the page of each model describes its values.

| Class | Module | Described on |
|---|---|---|
| {py:class}`~fairdm.core.sample.config.BaseSampleConfiguration` | `fairdm.core.sample.config` | [Sample model](sample.md#base-configuration) |
| {py:class}`~fairdm.core.measurement.config.BaseMeasurementConfiguration` | `fairdm.core.measurement.config` | [Measurement model](measurement.md#base-configuration) |

## Refused configurations

The registry checks a configuration when it is built and when it is registered, and a refusal stops the portal at start-up. The exceptions are in `fairdm.registry.exceptions`, except `ImproperlyConfigured`, which is Django's. `ConfigurationError`, `FieldValidationError` and `DuplicateRegistrationError` all subclass `RegistryError`.

| What is refused | Exception | When |
|---|---|---|
| No `model`. | `ConfigurationError` | Built |
| A keyword argument that is not an option. | `TypeError` | Built |
| A component with both a field list and a class. | `ImproperlyConfigured` | Built |
| A name in a field list, or a segment of a path, that does not resolve. | `FieldValidationError` | Built |
| A `search_fields` path that ends in a field that is not a `CharField` or a `TextField`. | `FieldValidationError` | Built |
| A class that does not subclass the base its component requires. | `ConfigurationError` | Built |
| An `admin_class` that is not `SampleChildAdmin` or `MeasurementChildAdmin` for the type's kind. | `ConfigurationError` | Built |
| An abstract model, `Sample` or `Measurement` itself, or a model that extends neither. | `ConfigurationError` | Registered |
| A model named `Project`, `Dataset`, `Organization` or `People`, whose `<name>-list` address belongs to a page FairDM ships. | `ConfigurationError` | Registered |
| A model that is already registered. | `DuplicateRegistrationError` | Registered |
| A class passed to `register` with no `model`. | `ValueError` | Registered |

A `FieldValidationError` names the model, the option that held the name, the name, and either a close match or the reason the path stopped:

```text
Invalid field 'rock_typ' in RockSample.fields: no such field on RockSample. Did you mean: rock_type?
```

```text
Invalid field 'rock_type__x' in RockSample.fields: 'rock_type' is not a relation, so the rest of the path cannot resolve
```

A `DuplicateRegistrationError` names the module and function of the first registration:

```text
RockSample already registered at rocks.config. Each model can only be registered once. Attempted duplicate registration from another.module.
```
