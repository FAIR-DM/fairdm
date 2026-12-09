# Data model

Every FairDM portal stores its data in the same core model of projects, datasets, samples and
measurements. Each research community extends that core with the kinds of sample and measurement
its own science needs, and the shared core is what lets portals built by different communities
be read together.

## The four levels

The core has four levels of record, which nest in the order a research effort usually unfolds.

```{mermaid}
erDiagram
    Project |o--o{ Dataset : "may hold"
    Dataset ||--o{ Sample : holds
    Dataset ||--o{ Measurement : holds
    Sample ||--o{ Measurement : "is measured by"
```

A **project** is the research effort itself: a grant, a collaboration or a programme. It carries
what is true of the whole effort, such as its descriptions, its funding, the organisation that owns it
and a status that runs from concept and planning through to complete, with a further status for
projects looking for collaborators. A project groups datasets, although a dataset doesn't have
to belong to one.

A **dataset** is a coherent collection of results, and it is the unit that is cited, made public
and, later, formally published. It carries what a data publisher needs to describe it, in the
shape of the DataCite Metadata Schema {cite:p}`datacite2024schema`: a licence, descriptions such as
an abstract and methods, the people and organisations credited on it, and its relations to
published literature, using DataCite's relation types such as "is cited by" or "is supplement
to". A dataset has two separate controls. One decides whether its description can be read
outside its team, and the other decides whether the samples and measurements in it are released.
A dataset can therefore be visible while its data is still held back, which is what the FAIR
principles ask when they say metadata should stay accessible even where the data is not
{cite:p}`wilkinson2016fair`.

A **sample** is an object that was collected, prepared or studied, such as a rock, a water sample
or a tissue section. It belongs to the dataset it was first described in, carries its own
location, and has a custody status from a controlled vocabulary, such as available, stored or
destroyed, that says where the physical specimen is. Samples can be related to one another, so a
drill core can be divided into depth intervals and each interval remains a sample in its own
right, linked to the core it came from. A sample can carry an IGSN, the persistent identifier for
physical samples, which since IGSN's partnership with DataCite is registered as a DataCite DOI
{cite:p}`klump2021igsn`.

A **measurement** is a value or observation made on a sample, such as a concentration, a density
or an age. It always names the sample it was made on, and that sample may belong to a different
dataset. A field team can describe its samples in one dataset while a laboratory records its
analyses in another, so each group manages its own records and the link between a result and its
sample is never lost. A measurement records its value and, where there is one, the uncertainty
beside it. It can hold its own location, and where it has none the portal shows the location of
its sample.

## What every record carries

All four levels share a common set of fields, so any tool can treat any record the same way.
Every record has a name, an optional image and a short identifier that is generated when it is
created, never changes and gives the record a permanent address in the portal. Its descriptions,
dates and identifiers are typed. An abstract, a methods statement, a collection period, a DOI or
an IGSN is each one row of a named type, and the types are terms from published controlled
vocabularies, each with its own persistent web address. Dates can be partial, so a record can say
"2021" or "June 2021" when the day isn't known. Keywords are drawn from controlled vocabularies,
and free tags sit beside them for the terms a vocabulary doesn't yet hold.

Every record also names the people and organisations behind it. A credit links a person or an
organisation to a record with one or more roles, such as creator, data collector or project
leader, and records the organisation a person was working for at the time. People and
organisations carry their own identifiers, an ORCID iD or a ROR ID, so that a credit points to
the same person or institution wherever it appears. The shape of a credit follows what DataCite
asks of a creator or contributor {cite:p}`datacite2024schema`. [Attribution](features/attribution.md)
describes how credit works in a portal.

## Extending the core

The core knows nothing about any particular science, and it isn't meant to. Each community
describes its own kinds of sample and measurement as Python classes that extend FairDM's base
`Sample` and `Measurement` models, adding the fields its data needs. A water quality community
might describe a water sample and a pH measurement like this.

```python
from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models


class WaterSample(Sample):
    water_body = models.CharField(max_length=200)
    depth = models.FloatField(help_text="Sampling depth below the surface, in metres.")


class PHMeasurement(Measurement):
    value = models.FloatField(help_text="pH at 25 °C.")
    uncertainty = models.FloatField(null=True, blank=True)
```

A water sample is still a sample, with a name, a location, credits, identifiers and everything
else the core provides, plus the fields that make it a water sample. The database enforces those
fields, so every value goes in with the meaning, type and constraints the community set. Once a
type is registered with the portal, it gets its own pages, forms, tables, filters, API endpoint
and spreadsheet import and export with no further code. [The FairDM approach](approach.md)
explains why the framework works this way, and the
[developer tutorial](../developers/tutorial.md) builds a portal from such types step by step.

In the database, the fields every sample shares sit in one common table and each type keeps its
own fields in a table beside it. A query for samples returns every sample in the portal, each as
its own type, while a query for water samples returns only those. A portal can hold as many types
as its community needs, side by side, and records of different types can still be listed,
searched and linked together.

## Why the core is fixed

A community can add as many types as it likes, but it can't change the shape of projects and
datasets or the way the four levels connect. That restriction is deliberate. Because every
portal shares the same core, a tool or a script written against one portal understands the
structure of all of them. Because the dataset level follows the DataCite schema, its metadata can
be handed to a data publisher without being remapped for each portal. And because research
portals usually outlive the projects that fund them, a core that changes slowly and deliberately
is one that a small community can keep running for years. Domain detail belongs in the
community's own types, where there is room for as much of it as the science requires. Those types
are ordinary Python code, so they can be packaged and installed in another portal. *(Planned)*
Installing a package of types will be all a receiving portal needs to do, so
that communities working on similar material can share one data model rather than each defining
its own.
