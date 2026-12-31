# Home page

The landing page at `/` is a stack of sections, each in a template block of its own and fed by one method of the home view.

The address `/` shows two pages. A signed-in user gets a dashboard (`fairdm/dashboard.html`), whose places, panels and context are in [Dashboard page](../../framework/reference/dashboard-page.md), and to which [an addon can add a panel](../../framework/guides/templates-and-components.md#placing-it-on-the-dashboard). Everyone else gets the landing page (`fairdm/landing.html`), the page visitors see first. The sections below give its sections, the template blocks that hold them and the view that feeds them. `HOME_PAGE_CONFIG`, `PORTAL_DESCRIPTION` and `ACCOUNT_ALLOW_REGISTRATION` change the page, and [Settings](settings.md) lists them.

The landing page is built from daisy-cotton-ext page blocks, whose stylesheet FairDM links for you. The view is `fairdm.views.generic.FairDMHomeView`, routed at `/` in `fairdm.conf.urls`.

## Sections

The page has no navigation bar, so the hero starts at the top of the window. The sections come in this order. Each is a template block, a component and a context entry the view provides. A section with nothing to show draws nothing.

| Section | Block | Component | Context entry | Left out when |
|---|---|---|---|---|
| Hero | `landing.hero` | [`c-landing.hero`](../../framework/reference/components.md#c-landinghero) | `hero`, `allow_registration` | never |
| Figures | `landing.stats` | [`c-landing.stats`](../../framework/reference/components.md#c-landingstats) | `portal_counts` | every count is zero |
| About | `landing.about` | [`c-landing.about`](../../framework/reference/components.md#c-landingabout) | `about` | never |
| Latest datasets | `landing.datasets` | [`c-landing.datasets`](../../framework/reference/components.md#c-landingdatasets) | `latest_datasets` | there is no public dataset |
| Samples and measurements | `landing.types` | [`c-landing.types`](../../framework/reference/components.md#c-landingtypes) | `sample_types`, `measurement_types` | no type is registered |
| Community | `landing.community` | [`c-landing.community`](../../framework/reference/components.md#c-landingcommunity) | `people`, `people_count`, `organizations` | there are no people and no organizations |
| New projects | `landing.projects` | [`c-landing.projects`](../../framework/reference/components.md#c-landingprojects) | `latest_projects` | there is no public project |
| API | `landing.api` | [`c-landing.api`](../../framework/reference/components.md#c-landingapi) | none: the template builds the address of the dataset endpoint | never |
| Invitation | `landing.join` | [`c-landing.join`](../../framework/reference/components.md#c-landingjoin) | `about`, `allow_registration` | never |
| Footer | `landing.footer` | [`c-landing.footer`](../../framework/reference/components.md#c-landingfooter) | `about`, `allow_registration` | never |

Two more blocks complete the template:

| Block | Holds |
|---|---|
| `landing.header` | Empty. Fill it to put a navigation bar above the hero, for example `<c-app.header />`. |
| `title` | The page title, the portal's name. |

`hero` has the keys `eyebrow`, `title`, `lead`, `image` and `logo`. `about` has `name`, `description`, `keywords`, `authority` and `authority_url`.

`landing.footer` fills the shell's `app.footer` block, and `landing.header` fills its `app.header` block. A portal fills a block from its own `fairdm/landing.html`, as the [home page guide](../guides/home-page-and-look.md#a-section-of-your-own) does:

```{literalinclude} ../example/sediments/templates/fairdm/landing.html
:language: django
:caption: sediments/templates/fairdm/landing.html
```

The hero's words come from `HOME_PAGE_CONFIG`, and the about section's from `PORTAL_DESCRIPTION`:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: PORTAL_DESCRIPTION
:end-before: MVP_CONFIG
```

## What a section may show

Every method that feeds a section returns only what a visitor who has not signed in may open. A private dataset and the samples and measurements of a dataset that is not published are never counted or named.

## {py:class}`~fairdm.views.generic.FairDMHomeView`

`FairDMHomeView` is the view at `/`. Its attributes set how much each section shows, and its methods build what the sections draw. A portal subclasses it and routes its own view at `/` ahead of FairDM's addresses:

```{literalinclude} ../example/config/urls.py
:language: python
:caption: config/urls.py
```

### Attributes

Each attribute is a class attribute, so a subclass changes it by setting it again.

| Attribute | Default | What it limits |
|---|---|---|
| `latest_limit` | `3` | Datasets in the latest datasets section, and projects in the new projects section. |
| `record_type_limit` | `5` | Sample types, and measurement types, listed before the rest are counted. |
| `people_limit` | `8` | People in the community section. |
| `organization_limit` | `6` | Organizations named in the community section. |
| `hero_defaults` | a dictionary | The hero's content where `HOME_PAGE_CONFIG` leaves a key out: `logo` (`True`), `eyebrow`, `title`, `lead` and `image` (`None`). |
| `landing_template_name` | `fairdm/landing.html` | The template a visitor gets. |
| `dashboard_template_name` | `fairdm/dashboard.html` | The template a signed-in user gets. |

```{literalinclude} ../example/sediments/views.py
:language: python
:caption: sediments/views.py
```

### Methods

Each method below builds one or more context entries of the landing page. A subclass overrides a method to change what its section draws, and calls `super()` to start from FairDM's result.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_landing_context`

- **Signature**: `get_landing_context(context)`
- **What it does**: Adds every entry the methods below build, and two more: `people_count` (the number of people the portal lists) and `allow_registration` (the `ACCOUNT_ALLOW_REGISTRATION` setting). Feeds the landing template.
- **Accepts**: The template context.
- **Returns**: The context with every entry added.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_portal_name`

- **Signature**: `get_portal_name()`
- **What it does**: Feeds `hero` and `about`.
- **Returns**: The name saved in the portal identity, else `SITE_NAME`.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_hero`

- **Signature**: `get_hero()`
- **What it does**: Feeds `hero`.
- **Returns**: A dictionary of `eyebrow`, `title`, `lead` (with `{site_name}` filled in, empty where the setting is `False`), `image` (an address, or empty) and `logo`.

```{literalinclude} ../example/reference/home_page.py
:language: python
:caption: reference/home_page.py
```

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_about`

- **Signature**: `get_about()`
- **What it does**: Feeds `about`.
- **Returns**: A dictionary of `name`, `description` (the saved one, else `PORTAL_DESCRIPTION`), `keywords`, `authority` and `authority_url`.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_counts`

- **Signature**: `get_counts()`
- **What it does**: Feeds `portal_counts`.
- **Returns**: A list of dictionaries with `title`, `icon` and `value` for public datasets, samples, measurements, people and organizations, leaving out any that is zero.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_latest_datasets`

- **Signature**: `get_latest_datasets()`
- **What it does**: Feeds `latest_datasets`. The example's `HomeView` above narrows it to published datasets.
- **Returns**: At most `latest_limit` public datasets, most recently modified first, loaded with `with_list_data()`.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_latest_projects`

- **Signature**: `get_latest_projects()`
- **What it does**: Feeds `latest_projects`.
- **Returns**: At most `latest_limit` public projects, most recently added first, loaded with `with_list_data()` and `with_contributors()`.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_record_types`

- **Signature**: `get_record_types(base, models)`
- **What it does**: Feeds `sample_types` and `measurement_types`.
- **Accepts**: `base` is `Sample` or `Measurement`, and `models` the registered types of it.
- **Returns**: A dictionary of `shown` (at most `record_type_limit` types, each with `name`, `description`, `count` and `url`, most public records first) and `more`.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_people`

- **Signature**: `get_people()`
- **What it does**: Feeds `people`.
- **Returns**: A list of at most `people_limit` people, credited on the most records anyone may see first. A credit on a private or unpublished record adds nothing. Deactivated accounts and profiles whose name is withheld are left out.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_organizations`

- **Signature**: `get_organizations()`
- **What it does**: Feeds `organizations`.
- **Returns**: A list of at most `organization_limit` organizations, credited on the most records anyone may see first.
