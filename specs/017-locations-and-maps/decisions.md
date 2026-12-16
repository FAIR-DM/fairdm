# FS-017 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/decisions.md (one-to-one, grouped by topic)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/037-sample-map/decisions.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/037-sample-map/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening and "The measurement page maps its sample only when the sample may be seen"; both are FS-014's too, the opening FS-009's and the other sections FS-009's and FS-011 to FS-015's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the two questions on the maps of a sample's and a measurement's page, which FS-013 and FS-014 hold too)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions of the same source in [decisions.md](decisions.md), which are grouped by topic, so a D-number from 030 is 030's wherever it now sits. The old specifications are named by their numbers: 030 (locations), 037 (the map of a project's or dataset's samples) and 018 (the record overview pages). All of 030 and 037 is here. 018's other sections are in FS-009 and FS-011 to FS-015, and the specification 023 that 037 names (the records lists' tabs) is in FS-013 and FS-014. "Plan D1" and the like in 030's sections are the decisions of its implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/030-geospatial-locations/plan.md, which is not kept.

## Locations on records

From 030. Questions the specification settled, with the reasoning that is too long for the specification
itself. Each says what would reopen it.

### Clarifications (030, session 2026-10-14)

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in the decisions of this file.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 030 files linked above.

- Q: Is a location a record that samples share, or a value on each sample? → A: A value on each
  sample and each measurement. Two samples at the same place hold the same coordinates and share
  nothing else. Correcting one never moves the other.
- Q: Does a person have a location of their own? → A: No. Where a person is shown on a map, the
  place is their primary affiliation's organization, as it is today.
- Q: What does elevation measure? → A: Metres above mean sea level, negative below it, as given.
- Q: What does uncertainty measure? → A: The distance in metres from the point within which the
  true location lies. It is never negative.
- Q: Does an organization's point carry elevation and uncertainty? → A: No. It is a plain point.
  Its coordinates are entered as decimal degrees, as a sample's are, in WGS 84 only.
- Q: How precisely is a location shown? → A: To five decimal places of a degree, about one metre.
  It is stored as typed, without rounding.
- Q: Are existing locations carried across the upgrade? → A: They need not be. No portal holds
  location data yet.

### D1. A location is a value on each record, not a shared model

The maintainer asked for the two designs to be weighed and agreed with the outcome. The comparison
is recorded in full because #496 and #497 build on it.

**A shared location model.** One row per distinct place, which every sample and measurement at that
place points to.

| For | Against |
|---|---|
| "Every sample at this place" is a join on one id | Records share a row only when their numbers match exactly. Coordinates converted from a UTM zone or a national grid differ in the last digits of the float, so one site becomes two rows. Elevation and uncertainty are part of the match, so a 10 m and a 15 m uncertainty at one site also split it. Sharing means "the same numbers", not "the same site". |
| #496 tags one row per place | #496 tags organizations too, and they hold a point of their own. It needs per-record tagging whatever this feature does. |
| Each pair of coordinates is stored once | The saving is a few bytes per record |
| | The location page was the only thing that read the sharing, and it goes (D7). |
| | Every generated form, filter, import column, export column and API field needs custom code to turn the foreign key into coordinates and back. A field on the model gets all of them from the registry (G2). |
| | A row could never be edited, only replaced by a get-or-create on the new coordinates. Anyone editing one in place, through the admin or a shell, moves every record that shares it. |
| | Rows left with no record after a move, a unique constraint on floating-point geometry, a join on every list, and a get-or-create on every imported row |

**Location fields on the Sample and Measurement base models.**

| For | Against |
|---|---|
| A geometry field on the model is how GeoDjango is documented and how an experienced Django developer expects a location to be held. Editing a sample's location edits it. | The point, elevation and uncertainty fields are declared on two base models rather than one |
| Generated forms, filters, admin, API and import and export see an ordinary field | Nothing holds a name or other details for a place, unless a portal models one |
| No joins, no get-or-create, no orphaned rows, no uniqueness on floats | |
| Organizations hold a point field too, so all three record types share one input, one API format and one set of lookups | |
| "Samples at the same site" is a within-distance lookup, which matches what a site is better than exact equality does | |
| IGSN sample metadata and Darwin Core both put the coordinates on the sample or occurrence itself | |

**The maintainer's arguments for a shared model, and the answers.**

1. *One query on the location table gives the map layer of the whole portal, and each point opens a
   card that fetches everything at it.* A location table cannot feed a map by itself, because a point
   exists only because a record sits there, and that record may be private. The layer has to join to
   the samples and measurements the viewer may open either way. With fields it is still one query:
   `Sample` is a polymorphic base model, so every sample type's point is in its one base table, and
   the layer is the visible samples grouped by point with a count on each. Measurements add a second
   query in both designs. At a size where that matters, the map is served as vector tiles built by
   PostGIS from the table, which also works the same either way. The card at a point is one indexed
   query in both: the rows pointing at a location, or the visible records within a small distance of
   the point. The second also gathers a site whose coordinates arrived in two systems.
2. *Counting the records at a location is easy.* The count comes from the same grouping as the map
   layer. It is one query either way, and it has to respect visibility either way.
3. *Tagging happens once against a single row, not fifty times.* It writes fewer rows, but it is not
   less work. Tagging is one spatial join in a single SQL statement either way, and loading a new set
   of areas is one statement either way. Most of the fifty records are measurements, which hold no
   location of their own unless they were made elsewhere (D3), so they take their sample's tags and
   store nothing. #496 has to tag organizations per record regardless, so a location model would give
   it two mechanisms. And #496 may work tags out when they are read rather than storing them, in
   which case nothing is written in either design.

