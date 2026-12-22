# Portal developers

Build a research data portal for your community with some Python and no web development. You describe your samples and measurements, and FairDM builds the portal around them.

This section is for you if you are setting up a portal for one research community, often as a researcher who writes some Python and has not used Django. Every page builds the same example, a portal for sediment cores, so what you read in one place carries over to the next.

## Tutorial

The tutorial takes you from an empty folder to a running portal, one numbered part at a time.

- [Build your first portal](tutorial/index.md)

## Guides

Each guide covers one part of a portal from end to end: what it is, how to build it and what to watch for.

- [Sample types](guides/sample-types.md)
- [Measurement types](guides/measurement-types.md)

## How to

**Your data model**

- [Register a sample or measurement type](how-to/your-data-model/register-a-sample-or-measurement-type.md)
- [Use a controlled vocabulary in a model](how-to/your-data-model/use-a-controlled-vocabulary-in-a-model.md)
- [Give a sample or measurement a location](how-to/your-data-model/give-a-registered-type-a-location.md)
- [Search a registered type by more than its name](how-to/your-data-model/search-a-registered-type-by-more-than-its-name.md)

**Forms, filters and the API**

- [Customise a sample form](how-to/forms-filters-and-the-api/customise-a-sample-form.md)
- [Add a filter to a sample type](how-to/forms-filters-and-the-api/add-a-filter-to-a-sample-type.md)
- [Write a custom form or filter for a measurement type](how-to/forms-filters-and-the-api/write-a-custom-form-or-filter-for-a-measurement-type.md)
- [Customise the admin for a measurement type](how-to/forms-filters-and-the-api/customise-the-admin-for-a-measurement-type.md)
- [Choose the fields the API returns](how-to/forms-filters-and-the-api/choose-the-fields-the-api-returns.md)
- [Change a type's API address](how-to/forms-filters-and-the-api/change-a-types-api-address.md)

**Look and content**

- [Change the portal theme](how-to/look-and-content/change-the-portal-theme.md)
- [Add a section to the home page](how-to/look-and-content/add-a-section-to-the-home-page.md)
- [Change what a home page section shows](how-to/look-and-content/change-what-a-home-page-section-shows.md)
- [Change the entrance layout](how-to/look-and-content/change-the-entrance-layout.md)
- [Change the entrance pane](how-to/look-and-content/change-the-entrance-pane.md)
- [Link to a legal document](how-to/look-and-content/link-to-a-legal-document.md)

**Settings and deployment**

- [Override a FairDM setting](how-to/settings-and-deployment/override-a-fairdm-setting.md)
- [Add an environment override module](how-to/settings-and-deployment/add-an-environment-override-module.md)
- [Deploy a portal in a container](how-to/settings-and-deployment/deploy-a-portal-in-a-container.md)
- [Add a start step to a container](how-to/settings-and-deployment/add-a-start-step-to-a-container.md)
- [Run a background worker in a container](how-to/settings-and-deployment/run-a-background-worker-in-a-container.md)
- [Back up a portal](how-to/settings-and-deployment/back-up-a-portal.md)
- [Restore a portal from a backup](how-to/settings-and-deployment/restore-a-portal-from-a-backup.md)
- [Move a portal's files and backups to S3](how-to/settings-and-deployment/move-a-portals-files-and-backups-to-s3.md)
- [Count API callers behind a proxy](how-to/settings-and-deployment/count-api-callers-behind-a-proxy.md)

**Development and testing**

- [Develop a portal on the development image](how-to/development-and-testing/develop-a-portal-on-the-development-image.md)
- [Sign in as each portal role while developing](how-to/development-and-testing/sign-in-as-each-portal-role-while-developing.md)
- [Load development data for the overview pages](how-to/development-and-testing/load-development-data-for-the-overview-pages.md)
- [Add a factory for a portal model](how-to/development-and-testing/add-a-factory-for-a-portal-model.md)
- [Test a portal with FairDM factories](how-to/development-and-testing/test-a-portal-with-fairdm-factories.md)

## Reference

The reference lists every option of what you write, with an example for each.

- [Model fields](reference/model-fields.md)

The rest of the reference you'll use is in the Framework section for now: the [sample](../framework/reference/data-model/sample.md) and [measurement](../framework/reference/data-model/measurement.md) models, [model configuration](../framework/reference/registering-types/model-configuration.md), [settings](../framework/reference/settings-and-deployment/settings.md) and [`fairdm.setup()`](../framework/reference/settings-and-deployment/configuration.md), [management commands](../framework/reference/settings-and-deployment/management-commands.md), [container images](../framework/reference/settings-and-deployment/container-images.md), [test factories](../framework/reference/development-and-testing/factories.md) and [development accounts](../framework/reference/development-and-testing/development-accounts.md).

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
```

```{toctree}
:hidden:
:caption: How to

how-to/your-data-model/index
how-to/forms-filters-and-the-api/index
how-to/look-and-content/index
how-to/settings-and-deployment/index
how-to/development-and-testing/index
```

```{toctree}
:hidden:
:caption: Reference

reference/model-fields
```
