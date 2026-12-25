# Build your first portal

You can build a working research data portal for your community with two short Python files. FairDM builds the pages, forms, tables and API around them.

This tutorial builds a portal for sediment cores, with the samples cut from them and the grain size measured on each. You do not need to have used Django, the web framework FairDM is built on. Every file is given in full, and every command is one you copy as it stands.

## What you will build

By the end you have a portal running on your own machine that:

- has a sediment sample type and a grain size measurement type, described in two short Python files,
- lists both types on its home page,
- holds a project, a dataset, a sediment sample and a grain size measurement, added in its administration interface,
- shows your records in a table, on a page of their own and through its API.

## Before you start

You need:

- [Docker](https://docs.docker.com/get-started/get-docker/) with Compose 2.24 or later, which runs the portal and its database. Docker Desktop includes Compose.
- [uv](https://docs.astral.sh/uv/), which runs Copier, and Git.
- A text editor and a terminal.
- Port 8000 free on your machine.
- An internet connection, to download FairDM and the images it runs on.

## The four parts

Each part is one page and ends with something you can see in your browser or your terminal.

1. [Create your portal](1-create-your-portal.md), which ends with the home page listing the template's starter types.
2. [Describe a sample type](2-describe-a-sample-type.md), which puts sediment samples on the home page.
3. [Add a measurement type](3-add-a-measurement-type.md), which puts grain size measurements beside them.
4. [Add your records](4-add-your-records.md), which shows a project down to one measurement in a table, on its own page and in the API.

```{toctree}
:hidden:

1-create-your-portal
2-describe-a-sample-type
3-add-a-measurement-type
4-add-your-records
```
