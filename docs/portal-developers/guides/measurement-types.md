# Measurement types

A measurement type is a Django model with the fields of one kind of analysis on a sample. Name its result `value`, and the portal shows the result the same way on every page.

A portal records what was measured as well as what was collected. A sediment core portal records the grain size of each sample, and might add a type for each other method its community reports, such as an XRF run or a radiocarbon date. This guide builds that portal's grain size measurement, in the same `sediments` app as the [sediment sample type](sample-types.md).

## A measurement type

A measurement type subclasses `Measurement` and adds the fields of its analysis:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:pyobject: GrainSizeMeasurement
```

`Measurement` comes from `fairdm.core.measurement.models`, and the fields from `fairdm.db.models`, which adds [quantity fields](../reference/model-fields.md#quantity-fields) to Django's own. Create the migration as for any model:

```bash
python manage.py makemigrations sediments
python manage.py migrate
```

## What every measurement has

Every measurement already has a `sample`, the sample it was made on, and a `dataset`, the dataset it is published in. The two can differ. A grain size run published in this year's dataset can be made on a sample collected for an older one. A measurement's `sample` can be a sample of any type, so a grain size measurement made on a water sample is as valid as one made on a sediment sample.

A measurement also has a name, an image, a `local_id`, a location and the descriptions, dates, identifiers and contributors every record has. The [measurement model reference](../../framework/reference/data-model/measurement.md) lists each one with its options. As with samples, a type can't declare a field with the name of one it inherits.

## How a result is shown

Name the result `value` and its uncertainty `uncertainty`, and the portal shows the result for you. A grain size of 48.25 micrometres with an uncertainty of 0.5 reads like this on the measurement's page and wherever the portal writes the measurement as text, `str(measurement)` included:

```text
48.25 ± 0.50 μm
```

The type writes no formatting code, so every measurement in every portal reads the same way. What the portal shows depends on what the type declares and what the record holds:

- **`value` and `uncertainty` are both set.** The result is the value with its uncertainty, to two decimals and with the unit's symbol. Declare both as quantity fields in the same units to get it.
- **Only `value` is set.** The result is the value alone. So is an uncertainty that can't be applied, such as a negative one, so the record's page still opens and the mistake can be fixed.
- **`value` is a plain number.** The result is the number as it is, because only a quantity carries a "±".
- **The type has no `value`.** The result is the measurement's name. A microscopy image, for example, has no single figure to report.
- **`value` is empty on a record.** The measurement is shown by its name, or by its portal ID when it has none.

:::{admonition} One headline result
:class: note

`value` holds one figure. A type with several results, such as a spectrum with several peak heights, records them as ordinary fields and names the headline one `value`, or none at all. Its page can then show the others, as [a page of its own](#a-page-of-its-own) describes.
:::

## Registering the type

A measurement type is registered in the app's `config.py`, beside the app's sample types:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:pyobject: GrainSizeMeasurementConfig
```

`BaseMeasurementConfiguration` comes from `fairdm.core.measurement.config`. Starting from its `fields` keeps the name, sample and dataset that every measurement form, table and API response needs, and the [model configuration reference](../../framework/reference/registering-types/model-configuration.md) has every other option. The portal checks the registration when it starts, and `registry.is_registered('sediments.grainsizemeasurement')` returns `True` once it is read.

Measurements are stored as samples are, in a table for each type joined to one base table, as the [sample types guide explains](sample-types.md#how-types-are-stored). `Measurement.objects.all()` returns every measurement, each as its own type, and `GrainSizeMeasurement.objects.all()` only grain size measurements.

## A page of its own

Every measurement opens on a shared overview page. A type with a `value` has its result shown along the foot of the page's header with no template at all. To show more, add a template named `<app_label>/<model_name>_overview.html` that extends `measurement/measurement_overview.html`, as a [sample type's page](sample-types.md#a-page-of-its-own) does. In it, `measurement` is the record as its own type.

A type that records its result another way fills the `overview.result` block with [`c-overview.result`](../../framework/reference/site-pages-and-appearance/components.md#c-overviewresult):

```django
{% extends "measurement/measurement_overview.html" %}

{% block overview.result %}
  <c-overview.result label="Concentration" value="{{ measurement.concentration_ppm }}" unit="ppm" />
{% endblock overview.result %}
```

The other blocks are listed in the [overview page blocks reference](../../framework/reference/record-pages/overview-page-blocks.md), with what each one shows.
