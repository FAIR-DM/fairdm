# Portal developers

Build a research data portal for your community with some Python and no web development. You describe your samples and measurements, and FairDM builds the portal around them.

This section is for you if you are setting up a portal for one research community, often as a researcher who writes some Python and has not used Django. A real portal starts from the [portal template](how-to/create-a-portal-from-the-portal-template.md), which generates a working portal to build on. Every page builds the same example, a portal for sediment cores, so what you read in one place carries over to the next.

## Tutorial

The tutorial takes you from an empty folder to a running portal, one numbered part at a time.

- [Build your first portal](tutorial/index.md)

## Guides

Each guide covers one part of a portal from end to end: what it is, how to build it and what to watch for.

- [Sample types](guides/sample-types.md)
- [Measurement types](guides/measurement-types.md)
- [Fields](guides/fields.md)
- [Registering a type](guides/registering-a-type.md)
- [Forms, tables, filters and the admin](guides/forms-tables-filters-and-the-admin.md)
- [The API](guides/the-api.md)
- [The home page and the portal's look](guides/home-page-and-look.md)
- [Settings](guides/settings.md)
- [Deployment](guides/deployment.md)
- [Developing and testing](guides/developing-and-testing.md)

## How to

The how-to guides cover starting a portal from the portal template, and specialised tasks that a portal meets once it is running.

- [Create a portal from the portal template](how-to/create-a-portal-from-the-portal-template.md)
- [Update a portal to a newer FairDM](how-to/update-a-portal-to-a-newer-fairdm.md)
- [Back up a portal](how-to/back-up-a-portal.md)
- [Restore a portal from a backup](how-to/restore-a-portal-from-a-backup.md)
- [Move a portal's files and backups to S3](how-to/move-a-portals-files-and-backups-to-s3.md)
- [Count API callers behind a proxy](how-to/count-api-callers-behind-a-proxy.md)
- [Run a background worker in a container](how-to/run-a-background-worker-in-a-container.md)
- [Add a start step to a container](how-to/add-a-start-step-to-a-container.md)

## Reference

The reference lists every option of what you write, with an example for each.

- [Model fields](reference/model-fields.md)
- [Sample](reference/sample.md)
- [Measurement](reference/measurement.md)
- [Model configuration](reference/model-configuration.md)
- [Form and filter mixins](reference/form-and-filter-mixins.md)
- [Home page](reference/home-page.md)
- [Entrance pages](reference/entrance-pages.md)
- [Configuration](reference/configuration.md)
- [Settings](reference/settings.md)
- [Management commands](reference/management-commands.md)
- [Container images](reference/container-images.md)
- [Test factories](reference/factories.md)
- [Development accounts](reference/development-accounts.md)

```{toctree}
:hidden:
:caption: Tutorial

tutorial/index
```

```{toctree}
:hidden:
:caption: Guides

guides/sample-types
guides/measurement-types
guides/fields
guides/registering-a-type
guides/forms-tables-filters-and-the-admin
guides/the-api
guides/home-page-and-look
guides/settings
guides/deployment
guides/developing-and-testing
```

```{toctree}
:hidden:
:caption: How to

how-to/create-a-portal-from-the-portal-template
how-to/update-a-portal-to-a-newer-fairdm
how-to/back-up-a-portal
how-to/restore-a-portal-from-a-backup
how-to/move-a-portals-files-and-backups-to-s3
how-to/count-api-callers-behind-a-proxy
how-to/run-a-background-worker-in-a-container
how-to/add-a-start-step-to-a-container
```

```{toctree}
:hidden:
:caption: Reference

reference/model-fields
reference/sample
reference/measurement
reference/model-configuration
reference/form-and-filter-mixins
reference/home-page
reference/entrance-pages
reference/configuration
reference/settings
reference/management-commands
reference/container-images
reference/factories
reference/development-accounts
```
