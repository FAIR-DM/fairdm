---
html_theme.hide_page_heading: true
---

# FairDM

```{image} _static/fairdm_light.svg
:alt: FairDM
:class: only-light
:width: 420px
```

```{image} _static/fairdm_dark.svg
:alt: FairDM
:class: only-dark
:width: 420px
```

Research data portals that are FAIR by design.

Research data is only useful when other people can find it, understand it and reuse it. Most
research groups have nobody to build the portal that makes that possible, so their data stays in
spreadsheets, shared drives and supplementary files that nobody can search.

FairDM is a Django framework for building those portals. You describe your community's samples
and measurements, and FairDM supplies the pages, permissions, metadata, contributor credit and
dataset publication, so you spend your time on the data instead of the boilerplate.
[Learn how FairDM works](about/index.md).

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} {octicon}`info;1.5em` About
:link: about/index
:link-type: doc

What FairDM is for and how it works, with the roadmap and how to contribute.
:::

:::{grid-item-card} {octicon}`people;1.5em` User guide
:link: users/index
:link-type: doc

Add, edit and publish research data in a portal.
:::

:::{grid-item-card} {octicon}`code;1.5em` Developer guide
:link: developers/index
:link-type: doc

Build a portal: define sample and measurement types, configure it and run it in production.
:::

:::{grid-item-card} {octicon}`shield-check;1.5em` Administrator guide
:link: administrators/index
:link-type: doc

Run a portal: manage people and roles, review content and check the configuration.
:::
::::

```{toctree}
:maxdepth: 1
:hidden:

about/index
developers/index
users/index
administrators/index
changelog
```
