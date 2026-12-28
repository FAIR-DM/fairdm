# 3. Add a measurement type

A measurement type records the result of one kind of analysis made on a sample.

This part adds `GrainSizeMeasurement`, the median size of the grains in a sediment sample, in the same two files as the sample type. It builds on the type you registered in [part 2](2-describe-a-sample-type.md), and it ends with the new type beside it on the home page.

## Describe the measurement

Open `sediments/models.py` and replace everything in it with these lines. The sediment sample is unchanged, and the grain size measurement follows it.

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
```

`GrainSizeMeasurement` builds on FairDM's `Measurement`, so every grain size measurement already has a name, a sample, a dataset and the other fields of the [measurement model](../reference/measurement.md). FairDM shows a measurement's result from [the fields named `value` and `uncertainty`](../guides/measurement-types.md#how-a-result-is-shown). Both are quantities in micrometres, so the portal shows `48.25 μm` and never a bare number.

## Register the measurement type

Open `sediments/config.py` and replace everything in it with these lines. The sediment sample's registration is unchanged, and the grain size measurement's follows it.

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:lines: 1-4,8,11-29,31-42
```

## Create the table

1. Describe the new table in a migration.

   ```bash
   docker compose exec django python manage.py makemigrations sediments
   ```

   The command ends with `sediments/migrations/0003_grainsizemeasurement.py` and `+ Create model GrainSizeMeasurement`.

2. Apply the migration.

   ```bash
   docker compose exec django python manage.py migrate
   ```

   The command ends with `Applying sediments.0003_grainsizemeasurement... OK`.

3. Restart the portal.

   ```bash
   docker compose restart django
   ```

4. Open <http://localhost:8000>, and reload it after a minute if it does not open at first.

Under **Samples and measurements**, the home page lists **Sediment samples** under **Samples** and **Grain size measurements** under **Measurements**.

```{image} images/3-home-grain-size.png
:alt: The Samples and measurements section of the home page, listing Sediment samples under Samples and Grain size measurements under Measurements.
:width: 100%
```
