# FS-017: Locations and maps

**Serves**: G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G9 (Records in the core model can be searched, sorted and filtered from the portal), G10 (Data and metadata are reachable by machines through a documented API), G11 (Round-trip import and export of tabular data), G12 (Private and public data sit side by side, controlled per object)

A location says where on the Earth a record is. Every sample and every measurement holds its own: a point in WGS 84, an optional elevation and an optional uncertainty, entered as signed decimal degrees and never shared with another record. An organisation holds a plain point, and a person holds none. A measurement with no location of its own is where its sample is, but only for someone who may open the sample. A developer asks the database which samples, measurements or organisations lie inside an area, within a distance of a point or nearest a point, and for the area a dataset's or a project's records cover, each combined with what a viewer may see. A researcher types a location on a sample's or a measurement's form, sends it in and gets it back in the location columns of a spreadsheet, and a program reads it from the API as GeoJSON. On a project's or a dataset's page, a reader sees on one map where every sample they may open was taken, opens any of them from it, and learns the same counts and the area covered as text without the map.

## User stories

### US-1 — A developer relies on what a location holds — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a sample or a measurement, **When** its location is read, **Then** it is three fields: `location`, a point in WGS 84, `location_elevation`, in metres above mean sea level and negative below it, and `location_uncertainty`, the distance in metres from the point within which the true place lies. Each is optional, and each is stored as it was given, without rounding.
2. **Given** a sample or a measurement, **When** it is saved with a negative uncertainty, or with an elevation or an uncertainty and no point, **Then** the database refuses it.
3. **Given** two samples at the same coordinates, **When** one sample's location is changed or cleared, or the sample is deleted, **Then** the other sample's location is unchanged, because no location is shared.
4. **Given** an organisation, **When** its location is read, **Then** it is a plain point in WGS 84 with no elevation and no uncertainty. **Given** a person, **Then** they hold no location of their own, and `as_geojson()` places them at their primary affiliation's organisation's point, or nowhere when that organisation has none.
5. **Given** a sample or a measurement with a location, **When** it is deleted, **Then** its location goes with it and nothing else refers to it.
6. **Given** the address `/location/<lon>/<lat>/`, **When** it is opened, **Then** the portal answers "not found": a location has no page of its own.

### US-2 — A developer finds records by where they are — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer writing a page or a report asks the database for the samples, measurements or organisations inside an area, within a distance of a point or nearest a point, and combines each with any other filter. None of it loads every location into Python.

**Acceptance scenarios**

1. **Given** samples inside and outside a box, or a polygon, **When** a developer asks for the samples `inside()` it, **Then** they get exactly those inside, and a point on the edge counts as inside.
2. **Given** samples at known distances from a point, **When** a developer asks for those `within_distance()` of it in metres or kilometres, **Then** they get exactly those within it, measured along the Earth's surface, so a lookup at high latitude is as accurate as one at the equator.
3. **Given** samples at known distances from a point, **When** a developer asks for them `nearest()` it, **Then** they come back nearest first, each carrying its distance, and a sample with no location comes last.
4. **Given** organisations inside and outside an area, **When** a developer asks the same three questions of organisations, **Then** they get the same answers from the organisations' points.
5. **Given** a measurement with no location of its own whose sample lies in an area, **When** a developer asks for the measurements inside the area for a viewer who may open the sample, **Then** the measurement is included. **Given** a measurement whose own location lies outside an area that holds its sample, **Then** it is not included.
6. **Given** any of these lookups, **When** it is combined with `visible_to()` for a viewer, in either order, **Then** the result holds only records in the area that the viewer may open, and no measurement placed there only by a sample the viewer may not open.
7. **Given** a portal holding many located samples, **When** an area or distance lookup runs, **Then** the database reads a spatial index rather than every row.

### US-3 — A developer reads where a measurement is, for a viewer — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A measurement is usually made where its sample was taken, so it records a location of its own only when it was made somewhere else.

**Acceptance scenarios**

