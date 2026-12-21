# Framework

FairDM is a Django framework, and this section describes how it works: every model, setting, view and service, and the reasons behind its design.

This section is for experienced Django developers who want to understand FairDM, extend it with plugins and addons, or work on the framework itself. The how-to guides cover tasks that use FairDM's services, views and permission system. The reference describes all of FairDM, including the parts a [portal developer](../portal-developers/index.md) uses, and the explanation gives the reasoning behind the design, with the [decision records](https://github.com/FAIR-DM/fairdm/tree/main/docs/adr) behind it. The contributing guides set out how to work on FairDM's own code.

## How to

**Extending pages**

- [Create a plugin](how-to/extending-pages/create-a-plugin.md)
- [Add pages to a plugin](how-to/extending-pages/add-pages-to-a-plugin.md)
- [Restrict a plugin to some users](how-to/extending-pages/restrict-a-plugin-to-some-users.md)
- [Create an addon](how-to/extending-pages/create-an-addon.md)
- [Extend an overview page](how-to/extending-pages/extend-an-overview-page.md)
- [Add an action to an overview page](how-to/extending-pages/add-an-action-to-an-overview-page.md)
- [Add a panel to the dashboard](how-to/extending-pages/add-a-panel-to-the-dashboard.md)
- [Customise a generated component](how-to/extending-pages/customise-a-generated-component.md)
- [Render markdown in a template](how-to/extending-pages/render-markdown-in-a-template.md)
- [Change how the team page looks](how-to/extending-pages/change-how-the-team-page-looks.md)
- [Change what the edit details page offers](how-to/extending-pages/change-what-the-edit-details-page-offers.md)

**Forms and lists in code**

- [Add a record field to a form](how-to/forms-and-lists-in-code/add-a-record-field-to-a-form.md)
- [Narrow a record field by another field](how-to/forms-and-lists-in-code/narrow-a-record-field-by-another-field.md)
- [Restrict a record field to one sample type](how-to/forms-and-lists-in-code/restrict-a-record-field-to-one-sample-type.md)
- [Add search and sort to a list view](how-to/forms-and-lists-in-code/add-search-and-sort-to-a-list-view.md)
- [Filter a list by a record](how-to/forms-and-lists-in-code/filter-a-list-by-a-record.md)
- [Filter projects by vocabulary keywords](how-to/forms-and-lists-in-code/filter-projects-by-vocabulary-keywords.md)
- [Use a sample form in a view](how-to/forms-and-lists-in-code/use-a-sample-form-in-a-view.md)
- [Add queryset methods to a measurement type](how-to/forms-and-lists-in-code/add-queryset-methods-to-a-measurement-type.md)
- [Loop over the registered types](how-to/forms-and-lists-in-code/loop-over-the-registered-types.md)

**Data in code**

- [Record sample relationships](how-to/data-in-code/record-sample-relationships.md)
- [Find records by where they are](how-to/data-in-code/find-records-by-where-they-are.md)
- [Import and export locations](how-to/data-in-code/import-and-export-locations.md)
- [Place an organization on a map](how-to/data-in-code/place-an-organization-on-a-map.md)
- [Register an import definition](how-to/data-in-code/register-an-import-definition.md)
- [Add a transform for another format](how-to/data-in-code/add-a-transform-for-another-format.md)

**People and accounts**

- [Credit a person on a record](how-to/people-and-accounts/credit-a-person-on-a-record.md)
- [Create a ghost person](how-to/people-and-accounts/create-a-ghost-person.md)
- [Import people from a list of ORCID iDs](how-to/people-and-accounts/import-people-from-orcid.md)
- [Sync a profile from ORCID or ROR without Celery](how-to/people-and-accounts/sync-a-profile-from-orcid-or-ror-without-celery.md)
- [Customise the profile form](how-to/people-and-accounts/customise-the-profile-form.md)
- [Extend the profile-claiming flow](how-to/people-and-accounts/extend-the-profile-claiming-flow.md)
- [Configure the agreement check](how-to/people-and-accounts/configure-the-agreement-check.md)

**Roles and permissions**

