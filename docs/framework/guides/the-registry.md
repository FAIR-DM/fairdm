# The registry

The registry is the one object that knows every sample and measurement type in a portal, and the configuration it holds for each type is what FairDM builds the type's form, table, filters, serializer and admin page from. Framework code never names a type. It asks the registry.

This guide builds on [Records](records.md) and describes what framework code does with the registry, so that your own code can do the same. How a portal writes a registration is in [Registering a type](../../portal-developers/guides/registering-a-type.md), and the options of a configuration are in the [model configuration reference](../../portal-developers/reference/model-configuration.md).

## What a registration is

A registration is a `ModelConfiguration` subclass that names a model, put in the registry by `@register`. The sediment cores portal registers its sample and its measurement type like this:

```{literalinclude} ../../portal-developers/example/sediments/config.py
:language: python
:caption: sediments/config.py
```

FairDM imports the `config` module of every installed app when the portal starts. `@register` builds one instance of the class with no arguments, and `registry.register` refuses a model that isn't a concrete subclass of `Sample` or `Measurement`, and one that is already registered. A refused registration stops the portal at start-up, in development and in production alike. Types are held in the order they were registered, and the apps that `fairdm.setup(apps=[...])` lists come ahead of FairDM's own ([ADR 0004](../../adr/0004-portal-apps-precede-framework-apps.md)).

## Reading the registry

Framework code asks for one type, or for all of them. The four properties return new lists, so changing one changes nothing in the registry:

| To get | Use | Each item is |
|---|---|---|
| The sample types | `registry.samples` | A model class |
| The measurement types | `registry.measurements` | A model class |
| Both | `registry.models` | A model class |
| Every configuration | `registry.get_all_configs()` | A configuration |

`get_for_model` returns the configuration of one type, from the class or from an `app_label.model_name` string with the model name in lower case. It never returns `None`. For a model that isn't registered it raises `NotRegisteredError`, which is also a `KeyError`, with a message that says what to do:

```pycon
>>> from fairdm.registry import registry
>>> registry.get_for_model("sediments.sedimentsample")
<SedimentSampleConfig: sediments.SedimentSample>
```

```text
fairdm.registry.exceptions.NotRegisteredError: sample.Sample is not registered with the FairDM registry. Register it with @fairdm.register, or use registry.is_registered() to ask without raising.
```

`registry.is_registered(model)` asks without raising, and answers `False` for a string that names nothing. The registry's methods and exceptions are listed in the [registry reference](../reference/registry.md).

## Looping over the types

Code that has to work for every type loops and asks, as FairDM's menus, listings and API router do. The loans addon counts its loans by sample type this way:

```{literalinclude} ../example/loans/summary.py
:language: python
:caption: loans/summary.py
```

A configuration names its model as `config.model`, its URL-safe name as `get_slug()` and its plural name as `get_verbose_name_plural()`. A type's listing is the URL name `<slug>-list`, so the sediment samples are at `/collections/samples/sedimentsample/`. The loop never mentions `SedimentSample`, so a portal that registers a fifth sample type gets a fifth row.

In a template, `{% get_registry_info object as info %}` from the `fairdm` library returns the configuration of a model, an instance or a queryset. It returns nothing for a type that isn't registered, where `get_for_model` would raise, because a template that asks what the registry knows isn't asserting that it knows:

```{literalinclude} ../example/portal/templates/portal/registry_name.html
:language: django
:caption: portal/templates/portal/registry_name.html
```

## How the parts are built

A configuration produces five parts, and the table `COMPONENTS` in `fairdm.registry.config` is the one place that says where each comes from:

```pycon
>>> from fairdm.registry.config import COMPONENTS
>>> list(COMPONENTS)
['form', 'table', 'filterset', 'serializer', 'admin']
```

Each part has a field list (`form_fields`, `table_fields`, `filterset_fields`, `serializer_fields`, `admin_list_display`) and a class attribute (`form_class` and the others) that replaces the generated part outright. A part is built by `get_form_class()`, `get_table_class()`, `get_filterset_class()`, `get_serializer_class()` or `get_admin_class()`, and what each returns is either the class the portal supplied or one that a factory in `fairdm.registry.factories` generates:

```pycon
>>> from fairdm.registry import registry
>>> from sediments.models import GrainSizeMeasurement, SedimentSample
>>> sediment = registry.get_for_model(SedimentSample)
>>> sediment.get_table_class().__name__
'SedimentSampleAutogeneratedTable'
>>> grain = registry.get_for_model(GrainSizeMeasurement)
>>> grain.get_table_class()
<class 'sediments.tables.GrainSizeMeasurementTable'>
```

A generated class is built each time the accessor is called and is never cached, so two calls return two classes. Call an accessor once where you need the class and keep it. Declaring a part's field list and its class together is refused at registration with `ImproperlyConfigured`, which is Django's own rule for `fields` and `form_class`.

The field list a factory receives comes from `resolve_fields(component)`. A part's own list wins, then the shared `fields`, then FairDM's default choice of fields, which the serializer's default narrows by leaving out `options` and `tags`. Tuples that group fields for layout are flattened, and anything in `exclude` is dropped:

```pycon
>>> from sediments.models import SedimentSample
>>> from fairdm.registry import ModelConfiguration
>>> config = ModelConfiguration(SedimentSample, fields=["name", ("core_number", "depth")], exclude=["name"])
>>> config.resolve_fields("form")
['core_number', 'depth']
```

The configuration is validated as it is built. A name in a field list that doesn't resolve, a `search_fields` path that isn't a text field and an admin class that doesn't extend the child admin are all `ConfigurationError` or `FieldValidationError`, raised at import, so a misconfigured portal doesn't start. Override an accessor, as the class's docstring shows, only where a field list can't say what you need.

:::{admonition} Ask the registry for the part
:class: warning

Build a type's form, table or filters from `registry.get_for_model(model)` and never from a class you import by name. A framework page that does the former follows the portal's own form, table or filter set. One that does the latter ignores it.
:::

## Where the registry is read

A registration is read in four places that you can read or extend. The admin class is registered with Django's admin site as the type registers, and a model the site already holds is left alone, so an admin class a portal registered itself is the one used. The API router builds one viewset for each type from `get_serializer_class()` and `get_filterset_class()`, which is why `/api/v1/samples/sediment-samples/` exists without a line written for it. The collections app adds a menu entry and a listing for each type, narrowed to published records outside private projects. And `PortalRoles.permissions_of` reads the registry, so a Data Curator holds the default permissions of every registered type, whatever the portal adds ([Permissions](permissions.md#portal-roles)).

Import and export read the registry too, to [build the columns of a type's file](import-and-export.md) from `get_table_schema()`.

## Queries on a type

A listing queries the type's default manager with the methods every sample or measurement queryset has: `published()`, `outside_private_projects()` and `with_related()`. A type that gets its own queryset methods has to keep them. Subclass `MeasurementQuerySet`, or `SampleQuerySet` for a sample type, not `QuerySet`. The sediment cores portal keeps this one in `cores`, its second app beside `sediments`:

```{literalinclude} ../example/cores/grain_sizes.py
:language: python
:caption: cores/grain_sizes.py
```

Attach it as the type's manager with `objects = GrainSizeQuerySet.as_manager()`. The methods chain with the built-in ones, and the rows come back as `GrainSizeMeasurement`, because the base queryset is a polymorphic one:

```pycon
>>> from sediments.models import GrainSizeMeasurement
>>> from cores.grain_sizes import GrainSizeQuerySet
>>> queryset = GrainSizeQuerySet(model=GrainSizeMeasurement)
>>> queryset.by_method("laser diffraction").with_uncertainty().published().with_related()
```

A queryset method adds no column, so it needs no migration. Use `with_related()` on a list so each row doesn't cost extra queries, and `with_metadata()` where the page shows descriptions, dates or identifiers. The other methods a record's queryset has are in [Records](records.md#managers-and-visibility).