1. **Given** a measurement with a location of its own, **When** `effective_location_for(user)` is read, **Then** it gives the measurement's point, elevation and uncertainty with the source "own", for any viewer, without reading the sample.
2. **Given** a measurement with no location of its own whose sample has one, **When** it is read for a viewer who may open the sample, **Then** it gives the sample's point, elevation and uncertainty with the source "sample".
3. **Given** the same measurement, **When** it is read for a viewer who may not open the sample, **Then** it gives no location.
4. **Given** measurements read with `with_effective_location(user)`, **When** each is read, **Then** it carries `effective_location` by the same rule.
5. **Given** a measurement with a location of its own, **When** its sample's location changes, **Then** the measurement's location is unchanged.

### US-4 — A developer asks for the area a dataset's or a project's records cover — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a dataset whose samples and measurements have locations, **When** a developer asks for its `spatial_coverage(user)`, **Then** they get the smallest box holding the samples' locations and the measurements' locations for that viewer, counting only records the viewer may see, and none when none of them is located.
2. **Given** a dataset whose locations lie on both sides of the 180th meridian and close to it, **When** its coverage is read, **Then** the box spans the meridian, its western bound east of its eastern one, and not the rest of the globe.
3. **Given** a dataset with a single located record, or with every location at one place, **When** its coverage is read, **Then** it is a box of no width at that point.
4. **Given** a project, **When** a developer asks for its `spatial_coverage(user)`, **Then** they get the box holding the located records the viewer may see in the project's datasets that the viewer may open: the public ones and those they hold a level on.
5. **Given** a measurement placed only by a sample the viewer may not open, **When** the coverage is read for that viewer, **Then** it adds nothing to the box.

### US-5 — A developer gives a registered type a location, or leaves it out — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a sample or measurement type whose registration lists `location` among its fields, **When** its form is generated, **Then** the form has the location input: a latitude, a longitude, an elevation and an uncertainty. **When** its spreadsheet columns are built, **Then** they include latitude, longitude, elevation and uncertainty (FS-018).
2. **Given** a type whose registration leaves `location` out, **When** its form and columns are generated, **Then** it has no location input and no location columns, and each of its records still has a location, empty.
3. **Given** a sample type that declares no field list of its own, **When** its components are generated, **Then** it has the location input, because the base sample configuration lists `location`. **Given** a measurement type that declares none, **Then** it has none, because the base measurement configuration does not list it.
4. **Given** a form of the developer's own over a model with a location, **When** it mixes in `LocationFormMixin`, **Then** the form shows the location input, saves the point, elevation and uncertainty to the record, and opens again on the stored values.

### US-6 — A user records where a sample was taken — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A researcher types the coordinates from their field notebook as signed decimal degrees in WGS 84, as a GPS receiver records them, south and west negative. Where the notebook uses a projected system or degrees, minutes and seconds, they convert it first.

**Acceptance scenarios**

1. **Given** a sample form, **When** the researcher enters a latitude and a longitude in decimal degrees, **Then** the sample is saved with that point in WGS 84. **When** either is negative, **Then** the point lies south or west of the origin.
2. **Given** a sample form, **When** it is opened, **Then** it asks for a latitude and a longitude in decimal degrees, WGS 84, and offers no choice of reference system or notation.
3. **Given** a sample form, **When** the researcher enters an elevation or an uncertainty, **Then** the sample is saved with each one given and without the one not given.
4. **Given** a latitude beyond 90 degrees, a longitude beyond 180, a value that is not a decimal number, one coordinate without the other, or a negative uncertainty, **When** the form is submitted, **Then** it is refused, says which value is wrong, and nothing is saved. Projected coordinates, such as an easting and a northing in metres, are refused as out of range.
5. **Given** an elevation or an uncertainty with no coordinates, **When** the form is submitted, **Then** it is refused and nothing is saved.
6. **Given** two samples at the same coordinates, **When** the researcher changes one sample's location, **Then** the other's is unchanged.
7. **Given** a sample with a location, **When** the researcher clears both coordinates and saves, **Then** the sample has no location, and its elevation and uncertainty are cleared with it.
8. **Given** a sample with a location, **When** its form is opened again, **Then** it holds the stored location in decimal degrees.
9. **Given** a sample with a location, **When** its page is opened, **Then** its location panel maps the point and gives the latitude and longitude to five decimal places, and the elevation and uncertainty where they are recorded (FS-013).
10. **Given** a list of samples, **When** its rows are read, **Then** each gives its latitude as the latitude and its longitude as the longitude, to five decimal places, and a sample with no location is still listed.

