# The REST API

FairDM builds a portal's API from the same registry that builds its pages. A registered type gets its endpoints without any code, and a model of your own joins the same router, under the same sign-in, limits and documentation, once you give it a serializer and a viewset.

An API is how researchers and instruments reach a portal's records without pages, so it has to hold the rules the pages hold. This guide builds on [the portal developer's API guide](../../portal-developers/guides/the-api.md), which covers what a portal configures: the fields a type returns, its address and the rates. Here you see how the API is put together, who it lets in and how to add a viewset. The example is the loans addon, which gets an endpoint that lists a sample's loans to the sample's team.

An address of a registered type is built from the type's name, and the route name follows it:

```pycon
>>> from django.urls import reverse
>>> reverse("api:samples-sediment-samples-list")
'/api/v1/samples/sediment-samples/'
```

## The API's parts

Everything is in `fairdm/api`. A module has one job, so the table says which one to change:

| Module | Holds |
|---|---|
| `router` | The router every endpoint is registered on |
| `urls` | The addresses under `/api/v1/`, with the schema and the documentation |
| `viewsets` | `BaseViewSet` and the viewsets of the core records |
| `endpoints` | `generate_viewset`, which builds a registered type's viewset, and `model_to_slug`, which names its addresses |
| `serializers` | The base serializers, the reference field and the quantity field |
| `permissions` | `FairDMObjectPermissions`, the default permission class |
| `filters` | The visibility filter and the filter sets |
| `throttling`, `pagination` | The rate limits and the page size |
| `schema`, `checks` | The generated documentation and the start-up check |

Its settings are in `fairdm/api/settings.py`, merged into the portal's settings when FairDM starts, so a portal changes one by assigning it after `fairdm.setup()`.

## Endpoints for a type

When the router is imported, it registers the four core records and then every sample and measurement type in the registry. `register_types` serves a sample type at `samples/<plural name>/` and a measurement type at `measurements/<plural name>/`, named `samples-<plural name>` and `measurements-<plural name>`. The plural name is the model's `verbose_name_plural`, in lower case with hyphens for spaces, which {py:func}`~fairdm.api.endpoints.model_to_slug` writes.

{py:func}`~fairdm.api.endpoints.generate_viewset` builds each viewset from the type's registration. It takes the serializer from the registration, adds the queryset with the relations the serializer reads, the sort fields, the filters and the type's description for the documentation, and keeps the registration on the class as `registration`:

```pycon
>>> from sediments.models import SedimentSample
>>> from fairdm.api.endpoints import generate_viewset
>>> from fairdm.registry import registry
>>> viewset = generate_viewset(registry.get_for_model(SedimentSample))
>>> viewset.__name__
'SedimentSampleViewSet'
```

A serializer you name in a registration has to build on `BaseSampleSerializer` or `BaseMeasurementSerializer`. The bases choose which datasets and samples a caller may pick, credit the person who creates a record and keep the location read-only, so a serializer that skips them would let a request past rules the pages keep. FairDM refuses one when the router is imported, so the portal doesn't start. {py:func}`~fairdm.api.endpoints.require_base_serializer` makes the check:

```text
django.core.exceptions.ImproperlyConfigured: Custom serializer_class 'SedimentSampleSerializer' for a Sample type must subclass 'fairdm.api.serializers.BaseSampleSerializer'.
```

A type whose serializer leaves out a required model field is refused by the system check `fairdm.E600`, because no record of it could be created through the API.

## The router

`fairdm_api_router` is a DRF `DefaultRouter`, and `fairdm.api.urls` mounts it at `/api/v1/` with the schema at `/api/v1/schema/` and Swagger UI at `/api/v1/docs/`. The addresses are in the `api` namespace, so `api:project-list` never clashes with a page of the portal. The router's addresses are read once, when `fairdm.api.urls` is first loaded.

A viewset joins the router from an app's `ready()`, which runs before the URL configuration is read. FairDM imports every app's `config` module in its own `ready()`, which fills the registry, so your app has to be listed after `fairdm` in `INSTALLED_APPS` or its `ready()` would run first. The loans addon is listed last. Its endpoint is registered like this:

```{literalinclude} ../example/loans/apps.py
:language: python
:caption: loans/apps.py
```

## Who sees what

Two classes keep the API to the portal's rules. {py:class}`~fairdm.api.filters.FairDMVisibilityFilter` narrows a project, dataset, sample or measurement list to the records the caller may see, through `all_objects.visible_to(user)`. {py:class}`~fairdm.api.permissions.FairDMObjectPermissions` decides one record and a write:

