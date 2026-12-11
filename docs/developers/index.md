# Developers

This section is for you if you build a research data portal on FairDM and deploy it. You define
your community's sample and measurement types, configure and extend the portal's pages, and run
it in production. If you are new, start with the tutorial. How-to guides take you through one
task each, reference pages describe the settings, models, components and APIs, and the
explanation covers why parts of FairDM work as they do. Explanation every reader needs is in the
[about pages](../about/index.md).

## Tutorial

- [Build your first sample and measurement types](tutorial.md)

## How to

**Sample and measurement types**

- [Add a sample type](how-to/sample-and-measurement-types/add-a-sample-type.md)
- [Add a measurement type](how-to/sample-and-measurement-types/add-a-measurement-type.md)
- [Register a sample or measurement type](how-to/sample-and-measurement-types/register-a-sample-or-measurement-type.md)
- [Add queryset methods to a measurement type](how-to/sample-and-measurement-types/add-queryset-methods-to-a-measurement-type.md)
- [Customise the admin for a measurement type](how-to/sample-and-measurement-types/customise-the-admin-for-a-measurement-type.md)
- [Record sample relationships](how-to/sample-and-measurement-types/record-sample-relationships.md)
- [Use a controlled vocabulary in a model](how-to/sample-and-measurement-types/use-a-controlled-vocabulary-in-a-model.md)
- [Loop over the registered types](how-to/sample-and-measurement-types/loop-over-the-registered-types.md)
- [Search a registered type by more than its name](how-to/sample-and-measurement-types/search-a-registered-type-by-more-than-its-name.md)

**Forms and filters**

- [Add a filter to a sample type](how-to/forms-and-filters/add-a-filter-to-a-sample-type.md)
- [Customise a sample form](how-to/forms-and-filters/customise-a-sample-form.md)
- [Use a sample form in a view](how-to/forms-and-filters/use-a-sample-form-in-a-view.md)
- [Write a custom form or filter for a measurement type](how-to/forms-and-filters/write-a-custom-form-or-filter-for-a-measurement-type.md)
- [Add a record field to a form](how-to/forms-and-filters/add-a-record-field-to-a-form.md)
- [Narrow a record field by another field](how-to/forms-and-filters/narrow-a-record-field-by-another-field.md)
- [Restrict a record field to one sample type](how-to/forms-and-filters/restrict-a-record-field-to-one-sample-type.md)
- [Add search and sort to a list view](how-to/forms-and-filters/add-search-and-sort-to-a-list-view.md)
- [Filter a list by a record](how-to/forms-and-filters/filter-a-list-by-a-record.md)
- [Filter projects by vocabulary keywords](how-to/forms-and-filters/filter-projects-by-vocabulary-keywords.md)

**Record pages**

- [Extend an overview page](how-to/record-pages/extend-an-overview-page.md)
- [Add an action to an overview page](how-to/record-pages/add-an-action-to-an-overview-page.md)
- [Give a sample or measurement type its own overview page](how-to/record-pages/give-a-sample-or-measurement-type-its-own-overview-page.md)
- [Change how the team page looks](how-to/record-pages/change-how-the-team-page-looks.md)
- [Change what the edit details page offers](how-to/record-pages/change-what-the-edit-details-page-offers.md)

**Site pages and appearance**

- [Change the portal theme](how-to/site-pages-and-appearance/change-the-portal-theme.md)
- [Add a section to the home page](how-to/site-pages-and-appearance/add-a-section-to-the-home-page.md)
- [Change what a home page section shows](how-to/site-pages-and-appearance/change-what-a-home-page-section-shows.md)
- [Change the entrance layout](how-to/site-pages-and-appearance/change-the-entrance-layout.md)
- [Change the entrance pane](how-to/site-pages-and-appearance/change-the-entrance-pane.md)
- [Add a panel to the dashboard](how-to/site-pages-and-appearance/add-a-panel-to-the-dashboard.md)
- [Customise a generated component](how-to/site-pages-and-appearance/customise-a-generated-component.md)
- [Render markdown in a template](how-to/site-pages-and-appearance/render-markdown-in-a-template.md)

**Plugins and addons**

- [Create a plugin](how-to/plugins-and-addons/create-a-plugin.md)
- [Add pages to a plugin](how-to/plugins-and-addons/add-pages-to-a-plugin.md)
- [Restrict a plugin to some users](how-to/plugins-and-addons/restrict-a-plugin-to-some-users.md)
- [Create an addon](how-to/plugins-and-addons/create-an-addon.md)

**People and accounts**

- [Credit a person on a record](how-to/people-and-accounts/credit-a-person-on-a-record.md)
- [Create a ghost person](how-to/people-and-accounts/create-a-ghost-person.md)
- [Import people from a list of ORCID iDs](how-to/people-and-accounts/import-people-from-orcid.md)
- [Sync a profile from ORCID or ROR without Celery](how-to/people-and-accounts/sync-a-profile-from-orcid-or-ror-without-celery.md)
- [Customise the profile form](how-to/people-and-accounts/customise-the-profile-form.md)
- [Extend the profile-claiming flow](how-to/people-and-accounts/extend-the-profile-claiming-flow.md)
- [Configure the agreement check](how-to/people-and-accounts/configure-the-agreement-check.md)
- [Link to a legal document](how-to/people-and-accounts/link-to-a-legal-document.md)

