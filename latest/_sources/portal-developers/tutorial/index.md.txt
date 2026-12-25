# Build your first portal

You can build a working research data portal for your community with two short Python files, and put it on a server. FairDM builds the pages, forms, tables and API around them.

This tutorial builds a portal for sediment cores, with the samples cut from them and the grain size measured on each. You do not need to have used Django, the web framework FairDM is built on. Every line you write is given, and every command is one you copy as it stands.

## What you will build

By the end you have a portal that:

- has a sediment sample type and a grain size measurement type, described in two short Python files,
- lists both types on its home page,
- holds a project, a dataset, a sediment sample and a grain size measurement, added in its administration interface,
- shows your records in a table, on a page of their own and through its API,
- has a form, a table, a filter set and an administration page shaped for sediment cores,
- introduces itself on its home page and sign-in page in your community's words,
- runs on a server of its own, at its own domain, over HTTPS.

## Before you start

You need:

- [Docker](https://docs.docker.com/get-started/get-docker/) with Compose 2.24 or later, which runs the portal and its database. Docker Desktop includes Compose.
- [uv](https://docs.astral.sh/uv/), which runs Copier, and Git.
- A text editor and a terminal.
- For [part 7](7-deploy-it.md), a server with Docker, a domain name, a mail account and `gpg`. The first six parts run on your own machine, so you can start without them.
- Port 8000 free on your machine.
- An internet connection, to download FairDM and the images it runs on.

## The seven parts

Each part is one page and ends with something you can see in your browser or your terminal.

1. [Create your portal](1-create-your-portal.md), which ends with the home page listing the template's starter types.
2. [Describe a sample type](2-describe-a-sample-type.md), which puts sediment samples on the home page.
3. [Add a measurement type](3-add-a-measurement-type.md), which puts grain size measurements beside them.
4. [Add your records](4-add-your-records.md), which shows a project down to one measurement in a table, on its own page and in the API.
5. [Shape the forms, tables and filters](5-shape-the-forms-tables-and-filters.md), which gives the sample a form of its own and the measurement a table and a filter.
6. [Make the home page your own](6-make-the-home-page-your-own.md), which gives the home page and the sign-in page your community's words and theme.
7. [Deploy it](7-deploy-it.md), which puts the portal on a server and ends with it answering over HTTPS.

```{toctree}
:hidden:

1-create-your-portal
2-describe-a-sample-type
3-add-a-measurement-type
4-add-your-records
5-shape-the-forms-tables-and-filters
6-make-the-home-page-your-own
7-deploy-it
```
