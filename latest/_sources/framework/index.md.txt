# Framework

Extend FairDM without forking it. Every portal is generated from a small set of extension points, and you can add to each of them from a package of your own, as long as you keep the rules each one enforces.

This section is for you if you are an experienced Django developer who works on FairDM itself, or extends it with plugins, addons and services of your own. Every page builds the same example, an addon that lets the sediment cores portal from the [portal developer section](../portal-developers/index.md) lend its samples, so what you read on one page carries over to the next. What a portal writes for its own types, such as models, registration, settings and factories, is in the [portal developer reference](../portal-developers/index.md#reference). The [decision records](https://github.com/FAIR-DM/fairdm/tree/main/docs/adr) give the reasons behind the design, and the contributing guides set out how to change FairDM's own code.

## Tutorial

The tutorial builds the loans addon from an empty package to a tab, a form and a decision, one numbered part at a time.

- [Build your first addon](tutorial/index.md)

## Guides

Each guide covers one part of FairDM you extend, from end to end: how it is built, how to hook into it and what it guarantees.

- [Addons](guides/addons.md)
- [Schema packages](guides/schema-packages.md)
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

The reference lists FairDM's internals by subject: records and their fields, people, organizations and credit, pages and plugins, access and roles, formats, the API and search, and last the generated Python API.

- [The registry](reference/registry.md)
- [Project](reference/project.md)
- [Dataset](reference/dataset.md)
- [Location](reference/location.md)
- [Record fields](reference/record-fields.md)
- [Permalinks](reference/permalinks.md)
- [Recent activity](reference/recent-activity.md)
- [Contributor](reference/contributor.md)
- [Person](reference/person.md)
- [Organization](reference/organization.md)
- [ContributorIdentifier](reference/contributor-identifier.md)
- [Affiliation](reference/affiliation.md)
- [Contribution](reference/contribution.md)
- [WithheldProfile](reference/withheld-profile.md)
- [OrganizationRequest](reference/organization-request.md)
- [Crediting](reference/crediting.md)
- [Affiliating](reference/affiliating.md)
- [Identifying](reference/identifying.md)
- [Managing](reference/managing.md)
- [Profile claiming](reference/profile-claiming.md)
- [Review requests](reference/review-requests.md)
- [Profile forms](reference/profile-forms.md)
- [Profile helpers](reference/profile-helpers.md)
- [Onboarding steps](reference/onboarding-steps.md)
- [Legal documents](reference/legal-documents.md)
- [ORCID and ROR lookups](reference/orcid-and-ror-lookups.md)
- [Base views](reference/base-views.md)
- [Record editing pages](reference/record-editing-pages.md)
- [Dashboard page](reference/dashboard-page.md)
- [Plugins](reference/plugins.md)
- [Overview plugins](reference/overview-plugins.md)
- [Overview page blocks](reference/overview-page-blocks.md)
- [Components](reference/components.md)
- [Template tags](reference/template-tags.md)
- [Contribution levels and record access](reference/contribution-levels-and-record-access.md)
- [Portal roles in code](reference/portal-roles.md)
- [Records import](reference/records-import.md)
- [Records export](reference/records-export.md)
- [Table schema](reference/table-schema.md)
- [Transforms](reference/transforms.md)
- [DataCite writer](reference/datacite.md)
- [JSON-LD writer](reference/jsonld.md)
- [Sitemap](reference/sitemap.md)
- [REST API](reference/rest-api.md)
- [Site search](reference/site-search.md)
- [Python API](reference/python-api.md)

## Explanation

The explanation gives the reasoning every part of the framework shares.

- [Architecture](explanation/architecture.md)

## Contributing

The contributing guides are for people who change FairDM's own code.

- [Set up a development checkout](../contributing/set-up-a-development-checkout.md)
- [Make a change and open a pull request](../contributing/make-a-change.md)
- [Run FairDM outside Docker](../contributing/run-fairdm-outside-docker.md)
- [Running the tests](../contributing/testing/index.md)
- [Working on the documentation](../contributing/documentation/index.md)
- [Changing the base views](../contributing/change-the-base-views.md)
- [Rebuilding the stylesheet](../contributing/rebuild-the-stylesheet.md)

## Standards

A change is held to the standards for tests, code documentation, Django code and the documentation itself.

- [Testing](../contributing/standards/testing.md)
- [Code documentation](../contributing/standards/code-documentation.md)
- [Django](../contributing/standards/django.md)
- [Documentation](../contributing/standards/documentation.md)
- [Writing style](../contributing/standards/writing-style.md)

```{toctree}
:hidden:
:caption: Tutorial

tutorial/index
```

```{toctree}
:hidden:
:caption: Guides

guides/addons
guides/schema-packages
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

reference/registry
reference/project
reference/dataset
reference/location
reference/record-fields
reference/permalinks
reference/recent-activity
reference/contributor
reference/person
reference/organization
reference/contributor-identifier
reference/affiliation
reference/contribution
reference/withheld-profile
reference/organization-request
reference/crediting
reference/affiliating
reference/identifying
reference/managing
reference/profile-claiming
reference/review-requests
reference/profile-forms
reference/profile-helpers
reference/onboarding-steps
reference/legal-documents
reference/orcid-and-ror-lookups
reference/base-views
reference/record-editing-pages
reference/dashboard-page
reference/plugins
reference/overview-plugins
reference/overview-page-blocks
reference/components
reference/template-tags
reference/contribution-levels-and-record-access
reference/portal-roles
reference/records-import
reference/records-export
reference/table-schema
reference/transforms
reference/datacite
reference/jsonld
reference/sitemap
reference/rest-api
reference/site-search
reference/python-api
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
