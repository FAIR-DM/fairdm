### Changed

- The portal developer tutorial builds the sediment cores portal that every guide uses, in four parts. It generates the portal from the portal template, replaces the template's starter sample type with `SedimentSample`, adds `GrainSizeMeasurement`, and ends with a project, a dataset, a sample and a measurement shown in a listing, on the sample's page and in the API. Every block of code on the pages is included from the example, and tests check the values the pages quote.
- The how-to guide "Create a portal from the portal template" is replaced by the first part of the tutorial. The steps for putting a portal on GitHub moved to the deployment guide, and the table of files the template writes moved to the developing and testing guide.

### Fixed

- A portal generated from the portal template shows its own name in development, the name Copier asked for, instead of "FairDM Demo". The local `.env` now sets `DJANGO_SITE_NAME`, as `.env.example` already did for production.
