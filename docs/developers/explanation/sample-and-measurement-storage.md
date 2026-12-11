# Sample and measurement storage

FairDM stores each sample and measurement type in a table of its own, joined to one base table that holds everything shared. Every type is a real database schema, and everything the types have in common is written once.

`Sample` and `Measurement` are base models, and each type you define is a subclass of one of them. FairDM uses [django-polymorphic](https://django-polymorphic.readthedocs.io/) for this, which builds on Django's multi-table inheritance.

With multi-table inheritance, the shared fields live in the base model's table and each subclass has a table of its own for the fields it adds. A one-to-one link joins the two. For a `RockSample`, the base table holds the name, the dataset, the location and the other fields every sample has. The `RockSample` table holds `rock_type`, `weight_grams` and the rest, and points back at the base row.

django-polymorphic adds a column to the base table that records which concrete type each row is. That column is what lets a query on the base model return the right subclass.

```{mermaid}
erDiagram
    Sample ||--o| RockSample : "is a"
    Sample ||--o| WaterSample : "is a"
    Measurement ||--o| XRFMeasurement : "is a"
    Measurement ||--o| ICPMSMeasurement : "is a"
```

## Querying base and type

You can ask for records at either level.

- `Sample.objects` returns every sample, and each result is an instance of its own type. A list of samples can hold a `RockSample` next to a `WaterSample`, and each shows its own fields.
- `RockSample.objects` returns only rock samples.

django-polymorphic reads the base rows first and then loads the type-specific columns with one further query for each type in the result. A list from `Sample.objects` therefore costs one query plus one for each type it holds, so a list that mixes two types costs three.

Everything that is the same for all types attaches to the base model, so it works for any type without extra code:

- the dataset a sample or measurement belongs to
- descriptions, dates, identifiers and credits
- relations between samples
- the sample a measurement was made on

A measurement refers to a sample, not to a rock sample or a water sample, so it can name a sample of any type. Pages, the API and the collections that list records across types use the same property.

## Why store it this way

**Each type is a real schema.** A type's fields are columns with the types, constraints and validators you declare, so the database enforces them. The alternative was to keep type-specific values in a JSON column or a generic key-value structure. That is easy to create and hard to validate, filter or index, and it moves the schema out of code and into data. [The constitution](https://github.com/FAIR-DM/fairdm/blob/main/CONSTITUTION.md) asks for domain structure as explicit Django models with declarative fields, not ad-hoc runtime structures, which is also what lets a portal be [declared instead of coded](configuration-over-code.md).

**Shared things are written once.** A single base table means a dataset's samples can be listed, counted, related and credited without knowing in advance which types exist. A portal that adds a type later does not have to change how any of that works.

**Types are ordinary Django models.** You write them as you would any model. They get migrations, the Django admin, validators and the ORM, and the registry can read their fields to build [forms, tables, filters and API serializers](what-registering-a-type-produces.md).

## What it rules out

**The base model cannot be saved.** `Sample` and `Measurement` are never records in their own right, only the shared part of a type. Saving one raises a validation error. A form or the admin shows the error, and saving the model directly, loading a fixture or running a factory raises it too. A type must be a concrete subclass.

**The registry refuses the base models.** Registering `Sample` or `Measurement` itself, or an abstract model, is refused when the registration is read, so a mistake stops the portal at start-up.

**A type cannot reuse a reserved name.** Every sample and measurement already has `location`, `location_elevation` and `location_uncertainty`, because [a location is a value on each record](../../adr/0032-a-location-is-a-value-on-each-record.md). A type that declares a field of the same name clashes with the inherited one, and Django refuses the model.

**Reading a type's own fields costs a join.** The price of a table for each type is that a type's own fields live in a second table. A list of one type read through its own model joins that table in the same query. A list that mixes types needs the extra query for each type described above.

## Projects and datasets

Projects and datasets are not polymorphic. They have one shape in every portal, which is part of what makes portals interoperable. Samples and measurements are where [the core data model](../../about/data-model.md) lets a portal add its own types.
