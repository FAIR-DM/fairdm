# Sample types

A sample type is a Django model with the fields your community records about a sample. Once it is registered, the portal builds its forms, tables, filters, API and pages from it.

Every FairDM portal has the same projects and datasets, so a dataset means the same thing from one portal to the next. What differs is what a community collects. A portal for sediment cores records which core a sample was cut from, at what depth and when. This guide builds on the portal that the [tutorial](../tutorial/1-create-your-portal.md) generates, and adds that portal's sediment sample in an app called `sediments` that the portal lists in `fairdm.setup(apps=["sediments"])`.

## A sample type

A sample type subclasses `Sample` and adds the fields your samples carry:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: from controlled_vocabularies
:end-before: class GrainSizeMeasurement
```

The `models` the file imports is FairDM's own, in place of Django's. It holds every field Django has, and adds [fields for quantities with units and for dates known only in part](../reference/model-fields.md). `depth` is stored in metres and comes back as a quantity, so the portal always shows it with its unit. `collected_on` takes a year, a year and month, or a full date, so a sample collected some time in 1987 is recorded as exactly that. `texture` takes one term from a published list, which the [fields guide](fields.md#terms-from-a-vocabulary) sets up.

A sample type is an ordinary Django model, so it gets a migration like any other:

```bash
docker compose exec django python manage.py makemigrations sediments
docker compose exec django python manage.py migrate
```

## What every sample has

A type declares only what is particular to it, because it inherits everything samples share. Every sample already has:

- a `name`, an `image`, `keywords` and `tags`
- `dataset`, the dataset the sample belongs to
- `local_id`, the identifier your lab gives it
- `status`, such as whether the specimen is still held
- `location`, `location_elevation` and `location_uncertainty`
- descriptions, dates, identifiers, contributors and links to related samples

Each of them has [options of its own](../reference/sample.md).

:::{admonition} Names a type can't reuse
:class: warning

A type can't declare a field with the name of one it inherits. Django refuses the model when the portal starts, with an error that names the field that clashes.
:::

## Registering the type

The portal builds nothing for a type until it is registered. Registration goes in the app's `config.py`, which FairDM reads when the portal starts. The file registers the sediment sample first, and the grain size measurement after it:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```

`fields` names the fields the type's form, table, filters, API and admin page use. Starting from `BaseSampleConfiguration.fields` keeps the fields every sample shares. A registration [produces a form, table, filter set, API and admin page](registering-a-type.md), and takes options to shape each. A mistake in a registration, such as registering `Sample` itself, stops the portal at start-up with an error that says what is wrong.

To check that the portal knows the type, ask the registry:

```bash
docker compose exec django python manage.py shell -c "from fairdm.registry import registry; print(registry.is_registered('sediments.sedimentsample'))"
```

The command prints `True`.

## How types are stored

Each type has a table of its own, joined to one base table that holds everything samples share. A sediment sample's name, dataset and location are in the base table. Its core number, depth and collection date are in the sediment sample table, which points back at the base row. A second type, such as a water sample, gets a table of its own beside it:

```{mermaid}
erDiagram
    Sample ||--o| SedimentSample : "is a"
    Sample ||--o| WaterSample : "is a"
```

FairDM uses [django-polymorphic](https://django-polymorphic.readthedocs.io/) for this, which builds on Django's multi-table inheritance. You can ask for samples at either level:

```python
from fairdm.core.sample.models import Sample

from sediments.models import SedimentSample

Sample.objects.all()          # every sample, each one as its own type
SedimentSample.objects.all()  # only sediment samples
```

A list from `Sample.objects` costs one query, and one more for each type it holds. A list of one type, read through its own model, joins its table in the same query.

This layout is what lets a portal describe its own science without changing anything shared:

- **Each type is a real schema.** Its fields are columns with the types, constraints and validators you declare, so the database enforces them.
- **Shared things are written once.** A dataset's samples can be listed, counted, credited and related without knowing which types exist, so adding a type later changes none of that.
- **Types are ordinary models.** They get migrations, validators and the ORM like any other model.

Measurements are stored the same way, with `Measurement` as their base. Projects and datasets are not. They have one shape in every portal, which is part of what lets one portal's data be read by another.

:::{admonition} The base models can't be saved
:class: warning

`Sample` and `Measurement` are never records in their own right, only the shared part of a type. Saving one raises a validation error, whether it comes from a form, the admin, a fixture or a factory. Every record in a portal belongs to a registered type.
:::

## A page of its own

Every sample opens on a shared overview page that shows only the fields all samples have. To show a sediment sample's core number, depth and collection date, add a template named after the type:

```{literalinclude} ../example/sediments/templates/sediments/sedimentsample_overview.html
:language: django
:caption: sediments/templates/sediments/sedimentsample_overview.html
```

The template's name is `<app_label>/<model_name>_overview.html`, in lowercase, and there is nothing to register. It extends `sample/sample_overview.html`, and in it `sample` is the record as its own type, so its fields are there to show. Every block you leave alone keeps the shared content, such as the history, the measurements, the side column and the citation, and each of those is one of the page's [blocks](../../framework/reference/overview-page-blocks.md).

A type that subclasses another type uses its parent's page until it has a template of its own. A type with no template anywhere in its line uses the shared page.