### US-7 — A user records where a measurement was made — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A reading taken in the field at a site some distance from the core it belongs to is recorded where it was made. Most measurements never need a location of their own.

**Acceptance scenarios**

1. **Given** a measurement form of a type that lists `location`, **When** the researcher enters a location, **Then** the measurement is saved with it, checked as a sample's is, and its sample's location is left alone.
2. **Given** a measurement with a location of its own, **When** its page is opened, **Then** the location panel is titled as where it was measured and maps the measurement's location.
3. **Given** a measurement with no location of its own whose sample has one and may be opened by the viewer, **When** its page is opened, **Then** the panel is titled as where the sample was taken and maps the sample's location.
4. **Given** a measurement with no location of its own whose sample the viewer may not open, **When** its page is opened, **Then** no location is shown, and the panel says why (FS-014).
5. **Given** a list of measurements, **When** its rows are read, **Then** each gives the measurement's own latitude and longitude, else its sample's for a viewer who may open the sample, else none.

### US-8 — A user places an organisation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A profile maintainer adds an organisation from ROR and it gets the coordinates ROR publishes for it. For one ROR does not know, or places wrongly, they type the point on the organisation's form.

**Acceptance scenarios**

1. **Given** a ROR record with coordinates, **When** an organisation is created or updated from it, **Then** the organisation has that point. **Given** a ROR record with no coordinates, **Then** the organisation's point is left empty.
2. **Given** an organisation's form, **When** it is opened, **Then** it asks for a latitude and a longitude in decimal degrees, WGS 84, and for no elevation or uncertainty. **When** the maintainer enters them, **Then** the organisation is saved with that point.
3. **Given** two organisations at the same coordinates, **When** one is moved, **Then** the other is unchanged.
4. **Given** an organisation with a point, **When** the maintainer clears both coordinates, **Then** the point is removed. **When** the form is saved unchanged, **Then** the point stays where it was.
5. **Given** coordinates that cannot be read or are out of range, **When** the form is submitted, **Then** it is refused and nothing is stored.

### US-9 — A developer reads a record's location through the API — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer writing a harvester requests samples, measurements and organisations from the API and reads each location in a form a GIS reads.

**Acceptance scenarios**

1. **Given** a sample with a location, **When** it is returned, **Then** its `location` is a GeoJSON point with longitude, then latitude, in WGS 84.
2. **Given** a sample with an elevation, **When** it is returned, **Then** the point carries the elevation as its third coordinate. **Given** an uncertainty, **Then** `location_uncertainty` gives it in metres beside the point.
3. **Given** a sample with no location, **When** it is returned, alone or in a list, **Then** its location is empty.
4. **Given** a measurement with a location of its own, **When** it is returned, **Then** it carries that location. **Given** one with none of its own, **Then** its location is empty, whatever its sample holds.
5. **Given** an organisation with a point, **When** it is returned, **Then** it carries the point as a GeoJSON geometry with no elevation. **Given** one with none, **Then** its location is empty.
6. **Given** a person, **When** they are returned, **Then** the response carries no location of their own.
7. **Given** a request that creates or changes a sample or a measurement, **When** it carries a location, **Then** the stored location is left as it was: locations are read through the API and never written.

### US-10 — A user exports and imports locations with their samples and measurements — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A research group's data arrives as spreadsheets, and a location that cannot go in with its row has to be typed again by hand.

**Acceptance scenarios**

