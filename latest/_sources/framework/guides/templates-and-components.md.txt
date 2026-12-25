# Templates and components

A FairDM page is assembled from components, so a template you write is a list of them and carries almost no markup of its own. When a component changes, every page built from it changes with it.

This guide builds on [Plugins](plugins.md) and adds a panel to the dashboard of the loans addon: the requests waiting for the signed-in person to decide. The panel is a component of the addon's own, built from components FairDM's dashboard uses:

```{literalinclude} ../example/loans/templates/cotton/loans/waiting.html
:language: django
:caption: loans/templates/cotton/loans/waiting.html
```

## Three sets of components

Every tag that starts with `c-` is a [django-cotton](https://django-cotton.com) component, a template found under a `cotton/` directory, with `/` in its path written as `.` in the tag. A page draws on three sets:

- **FairDM's own**, in `fairdm/templates/cotton/` and in each `fairdm/contrib/*/templates/cotton/`: the overview panels, the dashboard panels, the contributor items. The [components reference](../reference/components.md) lists them with their attributes.
- **django-mvp's**, the `c-mvp.*` family for pages, forms and lists, and `c-card` with its `c-card.header`, `c-card.body` and `c-card.footer` parts.
- **daisy_cotton's**, the small ones: `c-badge`, `c-button` and the rest of daisyUI.

You build from them for the reason the Loans tab did: the components carry the layout, the accessibility and the theme, so a page made of them follows FairDM wherever those change. Markup written by hand keeps the look it had on the day you wrote it. Before you write any, find the FairDM template that does the same job and follow its pattern. The loans panel follows `fairdm/templates/cotton/dashboard/organizations.html`.

A component states how to use it in a comment at the top of its file. Read it before you use the component:

```django
{# @description A section of an overview page: a heading with an optional count, the panel's own Edit control and a link to the full list, then its content. #}
{# @prop title:text | description:"The heading." #}
{# @prop count:text | description:"A count beside the heading." #}
{# @slot <p>Panel content</p> — The content. #}
```

`@prop` lines are the attributes, `@slot` lines the content a component takes. An attribute that holds a Python value is written with a leading colon, as in `<c-loans.waiting :loans="loans" />`. Any attribute a component doesn't name is passed to its outer element, which is how the panel gets `data-card`.

## A panel of your own

The loans panel is `c-overview.panel`, the section every FairDM overview and dashboard panel uses, with one `c-overview.row` for each request. The row takes its title and link as attributes and its facts and its button as the slots `meta` and `end`, and the panel's `count` shows how many requests are waiting. The file's own header comment says what it takes, so it can be drawn from any template.

The panel holds no query, as FairDM's own panels hold none. The addon puts its rule in one function, so the page that draws the panel and the person it is drawn for agree on who may decide:

```{literalinclude} ../example/loans/waiting.py
:language: python
:caption: loans/waiting.py
```

A person decides on the loans of the samples they may edit, the same rule the decision page applies. `accessible_to` returns the samples a person holds the edit level on, whether on the sample, its dataset or its project, and every sample for a portal role that reaches them all. A visitor, and a person who may edit nothing, are waited for on nothing, and a loan of any other sample never reaches the panel.

An addon doesn't own the portal's URLs, so it can't route `/` to a view of its own to feed the panel. A tag hands the panel its loans instead:

```{literalinclude} ../example/loans/templatetags/loan_tags.py
:language: python
:caption: loans/templatetags/loan_tags.py
```

## Placing it on the dashboard

The page a signed-in person lands on is drawn from named places, each a template block called `dashboard.<place>`, and FairDM fills only some. `dashboard.attention` is empty, which makes it the place for something that needs a decision. A portal adds the panel by extending FairDM's template in its own templates directory, where it is found before FairDM's ([ADR 0004](../../adr/0004-portal-apps-precede-framework-apps.md)):

```{literalinclude} ../example/portal/templates/fairdm/dashboard.html
:language: django
:caption: templates/fairdm/dashboard.html
```

A portal has one such file, so an addon can't ship it. It ships the component and the tag, and says which block to fill. With nothing waiting, the block draws nothing, not even an empty wrapper. The [dashboard reference](../reference/dashboard-page.md) lists every place and the panels FairDM puts there.

A block filled with `{{ block.super }}` keeps what FairDM draws and adds around it, and one filled without it replaces the panel.

:::{admonition} A place holds one element
:class: note

A place is placed as a whole by the page's stylesheet, so a block that adds to FairDM's panel with `{{ block.super }}` wraps both in one element of its own. Two siblings in one place would each take a cell and lay out badly.
:::

A portal can feed a panel as FairDM's own are fed. `FairDMHomeView.get_dashboard_context` puts each panel's data under the `dash` key, and a portal that routes `/` to its own subclass reads `dash.<key>` in the block.

## Page templates and blocks

A page extends django-mvp's `page_view.html`, as the dashboard does, and the template declares the blocks a page is made of:

| Block | Holds |
|---|---|
| `page.header` | Anything above the title, empty by default |
| `page.side` | A side column, drawn only when filled |
| `page.title` | The whole title row, built from the blocks below |
| `page.eyebrow`, `page.heading`, `page.lead` | The three lines of the title, each filled from the view |
| `page.info`, `page.actions` | The info button and the buttons at the end of the row |
| `page.content` | The page itself |
| `page.footer` | A toolbar at the bottom |

A view fills the title from `page_title`, `page_lead` and the other page attributes, so a template fills a block only to change what the view can't say. The dashboard does so: it fills `page.heading` with the greeting and `page.actions` with a link to the person's profile.

The other templates extend that one and add their own blocks. `list_view.html` adds `page.toolbar`, `page.filters`, `page.controls`, `page.refinements`, `page.summary`, `page.results`, `page.empty` and `page.pagination`. `form_view.html` adds `before_form`, `formset`, `actions` and `after_form`, and `detail_view.html` leaves `page.content` to you. You rarely extend them yourself. A list is a `FairDMListView` configured with its model, its title and its empty-state text, as `Loans` is, and the view draws every one of those blocks. What you write is the partial for one item, as `loan_list_item.html` does. The [base views reference](../reference/base-views.md) lists the configuration each view takes.

## Template tags

FairDM ships three tag libraries, `fairdm`, `plugin_tags` and `contributor_tags`, listed in the [template tags reference](../reference/template-tags.md). The one a page reaches for most is `holds_level`, which asks the question the decision page asks, so a template offers a button only to people who may use it:

```django
{% load plugin_tags %}
{% holds_level "edit" sample as can_edit %}
{% if can_edit %}<c-button text="Decide" size="sm" />{% endif %}
```

## Replace a generated part

A registered type gets a table, a form, a filter set, a serializer and an administration page generated from its configuration, and each can be replaced alone. The sediment cores portal does so for its grain size table, with a class of its own and no field list beside it:

```{literalinclude} ../../portal-developers/example/sediments/tables.py
:language: python
:caption: sediments/tables.py
```

`GrainSizeMeasurementConfig` sets `table_class = GrainSizeMeasurementTable` and `table_fields = None`, so `registry.get_for_model(GrainSizeMeasurement).get_table_class()` returns that class. For `SedimentSample` there is only a field list, so the table is generated, on `SampleTable`, with the **Dataset**, **Latitude** and **Longitude** columns that every sample table carries. A component can't have both a field list and a class, and a configuration that declares both is refused when it is built:

```text
django.core.exceptions.ImproperlyConfigured: Both for SedimentSample declares both table_fields and table_class. Specifying both a field list and a class for the table component is not permitted, because the field list would have no effect. Remove one of them.
```

The [model configuration reference](../../portal-developers/reference/model-configuration.md) lists every component's field list and class option.

## Change a list item

A list draws each item with a template, so changing how an item looks means writing that template and pointing the view at it. The **Team** page lists each portal role with its holders, drawing each person with `contributors/contributor_card.html`. A portal replaces the card with one built from components, and the grid it sits in:

```{literalinclude} ../example/portal/templates/portal/team_member.html
:language: django
:caption: templates/portal/team_member.html
```

The page passes the person as `object`. `TeamView` takes the card as `list_item_template` and the grid as `grid_config`:

```{literalinclude} ../example/portal/views.py
:language: python
:caption: portal/views.py
```

Route the same address to the subclass ahead of FairDM's URLs, so Django meets it first, and keep the name `team`, which the **Community** menu reverses. What the page lists doesn't change, because it reads the portal roles, so the page and the rights always agree.

## Markdown, safely

Several fields hold markdown that people type: a profile, the descriptions of a record, the purpose of a loan. Markdown allows raw HTML, so a description could carry a `<script>` tag or an `onerror` attribute, and every visitor who opened the page would run it. FairDM therefore never sends a markdown library's HTML to a page. `markdownify` renders the text with the extensions in `FAIRDM_MARKDOWN_EXTENSIONS`, then cleans the result with `nh3`, and `safe_markdown` is the filter that calls it:

```django
{% load fairdm %}
<div class="prose max-w-none">{{ loan.purpose|safe_markdown }}</div>
```

A purpose of `Pollen **counts** <script>alert(1)</script>` becomes `<p>Pollen <strong>counts</strong> </p>`, and the editor's live preview calls the same function, so a preview shows what the page shows. The cleaning keeps the tags in `ALLOWED_HTML_TAGS`, the attributes in `ALLOWED_HTML_ATTRIBUTES` and the link schemes in `ALLOWED_URL_SCHEMES`, which are `https` and `mailto`. A link to `http://example.org` loses its address, an image is dropped and every link gains `rel="noopener noreferrer"`. The [settings reference](../../portal-developers/reference/settings.md) describes each setting.

Cleaning runs on every render and the stored text is the markdown as written, so a change to the rules applies to old text without a migration. Three limits follow:

- **An extension can't widen what is allowed.** Cleaning runs after the extensions, so markup outside the allowed set is removed whatever produced it.
- **Removal is silent.** An author who wrote a script tag sees it vanish, with no message.
- **Cleaning is not a content check.** It makes the HTML safe to show and doesn't judge the text.

:::{admonition} Never add `|safe` after the filter
:class: warning

`safe_markdown` marks its output safe because `markdownify` has cleaned it. Wrapping other HTML in `|safe`, or in `{% autoescape off %}`, skips the cleaning and puts the visitor at risk.
:::

A card or a search result needs the words without the markup. Every project, dataset, sample and measurement has `get_abstract_summary()`, which renders the abstract through the same function, drops the tags and cuts the result at 400 characters. It returns an empty string when there is no abstract, so a template can test it. Django escapes the text like any string, so it is never marked safe:

```django
{% with summary=sample.get_abstract_summary %}
  {% if summary %}<p>{{ summary }}</p>{% endif %}
{% endwith %}
```

An abstract of `## Background` followed by `A core of **fine** silt.` gives `Background — A core of fine silt.`
