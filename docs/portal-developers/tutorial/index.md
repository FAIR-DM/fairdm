# Build your first portal

You can build a working research data portal from an empty folder, and the only Python you write is two short files. FairDM builds the pages, forms, tables and API around them.

This tutorial builds a portal for rock samples and the density measurements made on them. You do not need to have used Django, the web framework FairDM is built on. Every file is given in full, and every command is one you copy as it stands.

## What you will build

By the end you have a portal running on your own machine that:

- has a rock sample type and a density measurement type, described in two short Python files,
- lists both types on its home page,
- holds a project, a dataset, a rock sample and a density measurement, added in its administration interface,
- shows your records in a table, on a page of their own and through its API.

## Before you start

You need:

- [Docker](https://docs.docker.com/get-started/get-docker/) with Compose, which runs the portal and its database. Docker Desktop includes Compose.
- A text editor and a terminal.
- Port 8000 free on your machine.
- An internet connection, to download FairDM and the images it runs on.

## The five stages

Each stage is one page and ends with something you can see in your browser or your terminal.

1. [Set up the portal](1-set-up-the-portal.md), which ends with an empty portal open in your browser.
2. [Describe a sample type](2-describe-a-sample-type.md), which puts rock samples on the home page.
3. [Add a measurement type](3-add-a-measurement-type.md), which puts density measurements beside them.
4. [Add your records](4-add-your-records.md), from a project down to one measurement.
5. [Browse your records](5-browse-your-records.md) in a table, on their own pages and in the API.

```{toctree}
:hidden:

1-set-up-the-portal
2-describe-a-sample-type
3-add-a-measurement-type
4-add-your-records
5-browse-your-records
```
