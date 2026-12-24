# Framework

FairDM is a Django framework, and this section describes how it works: its models, views and services, and the reasons behind its design.

This section is for experienced Django developers who want to understand FairDM, extend it with plugins and addons, or work on the framework itself. The how-to guides cover tasks that use FairDM's services, views and permission system. The reference describes FairDM's internals and the generated Python API. What a portal writes against, such as its types, settings and factories, is in the [portal developer reference](../portal-developers/index.md#reference). The explanation gives the reasoning behind the design, with the [decision records](https://github.com/FAIR-DM/fairdm/tree/main/docs/adr) behind it. The contributing guides set out how to work on FairDM's own code.

## Guides

Each guide covers one part of FairDM you extend, from end to end, by building the loans addon.

- [Plugins](guides/plugins.md)

## How to

The how-to guides cover specialised tasks the guides leave out.

- [Add a panel to the dashboard](how-to/add-a-panel-to-the-dashboard.md)
- [Add a record field to a form](how-to/add-a-record-field-to-a-form.md)
- [Add a transform for another format](how-to/add-a-transform-for-another-format.md)
- [Add a viewset to the API router](how-to/add-a-viewset-to-the-api-router.md)
- [Add an action to an overview page](how-to/add-an-action-to-an-overview-page.md)
- [Add pages to a plugin](how-to/add-pages-to-a-plugin.md)
- [Add queryset methods to a measurement type](how-to/add-queryset-methods-to-a-measurement-type.md)
- [Add search and sort to a list view](how-to/add-search-and-sort-to-a-list-view.md)
- [Allow only some sites to call the API](how-to/allow-only-some-sites-to-call-the-api.md)
- [Change how the team page looks](how-to/change-how-the-team-page-looks.md)
- [Change the API rate limits](how-to/change-the-api-rate-limits.md)
- [Change what the edit details page offers](how-to/change-what-the-edit-details-page-offers.md)
- [Change who can open the control room](how-to/change-who-can-open-the-control-room.md)
- [Configure the agreement check](how-to/configure-the-agreement-check.md)
- [Create a ghost person](how-to/create-a-ghost-person.md)
- [Create a plugin](how-to/create-a-plugin.md)
- [Create an addon](how-to/create-an-addon.md)
- [Credit a person on a record](how-to/credit-a-person-on-a-record.md)
- [Customise a generated component](how-to/customise-a-generated-component.md)
- [Customise the API documentation](how-to/customise-the-api-documentation.md)
- [Customise the profile form](how-to/customise-the-profile-form.md)
- [Define a portal role of your own](how-to/define-a-portal-role-of-your-own.md)
- [Extend an overview page](how-to/extend-an-overview-page.md)
- [Extend the profile-claiming flow](how-to/extend-the-profile-claiming-flow.md)
- [Filter a list by a record](how-to/filter-a-list-by-a-record.md)
- [Filter projects by vocabulary keywords](how-to/filter-projects-by-vocabulary-keywords.md)
- [Find records by where they are](how-to/find-records-by-where-they-are.md)
- [Grant object permissions on a polymorphic model](how-to/grant-object-permissions-on-polymorphic-models.md)
- [Import and export locations](how-to/import-and-export-locations.md)
- [Import people from a list of ORCID iDs](how-to/import-people-from-orcid.md)
- [Loop over the registered types](how-to/loop-over-the-registered-types.md)
- [Narrow a record field by another field](how-to/narrow-a-record-field-by-another-field.md)
- [Place an organization on a map](how-to/place-an-organization-on-a-map.md)
- [Record sample relationships](how-to/record-sample-relationships.md)
- [Register an import definition](how-to/register-an-import-definition.md)
- [Render markdown in a template](how-to/render-markdown-in-a-template.md)
- [Restrict a plugin to some users](how-to/restrict-a-plugin-to-some-users.md)
- [Restrict a record field to one sample type](how-to/restrict-a-record-field-to-one-sample-type.md)
- [Restrict API tokens to some people](how-to/restrict-api-tokens-to-some-people.md)
- [Show part of a page to a record's team](how-to/show-part-of-a-page-to-a-records-team.md)
- [Sync a profile from ORCID or ROR without Celery](how-to/sync-a-profile-from-orcid-or-ror-without-celery.md)
- [Use a sample form in a view](how-to/use-a-sample-form-in-a-view.md)

## Reference

The reference describes FairDM's internals, with the generated Python API.

- [Affiliating](reference/affiliating.md)
- [Affiliation](reference/affiliation.md)
- [Base views](reference/base-views.md)
- [Components](reference/components.md)
- [Contribution levels and record access](reference/contribution-levels-and-record-access.md)
- [Contribution](reference/contribution.md)
- [ContributorIdentifier](reference/contributor-identifier.md)
- [Contributor](reference/contributor.md)
- [Crediting](reference/crediting.md)
- [Dashboard page](reference/dashboard-page.md)
- [Data model](reference/data-model.md)
- [DataCite writer](reference/datacite.md)
- [Dataset](reference/dataset.md)
- [Identifying](reference/identifying.md)
- [JSON-LD writer](reference/jsonld.md)
- [Legal documents](reference/legal-documents.md)
- [Location](reference/location.md)
- [Managing](reference/managing.md)
- [Onboarding steps](reference/onboarding-steps.md)
- [ORCID and ROR lookups](reference/orcid-and-ror-lookups.md)
- [OrganizationRequest](reference/organization-request.md)
- [Organization](reference/organization.md)
- [Overview page blocks](reference/overview-page-blocks.md)
- [Overview plugins](reference/overview-plugins.md)
- [Permalinks](reference/permalinks.md)
- [Person](reference/person.md)
- [Plugins](reference/plugins.md)
- [Portal roles in code](reference/portal-roles.md)
- [Profile claiming](reference/profile-claiming.md)
- [Profile forms](reference/profile-forms.md)
- [Profile helpers](reference/profile-helpers.md)
- [Project](reference/project.md)
- [Python API](reference/python-api.md)
- [Recent activity](reference/recent-activity.md)
- [Record editing pages](reference/record-editing-pages.md)
- [Record fields](reference/record-fields.md)
- [Records export](reference/records-export.md)
- [Records import](reference/records-import.md)
- [The registry](reference/registry.md)
- [REST API](reference/rest-api.md)
- [Review requests](reference/review-requests.md)
- [Site search](reference/site-search.md)
- [Table schema](reference/table-schema.md)
- [Template tags](reference/template-tags.md)
- [Transforms](reference/transforms.md)
- [WithheldProfile](reference/withheld-profile.md)

## Explanation

The explanation gives the reasoning shared by every part of the framework.

- [File import and export](explanation/file-import-and-export.md)
- [How FairDM views are layered](explanation/how-fairdm-views-are-layered.md)
- [How markdown is sanitised](explanation/how-markdown-is-sanitised.md)
- [How record fields decide what to offer](explanation/how-record-fields-decide-what-to-offer.md)

```{toctree}
:hidden:
:caption: Guides

guides/plugins
```

```{toctree}
:hidden:
:caption: How to

how-to/add-a-panel-to-the-dashboard
how-to/add-a-record-field-to-a-form
how-to/add-a-transform-for-another-format
how-to/add-a-viewset-to-the-api-router
how-to/add-an-action-to-an-overview-page
how-to/add-pages-to-a-plugin
how-to/add-queryset-methods-to-a-measurement-type
how-to/add-search-and-sort-to-a-list-view
how-to/allow-only-some-sites-to-call-the-api
how-to/change-how-the-team-page-looks
how-to/change-the-api-rate-limits
how-to/change-what-the-edit-details-page-offers
how-to/change-who-can-open-the-control-room
how-to/configure-the-agreement-check
how-to/create-a-ghost-person
how-to/create-a-plugin
how-to/create-an-addon
how-to/credit-a-person-on-a-record
how-to/customise-a-generated-component
how-to/customise-the-api-documentation
how-to/customise-the-profile-form
how-to/define-a-portal-role-of-your-own
how-to/extend-an-overview-page
how-to/extend-the-profile-claiming-flow
how-to/filter-a-list-by-a-record
how-to/filter-projects-by-vocabulary-keywords
how-to/find-records-by-where-they-are
how-to/grant-object-permissions-on-polymorphic-models
how-to/import-and-export-locations
how-to/import-people-from-orcid
how-to/loop-over-the-registered-types
how-to/narrow-a-record-field-by-another-field
how-to/place-an-organization-on-a-map
how-to/record-sample-relationships
how-to/register-an-import-definition
how-to/render-markdown-in-a-template
how-to/restrict-a-plugin-to-some-users
how-to/restrict-a-record-field-to-one-sample-type
how-to/restrict-api-tokens-to-some-people
how-to/show-part-of-a-page-to-a-records-team
how-to/sync-a-profile-from-orcid-or-ror-without-celery
how-to/use-a-sample-form-in-a-view
```

```{toctree}
:hidden:
:caption: Reference

reference/affiliating
reference/affiliation
reference/base-views
reference/components
reference/contribution-levels-and-record-access
reference/contribution
reference/contributor-identifier
reference/contributor
reference/crediting
reference/dashboard-page
reference/data-model
reference/datacite
reference/dataset
reference/identifying
reference/jsonld
reference/legal-documents
reference/location
reference/managing
reference/onboarding-steps
reference/orcid-and-ror-lookups
reference/organization-request
reference/organization
reference/overview-page-blocks
reference/overview-plugins
reference/permalinks
reference/person
reference/plugins
reference/portal-roles
reference/profile-claiming
reference/profile-forms
reference/profile-helpers
reference/project
reference/python-api
reference/recent-activity
reference/record-editing-pages
reference/record-fields
reference/records-export
reference/records-import
reference/registry
reference/rest-api
reference/review-requests
reference/site-search
reference/table-schema
reference/template-tags
reference/transforms
reference/withheld-profile
```

```{toctree}
:hidden:
:caption: Explanation

explanation/file-import-and-export
explanation/how-fairdm-views-are-layered
explanation/how-markdown-is-sanitised
explanation/how-record-fields-decide-what-to-offer
```

```{toctree}
:hidden:
:caption: Contributing

/contributing/index
```
