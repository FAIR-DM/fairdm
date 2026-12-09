# Data model

The core model every portal shares and how a community extends it. Written for someone
deciding whether their data fits, not as a developer reference.

## The four levels

- Project, dataset, sample, measurement, and how they nest.
- A diagram.

## Project

- The research effort the data belongs to: aims, funding, people, status.

## Dataset

- A citable collection of samples and measurements, with its own licence, descriptions and
  credits.
- The unit that is made public and, later, formally published.

## Sample

- A physical or conceptual object that was studied, where it came from, and how samples relate
  to each other (for example a parent sample and its subsamples).

## Measurement

- A value or observation made on a sample.
- Measurements can be made on samples held in another dataset.

## What every record carries

- Descriptions of typed kinds (abstract, methods and others), key dates, identifiers, keywords,
  locations and contributors.
- Types drawn from controlled vocabularies. See [Standards](standards.md).

## People and organizations

- Contributors are people and organizations, credited on any record with a role.
- See [Attribution](features/attribution.md).

## Extending the core

### A community's own sample and measurement types

- A short example: a rock sample type and a density measurement type.
- The fields belong to the community. The database enforces them.

### What each type gets

- List and overview pages, forms, tables, filters, an API endpoint, import and export, a place in
  the navigation.

## Why the core is fixed

- Fixed where interoperability depends on it, open where the science differs.
- What a fixed core rules out, and why that is the right trade.

## Sharing a data model between communities

- *(planned)* A community's types installed as a package in another portal.
