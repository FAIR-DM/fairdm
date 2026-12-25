# Framework

FairDM is a Django framework, and this section describes how it works: its models, views and services, and the reasons behind its design.

This section is for experienced Django developers who want to understand FairDM, extend it with plugins and addons, or work on the framework itself. The how-to guides cover tasks that use FairDM's services, views and permission system. The reference describes FairDM's internals and the generated Python API. What a portal writes against, such as its types, settings and factories, is in the [portal developer reference](../portal-developers/index.md#reference). The explanation gives the reasoning behind the design, with the [decision records](https://github.com/FAIR-DM/fairdm/tree/main/docs/adr) behind it. The contributing guides set out how to work on FairDM's own code.

## Tutorial

The tutorial builds the loans addon from an empty package to a tab, a form and a decision, one numbered part at a time.

- [Build your first addon](tutorial/index.md)

## Guides

Each guide covers one part of FairDM you extend, from end to end: how it is built, how to hook into it and what it guarantees.

- [Addons](guides/addons.md)
- [Plugins](guides/plugins.md)
- [Overview pages](guides/overview-pages.md)
- [Views](guides/views.md)
- [Templates and components](guides/templates-and-components.md)
- [The registry](guides/the-registry.md)
- [Records](guides/records.md)
- [Record fields](guides/record-fields.md)
- [Permissions](guides/permissions.md)
- [The REST API](guides/the-rest-api.md)
- [Import and export](guides/import-and-export.md)
- [Locations](guides/locations.md)

## How to

The how-to guides cover specialised tasks the guides leave out.

- [Add a transform for another format](how-to/add-a-transform-for-another-format.md)
- [Allow only some sites to call the API](how-to/allow-only-some-sites-to-call-the-api.md)
- [Change the API rate limits](how-to/change-the-api-rate-limits.md)
- [Change who can open the control room](how-to/change-who-can-open-the-control-room.md)
- [Configure the agreement check](how-to/configure-the-agreement-check.md)
- [Create a ghost person](how-to/create-a-ghost-person.md)
- [Credit a person on a record](how-to/credit-a-person-on-a-record.md)
- [Customise the API documentation](how-to/customise-the-api-documentation.md)
- [Customise the profile form](how-to/customise-the-profile-form.md)
- [Define a portal role of your own](how-to/define-a-portal-role-of-your-own.md)
- [Extend the profile-claiming flow](how-to/extend-the-profile-claiming-flow.md)
- [Import people from a list of ORCID iDs](how-to/import-people-from-orcid.md)
- [Place an organization on a map](how-to/place-an-organization-on-a-map.md)
- [Restrict API tokens to some people](how-to/restrict-api-tokens-to-some-people.md)
- [Sync a profile from ORCID or ROR without Celery](how-to/sync-a-profile-from-orcid-or-ror-without-celery.md)

## Reference

The reference lists FairDM's internals, with the generated Python API.

- [Affiliating](reference/affiliating.md)
- [Affiliation](reference/affiliation.md)
- [Base views](reference/base-views.md)
- [Components](reference/components.md)
- [Contribution](reference/contribution.md)
- [Contribution levels and record access](reference/contribution-levels-and-record-access.md)
- [Contributor](reference/contributor.md)
- [ContributorIdentifier](reference/contributor-identifier.md)
- [Crediting](reference/crediting.md)
- [Dashboard page](reference/dashboard-page.md)
- [DataCite writer](reference/datacite.md)
- [Dataset](reference/dataset.md)
- [Identifying](reference/identifying.md)
- [JSON-LD writer](reference/jsonld.md)
- [Legal documents](reference/legal-documents.md)
- [Location](reference/location.md)
- [Managing](reference/managing.md)
- [Onboarding steps](reference/onboarding-steps.md)
- [ORCID and ROR lookups](reference/orcid-and-ror-lookups.md)
- [Organization](reference/organization.md)
- [OrganizationRequest](reference/organization-request.md)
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

```{toctree}
:hidden:
:caption: Tutorial

tutorial/index
```

```{toctree}
:hidden:
:caption: Guides

guides/addons
guides/plugins
guides/overview-pages
guides/views
guides/templates-and-components
guides/the-registry
guides/records
guides/record-fields
guides/permissions
guides/the-rest-api
guides/import-and-export
guides/locations
```

```{toctree}
:hidden:
:caption: How to

how-to/add-a-transform-for-another-format
how-to/allow-only-some-sites-to-call-the-api
how-to/change-the-api-rate-limits
how-to/change-who-can-open-the-control-room
how-to/configure-the-agreement-check
how-to/create-a-ghost-person
how-to/credit-a-person-on-a-record
how-to/customise-the-api-documentation
how-to/customise-the-profile-form
how-to/define-a-portal-role-of-your-own
how-to/extend-the-profile-claiming-flow
how-to/import-people-from-orcid
how-to/place-an-organization-on-a-map
how-to/restrict-api-tokens-to-some-people
how-to/sync-a-profile-from-orcid-or-ror-without-celery
```

```{toctree}
:hidden:
:caption: Reference

reference/affiliating
reference/affiliation
reference/base-views
reference/components
reference/contribution
reference/contribution-levels-and-record-access
reference/contributor
reference/contributor-identifier
reference/crediting
reference/dashboard-page
reference/datacite
reference/dataset
reference/identifying
reference/jsonld
reference/legal-documents
reference/location
reference/managing
reference/onboarding-steps
reference/orcid-and-ror-lookups
reference/organization
reference/organization-request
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
:caption: Contributing

/contributing/index
```