1. **Given** samples with locations, **When** they are exported, **Then** each row carries its latitude and longitude in decimal degrees, WGS 84, its elevation and its uncertainty, and a row without a location carries empty cells.
2. **Given** an exported file, **When** it is imported into a dataset, **Then** each record has the location it was exported with.
3. **Given** a file with a row whose coordinates are not decimal numbers, are out of range, or give one coordinate without the other, **When** it is imported, **Then** that row is reported with the value that is wrong, and it is not saved.
4. **Given** measurements with and without locations of their own, **When** they are exported, **Then** a row carries only the measurement's own location.
5. **Given** an export or an import, **When** it is read, **Then** a location is never a table of its own: it is columns of its record's row.

### US-11 — A user sees where a project's or a dataset's samples come from — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A reader of a project's or a dataset's page wants to know where its samples were taken. The page maps every sample they may open that has a location, and says how many are mapped and how many have none.

**Acceptance scenarios**

1. **Given** a dataset whose samples the viewer may open, some with a location and some without, **When** the viewer opens the dataset's page, **Then** its map shows one point for each located sample, and the panel gives the number mapped and the number with no location.
2. **Given** a project with several datasets the viewer may open, **When** the viewer opens the project's page, **Then** its map shows the located samples of all those datasets, and the panel gives the number mapped, the number of datasets they come from and the number with no location.
3. **Given** the same page, **When** its counts are read, **Then** the number mapped and the number with no location add up to the Samples figure the same viewer sees in the page's header.
4. **Given** a project with a dataset the viewer may not open, **When** the viewer opens the project's page, **Then** none of that dataset's samples is a point, none is counted and none widens the area the map opens on. **Given** a member of that dataset's team, **Then** its samples are on the map and in the counts.
5. **Given** a record whose samples are spread over an area, **When** the map opens, **Then** it shows the whole of the record's coverage for the viewer (US-4), and samples on both sides of the 180th meridian open on the narrow area spanning it.
6. **Given** a coverage that is a single spot or very small, **When** the map opens, **Then** it opens close in, but no closer than a fixed zoom that still shows the area around it.
7. **Given** a record with tens of thousands of located samples, **When** the reader opens its page, **Then** the page opens and reads in full before the map's samples have arrived, and the map then shows every one of them.
8. **Given** samples the viewer may open, none of which has a location, **When** the viewer opens the page, **Then** the panel says there is nothing to map yet and shows no map.
9. **Given** a record in which the viewer may open no sample, including a public dataset whose records are not released to them, **When** they open its page, **Then** the page shows no map panel.
10. **Given** a sample that moves or loses its location, **When** the page is next opened, **Then** the map and the counts follow.

### US-12 — A user opens a sample from the map — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** many samples close together, **When** the map is zoomed out, **Then** they are grouped into clusters, each saying how many samples it holds, and the clusters' numbers add up to the number mapped.
2. **Given** a cluster, **When** the reader selects it, **Then** the map zooms in until its samples separate.
3. **Given** a point, **When** the reader selects it, **Then** they see the sample's name, its type and its dataset, with a link that opens the sample's page.
4. **Given** several samples at exactly the same location, **When** the reader selects them, **Then** each of those samples is listed and each opens its page.
5. **Given** the map has opened, **When** the reader looks for the tile credits, **Then** they are closed behind an information control, and selecting it opens them.
6. **Given** the pointer over the map, **When** the reader scrolls with no modifier key held, **Then** the page scrolls and the map does not zoom. The map zooms with its own controls, a pinch, or a scroll with the platform's modifier key held.

### US-13 — A user learns what the sample map shows without using it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a reader using a screen reader, **When** they reach the map, **Then** it is announced with the number of samples it shows and the area they cover, and the panel offers a link to the record's samples list, which gives each sample's latitude and longitude.
2. **Given** a browser that runs no scripts, **When** the reader opens the page, **Then** the panel still gives the counts, the area covered and the link to the samples list.
3. **Given** a tile service that cannot be reached, or map samples that fail to load, **When** the page is read, **Then** the counts, the area covered and the link stay, and the page is otherwise unaffected.
4. **Given** a viewer who may not open the record, **When** they request the address the map loads its samples from, **Then** it answers "not found", as the record's page does.

