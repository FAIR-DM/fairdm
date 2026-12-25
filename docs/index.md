---
html_theme.hide_page_heading: true
---

# FairDM

```{image} _static/fairdm_light.svg
:alt: FairDM
:class: only-light
:width: 420px
```

```{image} _static/fairdm_dark.svg
:alt: FairDM
:class: only-dark
:width: 420px
```

Give your research community a home for its data that the world can find, cite and build on.
Describe your samples and measurements in a few lines of Python and FairDM builds the portal
around them.

Every field of science produces data that only makes sense in context: where a sample came from,
how it was measured and who did the work. Too often that context is lost in spreadsheets, shared
drives and supplementary files that nobody else can search. A community that wanted better has
had two choices. It could pay for a bespoke portal that works like no other, or settle for a
general repository that stores files but knows nothing about its science.

FairDM exists to close that gap. It is an open-source Django framework that gives every portal
the same solid backbone of projects, datasets, samples and measurements, with credit for
contributors, access control and publication-ready metadata built in. Your community adds only
what is unique to its science. Because every portal shares one structure, a tool written for one
can read them all. And a research group with one person who knows some Python can run
infrastructure that once took a whole team.

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} {octicon}`info;1.5em` About
:link: about/index
:link-type: doc

What FairDM is, why we built it and where it is heading. Read about the ideas behind the
framework, the problems it sets out to solve and how you can help shape what comes next.
:::

:::{grid-item-card} {octicon}`people;1.5em` User guide
:link: users/index
:link-type: doc

Learn how to add, edit and publish research data in a FairDM-powered portal. Share your work
with collaborators when you are ready and get credit for every contribution.
:::

:::{grid-item-card} {octicon}`shield-check;1.5em` Administrator guide
:link: administrators/index
:link-type: doc

Learn how to run your FairDM-powered portal day to day. Manage people and their roles, review
new content and keep your portal's configuration healthy.
:::

:::{grid-item-card} {octicon}`code;1.5em` Portal developers
:link: portal-developers/index
:link-type: doc

Build a portal for your community with some Python and no web development. Describe the
samples and measurements of your field as models and FairDM gives you the pages to go with them.
:::

:::{grid-item-card} {octicon}`stack;1.5em` Framework
:link: framework/index
:link-type: doc

Extend FairDM with plugins, addons and services of your own, or work on the framework itself:
how each part is built, where to hook in and what it guarantees.
:::
::::

## What every portal comes with

Everything that doesn't depend on your science is already built, so your effort goes into what
makes your data yours.

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} {octicon}`database;1.5em` A data model that fits your science
:link: about/data-model
:link-type: doc

A shared backbone of projects, datasets, samples and measurements. You add the fields your
discipline needs and the database checks every value.
:::

:::{grid-item-card} {octicon}`mortar-board;1.5em` Credit where it's due
:link: about/features/attribution
:link-type: doc

Every record names the people and organizations behind it and the role each one played.
Contributors sign in with their ORCID.
:::

:::{grid-item-card} {octicon}`lock;1.5em` You decide who sees what
:link: about/features/community
:link-type: doc

Keep work private while it is in progress. Give collaborators access record by record and
publish when you are ready.
:::

:::{grid-item-card} {octicon}`plug;1.5em` An API for every record
:link: about/features/import-and-export
:link-type: doc

Every record and every type you add can be read and changed through a REST API, so your
scripts and analysis tools can work with the portal directly.
:::

:::{grid-item-card} {octicon}`location;1.5em` A place on the map
:link: about/features/discovery
:link-type: doc

Every sample and measurement carries a location the database can search, and a location stays
hidden from anyone who may not see the record.
:::

:::{grid-item-card} {octicon}`verified;1.5em` Ready for a DOI
:link: about/features/publication
:link-type: doc

Datasets carry the metadata DataCite asks for, so the step from your portal to a citable DOI is
a short one.
:::
::::

## From model to portal

A sample type is a Django model. Add the fields your science needs, register the model and your
portal has everything to go with it.

`````{tab-set}
````{tab-item} models.py
```python
from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models


class RockSample(Sample):
    rock_type = models.CharField(max_length=100)
    collection_date = models.DateField()
    weight_grams = models.FloatField(null=True, blank=True)


class DensityMeasurement(Measurement):
    value = models.FloatField(help_text="Density in grams per cubic centimetre.")
    uncertainty = models.FloatField(null=True, blank=True)
    method = models.CharField(max_length=200, blank=True)
```
````

````{tab-item} config.py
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
````
`````

From those two files your portal gets pages to list and view each type, forms, tables, search
filters, an API and data import and export. The [tutorial](portal-developers/tutorial/index.md) walks you
through it from an empty project.

## Built on tools you can trust

FairDM stands on tools with long track records and large communities: Python and Django,
PostgreSQL with PostGIS, Redis and Celery. Pages are rendered on the server and styled with
Tailwind CSS and daisyUI, so a portal looks finished without any frontend work. Container images
take it from your laptop to a server. [Technology and maintenance](about/technology.md)
explains each choice.

## In use

FairDM powers [heatflow.world](https://heatflow.world), the new home of the World Heat Flow
Database and more than a century of heat flow measurements from around the world.

## Free and open source

FairDM is free to use under the MIT licence. The code, the issues and the plans for what comes
next are all on [GitHub](https://github.com/FAIR-DM/fairdm). Whether you want to fix a typo,
report a bug or propose a feature, [Contributing](contributing/index.md) shows you how to start.

## Acknowledgements

FairDM is developed at the [GFZ Helmholtz Centre for Geosciences](https://www.gfz.de/en/) in
Potsdam, which supports its development. It is the framework powering the
[World Heat Flow Database Project](https://heatflow.world) and the Global Heat Flow Database. The
German Research Foundation (DFG) funds that project under project number 491795283.

::::{grid} 1 3 3 3
:gutter: 3

:::{grid-item-card}
:link: https://www.gfz.de/en/
:class-body: sd-d-flex-row sd-align-major-center sd-align-minor-center

```{image} _static/supporters/gfz.png
:alt: GFZ Helmholtz Centre for Geosciences
```
:::

:::{grid-item-card}
:link: https://heatflow.world
:class-body: sd-d-flex-row sd-align-major-center sd-align-minor-center

```{image} _static/supporters/whfd.png
:alt: World Heat Flow Database Project
```
:::

:::{grid-item-card}
:link: https://www.dfg.de/en/
:class-body: sd-d-flex-row sd-align-major-center sd-align-minor-center

```{image} _static/supporters/dfg.png
:alt: Deutsche Forschungsgemeinschaft, German Research Foundation
```
:::
::::

```{toctree}
:maxdepth: 1
:hidden:

about/index
users/index
administrators/index
portal-developers/index
framework/index
changelog
reference/glossary
```
