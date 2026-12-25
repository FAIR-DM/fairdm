# Framework

Extend FairDM without forking it. Every portal is generated from a small set of extension points, and you can add to each of them from a package of your own, as long as you keep the rules each one enforces.

This section is for you if you are an experienced Django developer who works on FairDM itself, or extends it with plugins, addons and services of your own. Every page builds the same example, an addon that lets the sediment cores portal from the [portal developer section](../portal-developers/index.md) lend its samples, so what you read on one page carries over to the next. What a portal writes for its own types, such as models, registration, settings and factories, is in the [portal developer reference](../portal-developers/index.md#reference). The [decision records](https://github.com/FAIR-DM/fairdm/tree/main/docs/adr) give the reasons behind the design, and the contributing guides set out how to change FairDM's own code.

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
- [Contributors and credit](guides/contributors-and-credit.md)
- [Accounts and profiles](guides/accounts-and-profiles.md)
- [The REST API](guides/the-rest-api.md)
- [Import and export](guides/import-and-export.md)
- [Locations](guides/locations.md)

## How to

The how-to guides cover specialised tasks the guides leave out.

- [Add a transform for another format](how-to/add-a-transform-for-another-format.md)
- [Allow only some sites to call the API](how-to/allow-only-some-sites-to-call-the-api.md)
- [Change the API rate limits](how-to/change-the-api-rate-limits.md)
- [Change who can open the control room](how-to/change-who-can-open-the-control-room.md)
- [Customise the API documentation](how-to/customise-the-api-documentation.md)
- [Define a portal role of your own](how-to/define-a-portal-role-of-your-own.md)
- [Import people from ORCID](how-to/import-people-from-orcid.md)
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

## Explanation

The explanation gives the reasoning every part of the framework shares.

- [Architecture](explanation/architecture.md)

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
guides/contributors-and-credit
guides/accounts-and-profiles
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
how-to/customise-the-api-documentation
how-to/define-a-portal-role-of-your-own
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
:caption: Explanation

explanation/architecture
```

```{toctree}
:hidden:
:caption: Contributing

/contributing/index
```