- [Define a portal role of your own](how-to/roles-and-permissions/define-a-portal-role-of-your-own.md)
- [Change who can open the control room](how-to/roles-and-permissions/change-who-can-open-the-control-room.md)
- [Grant object permissions on a polymorphic model](how-to/roles-and-permissions/grant-object-permissions-on-polymorphic-models.md)
- [Show part of a page to a record's team](how-to/roles-and-permissions/show-part-of-a-page-to-a-records-team.md)

**REST API**

- [Add a viewset to the API router](how-to/rest-api/add-a-viewset-to-the-api-router.md)
- [Customise the API documentation](how-to/rest-api/customise-the-api-documentation.md)
- [Change the API rate limits](how-to/rest-api/change-the-api-rate-limits.md)
- [Allow only some sites to call the API](how-to/rest-api/allow-only-some-sites-to-call-the-api.md)
- [Restrict API tokens to some people](how-to/rest-api/restrict-api-tokens-to-some-people.md)

## Reference

**Data model**

- [Data model](reference/data-model/index.md)
- [Project](reference/data-model/project.md)
- [Dataset](reference/data-model/dataset.md)
- [Sample](reference/data-model/sample.md)
- [Measurement](reference/data-model/measurement.md)
- [Location](reference/data-model/location.md)
- [Model fields](reference/data-model/model-fields.md)

**Registering types**

- [Model configuration](reference/registering-types/model-configuration.md)
- [The registry](reference/registering-types/registry.md)

**Settings and deployment**

- [Configuration](reference/settings-and-deployment/configuration.md)
- [Settings](reference/settings-and-deployment/settings.md)
- [Management commands](reference/settings-and-deployment/management-commands.md)
- [Container images](reference/settings-and-deployment/container-images.md)

**Development and testing**

- [Test factories](reference/development-and-testing/factories.md)
- [Development accounts](reference/development-and-testing/development-accounts.md)

**Site pages and appearance**

- [Components](reference/site-pages-and-appearance/components.md)
- [Template tags](reference/site-pages-and-appearance/template-tags.md)
- [Home page](reference/site-pages-and-appearance/home-page.md)
- [Entrance pages](reference/site-pages-and-appearance/entrance-pages.md)
- [Dashboard page](reference/site-pages-and-appearance/dashboard-page.md)
- [Site search](reference/site-pages-and-appearance/site-search.md)

**Record pages**

- [Base views](reference/record-pages/base-views.md)
- [Overview page blocks](reference/record-pages/overview-page-blocks.md)
- [Record editing pages](reference/record-pages/record-editing-pages.md)
- [Recent activity](reference/record-pages/recent-activity.md)
- [Permalinks](reference/record-pages/permalinks.md)

**Forms and filters**

- [Form and filter mixins](reference/forms-and-filters/form-and-filter-mixins.md)
- [Record fields](reference/forms-and-filters/record-fields.md)

**Plugins and addons**

- [Plugins](reference/plugins-and-addons/plugins.md)
- [Overview plugins](reference/plugins-and-addons/overview-plugins.md)

**People and accounts**

- [Contributor](reference/people-and-accounts/contributor.md)
- [Person](reference/people-and-accounts/person.md)
- [Organization](reference/people-and-accounts/organization.md)
- [Affiliation](reference/people-and-accounts/affiliation.md)
- [OrganizationRequest](reference/people-and-accounts/organization-request.md)
- [WithheldProfile](reference/people-and-accounts/withheld-profile.md)
- [Contribution](reference/people-and-accounts/contribution.md)
- [ContributorIdentifier](reference/people-and-accounts/contributor-identifier.md)
- [Profile helpers](reference/people-and-accounts/profile-helpers.md)
- [Profile forms](reference/people-and-accounts/profile-forms.md)
- [Transforms](reference/people-and-accounts/transforms.md)
- [Affiliating](reference/people-and-accounts/affiliating.md)
- [Crediting](reference/people-and-accounts/crediting.md)
- [ORCID and ROR lookups](reference/people-and-accounts/orcid-and-ror-lookups.md)
- [Identifying](reference/people-and-accounts/identifying.md)
- [Managing](reference/people-and-accounts/managing.md)
- [Profile claiming](reference/people-and-accounts/profile-claiming.md)
- [Onboarding steps](reference/people-and-accounts/onboarding-steps.md)
- [Legal documents](reference/people-and-accounts/legal-documents.md)
- [Review requests](reference/people-and-accounts/review-requests.md)

**Roles and permissions**

- [Portal roles in code](reference/roles-and-permissions/portal-roles.md)
- [Contribution levels and record access](reference/roles-and-permissions/contribution-levels-and-record-access.md)

**Import and export**

- [Records import](reference/import-and-export/records-import.md)
- [Records export](reference/import-and-export/records-export.md)
- [Table schema](reference/import-and-export/table-schema.md)
- [DataCite writer](reference/import-and-export/datacite.md)

**REST API**

- [REST API](reference/rest-api.md)

**Python API**

- [Python API](reference/python-api.md)

## Explanation

- [Configuration over code](explanation/configuration-over-code.md)
- [What registering a type produces](explanation/what-registering-a-type-produces.md)
- [Sample and measurement storage](explanation/sample-and-measurement-storage.md)
- [How a measurement reports its value](explanation/how-a-measurement-reports-its-value.md)
- [Location records](explanation/location-records.md)
- [Portal settings](explanation/portal-settings.md)
- [How the container images are versioned](explanation/how-the-container-images-are-versioned.md)
- [How FairDM views are layered](explanation/how-fairdm-views-are-layered.md)
- [How markdown is sanitised](explanation/how-markdown-is-sanitised.md)
- [How record fields decide what to offer](explanation/how-record-fields-decide-what-to-offer.md)
- [How API callers are limited](explanation/how-api-callers-are-limited.md)
- [REST API](explanation/rest-api.md)
- [File import and export](explanation/file-import-and-export.md)
- [Why factories create metadata only when asked](explanation/why-factories-create-metadata-only-when-asked.md)

## Contributing

- [Contributing to FairDM](../contributing/index.md)

```{toctree}
:hidden:
:caption: How to

how-to/extending-pages/index
how-to/forms-and-lists-in-code/index
how-to/data-in-code/index
how-to/people-and-accounts/index
how-to/roles-and-permissions/index
how-to/rest-api/index
```

```{toctree}
:hidden:
:caption: Reference

reference/data-model/index
reference/registering-types/index
reference/settings-and-deployment/index
reference/development-and-testing/index
reference/site-pages-and-appearance/index
reference/record-pages/index
reference/forms-and-filters/index
reference/plugins-and-addons/index
reference/people-and-accounts/index
reference/roles-and-permissions/index
reference/import-and-export/index
reference/rest-api
reference/python-api
```

```{toctree}
:hidden:
:caption: Explanation

explanation/configuration-over-code
explanation/what-registering-a-type-produces
explanation/sample-and-measurement-storage
explanation/how-a-measurement-reports-its-value
explanation/location-records
explanation/portal-settings
explanation/how-the-container-images-are-versioned
explanation/how-fairdm-views-are-layered
explanation/how-markdown-is-sanitised
explanation/how-record-fields-decide-what-to-offer
explanation/how-api-callers-are-limited
explanation/rest-api
explanation/file-import-and-export
explanation/why-factories-create-metadata-only-when-asked
```

```{toctree}
:hidden:
:caption: Contributing

/contributing/index
```
