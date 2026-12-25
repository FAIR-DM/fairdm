# Fields

A type's fields decide what the portal can record, check and search about a sample or measurement. FairDM adds fields for quantities, dates known only in part, terms from a published list and places.

This guide builds on the [sample types guide](sample-types.md), and adds to its sediment sample the fields a community expects to agree on: depths with units, collection dates as precise as anyone knows them, a texture from a shared list and a location on the map. Every field here is declared like any other Django field, and the portal's forms, tables, filters and API handle each one without further code.

## Numbers with units

A depth of 1.2 means nothing without its unit. A quantity field stores the number in the units you name and gives it back as a [pint](https://pint.readthedocs.io/) quantity:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: depth = models.QuantityField
:end-before: collected_on =
:dedent: 4
```

The value is stored in metres. A value given in another unit is converted when it is saved, and a plain number is taken to be in metres. The form shows a number box with a unit list beside it. Pass `unit_choices`, such as `["centimeter", "foot"]`, to offer more units there:

```python
from quantityfield.units import ureg

sample.depth = 120 * ureg.centimeter
sample.save()
sample.refresh_from_db()
sample.depth  # 1.2 meter
```

Validators such as `MinValueValidator(0)` compare the number in the base units. The API returns `{"value": 1.2, "unit": "meter"}`. The grain size measurement uses a decimal quantity field, and FairDM has [five quantity fields](../reference/model-fields.md#quantity-fields) in all, for floats, decimals and integers.

## Dates known in part

Field records often hold "1987" or "June 1987" and nothing more. A `PartialDateField` stores a date at the precision it was given:

```python
sample.collected_on = "1987"        # a year
sample.collected_on = "1987-06"     # a year and month
sample.collected_on = "1987-06-14"  # a full date
```

Nothing is stored that was not entered, so a year never turns into the first of January. The value reads back as a `PartialDate` with its `year`, `month`, `day` and `precision`, and filters take the same strings, as in `SedimentSample.objects.filter(collected_on__gte="1990")`. A `datetime.date` is refused, so give a string or a `PartialDate`.

## Terms from a vocabulary

Free text lets one team write "clay", another "Clay" and a third "argillaceous". A `ConceptField` limits a field to the terms of a published vocabulary, a SKOS concept scheme, so every sample describes its texture with the same words:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: texture = ConceptField
:end-before: class Meta
:dedent: 4
```

`vocabulary` is the address of the concept scheme, defined once at the top of the module:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: SEDIMENT_TEXTURE =
:end-at: SEDIMENT_TEXTURE =
```

The column stores the term's address, and a term that a sample holds can't be deleted. `related_name="+"` leaves the vocabulary's terms without a link back to the samples that use them. Leave out `null=True` and `blank=True` to make the field required.

### Loading the vocabulary

The terms themselves live in the database. Keep a copy of the vocabulary with the portal, so a deploy never depends on another server, and declare it in the portal's settings by a name of your choosing:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: CONTROLLED_VOCABULARIES
```

The file is SKOS in Turtle, RDF/XML or JSON-LD. Each term has an address under the scheme's and a label:

```{literalinclude} ../example/vocabularies/sediment-texture.ttl
:language: turtle
:caption: vocabularies/sediment-texture.ttl
:start-at: ":clay"
:end-before: ":silt"
```

Then create the migration and load the terms:

```bash
docker compose exec django python manage.py makemigrations sediments
docker compose exec django python manage.py migrate
docker compose exec django python manage.py sync_vocabularies
```

The migration records the vocabulary's address and nothing about where it is read from, so moving the file needs no migration. A vocabulary that no setting declares is fetched from its address. To take up a new release, replace the file and run `sync_vocabularies` again.

### Reading a term

The form shows a search box that offers the terms by name, and `full_clean()` refuses a term from any other vocabulary. In code, set a term by its address, and read its address or its label back:

```python
from sediments.models import SEDIMENT_TEXTURE, SedimentSample

sample = SedimentSample.objects.first()
sample.texture_id = f"{SEDIMENT_TEXTURE}/clay"
sample.save()

sample.get_texture_uri()    # "https://vocab.example.org/sediment-texture/clay"
sample.get_texture_label()  # "Clay"

SedimentSample.objects.filter(texture=f"{SEDIMENT_TEXTURE}/clay")
```

To offer only some of the terms, pass `collection` with the address of one of the vocabulary's collections, or `branch` with the address of a term to offer it and every term below it. A field that holds several terms is a [`MultiConceptField`](../reference/model-fields.md#multiconceptfield).

:::{admonition} A vocabulary needs an address you control
:class: note

Use a vocabulary your community already publishes where one exists. If you write one yourself, give it an address you control. Every sample stores its term by that address, so it has to stay the same for as long as the data does.
:::

## A place on the map

Every sample and measurement already has a location, so there is no field to add. `location` is a point in WGS 84, `location_elevation` is in metres above mean sea level, and `location_uncertainty` is the radius in metres within which the true place lies. Set them in code with the longitude first:

```python
from django.contrib.gis.geos import Point

sample.location = Point(8.4115, 49.0094, srid=4326)
sample.location_elevation = 112
sample.location_uncertainty = 5
sample.save()
```

All three are optional, but the database refuses an elevation or an uncertainty without a point, and a negative uncertainty. `BaseSampleConfiguration.fields` includes `location`, so the sediment sample's form already shows a location input with a latitude, a longitude, an elevation and an uncertainty. The input is FairDM's [location input](../../framework/reference/location.md), which reads signed decimal degrees and refuses anything else with a message.

Each record keeps its own copy of where it is. Two samples taken at the same coordinates hold a point each, so correcting one never moves the other. A borehole or a station that is a thing in its own right is a sample of its own, with the samples cut from it as its children. FairDM keeps [a location as a value on each record](../../adr/0032-a-location-is-a-value-on-each-record.md) and has no shared location rows, which would group records by matching numbers rather than by site.

### Where a measurement is

Most measurements are made where their sample was taken. A measurement with no location of its own takes its sample's on its page, in the lookups and in a dataset's coverage. To let a measurement type record its own, such as a reading taken in the field some way from the core, add `location` to its configuration's `fields`:

```python
from fairdm.core.measurement.config import BaseMeasurementConfiguration

fields = [*BaseMeasurementConfiguration.fields, "location", "method", "value"]
```

:::{admonition} A sample's location stays private
:class: warning

A measurement takes its sample's location only for a viewer who may open the sample. For anyone else, a measurement with no location of its own has none, so a public measurement never gives away where an unpublished sample was taken. The REST API returns only a measurement's own location.
:::

### Finding records by place

Samples and measurements can be found inside a box, within a distance or nearest a point. Distances are measured on the ground, and each lookup uses a spatial index:

```python
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from sediments.models import GrainSizeMeasurement, SedimentSample

site = Point(8.4037, 49.0069, srid=4326)
SedimentSample.objects.within_distance(site, D(km=5))
SedimentSample.objects.inside((8.0, 47.0, 9.0, 48.0))  # west, south, east, north
GrainSizeMeasurement.objects.nearest(site, user=request.user)
```

A measurement lookup takes the viewer, because which measurements have a location depends on who is asking. To search a box that [crosses the 180th meridian](../../framework/guides/locations.md#finding-records-by-place), give `inside` a `west` greater than its `east`.
