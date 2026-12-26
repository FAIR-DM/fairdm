# The registry

The registry knows every sample and measurement type a portal has, and each type's configuration.

The registry holds every registered sample and measurement type, each with its configuration. It is read through the lookups below, and a type joins it through the decorator or the `register` method.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:lines: 5
:dedent: 4
```

After `import fairdm`, `fairdm.register` is the same decorator and `fairdm.registry` the same registry. `registry` is the one {py:class}`~fairdm.registry.registry.FairDMRegistry` of the process and holds one configuration for each registered model. A portal registers one as [Registering a type](../../portal-developers/guides/registering-a-type.md) shows. `fairdm.registry` also exports `Authority`, `Citation`, `MeasurementConfig`, `ModelConfiguration`, `ModelMetadata` and `SampleConfig`, whose options are in [Model configuration](../../portal-developers/reference/model-configuration.md).

## Discovery

When the portal starts, FairDM imports the module named `config` in every installed app, and then the module named `plugins`. A registration in a module named `config` needs no other import, and a registration anywhere else takes effect only when something imports its module. Registration happens as the module is imported, so a refused registration stops the process on every start, under a development server and a production one alike. Types are held in the order they were registered. Apps that `fairdm.setup(apps=[...])` lists come ahead of FairDM's own, in the order listed, as [ADR 0004](../../adr/0004-portal-apps-precede-framework-apps.md) records.

## Registering

A type's configuration joins the registry through these.

### {py:func}`~fairdm.registry.registry.register`

- **Signature**: `register(config_cls)`
- **What it does**: Works as a class decorator. It builds one instance of `config_cls` with no arguments, registers the model the class names with that instance, and returns the class unchanged.
- **Accepts**: A configuration class with a `model` attribute.
- **Returns**: The class, unchanged.
- **Raises**: `ValueError` when `config_cls` has no `model` attribute or it is empty. `ConfigurationError` when the model is abstract, is `Sample` or `Measurement` itself, or is not a subclass of either, or when the configuration is refused, as in [Refused configurations](../../portal-developers/reference/model-configuration.md#refused-configurations). `DuplicateRegistrationError` when the model is already registered.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def register_with_the_decorator(
:end-before: def register_by_hand(
```

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.register`

- **Signature**: `registry.register(model_class, config=None)`
- **Default**: `config` is `None`.
- **What it does**: Registers a model. It refuses a model that is not a concrete subclass of `Sample` or `Measurement`, then one already registered. Then it registers the model's admin class and stores the configuration.
- **Accepts**: A `ModelConfiguration` instance, a configuration class the registry instantiates with the model, or `None`, which registers the model with a default configuration.
- **Raises**: `ConfigurationError` and `DuplicateRegistrationError`.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def register_by_hand(
:end-before: def register_the_admin_and_read_the_config(
```

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.register_admin`

- **Signature**: `registry.register_admin(model_class, config_instance)`
- **What it does**: Registers the admin class `config_instance.get_admin_class()` returns with Django's admin site. A model the admin site already holds is left alone, so an admin class a portal registered with `@admin.register` is the one used. `registry.register` calls it.

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.get_config`

- **Signature**: `registry.get_config(model_class, config=None)`
- **Default**: `config` is `None`.
- **What it does**: Builds a configuration instance. A class is instantiated with the model, an instance is returned as it is, and `None` gives the registered configuration or, for a model that is not registered, a default one.
- **Returns**: A `ModelConfiguration`.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def register_the_admin_and_read_the_config(
:end-before: def find_a_type(
```

## Reading

These methods read what the registry holds.

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.get_for_model`

- **Signature**: `registry.get_for_model(model_reference)`
- **What it does**: Finds the registered configuration of a model.
- **Accepts**: A model class, or a string `app_label.model_name` such as `"sediments.sedimentsample"`.
- **Returns**: The registered `ModelConfiguration`, and never `None`.
- **Raises**: `NotRegisteredError` when the model is not registered, which is also a `KeyError`. `ValueError` when the string has no `.` in it. `LookupError` when the string names no model.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def find_a_type(
:end-before: def ask_whether_a_type_is_registered(
```

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.is_registered`

- **Signature**: `registry.is_registered(model_reference)`
- **What it does**: Asks whether a model is registered, without raising.
- **Accepts**: What `get_for_model` accepts.
- **Returns**: `True` when the model is registered and `False` when it is not, and also `False` for a string that is malformed or names no model.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def ask_whether_a_type_is_registered(
:end-before: def list_the_types(
```

### `registry.samples`, `measurements` and `models`

- **Signature**: `registry.samples`, `registry.measurements` and `registry.models`, all properties.
- **What it does**: Lists model classes in registration order. `samples` holds the registered `Sample` classes, `measurements` the registered `Measurement` classes and `models` both.
- **Returns**: A new list of model classes, never configurations.

### {py:meth}`~fairdm.registry.registry.FairDMRegistry.get_all_configs`

- **Signature**: `registry.get_all_configs()`
- **What it does**: Lists every registered configuration, in registration order.
- **Returns**: A new list of `ModelConfiguration`.

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def list_the_types(
:end-before: def catch_a_missing_type(
```

## Exceptions

All are in `fairdm.registry.exceptions`.

| Class | Subclasses | Attributes | Raised for |
|---|---|---|---|
| {py:class}`~fairdm.registry.exceptions.RegistryError` | `Exception` | | The base of the four below. Catch it to catch any of them |
| {py:class}`~fairdm.registry.exceptions.ConfigurationError` | `RegistryError` | `model`, `config_class` | A configuration or a model that is refused. The message starts with the model's or configuration's name when given |
| {py:class}`~fairdm.registry.exceptions.FieldValidationError` | `RegistryError` | `field_name`, `model`, `attribute`, `suggestion`, `reason` | A name in a field list that does not resolve, or a `search_fields` path that is not a text field |
| {py:class}`~fairdm.registry.exceptions.NotRegisteredError` | `RegistryError`, `KeyError` | `model` | `get_for_model` on a model that is not registered |
| {py:class}`~fairdm.registry.exceptions.DuplicateRegistrationError` | `RegistryError` | `model`, `original_location`, `new_location` | A model registered twice |

```{literalinclude} ../example/reference/registry.py
:language: python
:caption: reference/registry.py
:start-at: def catch_a_missing_type(
```

## The registry info tag

`get_registry_info` is in the `fairdm` tag library. It takes a model class, an instance or a queryset and returns the registry configuration of its model, or nothing when the model is not registered, where `registry.get_for_model` would raise. The other tags are on [Template tags](template-tags.md).

```{literalinclude} ../example/reference/templates/reference/registry.html
:language: django
:caption: reference/templates/reference/registry.html
:start-at: "{# example: get-registry-info #}"
```
