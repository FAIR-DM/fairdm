# The FairDM approach

[Background](background.md) ended with a gap. Research communities need a structured home for
their data, built around their own science, and building one shouldn't mean starting from
nothing. FairDM's answer rests on a few design decisions, which this page sets out. What a
portal provides in practice is described under [Features](features/index.md).

## Many portals, one framework

FairDM is not a repository. It doesn't hold anyone's data, and there is no central FairDM
service to deposit into. It is the software a community uses to build and run a portal of its
own: a website and database for its projects, datasets, samples and measurements, under its own
name, on its own server or its institution's.

The result is many portals rather than one large store. Each is run by people who know the
science, who decide who joins and what is private or public. A general repository serves
everyone and so can't specialise. A FairDM portal serves one community and can. What keeps these
portals from becoming another set of isolated systems is that they are all built on the same
framework, around the same core.

## A shared core, extended by each community

Every FairDM portal holds the same four kinds of record. A project is a research effort. A
dataset is a collection of results within it. A sample is an object that was studied, and a
measurement is a value or observation made on a sample. Around them are the people and
organisations who contributed, each credited with a role. Every record carries descriptions,
dates, identifiers and keywords in the same shape, and their types are terms from shared
controlled vocabularies. This core is identical in every portal. [Data model](data-model.md)
describes it in full.

What the core can't know is the science. A rock sample, a soil core and a water sample have
little in common beyond being samples. FairDM lets each community define its own sample and
measurement types, with the fields, units and validation its field needs. Each type extends the
core. A rock sample is still a sample, with everything a sample has, plus the fields that make it
a rock sample. The database keeps the shared fields in one common table and each type's own
fields beside it. A query for samples returns every sample in the portal, whatever its type,
and a query for rock samples returns only those, with all their fields.

This is the balance the FAIR principles ask for when they say that data should meet the
standards of its own community {cite:p}`wilkinson2016fair`, without giving up the common
structure that lets tools work across communities. The core makes portals interoperable. The
community's own types make the data meaningful.

## Built from configuration

A portal needs far more than a data model. It needs pages to list and show records, forms to
enter them, tables, search, an API, file import and export, accounts, permissions and a way to
run it all on a server. FairDM supplies all of this. A community describes its sample and
measurement types as ordinary Python classes, Django models, and registers each one with a short
configuration that says which fields to show. From that, the framework builds the type's form,
table, filters, API endpoint, import and export, and administration pages, and gives it a place
in the portal's navigation.

This changes who can build a research data portal. It no longer takes a team of web developers.
One person who can write some Python can describe a community's data and have a working portal.
A portal that needs more can replace any generated part with its own, one piece at a time, and
only where the default doesn't fit. The interface is rendered on the server and needs no
frontend work at all.

## FAIR by design

A framework can't make data FAIR on its own. What it can do is make the FAIR way the default, so
that each community meets the principles without having to work out how. The table below shows
what a FairDM portal does for each of the four headings of the principles
{cite:p}`wilkinson2016fair`.

| Principle | What a FairDM portal does |
|---|---|
| Findable | Every record has a stable identifier and a permanent address in the portal. Records can carry identifiers issued elsewhere, such as DOIs, IGSNs, ORCID iDs and ROR IDs, each typed from a controlled list. Lists can be filtered and the portal can be searched. |
| Accessible | Records are reached over standard web protocols, as pages and through a REST API, under the same access rules. People sign in, and scripts use tokens. A dataset's description can be public while its samples and measurements are still held back. |
| Interoperable | Every portal shares the core model. Description, date, identifier and role types are terms from published vocabularies, each with its own persistent web address. Records link to related records, and to resources elsewhere, through typed identifiers. |
| Reusable | Datasets carry a licence, typed descriptions such as an abstract and methods, and credited contributors with their roles. Samples record where they came from, and measurements name the sample they were made on. Each community's own types carry the standards of its field. |

Some of this is still being built. Metadata embedded in each page for search engines, and
harvesting by other services, are planned, and these pages label them as planned wherever they
come up. Other things only people can supply. A portal can ask for an abstract and a licence and
show what is missing, but it can't judge whether the abstract is accurate or the data is sound.
That stays with the people who made it. [Standards](standards.md) describes each standard named
here.

## Built to last

Research portals often outlive the projects that fund them, and the data in them has to outlive
both. FairDM is designed with that in mind. The core model changes slowly and deliberately,
because portals, tools and stored data all depend on it. New capabilities arrive as addons that
a portal installs if it needs them, not as changes to the core. FairDM is built on
long-established open-source tools, Python, Django and PostgreSQL among them, and is itself open
source under the MIT licence. [Technology and maintenance](technology.md) covers this in more
detail, including how a portal's data is backed up.

FairDM also stays out of work that belongs to others. It is not a data publisher. A portal can
make a dataset public and prepare it for formal publication, but it doesn't register DOIs or
review datasets. That remains the job of data publishers and repositories, as
[Publication](features/publication.md) explains. Nor does FairDM hold any community's data model
itself. Those belong to the portals built on it.
