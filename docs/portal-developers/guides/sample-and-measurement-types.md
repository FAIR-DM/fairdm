# Sample and measurement types

Samples and measurements are where your portal describes its own science. Each type is a Django model with the fields your community records, and the portal builds its forms, tables, filters, API and pages from it.

Every FairDM portal has the same projects and datasets, so a dataset means the same thing from one portal to the next. What differs is what a community collects and measures. A portal for sediment cores records which core a sample was cut from and at what depth, and the grain size measured on it. This guide builds that portal's two types, a sediment sample and a grain size measurement, in an app called `sediments` that the portal lists in `fairdm.setup(apps=["sediments"])`.

## A sample type

A sample type subclasses `Sample` and adds the fields your samples carry:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: from django
:end-before: class GrainSizeMeasurement
```

Import fields from `fairdm.db.models` instead of `django.db.models`. It holds every field Django has, and adds [fields for quantities with units and for dates known only in part](../reference/model-fields.md). `depth` is stored in metres and comes back as a quantity, so the portal always shows it with its unit. `collected_on` takes a year, a year and month, or a full date, so a sample collected some time in 1987 is recorded as exactly that.

A sample type is an ordinary Django model, so it gets a migration like any other:

```bash
python manage.py makemigrations sediments
python manage.py migrate
```

## What every sample has

A type declares only what is particular to it, because it inherits everything samples share. Every sample already has:

- a `name`, an `image`, `keywords` and `tags`
- `dataset`, the dataset the sample belongs to
- `local_id`, the identifier your lab gives it
- `status`, such as whether the specimen is still held
- `location`, `location_elevation` and `location_uncertainty`
- descriptions, dates, identifiers, contributors and links to related samples

The [sample model reference](../../framework/reference/data-model/sample.md) lists each one with its options.

:::{admonition} Names a type can't reuse
:class: warning

A type can't declare a field with the name of one it inherits. Django refuses the model when the portal starts, with an error that names the field that clashes.
:::

## A measurement type

A measurement type subclasses `Measurement` and records the result of one kind of analysis. Add one for each method your community reports, such as a grain size analysis or an XRF run:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:pyobject: GrainSizeMeasurement
```

Every measurement already has a `sample`, the sample it was made on, and a `dataset`, the dataset it is published in. The two can differ. A grain size run published in this year's dataset can be made on a sample collected for an older one. Like a sample, a measurement also has a name, an image, a location and the rest of the shared fields listed in the [measurement model reference](../../framework/reference/data-model/measurement.md).

## How a result is shown

Name the result `value` and its uncertainty `uncertainty`, and the portal shows the result for you. A grain size of 48.25 micrometres with an uncertainty of 0.5 reads like this on the measurement's page and wherever the portal writes the measurement as text, `str(measurement)` included:

```text
48.25 ± 0.50 μm
```

The type writes no formatting code, so every measurement in every portal reads the same way. What the portal shows depends on what the type declares and what the record holds:

- **`value` and `uncertainty` are both set.** The result is the value with its uncertainty, to two decimals and with the unit's symbol. Declare both as [quantity fields](../reference/model-fields.md#quantity-fields) in the same units to get it.
- **Only `value` is set.** The result is the value alone. So is an uncertainty that can't be applied, such as a negative one, so the record's page still opens and the mistake can be fixed.
- **`value` is a plain number.** The result is the number as it is, because only a quantity carries a "±".
- **The type has no `value`.** The result is the measurement's name. A microscopy image, for example, has no single figure to report.
- **`value` is empty on a record.** The measurement is shown by its name, or by its portal ID when it has none.

:::{admonition} One headline result
:class: note

`value` holds one figure. A type with several results, such as a spectrum with several peak heights, records them as ordinary fields and names the headline one `value`, or none at all. Its page can then show the others, as [a page of its own](#a-page-of-its-own) describes.
:::

## Registering the types

The portal builds nothing for a type until it is registered. Registration goes in the app's `config.py`, which FairDM reads when the portal starts:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```

`fields` names the fields the type's form, table, filters, API and admin page use. Starting from the base configuration's list keeps the fields every sample or measurement shares, and the [model configuration reference](../../framework/reference/registering-types/model-configuration.md) has every other option. A mistake in a registration, such as registering `Sample` itself, stops the portal at start-up with an error that says what is wrong.

To check that the portal knows a type, ask the registry:

```bash
python manage.py shell -c "from fairdm.registry import registry; print(registry.is_registered('sediments.sedimentsample'))"
```

The command prints `True`.

## How types are stored

Each type has a table of its own, joined to one base table that holds everything samples share. A sediment sample's name, dataset and location are in the base table. Its core number, depth and collection date are in the sediment sample table, which points back at the base row:

```{mermaid}
erDiagram
    Sample ||--o| SedimentSample : "is a"
    Measurement ||--o| GrainSizeMeasurement : "is a"
```

FairDM uses [django-polymorphic](https://django-polymorphic.readthedocs.io/) for this, which builds on Django's multi-table inheritance. You can ask for records at either level:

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

:::{admonition} The base models can't be saved
:class: warning

`Sample` and `Measurement` are never records in their own right, only the shared part of a type. Saving one raises a validation error, whether it comes from a form, the admin, a fixture or a factory. Every record in a portal belongs to a registered type.
:::

Projects and datasets don't work this way. They have one shape in every portal, which is part of what lets one portal's data be read by another.

## A page of its own

Every sample opens on a shared overview page that shows only the fields all samples have. To show a sediment sample's core number, depth and collection date, add a template named after the type:

```{literalinclude} ../example/sediments/templates/sediments/sedimentsample_overview.html
:language: django
:caption: sediments/templates/sediments/sedimentsample_overview.html
```

The template's name is `<app_label>/<model_name>_overview.html`, in lowercase, and there is nothing to register. A sample type's page extends `sample/sample_overview.html`, and a measurement type's extends `measurement/measurement_overview.html`. In the template, `sample` or `measurement` is the record as its own type, so its fields are there to show. Every block you leave alone keeps the shared content, such as the history, the side column and the citation. The [overview page blocks](../../framework/reference/record-pages/overview-page-blocks.md) are listed with what each one shows.

A measurement type with a `value` has its result shown along the foot of the page's header with no template at all. A type that records its result another way fills the `overview.result` block with [`c-overview.result`](../../framework/reference/site-pages-and-appearance/components.md#c-overviewresult):

```django
{% block overview.result %}
  <c-overview.result label="Concentration" value="{{ measurement.concentration_ppm }}" unit="ppm" />
{% endblock overview.result %}
```

A type that subclasses another type uses its parent's page until it has a template of its own. A type with no template anywhere in its line uses the shared page.
