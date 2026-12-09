# The FairDM approach

How FairDM answers the problem set out in [Background](background.md). This page covers the
design ideas, not the mechanics.

## A framework for many portals

- FairDM is not a repository. It is the software each community uses to run its own portal.
- Many portals, each run by its community, instead of one central store for everything.

## A shared core, extended by each community

- Every portal has the same projects, datasets, samples and measurements, with the same shape
  for credit, identifiers, descriptions and dates.
- Each community adds sample and measurement types with the fields its science needs.
- The shared core is what lets one tool read many portals. The extensions are what make the
  data meaningful within a discipline.
- The detail is in [Data model](data-model.md).

## Built from configuration

- A community describes its types as Django models and registers them. The framework builds the
  pages, forms, tables, filters, API and import and export around them.
- Why this lowers the barrier: one person with some Python, not a web development team.
- Complexity only where a portal needs it.

## Run by the community

- A portal is run on the community's own server or its institution's, by people who know the
  science.
- The community decides who joins, what is private and what is public. See
  [Community](features/community.md).

## FAIR by design

- A table with one row for each principle:
  - **Findable:** stable identifiers and a page for every record, search, typed external
    identifiers, keywords.
  - **Accessible:** pages and a REST API under the same access rules. Metadata stays visible
    when data is restricted.
  - **Interoperable:** the shared core, controlled vocabularies, metadata in DataCite's shape.
  - **Reusable:** licences, descriptions of methods, credited contributors, provenance of
    samples.
- What a framework can't do: write an accurate abstract or judge the quality of the data. That
  stays with the people who made it.
- Links to [Standards](standards.md) for each standard named.

## A stable backbone

- Research portals outlive their funding. The core model changes slowly and deliberately.
- New capabilities arrive as addons rather than changes to the core.

## What FairDM does not do

- It is not a data publisher and does not register DOIs. See
  [Publication](features/publication.md).
- It is not a general content management system or a library of parts.
- It doesn't hold domain models itself. Those belong to the portals built on it.