## Behaviour

### Storing a location

- `Sample` (`fairdm/core/sample/models.py`) and `Measurement` (`fairdm/core/measurement/models.py`) each declare `location` (a GeoDjango `PointField`, SRID 4326, optional), `location_elevation` and `location_uncertainty` (`FloatField`s, optional). The names are prefixed so that a portal's own sample type can declare an `elevation` or a `depth` of its own. A location is a value on each record, never a row several records share (ADR 0032).
- Each model's own `Meta` lists `location_constraints()` and `geography_index()` (`fairdm/utils/location/db.py`): a check that an uncertainty is zero or more, a check that an elevation or an uncertainty needs a point, and a GiST index on the point cast to a geography (`sample_location_geog_idx`, `measurement_location_geog_idx`). They sit on the two concrete models, not a shared parent, so a type subclassing `Sample` without a `Meta` of its own inherits none.
- `Organization` (`fairdm/contrib/contributors/models.py`) has a plain `location` point with `lat` and `lon` properties and `organization_location_geog_idx`; a person has none. `Organization.as_geojson()` gives its point as a GeoJSON feature, and `Person.as_geojson()` gives their primary affiliation's organisation's point. How ROR and the editing page set an organisation's place, and when the weekly refresh may overwrite it, is FS-005's.
- Portals run on PostgreSQL with PostGIS (ADR 0031). The app `fairdm.contrib.location` stays installed holding only the migrations of the shared `Point` model it once had, because historical sample and contributor migrations depend on its label. `Point`, the location page at `/location/<lon>/<lat>/`, its plugin and the `FAIRDM_CRS`, `FAIRDM_X_COORD` and `FAIRDM_Y_COORD` settings are gone.

### Entering a location

- `LocationField` and `LocationWidget` (`fairdm/utils/location/forms.py`, template `location/widgets/location.html`) are a latitude and a longitude as number inputs, -90 to 90 and -180 to 180, in decimal degrees, WGS 84, and with `full=True` (the default) an elevation and an uncertainty of zero or more. The field cleans to a `Location` (point, elevation, uncertainty), or `None` when every input is empty, and refuses one coordinate without the other and an elevation or uncertainty with no coordinates. There is no reference-system choice and no other notation.
- `LocationFormMixin` gives a model form whose fields include `location` the full input in place of the model field's own, drops `location_elevation` and `location_uncertainty` from the form, opens on the stored values and writes the cleaned elevation and uncertainty to the instance. `SampleFormMixin` and `MeasurementFormMixin` include it, so a registered type's generated form has the input exactly when its configuration lists `location` (FS-015). `BaseSampleConfiguration` lists `location`; `BaseMeasurementConfiguration` does not.
- The organisation's editing form, `OrganizationProfileForm` in `fairdm/contrib/contributors/forms/profile.py` (FS-005), declares `location = LocationField(full=False, …)` and a `clean_location` that keeps the point. A second class of the same name in `forms/organization.py` does the same, and nothing in `fairdm/` uses it.

### A measurement's location

- A measurement's effective location is its own location where it has one, and otherwise its sample's, only for a viewer who may open the sample (ADR 0033). `MeasurementQuerySet.with_effective_location(user)` (`fairdm/core/measurement/managers.py`) annotates `effective_location` from a subquery on `Sample.objects.visible_to(user)`. `Measurement.effective_location_for(user)` returns an `EffectiveLocation` (point, elevation, uncertainty, source `"own"` or `"sample"`), answering from the instance with no query when the measurement has its own.
- The measurement's page reads it into its location panel (FS-014): "Where it was measured" for its own, "Where the sample was taken" for the sample's, and a sentence saying why there is no map when the sample has no location or may not be opened.

### Finding records by where they are

