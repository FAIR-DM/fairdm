# 2. Describe a sample type

A sample type is a short Python class that lists what your community records about one kind of physical sample.

This part replaces the template's `RockSample` with `SedimentSample`, a slice cut from a sediment core, and gives it a controlled list of textures. It builds on the portal you started in [part 1](1-create-your-portal.md), and it ends with the new type on the portal's home page.

## Describe the sample

Open `sediments/models.py` and replace everything in it with these lines:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:lines: 1-3,5-40
```

`SedimentSample` builds on FairDM's `Sample`, so every sediment sample already has a name, a dataset, a location and the other fields of the [sample model](../reference/sample.md). The four fields under it hold what your community records. `core_number` names the core the sample was cut from, `depth` is a quantity in metres, `collected_on` takes a year, a month or a full date, and `texture` takes one term from a vocabulary. Each one is a [model field](../reference/model-fields.md).

## Add the texture vocabulary

A vocabulary is a published list of terms, so that two samples described as silt mean the same thing. Create a folder named `vocabularies`, and a file in it named `sediment-texture.ttl`, with this content:

```{literalinclude} ../example/vocabularies/sediment-texture.ttl
:language: turtle
:caption: vocabularies/sediment-texture.ttl
```

Tell the portal where the file is. Open `config/settings.py` and replace everything in it with these lines:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: import fairdm
:end-before: PORTAL_DESCRIPTION
```

The portal reads the file when you load vocabularies, and the [fields guide](../guides/fields.md#terms-from-a-vocabulary) shows how to use a vocabulary that is published online.

## Register the type

Replace everything in `sediments/config.py` with these lines:

```{literalinclude} ../example/steps/2-describe-a-sample-type/config.py
:language: python
:caption: sediments/config.py
```

FairDM reads `config.py` in every app when the portal starts, and `fields` names the fields its generated pages use. `search_fields` and `table_fields` choose what a search matches and which columns a listing shows, two of the [options a registration takes](../reference/model-configuration.md).

## Create the table

1. Describe the change to the database in a migration, a file the portal uses to change its tables.

   ```bash
   docker compose exec django python manage.py makemigrations sediments
   ```

   The command names the migration it wrote, `sediments/migrations/0002_remove_rocksample_sample_ptr_sedimentsample_and_more.py`. Under the name it lists `+ Create model SedimentSample` and, because the new class replaces the starter types, `- Delete model DensityMeasurement` and `- Delete model RockSample`.

2. Apply the migration, and load the new vocabulary.

   ```bash
   docker compose exec django python manage.py migrate
   docker compose exec django python manage.py sync_vocabularies
   ```

   The first command ends with `Applying sediments.0002_remove_rocksample_sample_ptr_sedimentsample_and_more... OK`. The second prints `sediment-texture` first, and under it `5 records created.`

3. Restart the portal, so that it reads the new files.

   ```bash
   docker compose restart django
   ```

4. Open <http://localhost:8000>, and reload it after a minute if it does not open at first.

Under **Samples**, the home page now lists **Sediment samples**, described as `A slice of a sediment core, cut at a recorded depth.` The starter types are gone.

```{image} images/2-home-sediment-sample.png
:alt: The Samples and measurements section of the home page, listing Sediment samples under Samples, described as A slice of a sediment core, cut at a recorded depth.
:width: 100%
```
