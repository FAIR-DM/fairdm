# Introduction

The opening page, read like an abstract. Short: a reader should know after this page whether the
rest of the section is worth their time.

## What FairDM is

- One paragraph. An open-source Django framework for building research data portals.
- Each portal serves one research community and holds that community's data as structured,
  validated records.
- Every portal shares one core model and adds the fields its own science needs.

## The problem

- Research communities are asked to make their data FAIR, but the infrastructure to do that is
  either generic (files in a general repository) or bespoke (a portal built from scratch).
- Two or three sentences only. The full argument is in [Background](background.md).

## The approach

- A shared core of projects, datasets, samples and measurements that every portal uses.
- Each community extends the core with its own sample and measurement types.
- The framework supplies everything that doesn't depend on the science.
- Two or three sentences. The detail is in [The FairDM approach](approach.md) and
  [Data model](data-model.md).

## Who it is for

- Research communities and groups that want a home for their data.
- Institutions and data centres that support them.
- The developers asked to build and run the portal: one person with some Python is enough.

## FairDM in use

- The Global Heat Flow Database portal, run for the World Heat Flow Database Project, is built
  on FairDM.
- What that portal shows about the framework: a community model built on the core, in daily use.
- Written fresh for this page.

## Status

- Current version and what "before 1.0" means for someone adopting it now.
- What is stable (the core model) and what is still arriving, with a link to the roadmap.
- Open source under the MIT licence, maintained at the GFZ Helmholtz Centre for Geosciences.
