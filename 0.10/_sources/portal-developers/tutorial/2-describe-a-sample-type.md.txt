# Describe a sample type

A sample type is a short Python class that lists what your community records about one kind of physical sample. Once you register it, your portal lists it on the home page and builds its pages, forms and API around it.

## Create the app

1. Create an app named `rocks`, a folder that holds the Python files for your own types.

   ```bash
   docker compose run --rm django django-admin startapp rocks
   ```

   A `rocks` folder appears, holding `models.py` and a few other files.

2. Open `config/settings.py` and replace everything in it with these lines, which add `rocks` to the portal.

   ```python
   """Settings for yourportal."""

   import fairdm

   fairdm.setup(apps=["rocks"])
   ```

## Describe the sample

1. Open `rocks/models.py` and replace everything in it with these lines.

   ```python
   from fairdm.core.sample.models import Sample
   from fairdm.db import models


   class RockSample(Sample):
       rock_type = models.CharField(max_length=100)
       collection_date = models.DateField()
       weight_grams = models.FloatField(null=True, blank=True)

       class Meta:
           verbose_name = "Rock Sample"
           verbose_name_plural = "Rock Samples"
   ```

   `RockSample` builds on FairDM's `Sample`, so every rock sample already has a name, a dataset, a location and the other fields of the [sample model](../../framework/reference/data-model/sample.md). The three lines under it add the fields your community records, each one a [model field](../../framework/reference/data-model/model-fields.md).

2. Describe the new table in a migration, a file the portal uses to change its database.

   ```bash
   docker compose run --rm django python manage.py makemigrations rocks
   ```

   The command ends with `+ Create model RockSample`.

3. Create the table.

   ```bash
   docker compose run --rm django python manage.py migrate
   ```

   The command ends with `Applying rocks.0001_initial... OK`.

## Register the sample type

1. Create a file named `rocks/config.py`, with this content.

   ```python
   from fairdm.core.sample.config import BaseSampleConfiguration
   from fairdm.registry import register

   from .models import RockSample


   @register
   class RockSampleConfig(BaseSampleConfiguration):
       model = RockSample
       fields = [
           *BaseSampleConfiguration.fields,
           "rock_type",
           "collection_date",
           "weight_grams",
       ]
   ```

   FairDM reads `config.py` in every app when the portal starts, and `fields` names the fields its generated pages use. Every option is described in [Model configuration](../../framework/reference/registering-types/model-configuration.md).

2. Restart the portal, so that it reads the new file.

   ```bash
   docker compose restart django
   ```

3. Open <http://localhost:8000>, and reload it after a minute if it does not open at first.

The home page now has a section headed **Samples and measurements**. Under **Samples** it lists **Rock Samples**, with a dash beside it because the portal holds no rock samples yet.
