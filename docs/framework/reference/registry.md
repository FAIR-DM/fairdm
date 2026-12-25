# The registry

The registry holds every registered sample and measurement type, each with its configuration. Reach for this page to find the decorator that registers a type, the lookups that read the registry and the errors they raise.

```python
from fairdm.registry import FairDMRegistry, register, registry
```

After `import fairdm`, `fairdm.register` is the same decorator and `fairdm.registry` the same registry. `registry` is the one {py:class}`~fairdm.registry.registry.FairDMRegistry` of the process and holds one configuration for each registered model. The [registry guide](../guides/the-registry.md#reading-the-registry) teaches how to read it, the options of a configuration are on [Model configuration](../../portal-developers/reference/model-configuration.md), and [Registering a type](../../portal-developers/guides/registering-a-type.md) shows how a portal registers one. `fairdm.registry` also exports `Authority`, `Citation`, `MeasurementConfig`, `ModelConfiguration`, `ModelMetadata` and `SampleConfig`, which Model configuration describes.

## Discovery

When the portal starts, FairDM imports the module named `config` in every installed app, and then the module named `plugins`. A registration in a module named `config` needs no other import, and a registration anywhere else takes effect only when something imports its module. Registration happens as the module is imported, so a refused registration stops the process on every start, under a development server and a production one alike. Types are held in the order they were registered. Apps that `fairdm.setup(apps=[...])` lists come ahead of FairDM's own, in the order listed, as [ADR 0004](../../adr/0004-portal-apps-precede-framework-apps.md) records.

## Registering

A type's configuration joins the registry through these.

### `register`

`register(config_cls)`

A class decorator. It builds one instance of `config_cls` with no arguments, registers the model the class names with that instance, and returns the class unchanged.

| Raises | When |
|---|---|
| `ValueError` | `config_cls` has no `model` attribute, or it is empty |
| `ConfigurationError` | The model is abstract, is `Sample` or `Measurement` itself, or is not a subclass of either, or the configuration is refused. See [Refused configurations](../../portal-developers/reference/model-configuration.md#refused-configurations) |
| `DuplicateRegistrationError` | The model is already registered |

```python
import fairdm
from fairdm.registry import SampleConfig
from sediments.models import SedimentSample


@fairdm.register
class SedimentSampleConfig(SampleConfig):
    model = SedimentSample
```

### `registry.register`

`registry.register(model_class, config=None)`

Registers a model. `config` is a `ModelConfiguration` instance, a configuration class the registry instantiates with the model, or `None`, which registers the model with a default configuration. It refuses a model that is not a concrete subclass of `Sample` or `Measurement`, then one already registered. Then it registers the model's admin class and stores the configuration. Raises `ConfigurationError` and `DuplicateRegistrationError`.

```python
registry.register(SedimentSample, SedimentSampleConfig)
```

### `registry.register_admin`

`registry.register_admin(model_class, config_instance)`

Registers the admin class `config_instance.get_admin_class()` returns with Django's admin site. A model the admin site already holds is left alone, so an admin class a portal registered with `@admin.register` is the one used. `registry.register` calls it.

### `registry.get_config`

`registry.get_config(model_class, config=None)`

Returns a configuration instance. A class is instantiated with the model, an instance is returned as it is, and `None` gives the registered configuration or, for a model that is not registered, a default one.

## Reading

These methods read what the registry holds.

### `registry.get_for_model`

`registry.get_for_model(model_reference)`

Returns the registered `ModelConfiguration` of a model, and never `None`. It accepts a model class, or a string `app_label.model_name` such as `"sediments.sedimentsample"`.

| Raises | When |
|---|---|
| `NotRegisteredError` | The model is not registered. It is also a `KeyError` |
| `ValueError` | The string has no `.` in it |
| `LookupError` | The string names no model |

```pycon
>>> from fairdm.registry import registry
>>> registry.get_for_model("sediments.sedimentsample").model
<class 'sediments.models.SedimentSample'>
```

### `registry.is_registered`

`registry.is_registered(model_reference)`

Returns `True` when the model is registered and `False` when it is not, and also `False` for a string that is malformed or names no model. It accepts what `get_for_model` accepts.

### `registry.samples`, `measurements` and `models`

Properties, each a new list of model classes in registration order. `samples` holds the registered `Sample` classes, `measurements` the registered `Measurement` classes and `models` both. Each item is a model class, not a configuration.

```pycon
>>> registry.samples
[<class 'sediments.models.SedimentSample'>]
```

### `registry.get_all_configs`

`registry.get_all_configs()`

Returns a new list of every registered `ModelConfiguration`, in registration order.

## Exceptions

All are in `fairdm.registry.exceptions`.

| Class | Subclasses | Attributes | Raised for |
|---|---|---|---|
| {py:class}`~fairdm.registry.exceptions.RegistryError` | `Exception` | | The base of the four below. Catch it to catch any of them |
| {py:class}`~fairdm.registry.exceptions.ConfigurationError` | `RegistryError` | `model`, `config_class` | A configuration or a model that is refused. The message starts with the model's or configuration's name when given |
| {py:class}`~fairdm.registry.exceptions.FieldValidationError` | `RegistryError` | `field_name`, `model`, `attribute`, `suggestion`, `reason` | A name in a field list that does not resolve, or a `search_fields` path that is not a text field |
| {py:class}`~fairdm.registry.exceptions.NotRegisteredError` | `RegistryError`, `KeyError` | `model` | `get_for_model` on a model that is not registered |
| {py:class}`~fairdm.registry.exceptions.DuplicateRegistrationError` | `RegistryError` | `model`, `original_location`, `new_location` | A model registered twice |

```python
from fairdm.registry import registry
from fairdm.registry.exceptions import NotRegisteredError

try:
    registry.get_for_model(Loan)
except NotRegisteredError:
    ...
```

## The `get_registry_info` tag

`get_registry_info` is in the `fairdm` tag library. It takes a model class, an instance or a queryset and returns the registry configuration of its model, or nothing when the model is not registered, where `registry.get_for_model` would raise. The other tags are on [Template tags](template-tags.md).

```django
{% load fairdm %}
{% get_registry_info sample as info %}
{% if info %}{{ info.get_verbose_name_plural }}{% endif %}
```
