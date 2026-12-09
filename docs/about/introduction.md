# Introduction

FairDM lets a research community run a data portal of its own, shaped around its science and
built to the FAIR principles from the first record.

FairDM is an open source framework for building research data portals, written in Python on
Django. Each portal serves one research community and holds that community's data as structured
records rather than files: projects, the datasets within them, the samples studied and the
measurements made on them. Every portal shares the same core, and each community adds the kinds
of sample and measurement its own science needs. Everything that doesn't depend on the science
comes with the framework, from pages, forms and search to accounts, credit for contributors, an
API, spreadsheet import and export, and backups.

## The problem

Funders and publishers now expect research data to be findable, accessible, interoperable and
reusable {cite:p}`wilkinson2016fair,ec2018turningfair`, and research communities have two common places to put it.
A general repository will take any file from any discipline and keep it for the long term, but it
knows nothing about the science in it, so every dataset arrives in its own shape
{cite:p}`stall2020generalist`. A repository built for one field can hold data in a structure its
community understands, but it is expensive to build and hard to keep running. In a study of 1,727
molecular biology databases, a fifth of even the most cited were no longer accessible
{cite:p}`imker2018databases`. Most communities can afford neither a portal of their own nor the
loss of structure that comes with a general repository, and much of their data stays invisible
to anyone outside the group that made it {cite:p}`heidorn2008longtail`.

## The approach

FairDM takes the expensive part of a domain portal and builds it once, for every community. The
shared core of projects, datasets, samples and measurements follows the DataCite schema at the
dataset level, so its metadata is ready for formal publication, and the
[community's own types](data-model.md) carry as much scientific detail as the field requires. A
community describes those types in a few lines of Python, and the framework builds their forms,
tables, filters, API and file import from that description. Because every portal shares the same
core and the same open standards, portals built by different communities can be read the same
way, by people and by software.

## Who it is for

FairDM is for research communities and groups that need a structured home for their data, and
for the institutes, data centres and infrastructure programmes that support them. It is also for
the person asked to build that home. A working portal needs one developer who can write some
Python, not a team of web developers, and it runs on widely used
[open source software](technology.md) that a small team can look after for years.

## FairDM in use

FairDM powers the [portal for the Global Heat Flow Database](https://portal.heatflow.world),
built for the [World Heat Flow Database Project](https://heatflow.world). There, the heat flow
community's data is held in sample and measurement types of its own, built on the same shared
core as every other portal.

## Status

The current release is 0.9.0, from December 2026. FairDM is in use, but until version 1.0 a
release can still change how a portal is built, and the parts still being built are marked
*[planned]* throughout these pages. FairDM is free to use under the MIT licence and is developed
at the GFZ Helmholtz Centre for Geosciences in Potsdam.
