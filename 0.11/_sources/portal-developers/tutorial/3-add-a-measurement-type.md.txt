# Add a measurement type

A measurement type records the result of one kind of analysis made on a sample. You add it the same way as the sample type, in the same two files.

## Describe the measurement

1. Open `rocks/models.py` and replace everything in it with these lines. The rock sample is unchanged, and the density measurement follows it.

   ```python
   from fairdm.core.measurement.models import Measurement
   from fairdm.core.sample.models import Sample
   from fairdm.db import models


   class RockSample(Sample):
       rock_type = models.CharField(max_length=100)
       collection_date = models.DateField()
       weight_grams = models.FloatField(null=True, blank=True)

       class Meta:
           verbose_name = "Rock Sample"
           verbose_name_plural = "Rock Samples"


   class DensityMeasurement(Measurement):
       value = models.FloatField(help_text="Density in grams per cubic centimetre.")
       uncertainty = models.FloatField(null=True, blank=True)
       method = models.CharField(max_length=200, blank=True)

       class Meta:
           verbose_name = "Density Measurement"
           verbose_name_plural = "Density Measurements"
   ```

   `DensityMeasurement` builds on FairDM's `Measurement`, so every density measurement already has a name, a sample, a dataset and the other fields of the [measurement model](../../framework/reference/data-model/measurement.md). FairDM shows a measurement's result from [the fields named `value` and `uncertainty`](../../framework/explanation/how-a-measurement-reports-its-value.md).

2. Describe the new table in a migration.

   ```bash
   docker compose run --rm django python manage.py makemigrations rocks
   ```

   The command ends with `+ Create model DensityMeasurement`.

3. Create the table.

   ```bash
   docker compose run --rm django python manage.py migrate
   ```

   The command ends with `Applying rocks.0002_densitymeasurement... OK`.

## Register the measurement type

1. Open `rocks/config.py` and replace everything in it with these lines. The rock sample's registration is unchanged, and the density measurement's follows it.

   ```python
   from fairdm.core.measurement.config import BaseMeasurementConfiguration
   from fairdm.core.sample.config import BaseSampleConfiguration
   from fairdm.registry import register

   from .models import DensityMeasurement, RockSample


   @register
   class RockSampleConfig(BaseSampleConfiguration):
       model = RockSample
       fields = [
           *BaseSampleConfiguration.fields,
           "rock_type",
           "collection_date",
           "weight_grams",
       ]


   @register
   class DensityMeasurementConfig(BaseMeasurementConfiguration):
       model = DensityMeasurement
       fields = [
           *BaseMeasurementConfiguration.fields,
           "value",
           "uncertainty",
           "method",
       ]
   ```

2. Restart the portal.

   ```bash
   docker compose restart django
   ```

3. Open <http://localhost:8000>, and reload it after a minute if it does not open at first.

Under **Samples and measurements**, the home page lists **Rock Samples** under **Samples** and **Density Measurements** under **Measurements**.