**Where sharing does belong.** A place that is a thing in its own right, with a name, a description,
a history and an identifier of its own, such as a borehole, a station or an outcrop. Research data
already models that as a parent sample with the samples taken from it as its children, and IGSN
registers it that way. A portal that needs sites declares that sample type. A shared row of bare
coordinates gives the grouping without anything that makes a site a site.

*Revisit if:* a portal needs places with properties of their own that a parent sample cannot carry.
**ADR:** docs/adr/0032-a-location-is-a-value-on-each-record.md

### D2. Organizations hold a plain point, and people hold none

The maintainer drew the line: the full location, with its reference systems, elevation and
uncertainty, is for samples and measurements. An organization gets a plain point. The location field
sits on the contributor base model today, so a person has one too, though nothing sets it. A person's
place on a map is already taken from their primary affiliation's organization, and an individual's
own coordinates would be personal data with no use in research metadata. The field moves to the
organization.

An organization's point is entered as decimal degrees, as a sample's coordinates are, so there is
one way to type a latitude, in WGS 84 only. Every organization's point comes from ROR or from someone
reading a map, and neither uses a projected system.

*Revisit if:* a portal needs to place a person somewhere other than where they work.
**ADR:** none — stated on the locations and contributors pages; it follows from the spec's boundary

### D5. A location is a point

A survey line, a cruise track or a mapped area needs a line or polygon geometry, and boreholes need
a depth interval. The maintainer agreed to keep the core to a point. A borehole is a point at its
collar, and a sample type that needs a depth interval, or a line, declares fields of its own.

*Revisit if:* several portals declare the same line or area field on their own sample types.
**ADR:** none — the spec's boundary states it

### D6. Coordinates are stored in WGS 84, entered in WGS 84, and shown to five places

Storing one system means every lookup, API response and export agrees without converting again,
and WGS 84 is what GeoJSON, DataCite and IGSN use. The form first accepted any reference system
with an EPSG code and converted on the way in, for a notebook that gives a UTM zone or a national
grid. The maintainer withdrew that after the walkthrough, and later the notations too (D29): every
coordinate is entered as decimal degrees in WGS 84. The coordinates as typed are the stored point, and nothing is kept beside it.

The point is kept as typed, without rounding. It is shown to five decimal places of a degree,
about a metre at the equator, which is finer than any field position the portals hold. How good a
location is, is recorded in its uncertainty, not in how many decimals it carries, so no precision is
recorded per location and the three precision settings go.

Elevation is metres above mean sea level as the researcher gives it, negative below.

*Revisit if:* a portal needs the coordinates exactly as recorded for provenance.
**ADR:** none — the locations page states what is stored and how it is shown

### D8. Existing locations are not carried across the upgrade

The maintainer said no portal holds location data yet. The migration that replaces `Point` with the
new fields need not copy coordinates across.

*Revisit if:* a portal with location data upgrades before this lands.
**ADR:** none — local to this upgrade, nothing downstream inherits it

### D9. The move to PostGIS is its own issue

Moving the database to PostGIS, replacing the development SQLite database, making
`docker-compose.yml` work, running the test suite on PostGIS, and correcting the documents that
describe a setup that does not exist, gives no developer or user a new way to do anything. It is
tracked in #500, which lands first. It can be merged and proven on its own, before any location code
exists, and the suite passing on PostGIS is the proof. The shared test workflow starts no database
service, so FairDM gets a test workflow of its own.
**ADR:** none — a delivery decision; the PostGIS move has ADR 0031

### D12. The fields are `location`, `location_elevation` and `location_uncertainty`

A sample type is a subclass of `Sample` in its own table, and cannot declare a field with a name
`Sample` already uses. Portals give their own sample types an `elevation` or a `depth`. Prefixing
the two new values with `location_` keeps them out of the way, and reads as part of the location.

*Revisit if:* never; renaming a field later breaks every portal that reads it.
**ADR:** none — a naming choice the model docstring and the locations page state

### D13. A geometry column, measured as geography for distance

A geography column bows a box's edges along great circles, so "inside this box" would not follow
the parallels a researcher means. A geometry column in WGS 84 keeps the box's edges straight in
latitude and longitude, and the distance lookups cast to geography, which measures on the
spheroid. An expression index on the cast keeps them indexed.

*Revisit if:* lines and areas come into the core, where geography's edges might be wanted.
**ADR:** none — follows from D1 and is stated on the locations page

### D15. Review findings, as applied

The plan was reviewed before any code was written: no critical or high findings, eight medium and
three low. Applied as plan and task edits: the API's location fields all read-only (SEC-001), the
coverage narrowing measurements by `visible_to` (SEC-002), the latitude and longitude columns not
sortable (ARCH-001), the geography indexes listed in each model's own `Meta` (ARCH-002), the three
references the removal grep misses (ARCH-003), an organization geography index and its query-plan
test (ARCH-004), the measurement area lookup as two subqueries (ARCH-005), the import columns
named after the model fields (SPEC-001), both organization forms given the point input (SPEC-003),
one written visibility rule for the effective location (ARCH-006), the admin left on the plain
`ModelAdmin` (ARCH-007), and the foreign keys replaced by `RemoveField` and `AddField` (ARCH-008).