**Roles and permissions**

- [Define a portal role of your own](how-to/roles-and-permissions/define-a-portal-role-of-your-own.md)
- [Change who can open the control room](how-to/roles-and-permissions/change-who-can-open-the-control-room.md)
- [Grant object permissions on a polymorphic model](how-to/roles-and-permissions/grant-object-permissions-on-polymorphic-models.md)
- [Show part of a page to a record's team](how-to/roles-and-permissions/show-part-of-a-page-to-a-records-team.md)

**Locations**

- [Give a sample or measurement a location](how-to/locations/give-a-registered-type-a-location.md)
- [Find records by where they are](how-to/locations/find-records-by-where-they-are.md)
- [Import and export locations](how-to/locations/import-and-export-locations.md)
- [Place an organization on a map](how-to/locations/place-an-organization-on-a-map.md)

**Import and export**

- [Register an import definition](how-to/import-and-export/register-an-import-definition.md)
- [Add a transform for another format](how-to/import-and-export/add-a-transform-for-another-format.md)

**REST API**

- [Add a viewset to the API router](how-to/rest-api/add-a-viewset-to-the-api-router.md)
- [Change a type's API address](how-to/rest-api/change-a-types-api-address.md)
- [Choose the fields the API returns](how-to/rest-api/choose-the-fields-the-api-returns.md)
- [Customise the API documentation](how-to/rest-api/customise-the-api-documentation.md)
- [Change the API rate limits](how-to/rest-api/change-the-api-rate-limits.md)
- [Allow only some sites to call the API](how-to/rest-api/allow-only-some-sites-to-call-the-api.md)
- [Count API callers behind a proxy](how-to/rest-api/count-api-callers-behind-a-proxy.md)
- [Restrict API tokens to some people](how-to/rest-api/restrict-api-tokens-to-some-people.md)

**Settings and deployment**

- [Override a FairDM setting](how-to/settings-and-deployment/override-a-fairdm-setting.md)
- [Add an environment override module](how-to/settings-and-deployment/add-an-environment-override-module.md)
- [Deploy a portal in a container](how-to/settings-and-deployment/deploy-a-portal-in-a-container.md)
- [Add a start step to a container](how-to/settings-and-deployment/add-a-start-step-to-a-container.md)
- [Run a background worker in a container](how-to/settings-and-deployment/run-a-background-worker-in-a-container.md)
- [Back up a portal](how-to/settings-and-deployment/back-up-a-portal.md)
- [Restore a portal from a backup](how-to/settings-and-deployment/restore-a-portal-from-a-backup.md)
- [Move a portal's files and backups to S3](how-to/settings-and-deployment/move-a-portals-files-and-backups-to-s3.md)

**Development and testing**

- [Develop a portal on the development image](how-to/development-and-testing/develop-a-portal-on-the-development-image.md)
- [Sign in as each portal role while developing](how-to/development-and-testing/sign-in-as-each-portal-role-while-developing.md)
- [Load development data for the overview pages](how-to/development-and-testing/load-development-data-for-the-overview-pages.md)
- [Add a factory for a portal model](how-to/development-and-testing/add-a-factory-for-a-portal-model.md)
- [Test a portal with FairDM factories](how-to/development-and-testing/test-a-portal-with-fairdm-factories.md)

**Upgrading FairDM**

- [Upgrade a portal to django-literature 0.3](how-to/upgrading-fairdm/upgrade-a-portal-to-django-literature-0-3.md)
- [Upgrade a portal to vocabulary addresses](how-to/upgrading-fairdm/upgrade-a-portal-to-vocabulary-addresses.md)
- [Upgrade a portal to django-partial-dates](how-to/upgrading-fairdm/upgrade-a-portal-to-django-partial-dates.md)

## Reference

**Sample and measurement types**

- [Core models](reference/sample-and-measurement-types/core-models.md)
- [Sample model](reference/sample-and-measurement-types/sample-model.md)
- [Measurement model](reference/sample-and-measurement-types/measurement-model.md)
- [Model configuration](reference/sample-and-measurement-types/model-configuration.md)
- [The registry](reference/sample-and-measurement-types/registry.md)
- [Model fields](reference/sample-and-measurement-types/model-fields.md)
- [Permalinks](reference/sample-and-measurement-types/permalinks.md)

**Forms and filters**

- [Form and filter mixins](reference/forms-and-filters/form-and-filter-mixins.md)
- [Record fields](reference/forms-and-filters/record-fields.md)

**Record pages**

- [Base views](reference/record-pages/base-views.md)
- [Overview page blocks](reference/record-pages/overview-page-blocks.md)
- [Record editing pages](reference/record-pages/record-editing-pages.md)
- [Recent activity](reference/record-pages/recent-activity.md)

**Site pages and appearance**

- [Components](reference/site-pages-and-appearance/components.md)
- [Template tags](reference/site-pages-and-appearance/template-tags.md)
- [Home page](reference/site-pages-and-appearance/home-page.md)
- [Entrance pages](reference/site-pages-and-appearance/entrance-pages.md)
- [Dashboard page](reference/site-pages-and-appearance/dashboard-page.md)
- [Site search](reference/site-pages-and-appearance/site-search.md)

**Plugins and addons**

- [Plugins](reference/plugins-and-addons/plugins.md)
- [Overview plugins](reference/plugins-and-addons/overview-plugins.md)

**People and accounts**

- [Contributor models](reference/people-and-accounts/contributor-models.md)
- [Affiliating](reference/people-and-accounts/affiliating.md)
- [Crediting](reference/people-and-accounts/crediting.md)
- [Identifying](reference/people-and-accounts/identifying.md)
- [Managing](reference/people-and-accounts/managing.md)
- [Profile claiming](reference/people-and-accounts/profile-claiming.md)
- [Onboarding steps](reference/people-and-accounts/onboarding-steps.md)
- [Legal documents](reference/people-and-accounts/legal-documents.md)
- [Review requests](reference/people-and-accounts/review-requests.md)

**Roles and permissions**

- [Portal roles in code](reference/roles-and-permissions/portal-roles.md)
- [Contribution levels and record access](reference/roles-and-permissions/contribution-levels-and-record-access.md)

**Location fields**

- [Location fields](reference/location-fields.md)

**Import and export**

- [Records import](reference/import-and-export/records-import.md)
- [Records export](reference/import-and-export/records-export.md)
- [Table schema](reference/import-and-export/table-schema.md)

**REST API**

- [REST API](reference/rest-api.md)

**Settings and deployment**

- [Configuration](reference/settings-and-deployment/configuration.md)
- [Settings](reference/settings-and-deployment/settings.md)
- [Container images](reference/settings-and-deployment/container-images.md)
- [Management commands](reference/settings-and-deployment/management-commands.md)

**Development and testing**

- [Test factories](reference/development-and-testing/factories.md)
- [Development accounts](reference/development-and-testing/development-accounts.md)

**Python API**

- [Python API](reference/python-api.md)

## Explanation

- [Configuration over code](explanation/configuration-over-code.md)
- [What registering a type produces](explanation/what-registering-a-type-produces.md)
- [Sample and measurement storage](explanation/sample-and-measurement-storage.md)
- [How a measurement reports its value](explanation/how-a-measurement-reports-its-value.md)
- [How record fields decide what to offer](explanation/how-record-fields-decide-what-to-offer.md)
- [How FairDM views are layered](explanation/how-fairdm-views-are-layered.md)
- [How markdown is sanitised](explanation/how-markdown-is-sanitised.md)
- [Location records](explanation/location-records.md)
- [File import and export](explanation/file-import-and-export.md)
- [REST API](explanation/rest-api.md)
- [How API callers are limited](explanation/how-api-callers-are-limited.md)
- [Portal settings](explanation/portal-settings.md)
- [How the container images are versioned](explanation/how-the-container-images-are-versioned.md)
- [Why factories create metadata only when asked](explanation/why-factories-create-metadata-only-when-asked.md)

```{toctree}
:hidden:
:caption: Tutorial

tutorial
```

```{toctree}
:hidden:
:caption: How to

how-to/sample-and-measurement-types/index
how-to/forms-and-filters/index
how-to/record-pages/index
how-to/site-pages-and-appearance/index
how-to/plugins-and-addons/index
how-to/people-and-accounts/index
how-to/roles-and-permissions/index
how-to/locations/index
how-to/import-and-export/index
how-to/rest-api/index
how-to/settings-and-deployment/index
how-to/development-and-testing/index
how-to/upgrading-fairdm/index
```

```{toctree}
:hidden:
:caption: Reference

reference/sample-and-measurement-types/index
reference/forms-and-filters/index
reference/record-pages/index
reference/site-pages-and-appearance/index
reference/plugins-and-addons/index
reference/people-and-accounts/index
reference/roles-and-permissions/index
reference/location-fields
reference/import-and-export/index
reference/rest-api
reference/settings-and-deployment/index
reference/development-and-testing/index
reference/python-api
```

```{toctree}
:hidden:
:caption: Explanation

explanation/configuration-over-code
explanation/what-registering-a-type-produces
explanation/sample-and-measurement-storage
explanation/how-a-measurement-reports-its-value
explanation/how-record-fields-decide-what-to-offer
explanation/how-fairdm-views-are-layered
explanation/how-markdown-is-sanitised
explanation/location-records
explanation/file-import-and-export
explanation/rest-api
explanation/how-api-callers-are-limited
explanation/portal-settings
explanation/how-the-container-images-are-versioned
explanation/why-factories-create-metadata-only-when-asked
```
