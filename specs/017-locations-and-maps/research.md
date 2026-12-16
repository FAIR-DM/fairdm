# FS-017 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/research.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/037-sample-map/research.md (one-to-one)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions of the same source in [decisions.md](decisions.md), which are grouped by topic, so a D-number from 030 is 030's wherever it now sits. The old specifications are named by their numbers: 030 (locations), 037 (the map of a project's or dataset's samples) and 018 (the record overview pages). All of 030 and 037 is here. 018's other sections are in FS-009 and FS-011 to FS-015, and the specification 023 that 037 names (the records lists' tabs) is in FS-013 and FS-014. "Plan D1" and the like in 030's sections are the decisions of its implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/plan.md, which is not kept. N1 to N8 in 037's section answer the notes of the same numbers in [planning-notes.md](planning-notes.md).

## Locations on records

From 030. Written 2026-10-14 against `origin/main` at `c9c12314`, after the prototype was approved.

### The maintainer's planning note

#### Survey the available packages

**Adopted.** Each part of the feature was checked against what Django, GeoDjango and published
packages already provide before any new code was planned.

| Need | Found | Verdict |
|---|---|---|
| Store a point, index it, query it | GeoDjango's `PointField`, PostGIS GiST indexes, the `coveredby`, `dwithin` and `distance` lookups, `Distance` and `Extent` | Use GeoDjango. Nothing to add |
| Convert from any EPSG system to WGS 84 | GeoDjango's `GEOSGeometry.transform()` over GDAL and PROJ, installed since #500 | Not used: coordinates are entered in WGS 84 only (D29, #512) |
| Read coordinates typed in three notations | [`lat-lon-parser`](https://pypi.org/project/lat-lon-parser/) 1.3.1 was surveyed and first adopted; `LatLon23` was the alternative (GPL) | Not used: coordinates are entered as signed decimal degrees (D29, #513), which Django's `FloatField` reads with `MinValueValidator` and `MaxValueValidator` |
| A form input for a location | Django's GIS form widgets (`OSMWidget`, `OpenLayersWidget`) draw a map to click on and take no typed coordinates. `django-map-widgets` is the same idea with Google or Mapbox | Not adopted. The approved screen is typed coordinates, so the input is a `MultiValueField` and `MultiWidget` of our own, which is how Django composes one |
| GeoJSON in the API | [`djangorestframework-gis`](https://pypi.org/project/djangorestframework-gis/) 1.3.0 (2026-09, BSD, needs DRF below 3.19, which fairdm's 3.18.1 meets) gives a `GeometryField`. The elevation is a separate column, so the third coordinate has to be composed whichever field is used | Not adopted. One read-only field that writes `{"type": "Point", "coordinates": [...]}` from three model values is a few lines over `GEOSGeometry.coords`, and a dependency for it was removed in #196 |
| Location columns in tabular import and export | `django-import-export` 4.4.1 has no geometry widget | One `Widget` per column, with the coordinates read by the form's own field |
| Spatial coverage across the 180th meridian | PostGIS `ST_Extent` takes the minimum and maximum longitude. `ST_ShiftLongitude` moves western longitudes past 180 | Two `Extent` aggregates, one on the shifted points, and the narrower box kept. No package does this |

### What the prototype asks for

Every line under *What the screens need from the code* and *What the sketch faked* in
the prototype's [sketch.md](https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/sketch.md), and how the plan meets it:

| Prototype line | Met by |
|---|---|
| An input reading decimal degrees in WGS 84 | `LocationField` (plan D3) on Django's number fields and GeoDjango |
| Latitude and Longitude | The boxes are always Latitude and Longitude, in WGS 84 (D29) |
| The stored location back in decimal degrees | The widget's `decompress` reads the three model fields |
| Elevation and uncertainty on the sample page | Two fields on the record (plan D1) |
| The measurement's own location, and its sample's for a viewer who may open the sample | `Measurement.located_for()` (plan D5) |
| A plain point on an organization | `Organization.location`, with the WGS 84-only input (plan D2) |
| Latitude and longitude the right way round in the tables, the measurement table on the effective location | Columns read `location.y` and `location.x`, the measurement table reads the annotated effective location (plan D7) |
| No repeated Location column | The table factory leaves a geometry field out and the base tables carry latitude and longitude |
| Faked: elevation, uncertainty and the measurement's location in `options` | Model fields. The demo's seeded `options` go |
| Faked: the shared `Point` table | Removed (plan D1, D8) |
| Faked: the measurement input on every measurement form | Shown only when the registration lists `location`, as for samples (FR-009) |
| Faked: the hard-coded list of geographic codes in the script | Gone with the reference-system box (D29) |
| Faked: a second parser in the browser | Not needed: the boxes are number inputs and the browser's own range check applies. The server's check is the one that decides |
| Faked: the table factory dropping `location` by name | Dropped by field type, any `GeometryField` |
| Faked: the location page still served | Removed (FR-028) |

### What already exists

One line for each piece of new code, with where the search stopped.

- **Point, elevation and uncertainty fields** — Django and GeoDjango: `PointField`, `FloatField`,
  `CheckConstraint`.
- **Area lookup** — GeoDjango: `coveredby`, which counts a point on the edge as inside, where
  `within` does not.
- **Distance lookup and nearest first** — GeoDjango: `dwithin` and `Distance` on a geography cast,
  `D(m=...)`.
- **Measurement's effective location** — Django: `Coalesce`, `Case` and `When` over the sample's
  location, filtered by the existing `Sample.objects.visible_to()`.
- **Spatial coverage** — GeoDjango `Extent`, plus `Func(function="ST_ShiftLongitude")`. New code
  only for choosing the narrower box.
- **Coordinate parsing** — Django's `FloatField` with range validators; nothing of our own.
- **Conversion between reference systems** — not needed; coordinates are entered in WGS 84 (D29).
- **The location input** — Django `MultiValueField` and `MultiWidget`. New code: the field, the
  widget and its template.
- **GeoJSON in the API** — DRF `Field`. New code: one read-only serializer field.
- **Import and export columns** — `django-import-export` `Field` and `Widget`. New code: the four
  columns.
- **The location card** — the existing `c-card.location` component, extended with elevation and
  uncertainty.
- **ROR coordinates** — the existing `RORTransform.import_location`, writing a point instead of a
  shared row.
- **The admin** — GeoDjango's `GISModelAdmin`, which draws a point field on a map without any
  configuration.

### Everything else the plan needed settled

#### Geometry, not geography, for the column

A geography column measures distance in metres along the Earth, but its polygon edges are great
circles. A box from 40° to 50° N drawn in geography bows away from the 50th parallel, so "inside
this box" would not mean what a researcher drawing it means. A geometry column in WGS 84 keeps
the box's edges on the parallels and meridians, and the distance lookups cast the point to
geography, which measures on the spheroid. An expression GiST index on that cast keeps the
distance lookups indexed (FR-020).

#### Names that do not clash with a sample type's own fields

Samples are a multi-table polymorphic model, so a sample type cannot declare a field with the same
name as one on `Sample`. Portals already declare `elevation` and `depth` on their own sample types
(the Global Heat Flow Database portal's sites carry an elevation). The new fields are named
`location`, `location_elevation` and `location_uncertainty`, so that none of them takes a name a
portal is likely to have used.

#### The shared rows go

`Point` stops existing. The sample and contributor foreign keys are replaced by fields, the
location page, its plugin, its address and its admin are removed, and the migration that drops the
table runs after the two that remove the keys. No data is carried across (decisions D8).

#### The API stays read-only for locations

The API serializers for records accept writes. The location is returned and not written, because
the spec asks only that it be read (FR-029). Writing it is a later question.

#### Visibility

`Sample.objects.visible_to(user)` and `Measurement.objects.visible_to(user)` exist and decide
every page. A measurement's fallback to its sample's location is a subquery on
`Sample.objects.visible_to(user)`, so the rule a viewer meets on the measurement page is the same
rule every lookup, every table and the spatial coverage meet.

## The sample map on project and dataset pages

From 037. ### Assumptions checked

Run before the specification was put up for approval, against the development stack seeded with
`seed_overviews` and `seed_overview_prototype`.

| Assumption | Result |
|---|---|
| `Project.spatial_coverage(user)` returns the box of a project's located samples and measurements for a visitor | Works. A seeded project gave a box of about 7.8° to 8.7° E, 48.8° to 49.2° N |
| `Dataset.spatial_coverage(user)` does the same for a dataset | Works. A seeded dataset gave a smaller box inside the project's |
| The project and dataset samples lists are routed (`project:samples`, `dataset:samples`) | Both resolve and the project's list answers 200 |
| The samples list gives each sample's latitude and longitude, which FR-021 relies on | It does: the list has latitude and longitude columns filled for each located sample |
| A located sample the visitor may open has a page | Yes, through `Sample.objects.visible_to(None)` and `get_absolute_url()` |
| The sample and measurement maps draw OpenFreeMap tiles with no key | Yes: `fairdm/templates/overview/includes/map_library.html` uses `tiles.openfreemap.org`, with MapLibre 5 pinned |

None failed.

### Planning notes, answered

#### N1. The prototype this feature comes from

**Adopted.** `PROTOTYPE.md` was read whole and part F2 against the prototype's code:
`fairdm/templates/cotton/ov/coverage.html`, the `data-points` branch of `initMaps` in
`fairdm/static/js/overview.js`, `map_points` in `fairdm/core/overview_proto.py`, the
`overview.map` block in the project and dataset templates and the `.ov-map-legend` and popup rules
in the prototype's stylesheet. The maintainer's design rules on #668 that touch this panel are
listed under N6.

#### N2. The map points are built here

**Adopted, rebuilt.** The points and the counts come from the same `visible_to` queryset each
page already counts its Samples figure from, so FR-018 holds by construction. The view opens on
`Project.spatial_coverage(user)` and `Dataset.spatial_coverage(user)`, which already handle the
180th meridian and the viewer's access. The prototype's cap of 1,500 points, its points written
into the page and its fit to the points' minimum and maximum are not carried over (D2, D4).

#### N3. The map script is reused, not rebuilt

**Adopted.** `startMap`, `addAttribution` and `initMaps` on `[data-map]` are on main
(`fairdm/static/js/overview.js`, merged with the sample page). `initMaps` gains a second kind of
`[data-map]` element, one that names the address of its points, and draws the prototype's
clustered source, cluster, count and point layers, the cluster click and the point popup through
`startMap`. No second map script.

#### N4. The panel is reused, not rebuilt

**Adopted.** The panel sits in `c-overview.panel` (`fairdm/templates/cotton/overview/panel.html`
on main, the prototype's `c-ov.panel`). Its `more_url` gives the "See all" link to the samples
list that FR-021 asks for.

#### N5. The look is ported, never redrawn

**Adopted.** `cotton/ov/coverage.html` lands as `cotton/overview/coverage.html`, under the
`c-overview.*` names main gave the prototype's `c-ov.*` components. The `overview.map` block
follows `overview.charts` in `project/project_detail.html` and `dataset/dataset_detail.html`, as
in the prototype. The `.ov-map-legend` and popup rules come from the prototype's stylesheet into
`fairdm/static/css/fairdm.css`, which holds main's `.ov-map` rules. The map is drawn on the
`positron` style, as the prototype's coverage map is.

#### N6. Design rules from #668 that apply here

**Adopted.** The panel has no edit control, since a location is edited on its sample. The tile
credits start closed through `addAttribution`. No badge is added.

#### N7. What departs from the prototype and why

**Adopted.** The five changes in behaviour are D2, D3, D4, D8 and FR-023. The one visible change
is a line in the legend stating the area covered and the "See all" link (D3). The points are
served from an address of their own beside the record's page and fetched once the page has drawn.
That address asks the record's own page whether the viewer may open it, so it answers "not found"
exactly where the page does (FR-024).

#### N8. Specifications edited in the same pull request

**Adopted.** Two tasks: 018 FR-016 and the "Showing records on maps" line in 030's boundary.

### Decisions for the plan

#### Where the points come from

An additional view of each record's overview plugin, as the sample page's redirect is, at
`<record address>sample-points/`, named `project:overview-sample-points` and
`dataset:overview-sample-points`. It builds the owning plugin for the same request and asks it:
its `has_permission()` decides access, its `handle_no_permission()` answers "not found" for a
private record and its samples are the ones the page counts. Nothing about access is written
twice.

The answer is GeoJSON, a `FeatureCollection` of points with the sample's name, its type, its
dataset and its address. MapLibre reads that directly into a clustered source.

#### Scale

At 20,000 samples (SC-004) the answer is a few megabytes before compression. It is read with
`values()`, the type label from the content-type cache and the address reversed once per row, so
it costs one query and no model instances. The build times it at 20,000 and records the figure.

#### Samples at one spot

At the zoom where clusters stop, samples at one location sit on top of each other. Selecting a
point reads every rendered point under the pointer and the popup lists each of them, so every
sample can be opened (FR-011, SC-003).

### What already exists

| Piece the plan would write | Found at | Where |
|---|---|---|
| Visible samples of a project or dataset | this repo | `Sample.objects.filter(...).visible_to(user)`, as each overview plugin counts them |
| The area the map opens on | this repo | `Project.spatial_coverage`, `Dataset.spatial_coverage` |
| An address beside a record's page that answers as the page does | this repo | `Plugin.extra_views` and `PrivateRecordNotFoundMixin` (`fairdm/contrib/plugins/`) |
| A JSON answer | Django | `JsonResponse` |
| Map, controls, credits closed, cooperative scrolling | this repo | `startMap`, `addAttribution` in `fairdm/static/js/overview.js` |
| Clustering, cluster expansion zoom, popups | installed package | MapLibre GL JS 5, loaded by `overview/page.html` when `has_map` is set |
| The panel frame, heading, "See all" | this repo | `c-overview.panel` |
| Number formatting in the legend | Django | `django.contrib.humanize` `intcomma` |
| The samples list with coordinates | this repo | `project:samples`, `dataset:samples` (FS-013, FS-014) |
| Points as GeoJSON features | new code | `get_sample_points` on `RecordOverviewPlugin`, beside `get_type_mix` |
| The panel's figures | new code | `get_sample_map` on `RecordOverviewPlugin` |
| The area as a sentence | new code | `describe_coverage` in `fairdm/core/overview.py`, beside the other formatters |
| The coverage panel | ported | prototype `cotton/ov/coverage.html` |
| Cluster layers and point popup | ported | prototype `initMaps`, `data-points` branch |