Not applied: a test that `/location/<lon>/<lat>/` answers "not found" (SPEC-002). A removed route
gets no test of its own, in line with the project's testing standard. SC-007 is read as excluding
the changelog, which names the removed settings so a portal knows to stop setting them.

Nearest-first ordering stays on `Distance`, which PostgreSQL sorts after filtering. Changing it to
the `<->` operator is a watch item for US2, taken only if the query plan the lookups' test records shows a sequential scan for the lookups SC-005 names.

*Revisit if:* the review before merging finds one of these did not hold.
**ADR:** none — review record, local to this feature

### D16. The location constraints are listed in each concrete model's own Meta

**Decision:** `LocatedRecord.Meta` declares only `abstract = True`. `Sample.Meta` and
`Measurement.Meta` each set `constraints = location_constraints()`, next to their own indexes.

**Why:** A sample type that declares no `Meta` of its own, such as the demo's `CustomParentSample`
and `ExampleMeasurement`, inherits the abstract parent's `Meta`. Constraints declared there landed
on the child's table, which has none of the three columns, and `makemigrations` proposed a check
constraint that cannot be created. Declared on the two concrete models they exist once, on the
table that holds the columns.

**Revisit if:** a third concrete model gains the three fields.
**ADR:** none — a model-layout detail stated in the model's docstring

### D19. Migration 0023 does not read the contributor's location column

**Decision:** The data step in `0023_levels_from_stored_permissions` loads people with
`defer("location")`.

**Why:** Its test runs the historical models of the state before it against a database built from
the current models. Once a later migration drops `contributors_contributor.location_id`, loading a
person selected a column that does not exist and all twenty-one cases failed. The step uses nothing
in that column, so a migration run in order behaves as it did.

**Revisit if:** the test is rewritten to build its database at the historical state.
**ADR:** none — local to one historical migration

### D30. The location code is a utility package, and the app keeps only its migrations

**Decision:** `LocatedRecord` is removed. `Sample` and `Measurement` declare `location`,
`location_elevation` and `location_uncertainty` themselves and call `location_constraints()` and
`geography_index()` in their own `Meta`. The form field and widget, form mixin, queryset lookups,
coverage, import columns and widget template move to `fairdm/utils/location/` and
`fairdm/templates/location/`. `fairdm.contrib.location` stays installed with only
`__init__.py`, `apps.py` and `migrations/`. The tests moved to `tests/test_utils/test_location/`.

**Why:** The maintainer, when the change was reviewed for merging: the code is utilities, not an app, and nothing but two
models used the abstract base. The database does not change, so `makemigrations --check` shows
nothing for sample or measurement. The app cannot go: sample migrations 0001 and 0011 and
contributors 0008 depend on the label `fairdm_location`, and portals have applied them.

**Revisit if:** the historical migrations are squashed, which would let the app go.
**ADR:** none — a placement of code under ADR 0032, which already states the decision

## Entering a location

From 030.

### Clarifications (030, session 2026-10-14)

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in the decisions of this file.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 030 files linked above.

- Q: May a researcher type coordinates in a projected system or another reference system? → A: No.
  Every coordinate is entered in WGS 84, and a researcher whose notebook uses another system
  converts it first. The maintainer asked for this after the walkthrough, and accepting other
  systems is #512.
- Q: May a researcher type degrees and minutes, degrees, minutes and seconds, or hemisphere
  letters? → A: No. A coordinate is a signed decimal number of degrees, south and west negative.
  The maintainer asked for decimal degrees only for now, and the other notations are #513.

### D11. Coordinates are read by Django's number fields

The maintainer asked for the available packages to be surveyed, and `lat-lon-parser` was adopted to
read three notations. After the walkthrough he asked for decimal degrees only (D29), so a
latitude and a longitude are plain `FloatField`s with range validators and the package is gone.
The comparison is in research.md.

*Revisit if:* #513 brings other notations back, which is when a parser is worth a dependency.
**ADR:** none — a dependency choice local to one field, recorded in research.md

### D26. Each organization form declares the point-only field and keeps its point

**Decision:** `OrganizationProfileForm` in `forms/profile.py` and the two forms in
`forms/organization.py` each declare `location = LocationField(full=False, ...)` and a
`clean_location` that returns the cleaned value's point. There is no shared mixin and
`LocationFormMixin` is not used.

**Why:** An organization has no elevation or uncertainty, so the mixin's second job (writing them
to the instance) does not apply, and three one-line methods are smaller than a class a third
caller would have to inherit. The field is declared, not swapped in `__init__`, so a portal's
subclass can replace it like any other declared field.

**Revisit if:** a fourth organization form needs the same pair.
**ADR:** none — a form-layout detail, local to the organization forms

### D29. Coordinates are entered as decimal degrees in WGS 84

**Decision:** The location input takes a latitude and a longitude as signed decimal degrees in
WGS 84, from -90 to 90 and from -180 to 180, plus an elevation and an uncertainty on the full
input. They are ordinary number fields with range validators. There is no reference-system box, no
conversion, no degrees-and-minutes or degrees-minutes-seconds notation, no hemisphere letters, no
"Reads as" hint and no `lat-lon-parser` dependency. Other systems are #512, other notations #513.

**Why:** The maintainer, after the walkthrough: all coordinate input must be declared in WGS 84,
and for now decimal degrees only, with the onus on the person entering data to convert. A
reference-system box asks a researcher to know an EPSG code, and a wrong code converts to a
plausible wrong place. A number input also needs no parser of ours, no parsing script in the
browser and no length cap. Tabular import reads the same two numbers with the same ranges. What
stayed: the elevation and uncertainty rules, both coordinates together, the approved layout and
escaping of what is typed.

