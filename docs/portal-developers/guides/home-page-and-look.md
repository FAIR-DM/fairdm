# The home page and the portal's look

A portal looks like FairDM until you give it its own words, colours and logo. Settings change most of it, and a template or a view of your own changes the rest.

Every FairDM portal shares one layout, so a visitor who knows one portal can find their way around another. What a portal makes its own is how it introduces itself: the name and words on its home page, its theme, its logo and the pane beside the sign-in form. This guide gives the sediment portal each of these, from its settings in `config/settings.py` and its `sediments` app.

## The home page's words

A visitor who has not signed in lands on a page of sections: a hero, the portal's figures, an about section, the latest datasets, the registered types, the community, new projects, the API and an invitation to join. A signed-in person gets their dashboard instead. The words at the top come from two settings:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: PORTAL_DESCRIPTION
:end-before: MVP_CONFIG
```

`HOME_PAGE_CONFIG` sets the hero. `title`, `lead` and `eyebrow`, the small line above the title, are text, and `{site_name}` in any of them becomes the portal's name. Set one to `False` to hide it, and `logo` to `False` to hide the logo. `image` takes a static file's path or an address for a picture beside the words. `PORTAL_DESCRIPTION` is what the about section says. A description saved for the portal in the administration pages takes its place.

Every section shows only what a visitor who has not signed in may open. A private dataset, a public dataset in a private project and the records of an unpublished dataset are never counted or named. A section with nothing to show, such as the latest datasets on a new portal, is left out.

## A section of your own

Each section is a template block named `landing.<section>`. To add one, add `fairdm/landing.html` to the app's templates and extend FairDM's template of the same name:

```{literalinclude} ../example/sediments/templates/fairdm/landing.html
:language: django
:caption: sediments/templates/fairdm/landing.html
```

`{{ block.super }}` draws the section FairDM puts in the block, so the funding section appears straight after the about section. A block filled without it replaces FairDM's section. The portal's template is found before FairDM's because [a portal's apps are listed ahead of FairDM's](../../adr/0004-portal-apps-precede-framework-apps.md).

The page has no navigation bar, so the hero starts at the top of the window. To put one back, fill the empty `landing.header` block with `<c-app.header />`. The [home page reference](../../framework/reference/site-pages-and-appearance/home-page.md) lists every block in order, with the component that draws it.

## What a section shows

Each section reads its records from one method of the home view. To show six datasets instead of three, or only published ones, subclass the view:

```{literalinclude} ../example/sediments/views.py
:language: python
:caption: sediments/views.py
:pyobject: HomeView
```

`FairDMHomeView` comes from `fairdm.views.generic`. Its limits are `latest_limit`, `record_type_limit`, `people_limit` and `organization_limit`, and each section has a method, such as `get_latest_datasets()`, `get_latest_projects()` or `get_people()`. Route `/` to the view ahead of FairDM's own addresses, in the portal's URL module:

```{literalinclude} ../example/config/urls.py
:language: python
:caption: config/urls.py
```

FairDM routes from `config.urls` unless `DJANGO_ROOT_URLCONF` names another module. The section draws a card for each dataset, so load the datasets with `with_list_data()`, as `get_latest_datasets()` does, or each card costs further queries. Projects need `with_list_data().with_contributors()`.

:::{admonition} A section may show only public records
:class: warning

The landing page is open to everyone. A method you override must return only records a visitor who has not signed in may open, which is what `get_visible()` gives. Starting from `Dataset.objects.all()` would put private datasets on the front page.
:::

## The theme

Pages are styled with [daisyUI](https://daisyui.com/) themes. A portal starts on FairDM's own pair, `fairdm` and `fairdm-dark`. To use other themes, set the `theme` key of `MVP_CONFIG` after `fairdm.setup()`:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: MVP_CONFIG
:end-before: LOGGING
```

`default` is the theme for a visitor who has expressed no preference, and `dark` the one for a visitor who prefers dark pages. The button in the header steps through the two and automatic, which follows the visitor's device, and a visitor's choice is remembered in their browser. Any of daisyUI's themes can be named, such as `corporate`, `nord`, `emerald` or `dracula`, and so can a theme your own stylesheet defines. A name that matches no theme falls back to the default without an error, so check the pages after a change.

Assign the `theme` key, never the whole `MVP_CONFIG`, which holds FairDM's other entries such as the site's name and the header's layout.

### Record colours

Each of the four kinds of record has a colour. It marks a record's card in a listing, the top of its page, its badge and the title of its tab, so a page says what it holds before its heading is read. The colour is only ever a line or a surface, never the colour of text, and the kind of record is always named beside it.

The colours are defined only in FairDM's two themes. On any other theme, a project draws the theme's `info` colour, a dataset `success`, a sample `secondary` and a measurement `accent`. A theme of your own can define them in its `[data-theme]` block as `--color-entity-project`, `--color-entity-dataset`, `--color-entity-sample` and `--color-entity-measurement`, each with a `-tint` beside it. To mark something in a template of your own, give it `record-sample` or the class for its kind, and `record-tag` on a badge that names the kind:

```django
<span class="record-tag record-sample">{{ sample.verbose_name|capfirst }}</span>
```

## The logo

The portal's logo and icon are static files. To replace them, add your own to the portal's static files under the same names: `brand/logo.svg`, `brand/logo_dark.svg`, `brand/icon.svg`, `brand/icon_dark.svg` and `brand/favicon.svg`.

A portal can be installed as an app, and the app's icons are separate files drawn from `brand/icon.svg`. Draw them again after replacing the icon:

```bash
pip install resvg-py
python manage.py mvp_pwa_icons
```

The command writes `brand/pwa/` into the first folder of `STATICFILES_DIRS`. After changing the theme, set `MVP_CONFIG["pwa"]["theme_color"]` to the colour of its header and run the command again.

## The sign-in pages

The sign-in, sign-up and password pages show their form in one half of the window and a pane that names the portal in the other. The pane shows the portal's name and description and who runs it, so the settings above change it too. To write the pane yourself, add `cotton/entrance/aside.html` to the app's templates:

```{literalinclude} ../example/sediments/templates/cotton/entrance/aside.html
:language: django
:caption: sediments/templates/cotton/entrance/aside.html
```

The pane is a [Cotton](https://django-cotton.com/) component, and `<c-vars>` declares the four values it receives. The portal's name is a paragraph rather than a heading, because each entrance page already has one top-level heading, on its form. The pane is drawn only in windows wider than 1024 pixels.

The layout itself, with the pane on the other side or another background, comes from `mvp_accounts/entrance/base.html`. The [entrance pages reference](../../framework/reference/site-pages-and-appearance/entrance-pages.md) describes the template and what to keep when replacing it.

## Links to legal documents

A portal's privacy policy, terms of use and impressum are pages under `/legal/`, written in the administration pages. FairDM can't know which documents a portal has, so it links to none of them. Link to each from where visitors look for it, such as a footer, with the document's slug:

```django
<a class="link" href="{% url 'mvp_compliance:document' 'terms-of-use' %}">Terms of use</a>
```

The address always shows the version in force, and `?version=2026.1` shows an older one. A slug that names no published document answers "not found", so check the link once the document is published. [Writing and publishing a legal document](../../administrators/how-to/write-and-publish-a-legal-document.md) covers the administrator's side.