- `LocatedQuerySet` (`fairdm/utils/location/managers.py`) gives `inside(area)`, `within_distance(point, distance)` and `nearest(point)`. `SampleQuerySet` and `OrganizationQuerySet` mix it in. An area is a GEOS polygon or a `(west, south, east, north)` tuple, a tuple with west greater than east being a box across the 180th meridian; a point without a reference system is taken as WGS 84; a distance is a `D` measure or a number of metres. `inside` uses `coveredby`, so the edge counts; the distance lookups cast to a geography and measure on the spheroid; `nearest` annotates `distance` and puts records with no location last. The readers and the cast are static methods of `Spatial`.
- `MeasurementQuerySet.inside(area, user=None)`, `within_distance(point, distance, user=None)` and `nearest(point, user=None)` use the effective location for that viewer. The area and distance lookups filter on the union of two subqueries, measurements whose own location matches and measurements with none whose visible sample matches, so each reads its own spatial index. Every lookup returns a queryset that combines with `visible_to()` and any other filter.

### The area records cover

- `spatial_coverage(*querysets_and_fields)` (`fairdm/utils/location/coverage.py`) takes `(queryset, field)` pairs, the field naming a point column or annotation, aggregates `Extent` over each queryset twice, once with longitudes shifted to 0 to 360 by `ST_ShiftLongitude`, and keeps the narrower box. It returns a `Coverage` (west, south, east, north), with west greater than east for a box across the 180th meridian, or `None`.
- `Dataset.spatial_coverage(user=None)` counts the dataset's samples and measurements `visible_to(user)`, measurements by their effective location. `Project.spatial_coverage(user=None)` does the same over the project's datasets that are public or that the viewer holds the view level on. With no viewer, the coverage is what a visitor may see. A dataset's DataCite metadata writes the coverage as its `geoLocationBox` (FS-019).

### Locations in lists, spreadsheets and the API

- `SampleTable` and `MeasurementTable` (`fairdm/contrib/collections/tables.py`) carry `latitude` and `longitude` columns, not sortable, reading the sample's `location` and the measurement's `effective_location` for the viewer (FS-013, FS-014). A geometry field is never a column of its own.
- `LOCATION_COLUMNS` (`latitude`, `longitude`, `location_elevation`, `location_uncertainty`, `fairdm/utils/location/resources.py`) are the spreadsheet columns. `location_columns()` (`fairdm/contrib/import_export/schema.py`) offers all four when a type's configuration lists `location` or lists nothing, and otherwise only an elevation or uncertainty it names, with the coordinates they need. `LocatedResourceMixin`, which `RecordResource` carries, writes a record's own location into the four columns and reads them on import through `LocationField`, so the import refuses what the form refuses and reports the row without saving it. How files are exported and imported is FS-018's.
- `GeoJSONPointField` (`fairdm/api/serializers.py`) gives `location` as a GeoJSON point, longitude first, with `location_elevation` as the third coordinate where the record has one, and `None` without a point. `BaseSampleSerializer` and `BaseMeasurementSerializer` add `location_uncertainty`, and list `location`, `location_elevation` and `location_uncertainty` as read-only; `OrganizationListSerializer` gives the point alone. A measurement's response carries its own location, never its sample's. Person responses carry none. The rest of the API is FS-020's.

### Maps on a record's page

- Maps are drawn with MapLibre GL, loaded by the `overview.map_library` block of `overview/page.html` only when the page sets `has_map`, on OpenFreeMap tiles that need no key, account or add-on (FS-009). `fairdm/static/js/overview.js` holds the one map script: `startMap` (cooperative gestures, so scrolling over a map scrolls the page), `addAttribution` (tile credits closed behind an information control) and `initMaps`, which draws every element marked `data-map`.
- A sample's page and a measurement's page carry `<c-overview.location>` at the head of the side column, a single point with its latitude and longitude to five decimal places and the elevation and uncertainty where recorded (FS-013, FS-014). An organisation's page carries `<c-card.location>` when it has a point (FS-005).

### The sample map on project and dataset pages