**Revisit if:** #512 or #513 is taken up.
**ADR:** none, #512 and #513 decide whether other systems and notations return

## A measurement's location

From 030.

### Clarifications (030, session 2026-10-14)

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in the decisions of this file.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 030 files linked above.

- Q: A measurement records no location of its own. Where is it? → A: Where its sample is. Anything
  that asks where a measurement is gets its own location first and its sample's otherwise.
- Q: A measurement is public and its sample is not. May a visitor learn the sample's location
  through the measurement? → A: No. A measurement's location falls back to its sample's only for
  someone who may open the sample. For anyone else a measurement with no location of its own has
  none.

### D3. A measurement falls back to its sample's location, but only for a viewer who may open the sample

A measurement is usually made where its sample was taken, so asking for a location on every
measurement would ask for the same coordinates again and again. Its own location is optional, and
anything that asks where a measurement is gets its own location first and its sample's otherwise.

A measurement can belong to a different dataset from its sample, so it can be public while its
sample is private. Falling back without a check would let a visitor read the private sample's
location from the public measurement, or work it out from which area lookups return the
measurement. So the fallback applies only for a viewer who may open the sample. The measurement page
already follows this rule: it says the sample belongs to a dataset the visitor cannot see, and shows
no map.

*Revisit if:* a measurement's location needs to be set to its sample's, rather than inherited from
it, so that later edits to the sample do not move it.
**ADR:** docs/adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md

### D20. The measurement page reads one named tuple, and an own location needs no query

**Decision:** `Measurement.effective_location_for(user)` returns an `EffectiveLocation` named tuple
of point, elevation, uncertainty and source, which is the four-part tuple of the plan with names.
It answers from the instance when the measurement has a location of its own, and otherwise reads
the `with_effective_location` annotation for its own row. The overview template drops the
`own_location` context value, which only the prototype had, and branches on
`effective_location.source`. The card's markup and copy are as approved.

**Why:** The sample's visibility rule lives in the annotation alone, so the page cannot disagree
with a lookup. A measurement with its own location never needs the sample, so that case costs no
query. Names read better in the template than positions.

**Revisit if:** a location has a third source, or a measurement's own location becomes hidden from
some viewers, which would put the own branch behind the annotation too.
**ADR:** none — a template-context detail, local to the measurement page

## Finding records by where they are, and the area they cover

From 030.

### D10. DataCite gets a box, and a box may cross the 180th meridian

DataCite's `geoLocationBox` is a western and an eastern bound, each anywhere from -180 to 180, and
the schema does not require the western one to be the smaller. A box across the 180th meridian is
written with its western bound east of its eastern one, as ISO 19115 bounding boxes are. A box taken
from the minimum and maximum longitude turns a Pacific cruise into one that covers the globe, so
spatial coverage chooses the narrower of the two boxes that hold the locations. A polygon would
describe a dataset more closely, and is left until a repository the portals publish to needs one.
The box is what the export already writes. The dataset metadata template also refers to a centroid
the dataset model has never had, and that reference goes.

*Revisit if:* a repository the portals publish to indexes `geoLocationPolygon`.
**ADR:** none — moved to #511 with the DataCite story

### D17. `Dataset.bbox` reads the samples' points until the spatial coverage replaces it

**Decision:** `Dataset.bbox` aggregates `Extent("location")` over the dataset's samples and returns
the four bounds, or None. `fairdm/contrib/location/utils.py` is deleted as planned.

**Why:** The DataCite template and an existing test read `dataset.bbox`, and its helper read the
removed `Point` rows. The spatial coverage of plan D6 is a later story.

**Revisit if:** the spatial coverage story lands, which deletes `bbox`.
**ADR:** none — temporary, and `bbox` was removed in a later story

### D21. Measurement lookups are two `pk__in` subqueries joined by a SQL `UNION`

**Decision:** `MeasurementQuerySet.inside` and `within_distance` filter `pk__in` over the `UNION` of
the pks of the measurements whose own location matches and the pks of the measurements with none
whose sample, visible to the viewer, matches. They are not an `OR` of two `pk__in` conditions.

**Why:** `pk IN (a) OR pk IN (b)` makes the planner scan the measurement table with two hashed
subplans, which reads no spatial index. The `UNION` form lets each branch use its own index
(`measurement_location_*` and `sample_location_*`), and the plans in `TestQueryPlan` show it.

**Revisit if:** a viewer's `visible_to()` subquery makes a plan slow enough on a large portal that
the sample branch should be narrowed by dataset first.
**ADR:** none — a query-shape detail stated in the lookup's docstring

### D22. A project's coverage counts public datasets and those the viewer holds a level on

**Decision:** `Project.spatial_coverage(user)` takes the project's datasets that are public, plus
those the viewer holds at least the view level on (including a portal-wide view right), then
narrows their samples and measurements by `visible_to(user)` as `Dataset.spatial_coverage` does.

**Why:** It is the rule the dataset overview already uses for the siblings it counts, so the box
never covers a dataset the viewer could not open. A person who holds a level on one sample of a
private dataset still counts that sample on the dataset's own coverage but not on the project's,
because they may not open the dataset.

**Revisit if:** #510 changes what a project's visibility hides, since this builds on `visible_to`
as it is.
**ADR:** none — follows the rule the project overview already uses

### D23. The geometry helpers sit on one class, and the DataCite template reads the coverage

