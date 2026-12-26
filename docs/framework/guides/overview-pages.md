# Overview pages

A record's overview page is one shared template made of named blocks, fed by a plugin that works out everything the blocks draw. You extend it by filling a block, so your addition sits beside FairDM's own and follows it when it changes.

Projects, datasets, samples and measurements each open on an overview, and so do people and organizations. They share one template, so what you learn extending one carries over to the others. This guide builds on the [plugins guide](plugins.md), because an overview is the first tab of a record and a plugin like any other. It adds a **Request a loan** action to the overview of a sediment sample, the way FairDM builds its own actions.

## Blocks and a plugin

Every overview extends `overview/page.html`, and a block that means the same thing on two pages has the same name on both. `overview.badges` holds the header's badges, `overview.actions` its buttons, `overview.main` the wide column and `overview.side` the narrow one. The page has more blocks than these four, in the [order the page draws them](../reference/overview-page-blocks.md). A block that wraps others, such as `overview.main`, keeps its content only when you write `{{ block.super }}`.

What the blocks read is worked out by the record's `Overview` plugin. What every record computes the same way, such as credits, people, identifiers, the citation and the timeline, is a method of `RecordOverviewPlugin`. A sample's and a measurement's plugins subclass it through `TypedOverviewPlugin`, which also chooses the template. A portal changes a page in [three ways](../../adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md): filling blocks for what it shows, overriding a plugin method for what it computes, and adding a template for a type's own fields. A plugin's attributes, such as [`people_named`](../reference/overview-plugins.md), set how many credits the People panel names, `6` by default.

## A template for each type

`TypedOverviewPlugin` offers, for the record's own type and each parent up to the base model, a template named `<app_label>/<model_name>_overview.html`, and then the shared page. A sediment sample is drawn from the first of these that exists:

```pycon
>>> from fairdm.core.sample.plugins import Overview
>>> view = Overview()
>>> view.base_object = sample
>>> view.get_template_names()
['sediments/sedimentsample_overview.html', 'sample/sample_overview.html']
```

The sediments portal ships the first of them. It extends the sample's page and fills the blocks its own fields need:

```{literalinclude} ../../portal-developers/example/sediments/templates/sediments/sedimentsample_overview.html
:language: django
:caption: sediments/templates/sediments/sedimentsample_overview.html
```

It builds each card from the same components FairDM's pages use, `c-card` with its `c-card.header` and `c-card.body`, and `c-mvp.data-field` for each value. The record is `sample` in the context, and every other entry the blocks read is listed in the blocks reference. A portal sets nothing to register this template, because the plugin finds it by name.

## Why addons need hooks

The loans addon wants a button on the overview of every sample, whatever its type. It has two obvious routes and both are closed. A second `Overview` plugin on `Sample` is refused, because the name `overview` is taken:

```text
fairdm.contrib.plugins.checks.PluginRegistrationError: Overview registered against Sample: fairdm.core.sample.plugins.Overview already uses the name 'overview'
```

A template of the addon's own at `sample/sample_overview.html` is never found. A portal that names an addon in `fairdm.setup(addons=...)` gets its app added to `INSTALLED_APPS` after FairDM's, as `loans/fdm_setup.py` does, and Django returns the first template of a name it finds. A portal's own apps are placed ahead of FairDM's by [ADR 0004](../../adr/0004-portal-apps-precede-framework-apps.md), so a portal can shadow a FairDM template and an addon can't.

So the addon supplies what the page needs and a portal places it, with one changed line. The addon works out where the action leads and who sees it, and offers a template that extends the sample's page with the action in place.

## An action beside Edit

FairDM draws an action only for someone who may use it. The header's **Edit** is drawn when the plugin's `edit` links hold a `details` address, and `edit_links` leaves out any page its viewer would be refused. The addon follows the same pattern for the one page it adds:

```{literalinclude} ../example/loans/overview.py
:language: python
:caption: loans/overview.py
```

{py:func}`~fairdm.contrib.plugins.access.can_open` is the question the request page itself asks. It checks that the viewer may see the sample, then the page's own `check`, which for `LoanRequest` is `signed_in`. So a visitor is offered nothing, a signed-in person is offered the page, and nobody is offered a page for a sample they can't see. `loan_links` returns an address or nothing, as `edit_links` does. A template can't call it directly, so a tag reaches it with the request from the context:

```{literalinclude} ../example/loans/templatetags/loans.py
:language: python
:caption: loans/templatetags/loans.py
```

The addon's template extends the sample's page and fills `overview.manage`, the block inside the header's actions that holds **Edit**. `{{ block.super }}` keeps **Edit**, and the button is a `c-button` as in FairDM's own notices and panels:

```{literalinclude} ../example/loans/templates/loans/sample_overview.html
:language: django
:caption: loans/templates/loans/sample_overview.html
```

The portal then points its sediment template at the addon's, instead of at FairDM's. This is the whole change to the template above:

```{literalinclude} ../example/portal/templates/sediments/sedimentsample_overview.html
:language: django
:caption: portal/templates/sediments/sedimentsample_overview.html
```

Open a sample as a signed-in person and **Request a loan** stands beside **Edit** and leads to `/samples/<uuid>/loans/request/`. Open it as a visitor and the button is gone.

:::{admonition} The button is not the guard
:class: warning

Hiding an action only keeps people from a link that would refuse them. The request page decides for itself on every request: a visitor who types its address is sent to sign in, and a person who may not see the sample is told it doesn't exist. Never rely on a block's condition to keep a page closed.
:::

## Where actions belong

An action on the whole record goes in `overview.manage`, as above. An action on one part of the record belongs on the panel that shows that part, drawn with `c-overview.panel`, which takes the address as `edit_url` and draws it as the panel's control beside **See all**. Elsewhere, `c-overview.edit` draws the same control and nothing at all when its address is empty:

```{literalinclude} ../example/loans/templates/loans/request_control.html
:language: django
:caption: loans/templates/loans/request_control.html
```

Pass an empty address to anyone who may not use the action, and the control is absent. The shared parts already follow this: the header's **Edit**, the keywords' **Edit**, **Manage** on People and **Delete** as the last line of the Details panel, each drawn from the [editing pages](views.md#editing-pages) the viewer may open. Each control is drawn by the [`c-overview.edit` component](../reference/components.md#c-overviewedit).
