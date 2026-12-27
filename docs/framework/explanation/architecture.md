# Architecture

FairDM is a Django package that turns a few declarations into a research data portal. Four record models, a registry that reads what a portal registers, plugins for every page and one answer to who may do what carry the rest, and each is a place you can add to without changing FairDM.

A portal developer writes models, a registration and settings, and never sees most of what follows. You see it when you write an addon or change FairDM itself, so this page says how the parts fit and why they fit that way. Each part has a guide that teaches you to work with it, and each design choice that was weighed against another has a decision record in `docs/adr/`.

```{mermaid}
flowchart TD
    Portal["Portal: models, registration, settings"] --> Registry
    Addon["Addons: settings, apps, pages"] --> Plugins
    Registry["Registry"] -->|"form, table, filters, serializer, admin"| Pages
    Plugins["Plugins"] --> Pages["Record pages and API"]
    Pages --> Access["Access: levels and portal roles"]
    Pages --> Services["Services: credit, people, organizations"]
    Core["Core: project, dataset, sample, measurement"] --> Pages
```

## Core and contrib

`fairdm.core` holds the four records: project, dataset, sample and measurement. A project groups datasets, a dataset owns the samples and measurements beneath it, and a measurement is made on a sample. Samples and measurements are polymorphic, so a portal adds types of its own beneath them and still lists, counts and permits them as one kind. The shared fields, the managers and the sample relationships are on the [Records guide](../guides/records.md).

`fairdm.contrib` holds the apps built around the records: collections, import and export, metadata formats, activity, identity, onboarding and the admin. The core says what a record is, and each contrib app says one thing a portal does with records, so a part of FairDM you change is found by what it does and not by which model it touches.

Every contrib app is installed in every portal, and [the core never imports one](../../adr/0059-the-core-never-imports-a-contrib-app.md): a contrib app builds on the records, and the records do not depend on it. That keeps a contrib app that a portal can run without free to move out to an addon of its own. An app the core cannot run without moves up to `fairdm/` beside the core instead. `fairdm.contributors`, which holds the people and organizations credited on records and the levels that decide what each may do, `fairdm.plugins`, which every record page is built on, `fairdm.autocomplete`, the form fields and filters that look records up as you type, and `fairdm.location`, which the sample and measurement models are built on, are four. `fairdm.location` holds no model of its own, because [a location is a value on each record](../../adr/0032-a-location-is-a-value-on-each-record.md). An import-linter contract in `pyproject.toml` holds the rule, and lists the imports from before it, which go one app at a time.

## The registry

A portal registers a sample or measurement type once, and the registry hands every other part of FairDM that type's configuration. The form, table, filter set, serializer and admin page are built from it, so framework code never names a type and a type needs no code to appear everywhere. Framework code asks the registry for a part with the calls in [the registry guide](../guides/the-registry.md#reading-the-registry).

Generating the parts has a cost: a generated form must behave like a hand-written one. [The generated form and filter set carry the framework's mixins](../../adr/0006-generated-components-carry-the-framework-mixins.md), and a portal's own class inherits the same ones, so the two routes converge. The registry accepts only samples and measurements. Projects and datasets are the same in every portal, so nothing is registered for them.

## Plugins and pages

Every page a record shows is a plugin: a view FairDM hangs from the record, with an address under it, a tab and a decision about who may open it. A record's overview, its contributors, its measurements and the pages that edit it are plugins, and so are the ones an addon adds. One mechanism for FairDM's own pages and for yours means nothing is privileged, and a page you add behaves the way the built-in ones do. The [plugins guide](../guides/plugins.md) builds one, and [overview pages](../guides/overview-pages.md) explains the one page that is a template of named blocks.

A plugin carries its record's visibility with it, so a page cannot forget the rule that keeps a private record private. [Every page states its own access rules](../../adr/0012-every-page-states-its-own-access-rules.md), because a rule inherited from the owning page once failed without a sign. [Every record has a page of its own](../../adr/0007-every-record-has-a-page-of-its-own.md), measurements included.

The views plugins are built from are seven configured base views stacked on django-mvp's, and the pages are assembled from components, so a change to a shell or a component reaches every page at once. The [views guide](../guides/views.md) and the [components guide](../guides/templates-and-components.md) cover them.

## Addons as settings layers

An addon is a package that a portal names, and what it adds arrives as a layer of settings. FairDM's baseline applies first, then the addons in the order listed, then the portal's own override and the portal's own assignments. A later layer wins, so an addon can replace what FairDM set and a portal can always replace what an addon set. An addon lays its layer down in [its setup module](../guides/addons.md#the-setup-module).

Settings are what Django already reads, so an addon needs no registration step beyond its name, and `show_config` can say which layer set a value. The same order applies to templates, since [a portal's apps come ahead of FairDM's](../../adr/0004-portal-apps-precede-framework-apps.md), so a portal that ships a file at a FairDM path has its own file served. The limit is that a layer only sets values. Two addons that set the same one are resolved by the order they are listed in, and the second sees what the first wrote.

## Who may do what

Access is decided in two layers, and both answer the same `has_perm` question. The first is a [level stored on a person's credit](../guides/permissions.md#a-level-on-a-credit) for a record: view, edit or manage, each including the one before. A level on a project applies to its datasets, and a level on a dataset applies to its samples and measurements. The second is a [portal role](../guides/permissions.md#portal-roles), which reaches every record. FairDM ships four, and a right granted any other way gives a right on no individual record. FairDM [lets a level on the contribution decide rights over a core record](../../adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md) and takes [the portal role as the unit of portal-wide rights](../../adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md).

A level is one stored number rather than several permission rows, so one place knows the whole rule and a level on a project reaches everything beneath it. Visibility is a separate question again. [No page opens a record its reader may not see](../../adr/0055-no-page-opens-a-record-its-reader-may-not-see.md), so a plugin applies the record's visibility before its own check and a page can only narrow who gets in. The cost is that a permission your own record type adds is refused until you map it to a level.

## Services own the changes

A change to who is credited, where a person works, which identifiers a person holds, who manages an organization and which details of a person are withheld each has one class that makes it: `Crediting`, `Affiliating`, `Identifying`, `Managing` and `Withholding` in `fairdm.contributors.services`. Keeping each change in one class means the rules it enforces, such as a record always having someone who can manage it, are written once and hold wherever the change comes from, and a developer [calls each service](../guides/contributors-and-credit.md) to make that change.

A service protects only the callers that use it. A page that wrote a credit row itself would skip the rule, so a change to who is credited goes through `Crediting` in a review as it does in the code.

## Formats and the API

The REST API is built from the same registry as the pages. [Every metadata format is defined once, in the format list](../../adr/0054-every-metadata-format-is-defined-once-in-the-format-list.md), and the API's renderers, the record page's redirect and the metadata viewer read that one list. A file a portal exports is laid out by the same description of columns that reads it back. The [API guide](../guides/the-rest-api.md) and the [import and export guide](../guides/import-and-export.md) teach the two.