**Decision:** The lookups' input readers and the geography cast are static methods of `Spatial` in
`fairdm/utils/location/managers.py`, so they are not public methods of every queryset that mixes
the lookups in. `datacite44.xml` reads `dataset.spatial_coverage` (no viewer) for the box and leaves
its `centroid` block for the DataCite story.

**Why:** The measurement queryset needs the same readers but not the mixin's methods, whose
signatures differ by the viewer. The template change is the least that removes the last reader of
`Dataset.bbox`.

**Revisit if:** a third queryset needs them, which would still be this class.
**ADR:** none — an internal code layout choice

## Locations in the API and in spreadsheets

From 030.

### Clarifications (030, session 2026-10-14)

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in the decisions of this file.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 030 files linked above.

- Q: What does the API return for a measurement with no location of its own? → A: No location. The
  API returns what the record holds, and the sample's location is on the sample.

### D4. The API returns what a record holds, and no fallback

The API returns the location stored on the record. A measurement with no location of its own
returns none, and its sample's location is read from the sample, which the measurement links to. A
fallback in the API would make a measurement's location change when its sample's does, with nothing
in the measurement's response to say so, and would need the visibility rule of D3 in every
serializer. A harvester that wants the effective location follows the link, as it does for
everything else about the sample.

Locations are GeoJSON geometries (RFC 7946): WGS 84, longitude first, elevation as an optional third
coordinate. The uncertainty is not part of GeoJSON, so it sits beside the geometry as a number of
metres. Darwin Core calls the same value `coordinateUncertaintyInMeters`.

*Revisit if:* callers routinely request every measurement's sample only to read its location.
**ADR:** none — the API page documents what a measurement returns

### D14. The API returns locations and does not take them

The record serializers accept writes, but the spec asks only that a location be read (FR-029).
The location fields are read-only in the API, so a create or a change through the API leaves a
location as it was.

*Revisit if:* a portal needs to write locations through the API.
**ADR:** none — the API page documents the field as read-only

### D24. One GeoJSON field reads the elevation from the record, and the API gains no elevation field

**Decision:** `GeoJSONPointField` reads the whole record and appends `location_elevation` as the
third coordinate when the record has the attribute and it is set. `location_elevation` is not a
field of its own in the API's responses. It is in `read_only_fields` so a type whose registration
lists it still cannot be written through it.

**Why:** A GeoJSON position carries its elevation, so a second field would say the same thing
twice. An organization has no such attribute, so the same field gives it a two-coordinate point
without a separate class.

**Revisit if:** a portal needs to write locations through the API (D14).
**ADR:** none — the API page documents the field

### D25. A resource expands `location` when it is built, and the point is read by the input's own field

**Decision:** `LocatedResourceMixin` replaces `location` in a resource's fields with the four
columns when the resource is created, and sets the point on import by passing the row's two
coordinates, elevation and uncertainty to `LocationField.compress`. The registry's resource
factory puts the mixin ahead of `ModelResource` only where the type's fields list `location`, and
`BaseFairDMResource` carries it for the hand-written resources.

**Why:** Import-export's field list is fixed when the class is defined, and a registered type's
field list is not known until the factory runs, so the one place that sees both is the
constructor. Reading the point through `LocationField` gives the import every rule and message of
the form (both coordinates or neither, no elevation without a point, no negative uncertainty)
without a second copy of them, and a refused row reaches import-export as a validation error, so
it is reported and not saved.

**Revisit if:** a resource needs a reference-system column (the import then needs the input's
first part, which `compress` already takes).
**ADR:** none — the locations page documents the columns

### D27. The DataCite story moved out of this feature

The story for a dataset's DataCite metadata (US7, #508) assumed the export worked. When the build
reached it, the template could not be rendered (it loads a `partials` tag library that is not
installed on Django 5.2) and no route serves it. Delivering the story meant repairing an export
unrelated to locations, so the maintainer had it taken out. It is #511, with the four acceptance
scenarios it carried. The spatial coverage it needs is delivered here, and the template already
reads it.

*Revisit if:* never; #511 owns it.
**ADR:** none — a scope change recorded in the spec's boundary and in #511

### D28. The import path reads coordinate cells where the row is read, not in the coordinate widget

**Decision:** `LocatedResourceMixin.set_location` passes the row's latitude and longitude cells,
with the record's elevation and uncertainty, to `LocationField.clean`. The coordinate columns carry
a number widget but are not read through it.

**Why:** The coordinate fields have no model attribute, so import-export never calls their widget's
`clean` on import. `set_location` is where the cells are read, and the form's own field there gives
the form's ranges and messages.

**Revisit if:** the coordinate fields gain an attribute and import starts cleaning through the widget.
**ADR:** none — a placement detail of a fix made in review

## Removing the shared location

From 030.

### D7. A location has no page of its own

