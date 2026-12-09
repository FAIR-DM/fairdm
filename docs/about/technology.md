# Technology and maintenance

FairDM is built from widely used open source software, so that a small team can run a portal
safely and keep it running for years.

A research portal has to outlast the project that builds it, so FairDM is built on tools that
have already lasted. It is written in [Python](https://www.python.org/) with
[Django](https://www.djangoproject.com/), a web framework whose releases receive security and
data-loss fixes for three years {cite:p}`django2026release`. Data is held in
[PostgreSQL](https://www.postgresql.org/), whose major versions are supported for five years
{cite:p}`postgresql2026versioning`, with the [PostGIS](https://postgis.net/) extension for
locations. Work that shouldn't hold up a page, such as writing backups, runs in the background
in [Celery](https://docs.celeryq.dev/), and [Redis](https://redis.io/) holds the cache and the
queue of waiting tasks. FairDM's own container setup runs [Valkey](https://valkey.io/), an open
source fork of Redis that works in its place. All of these are open source and maintained by
large communities. Security fixes arrive from the people who know the code best, and a portal's
developers can find answers, documentation and help for the tools it is built on without relying
on FairDM's maintainers alone.

## How a portal is built

A portal has three parts. FairDM provides the core, with its records, people, permissions,
interface, API and imports. A community's own code adds the sample and measurement types
particular to its science and the settings that make the portal its own. Addons supply anything
the core leaves out, and a portal installs only those it needs. FairDM itself is assembled from
packages released and versioned on their own, among them [django-mvp](https://github.com/django-mvp/django-mvp)
for the application layout and page components,
[django-literature](https://github.com/SamuelJennings/django-literature) for publications,
[django-content-license](https://github.com/SamuelJennings/django-content-license) for licences
and [django-controlled-vocabularies](https://github.com/FAIR-DM/django-controlled-vocabularies)
for vocabularies, so that each can be improved and reused by
projects that are not FairDM portals.

Pages are drawn on the server, in Django's own templates, from a library of shared components
styled with daisyUI and Tailwind CSS. The styles come ready-built with the framework, so a
working portal needs no JavaScript build step and no frontend developer. Parts of a page that
change, such as a filtered table or a step in a form, update in place without a full reload.

## Running a portal

FairDM publishes the container images a portal is built on, and each release names the database
version it is tested with. A portal's production image starts from FairDM's runtime image, which
holds no compiler and no development tools, and runs three processes from it: the web server, a
background worker and the scheduler that starts the regular tasks. The database and the cache
run beside them.

A production portal checks its own configuration before it starts. A missing secret key, an
insecure setting or a backup without encryption stops it from starting at all, rather than
leaving it running with a weakness no one has noticed. Each problem has a code and a page in
the documentation that explains how to fix it. Once a portal is running, its errors can be sent
to Sentry for the developers to follow up, and a control room in the administration interface
shows whether the cache and the background workers are working.

## Keeping data safe

A community's portal may hold the only structured copy of decades of its data, so backups are
part of the framework, not left for each portal to add. A portal backs up its database and its
uploaded files every week without any configuration, keeps the four most recent backups of each
by default, and removes older ones. The schedule and the number kept can be changed in the
administration interface and the settings. Backups can be written to a volume on the server or to
S3-compatible object storage, in a bucket of their own, kept apart from the portal's files. A
production portal that keeps its backups only on its own disk is warned, since a backup on the
same machine is lost with it.

Every backup is encrypted. A production portal refuses to start without an encryption key, and
it holds only the public half of that key. The private key, which is needed to read a backup,
is kept away from the server. A backup copied from storage can't be read without it, and an
attacker who takes over the portal itself still can't read its earlier backups.

A backup is only worth what can be restored from it. A portal is restored from its backups with
the standard restore commands of the tools it is built on, and the same steps can be rehearsed
in a separate, empty deployment, which proves that a backup and its key work without touching
the running portal.

## How FairDM is developed

FairDM's code, issues and plans are public on GitHub, under the MIT licence. More than 5,000
automated tests run on every change, including tests that drive a real browser, and they run
inside FairDM's development image, the one a portal's production image is built from, against
the database version a release declares. Updates to FairDM's own dependencies are proposed automatically each week and
accepted only when the tests pass. Every release is published on the Python Package Index and
recorded in the changelog, and the reasoning behind more than fifty design decisions is kept in
published decision records.

## Status and direction

FairDM's current release is 0.9.0, from December 2026. Before version 1.0, a release can still
change how a portal is built. Version 1.0 will follow
once every goal the [roadmap](../ROADMAP.md) marks as expected has been met, and from then on, a
change that could break a portal will only arrive in a new major version
{cite:p}`preston2013semver`.

## Who maintains FairDM

FairDM is developed and maintained at the [GFZ Helmholtz Centre for
Geosciences](https://www.gfz.de/en/) in Potsdam, which supports its development. It is developed
as part of the [World Heat Flow Database Project](https://heatflow.world), funded by the German
Research Foundation (DFG) under project number 491795283, and powers the project's
[portal for the Global Heat Flow Database](https://portal.heatflow.world).

The code is free and open to everyone else as well. Anyone can report a
problem, propose a feature or [contribute code and documentation](../contributing/index.md).