| Request | Answer |
|---|---|
| Anyone reads a public record | `200` |
| A visitor reads a private record | `404` |
| A signed-in person without a level reads a private record | `404` |
| A visitor writes | `401` |
| A signed-in person without the level changes a public record | `403` |
| Someone at the edit level changes a record | `200` |

A private record answers `404` rather than `403`, so a caller can't tell it from a record that doesn't exist. For a project, dataset, sample or measurement, the level is the person's [contribution level](permissions.md), asked through `user.has_perm`, which is the same answer the pages get. A project or dataset is public when its own visibility is public, and a sample or measurement when its own dataset is public and published. The project above a dataset has no bearing.

:::{admonition} Another model needs its own filter
:class: warning

The visibility filter knows the four kinds of record, and lists people, organizations and affiliations to everyone. For any other model, such as `Loan`, `get_public_filter` raises `ImproperlyConfigured`, so a viewset of your own names its own `filter_backends` and narrows its own queryset. The default permission class decides a single object of another model by asking for a stored `view` permission such as `loans.view_loan`, which nobody on a sample's team holds, so it answers `404` to the team. Name your own permission class as well.
:::

## A viewset of your own

The loans endpoint lists a sample's loans to the sample's team, the rule the **Loans** tab applies. A loan is a model of the addon's, so the serializer names the sample and the borrower as the rest of the API names records, with `RecordReferenceField`. It returns the record's short identifier and address, and `null` where the caller may not see the record. `RecordListSerializer` checks a whole page of references in one query:

```{literalinclude} ../example/loans/serializers.py
:language: python
:caption: loans/serializers.py
```

The viewset is read-only and narrows the queryset to the samples the caller holds the view level on. `accessible_to` answers for the levels on the sample, the dataset above it and the project above that, and for a portal role that reaches every record, so it agrees with `on_the_team` on the tab. `filter_backends` names FairDM's own filter and the ordering filter and leaves `FairDMVisibilityFilter` out, because that filter knows only the four kinds of record. `under_heading` puts the operations under **Loans** in the documentation:

```{literalinclude} ../example/loans/api.py
:language: python
:caption: loans/api.py
```

`IsAuthenticated` answers `401` to a visitor. A signed-in person off the team gets an empty list, and the address of one loan answers `404`, because the loan isn't in their queryset. A loan is addressed by its number, as the decision page is, because the addon's model has no short identifier. A model of your own that needs one adds a `uuid` and sets `lookup_field`.

The result is two addresses, `/api/v1/loans/` and `/api/v1/loans/{id}/`, named `api:loan-list` and `api:loan-detail`. The root lists `loans`, and `POST` and `DELETE` are answered `405`.

## Tokens and limits

The API knows a caller by a token or by the portal's session. FairDM sets `knox.auth.TokenAuthentication` first, because DRF answers a visitor `403` instead of `401` when the first authenticator has no way to say how to sign in. A token is created on the person's account pages ([ADR 0028](../../adr/0028-api-tokens-are-created-on-the-account-pages.md)), sent as `Authorization: Token <token>`, and acts as that person. One that doesn't exist is answered `401`. [A how-to](../how-to/restrict-api-tokens-to-some-people.md) limits who may create one.

Each kind of caller has a burst limit and a daily limit. The four throttles are in `fairdm.throttling`, each on a scope named for it:

| Scope | Default | Counts |
|---|---|---|
| `anon_burst` | `30/minute` | A visitor, by network address |
| `anon_day` | `2000/day` | A visitor, by network address |
| `user_burst` | `120/minute` | A signed-in person |
| `user_day` | `20000/day` | A signed-in person |

The signed-in throttles return no cache key for a visitor, so a visitor is counted only by the anonymous ones. [Changing the rates](../how-to/change-the-api-rate-limits.md) is a how-to. A page on any other website may call the API under `/api/` and nowhere else, with no credentials, so the portal's sign-in cookie is never accepted from another origin. A token is what such a page sends, and [the list of sites can be narrowed](../how-to/allow-only-some-sites-to-call-the-api.md).

## The documentation

`/api/v1/schema/` is an OpenAPI description that drf-spectacular generates from the routes the portal is running, and `/api/v1/docs/` shows it as Swagger UI. A viewset appears in it without any work. `under_heading` groups its operations under a heading of your own, and a hook, `describe_api`, adds the sections on authentication, limits and paging to the description from the portal's settings. [The text is changed through two settings](../how-to/customise-the-api-documentation.md).

The schema then lists `/api/v1/loans/` under the tag `Loans`, with a `get` and no `post`. Every address, status code and filter the API serves is in the [REST API reference](../reference/rest-api.md).