`/location/<lon>/<lat>/` listed the samples sharing one `Point` row. With no shared row there is
nothing for it to be the page of, and "what else is near here" is a question for a map (#497) or a
within-distance lookup. The page, its address, its plugin and the collection tables' link to it go.

*Revisit if:* #497 needs an address for the records near a point.
**ADR:** none — a removal recorded in the changelog

### D18. Existing tests whose subject the story removes

**Decision:** Tests that only asserted the removed location page or its link column are deleted,
and tests that built a `Point` row were changed to pass a GEOS point. Three kinds were changed
beyond that:

- `TestARecordWithoutAUuid` and `TestMenusExistForAnyRecord` used the location page as the one
  record with no uuid. Both are deleted. Nothing else in the codebase calls
  `declare_addressing`, so the machinery now has no test and no caller.
- The profile-form tests added a person's `location`, which a person no longer has. They add
  `config`, a `Person` field the shipped form leaves out, and the guide's example does the same.
- `test_generated_form_carries_the_specimen_types_own_fields` expects `location` among the rock
  sample form's fields, because the demo registration lists it.

**Why:** Each assertion was kept or, where its subject is gone, removed with it.

**Revisit if:** the plugin system gains another record without a uuid, which would take the
addressing test back.
**ADR:** none — test housekeeping, local to this feature

## Maps on a sample's and a measurement's page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the two about the maps on a sample's and a measurement's page. FS-013 and FS-014 hold them too, for the pages themselves, and the questions about what all four record pages share are FS-009's. FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-29: review of the working prototype

- Q: Does a sample's location get a map? → A: Yes, an interactive map in the side column, at its
  head, with the point marked and the coordinates listed with it. The tile credits
  start closed behind their (i) button. A measurement shows its own location on the
  same kind of map, or its sample's when it has none of its own, the sample has one and the viewer
  may see the sample.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: Where does a measurement's map go? → A: At the head of the side column, as on a sample.

### The measurement page maps its sample only when the sample may be seen

A measurement can be published while its sample's dataset is not. The page already describes such a
sample without naming or linking it, and a map would give away where it was taken, so the map
follows the same rule as the sample's name.

## The sample map on project and dataset pages

From 037. Each decision below was settled from the agreed prototype on the `prototype-overview-pages`
branch, the maintainer's decisions on #668 and issue #674, without putting it to him again. Each
says what was open, what was chosen and why it holds.

### Clarifications (037, session 2026-11-13)

Each question was answered from the agreed prototype and the maintainer's decisions on #668,
without putting it to him again. The longer reasoning is in the decisions below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 037 files linked above; "030, FR-021 to FR-023", "030, FR-023" and "018, FR-019" refer to the old 030 and 018 specifications.

- Q: The prototype maps at most 1,500 samples. How many does the map show? → A: Every sample with
  a location that the viewer may open, with no limit. The page itself does not wait for them: it
  opens and reads in full while the map's samples are still arriving, however many there are.
- Q: What does a reader who cannot see the map get? → A: The map has a text equivalent: how many
  samples it shows and the area they cover. The panel also links to the record's samples list,
  which gives every sample with its latitude and longitude, so each location the map shows can be
  reached as text. The same counts and link are there when the browser runs no scripts.
- Q: Which samples count? → A: Only those the viewer may open (018, FR-019). On a project, only
  the samples in datasets the viewer may open. A sample the viewer may not open adds no point, no
  count and nothing to the area the map opens on (030, FR-023).
- Q: Where does the map open? → A: On the record's spatial coverage for that viewer (030, FR-021
  to FR-023), so samples on both sides of the 180th meridian open on a narrow view rather than the
  whole globe. A coverage of a single spot opens close in, not at the closest zoom the tiles allow.
- Q: When is the panel shown? → A: When the viewer may open at least one sample in the record. A
  viewer who may open no sample sees no panel. A viewer who may open samples none of which has a
  location sees the panel saying there is nothing to map yet and no map.
- Q: What happens to samples at exactly the same spot, which no zoom separates? → A: Selecting
  them lists each of those samples and each opens its page.