- `RecordOverviewPlugin` (`fairdm/core/plugins.py`) gives `get_sample_map(samples, coverage, points_url, count_datasets=…)`, the panel's figures in one aggregate query (`located`, `missing`, `bounds`, `area`, `points_url` and, on a project, `datasets`), or `None` when the viewer may open no sample; `get_sample_points(samples)`, a GeoJSON `FeatureCollection` of the located samples ordered by name, each with its name, type, dataset and page address, read with `values()` in one query; and `add_sample_map(page, samples)`, which wires both to the record's coverage for the viewer and sets `has_map` only when a sample is located. `describe_coverage()` (`fairdm/core/overview.py`) writes the area as text, for instance "48.80° N to 49.20° N, 7.80° E to 8.70° E".
- Each page's `get_map_samples()` gives the samples its Samples figure counts: on a project, the project's samples `visible_to` the viewer (`map_counts_datasets` is set, so the panel counts datasets); on a dataset, its samples the viewer may see, or none when the viewer is not offered the dataset's records (FS-012). A sample the viewer may open through a level on itself alone is mapped and counted, though it may lie outside the area the map opens on.
- The `SamplePoints` plugin answers the points at `sample-points/` below the record's page (`project:overview-sample-points`, `dataset:overview-sample-points`). It builds the record's own overview plugin with the mount's model and asks it, so it answers "not found" exactly where the page does and gives only the samples the page counts. The page holds no points; the script fetches them once the page has drawn.
- The `overview.map` block of `project/project_detail.html` and `dataset/dataset_detail.html` draws `<c-overview.coverage>` (`fairdm/templates/cotton/overview/coverage.html`) in a panel titled "Where the samples come from" whose See all leads to the record's samples list. The map element carries an accessible name stating the number of samples and the area. Its legend, drawn on the server, gives the counts, the area and a hint to select a cluster or a point. With samples but none located, the panel says there is nothing to map and draws no map.
- The script draws the points on the `positron` style as a clustered source (clusters stop at zoom 11), fits the bounds with padding and a closest zoom of 10, zooms a selected cluster to the zoom that separates it, and lists in one popup every point under a selection, each linking to its sample. Measurements are never points; a measurement's own location counts only in the coverage the map opens on.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A location is a value on each record, not a shared row** (ADR 0032). Records shared a row only when their numbers matched exactly, so sharing meant "the same numbers", not "the same site"; a site with properties of its own is a parent sample.
- **A location is a point.** Lines, areas and depth intervals are a sample type's own fields.
- **Coordinates are entered as signed decimal degrees in WGS 84 and stored as typed**, shown to five decimal places. Other reference systems (#512) and other notations (#513) are converted by the person typing, for now.
- **An organisation holds a plain point and a person none**; a person is placed where their primary affiliation is.
- **A measurement falls back to its sample's location only for a viewer who may open the sample** (ADR 0033), in every page, table, lookup and coverage. The API returns what a record holds and never falls back.
- **Locations are read through the API and never written.**
- **Spatial coverage is a box that may cross the 180th meridian**, the narrower of the two boxes that hold the locations.
- **The sample map is part of FairDM, on the tiles the other maps use**, maps every sample the viewer may open with no limit, and is served from its own address so the page never waits for it. Its counts agree with the page's Samples figure.
- **The map has a text equivalent**: the counts, the area covered and a link to the samples list, which gives every location as text.
- **Measurements are not points on the sample map.**

## Out of scope

- Who may see a record, a sample or a dataset, and so what a viewer's lookups, coverage, map and counts hold: FS-008. Publishing a dataset, and so when its records are released: FS-016.
- The shared page anatomy, its panels and the map library block a portal may replace: FS-009. The sample's, measurement's, project's and dataset's own pages: FS-013, FS-014, FS-011, FS-012. An organisation's page and its ROR synchronisation: FS-005. People: FS-004.
- How lists search, sort and filter: FS-010. Exporting and importing spreadsheets: FS-018. A record's DataCite and JSON-LD metadata, its `geoLocations` included: FS-019. The REST API beyond its location fields: FS-020. Running on PostGIS in development and production: FS-023, FS-024.
- Tagging records with the areas their location falls in (#496). Datasets, samples and organisations on maps of their own, a community map of organisations, filtering by an area drawn on a map, any map on a list page, and serving map tiles from the portal itself (#497, an add-on). A Map tab among a record's tabs (#405, closed in favour of an add-on).
- Lines, areas and depth intervals; drawing the coverage as a box on the map; measurements as points on the sample map.
- Showing a sensitive location less precisely; keeping coordinates exactly as they were typed beside the stored point.
- Entering coordinates in another reference system (#512) or as degrees and minutes, or degrees, minutes and seconds, with or without hemisphere letters (#513).
- Filtering API lists by area or distance, and writing a location through the API.

## Code

- `fairdm/core/sample/models.py` (`Sample.location`, `location_elevation`, `location_uncertainty`), `fairdm/core/measurement/models.py` (`Measurement.location`, `location_elevation`, `location_uncertainty`, `EffectiveLocation`, `effective_location_for`), `fairdm/contrib/contributors/models.py` (`Organization.location`, `lat`, `lon`, `as_geojson`; `Person.as_geojson`)
- `fairdm/utils/location/db.py` (`location_constraints`, `geography_index`), `managers.py` (`Spatial`, `LocatedQuerySet`), `coverage.py` (`Coverage`, `spatial_coverage`), `forms.py` (`Location`, `LocationField`, `LocationWidget`, `LocationFormMixin`), `resources.py` (`LOCATION_COLUMNS`, `LocatedResourceMixin`); `fairdm/templates/location/widgets/location.html`; `fairdm/contrib/location/` (migrations only)
- `fairdm/core/sample/managers.py` (`SampleQuerySet`), `fairdm/core/measurement/managers.py` (`MeasurementQuerySet.with_effective_location`, `inside`, `within_distance`, `nearest`), `fairdm/contrib/contributors/managers.py` (`OrganizationQuerySet`), `fairdm/core/dataset/models.py` and `fairdm/core/project/models.py` (`spatial_coverage`)
- `fairdm/core/sample/forms.py` (`SampleFormMixin`), `fairdm/core/measurement/forms.py` (`MeasurementFormMixin`), `fairdm/core/sample/config.py`, `fairdm/core/measurement/config.py`, `fairdm/contrib/contributors/forms/profile.py` (`OrganizationProfileForm`), `fairdm/contrib/contributors/utils/transforms.py` (`RORTransform.import_location`)
- `fairdm/contrib/collections/tables.py` (`SampleTable`, `MeasurementTable`), `fairdm/contrib/import_export/schema.py` (`location_columns`), `fairdm/contrib/import_export/resources.py` (`RecordResource`), `fairdm/api/serializers.py` (`GeoJSONPointField`, `BaseSampleSerializer`, `BaseMeasurementSerializer`, `OrganizationListSerializer`)
- `fairdm/core/plugins.py` (`RecordOverviewPlugin.get_sample_points`, `get_sample_map`, `add_sample_map`, `SamplePoints`), `fairdm/core/overview.py` (`describe_coverage`), `fairdm/core/project/plugins.py` and `fairdm/core/dataset/plugins.py` (`get_map_samples`), `fairdm/templates/cotton/overview/coverage.html`, `fairdm/templates/cotton/overview/location.html`, `fairdm/templates/cotton/card/location.html`, `fairdm/templates/overview/page.html` (`overview.map_library`), `fairdm/static/js/overview.js`
- Docs: `docs/framework/reference/data-model/location.md`, `docs/framework/how-to/data-in-code/find-records-by-where-they-are.md`, `import-and-export-locations.md`, `place-an-organization-on-a-map.md`, `docs/portal-developers/how-to/your-data-model/give-a-registered-type-a-location.md`, and `docs/adr/0031-portals-run-on-postgis.md`, `0032-a-location-is-a-value-on-each-record.md`, `0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md`