- Q: Are the tile credits shown? → A: They start closed, behind an information control that opens
  them, as on every map in the redesigned pages (#668).
- Q: Does scrolling the page over the map zoom the map? → A: No. Scrolling over the map scrolls
  the page. The map zooms with its own controls, a pinch or a scroll with the platform's modifier
  key held.

### D1. Who can newly do what

A reader of a project or dataset page sees on a map where the record's samples were taken, and
opens any of them from it. No specification describes a map on these pages: 018 lists it as not
yet available. So this is a feature and not a change to an existing one.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D2. No limit on the number of samples

**Open:** the prototype maps at most 1,500 samples and #674 asks for that to be settled.

**Chosen:** every located sample the viewer may open is mapped (FR-006). The page does not wait for
them (FR-023).

**Why:** a limit leaves samples off the map with nothing to say which, so the map would no longer
answer "where do the samples come from" for a large project. Clustering keeps tens of thousands of
points readable and the browser library the sample pages already use clusters that many without
trouble. What a limit protected was the page's own size, since the prototype writes every point
into the page. FR-023 protects that directly instead. SC-004 sets the scale the build proves:
20,000 located samples.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D3. What a screen reader gets

**Open:** the prototype gives a screen reader nothing beyond the counts and #674 asks for that to
be settled.

**Chosen:** the map is announced with the number of samples it shows and the area they cover
(FR-020) and the panel links to the record's samples list, which already gives each sample's
latitude and longitude (FR-021). The same is there without scripts (FR-022).

**Why:** a list of every point inside the panel would repeat the samples list and on a large
project it would be thousands of lines on the overview page. The samples list already exists, is
paged, sorted and filtered and shows both coordinates (checked, research.md). Linking to it gives
every location as text through a page built for the purpose. WCAG 2.2 success criterion 1.1.1 asks
for a text alternative that serves the same purpose as the image. The counts and the area say what
the map shows and the list gives what is in it. The constitution's rule that a portal works
without custom JavaScript (Article XIII) is met by the same text.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D4. The view opens on the spatial coverage

**Open:** the prototype fits the view to the minimum and maximum of the points it drew, which
spans the whole globe for samples on both sides of the 180th meridian.

**Chosen:** the map opens on the record's spatial coverage for the viewer (FR-008), from
specification 030.

**Why:** it is the same area the record's DataCite metadata states, it already handles the 180th
meridian and it already counts only what the viewer may open. The issue names it.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D5. Measurements are not points

**Open:** spatial coverage includes measurements with a location of their own. The prototype maps
samples only.

**Chosen:** the map places samples only (FR-007). A measurement's own location still counts in the
coverage and so in the area the map opens on.

**Why:** the panel answers "where the samples come from" and #674 and the prototype map samples.
Placing measurements too would need a second kind of point and a way to tell them apart, which
nobody has seen. The coverage is the record's stated area, so opening on it is right even when a
measurement lies outside every sample.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D6. Which samples count on a project

**Chosen:** the samples of the project's datasets that the viewer may open, as the project's
Samples figure already counts them (FR-004, FR-018).

**Why:** the panel's numbers then agree with the header's figure for every viewer, which is what a
reader will compare them with.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D7. When the panel shows

**Chosen:** the panel shows when the viewer may open at least one sample in the record (FR-001,
FR-002). With samples but no locations, it says there is nothing to map (FR-019).

**Why:** this is what the prototype does. A record with no samples has nothing the panel could say.
A record whose samples have no location tells its team the map is waiting on them.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D8. Samples at the same spot

**Open:** the prototype stops clustering past a fixed zoom, so samples at identical coordinates sit
on top of each other and only one of them can be selected.

**Chosen:** selecting samples that no zoom separates lists each of them (FR-011).

**Why:** samples split from one specimen or taken at one borehole, often share a location exactly.
Without this, some of them could never be opened from the map, against what #674 asks.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D9. A single-spot coverage opens close in

**Chosen:** a coverage that is a single spot or very small opens close in but no closer than a
fixed zoom (FR-009).

**Why:** the prototype caps the fit at a fixed zoom, so one sample does not open on a blank street
view. The requirement keeps that behaviour without fixing the number.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D10. Map in the core, on the same tiles

**Chosen:** the map is part of FairDM and draws OpenFreeMap tiles, as the sample and measurement
pages do (FR-014). #497 keeps the organization map and tiles served by the portal itself.

**Why:** the maintainer passed this split with the prototype. It is written into the boundary.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D11. Specifications this one edits

**Chosen:** the build edits 018's FR-016 so the map is no longer listed as not yet available, and
030's boundary line that left the dataset map to #497.

**Why:** a specification reads as the current state. #672 removes the placeholder from the pages,
and this feature makes the capability real, so 018 and 030 must say so when it merges.

**ADR:** none — a product decision about this feature, recorded in its specification.

### D12. The points' address resolves the record the page does

**Chosen:** the address beside each page builds the page's own plugin with the mount's model before
asking it who may open the record, and an address naming no record answers "not found".

**Why:** the plugin resolves its record from the model bound to its mount. Built without it, it
resolves no record and its visibility check lets everyone in, so a private project's samples would
be served to anyone holding the address (FR-024).

**ADR:** none — a rule of this one view, written in its docstring and pinned by its tests.

### D13. The map's methods sit on the overview plugin

**Chosen:** the points and the panel's figures are methods of the overview plugin a portal already
subclasses to change one piece of a page, beside the type mix and the charts. Only the sentence
naming the area is a standalone formatter.

**Why:** the constitution's Article X prefers a view method to a helper called by a view, and a
portal that wants different properties on a point overrides one method.

**ADR:** none — follows the existing pattern of the overview plugins.

### D14. A dataset whose records the viewer may not see maps nothing

**Chosen:** on a public dataset whose records are not yet released to the viewer, the samples the
map reads are none, so the panel is absent and the points' address answers an empty collection,
as the page's counts and charts are absent.

**Why:** one rule in one place, the dataset's own sample set, rather than a check in the page and
another in the address.

**ADR:** none — local to this feature.

### D15. A sample opened through a level on itself alone

**Open:** a viewer who holds a level on one sample in a private dataset may open that sample, so
the project's Samples figure counts it (FR-018). FR-004 counts only datasets the viewer may open.

**Chosen:** FR-018 decides it. The sample is mapped and counted, and it may lie outside the area
the map opens on, which counts only datasets the viewer may open (030).

**Why:** the panel's numbers must agree with the header's figure, which the reader compares them
with. The difference between FR-004's wording and this case goes to the specification's next
change rather than being edited here.

**ADR:** none — local to this feature.

### D16. The edits to specifications and the documentation were written directly

**Chosen:** the two tasks that made these edits were written directly while the feature was built, not handed on.

**Why:** they are prose describing what groups 1 and 2 built, with no design content and no code.

**ADR:** none — how this build was carried out.

### D17. SC-004, measured

**Chosen:** a project with 20,000 located samples was measured on the test database. Its page answered in 0.28 s with the panel's counts, and its points address answered all 20,000 points in 1.28 s, 4.5 MB before compression. The page holds no points, so it is readable before they arrive however many there are.

**Why:** the code review asked for the figure the plan promised. Nothing measured asks for a cache or a smaller answer.

**ADR:** none — a measurement of this feature.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Locations on records

- **There is no shared base model for the three fields** (D16: "`LocatedRecord.Meta` declares only `abstract = True`. `Sample.Meta` and `Measurement.Meta` each set `constraints = location_constraints()`"). `LocatedRecord` no longer exists. `Sample` and `Measurement` declare `location`, `location_elevation` and `location_uncertainty` themselves, and each `Meta` lists `location_constraints()` and `geography_index()` from `fairdm/utils/location/db.py`. Why: D30, in the same change that built the feature ("Capture, store and query locations as geospatial data", #501).
- **No admin class is a GIS admin** (research, "What already exists": "The admin — GeoDjango's `GISModelAdmin`"). No class in `fairdm/` derives from `GISModelAdmin`; `SampleChildAdmin` and `MeasurementChildAdmin` (django-polymorphic's child admin over Django's own) list the three fields in a fieldset, as D15 (ARCH-007) decided.
- **`declare_addressing` has no caller and no test** (D18). It is still defined in `fairdm/contrib/plugins/registration.py`, and nothing in `fairdm/` or `tests/` calls it, as D18 records.
- **The historical migrations still name `Point`** (SC-007 of 030: "no module … refers to `Point`"). `fairdm/contrib/contributors/migrations/0008_migrate_to_location_model.py` and the migrations of `fairdm.contrib.location` name it, which is why D30 keeps the app installed; the changelog names the removed settings, as D15 reads SC-007. No other module, setting or template does.

### Entering a location

- **There are two organisation forms, one in each module, and only one is used** (D26: "`OrganizationProfileForm` in `forms/profile.py` and the two forms in `forms/organization.py`"). `fairdm/contrib/contributors/forms/organization.py` declares one `OrganizationProfileForm`, and `forms/profile.py` declares the other. Each declares `location = LocationField(full=False, …)` and a `clean_location` that keeps the point. The organisation's editing page uses the one in `forms/profile.py` (FS-005); nothing in `fairdm/` imports the one in `forms/organization.py`, which only its own test reads.

### A measurement's location

- **The fallback is `effective_location_for(user)`** (research, "What the prototype asks for": "`Measurement.located_for()` (plan D5)"). The method is `Measurement.effective_location_for(user)`, returning an `EffectiveLocation`, and the queryset annotation is `MeasurementQuerySet.with_effective_location(user)`, as D20 records.
- **A measurement whose sample may not be opened still shows a location panel** (018's decision "The measurement page maps its sample only when the sample may be seen": the map follows the same rule as the sample's name). No map is drawn, as decided, and the panel says why: "The sample belongs to a dataset that has not been published, so its location is not shown", or that no location has been recorded for the sample (`measurement/measurement_overview.html`, FS-014).

### Finding records by where they are, and the area they cover

- **`Dataset.bbox` is gone** (D17: "`Dataset.bbox` aggregates `Extent("location")` over the dataset's samples"). `Dataset.spatial_coverage(user)` and `Project.spatial_coverage(user)` replace it, as D17's "Revisit if" foresaw, in the same change (#501).
- **The DataCite export is a writer, not a template** (D23: "`datacite44.xml` reads `dataset.spatial_coverage` (no viewer) for the box and leaves its `centroid` block"; D10: "The box is what the export already writes"). `datacite44.xml` no longer exists. `fairdm/contrib/formats/writers/datacite.py` writes a project's or a dataset's `geoLocationBox` from `spatial_coverage()` with no viewer, and a sample's or a measurement's `geoLocationPoint` from its own point, never its sample's; there is no centroid. Why: "Read a record's metadata in other formats" (#856) replaced the templates, and "Give a sample's and a measurement's DataCite its location and its dataset" (#864) added the points. The formats are FS-019's.

### Locations in the API and in spreadsheets

- **One resource carries the location columns, and the schema decides which a type offers** (D25: "The registry's resource factory puts the mixin ahead of `ModelResource` only where the type's fields list `location`, and `BaseFairDMResource` carries it for the hand-written resources"). `BaseFairDMResource` no longer exists. `RecordResource(LocatedResourceMixin, resources.ModelResource)` in `fairdm/contrib/import_export/resources.py` carries the mixin for every type, and `location_columns()` in `fairdm/contrib/import_export/schema.py` decides the columns: all four when the configuration lists `location` or lists nothing, otherwise only an elevation or uncertainty it names, with the coordinates they need, otherwise none. Each column carries a label, a description, a range and the headings an import recognises for it (for instance "lat" and "y" for the latitude). Why: "Import a spreadsheet of samples or measurements into a dataset" (#701) and "The columns of a sample or measurement type" (#700), which FS-018 holds.

### The sample map on project and dataset pages

- **The map library is a block of the shared page, not an include** (research, "Assumptions checked": "`fairdm/templates/overview/includes/map_library.html` uses `tiles.openfreemap.org`"; N3 of the planning notes: "replacing `overview/includes/map_library.html`"). `overview/includes/map_library.html` no longer exists. `overview/page.html` loads MapLibre in its `overview.map_library` block when the page sets `has_map`, and the tile styles (`liberty` for one point, `positron` for the sample map) are named in `fairdm/static/js/overview.js`. A portal that serves the library itself replaces the block (FS-009).
- **The map's numbers follow the page's Samples figure, as D15 settled** (037's FR-004: "counting only datasets the viewer may open"). On a project, `get_map_samples()` gives the project's samples `visible_to` the viewer, so a sample the viewer may open through a level on itself alone is mapped and counted, while the coverage the map opens on counts only the datasets the viewer may open. On a dataset whose records are not offered to the viewer, the map holds nothing (D14), so the same sample is neither mapped nor counted there.
