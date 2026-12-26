# Dashboard page

The dashboard is the page a signed-in person gets at `/`: their work in a wide column and the community in a side column, every place on it a template block a portal can fill.

Visitors get the landing page at the same address, from the same view. {py:class}`~fairdm.views.generic.FairDMHomeView` is routed at `/` as `home` and renders `fairdm/dashboard.html` for a signed-in person. A visitor's landing page is drawn by the same view from the template in the [home page reference](../../portal-developers/reference/home-page.md), and a portal fills the dashboard's blocks in its own templates, with the examples in [Templates and components](../guides/templates-and-components.md#placing-it-on-the-dashboard).

## Template blocks

The page's heading is `page.heading`, which holds the greeting, and `page.actions`, which holds the link to the person's public profile. Both come from the layout it extends. Every other place is a block named `dashboard.<place>`. A place with nothing in it draws nothing, not even a wrapper. Below the `lg` breakpoint the columns stack with the wide column first.

### The wide column

| Block | FairDM puts there | Component | `data-card` |
|---|---|---|---|
| `dashboard.setting_up_narrow` | The set-up panel, drawn for screens below `lg` only | `c-dashboard.setting-up` with `narrow` | `setting_up_narrow` |
| `dashboard.getting_started` | Nothing | none | |
| `dashboard.start` | Three ways to start new work | `c-dashboard.start` | `start` |
| `dashboard.pick_up` | Nothing | none | |
| `dashboard.attention` | Nothing | none | |
| `dashboard.roles` | Nothing | none | |
| `dashboard.work` | The person's datasets and projects, in two panels | `c-dashboard.work` | `datasets`, `projects` |
| `dashboard.in_use` | Nothing | none | |
| `dashboard.main_end` | Nothing | none | |

### The side column

| Block | FairDM puts there | Component | `data-card` |
|---|---|---|---|
| `dashboard.setting_up` | The set-up panel, drawn from `lg` up only | `c-dashboard.setting-up` | `setting_up` |
| `dashboard.news` | Nothing | none | |
| `dashboard.this_month` | Nothing | none | |
| `dashboard.organizations` | The organizations the person currently belongs to | `c-dashboard.organizations` | `organizations` |
| `dashboard.people` | Nothing | none | |
| `dashboard.tools` | Links to API tokens, the API documentation, account settings and the control room | `c-dashboard.tools` | `tools` |
| `dashboard.side_end` | Nothing | none | |

The set-up panel exists twice, so it sits first in the side column from `lg` up and first in the page below it. `dashboard.setting_up` and `dashboard.setting_up_narrow` each draw one copy, and the stylesheet hides the copy that does not fit the screen. The two copies use different element ids, ending in `-narrow` for the narrow one. A template that fills one of the blocks fills the other the same way. Both draw only when `dash.setting_up` is set.

```{literalinclude} ../example/reference/templates/reference/dashboard_page.html
:language: django
:caption: reference/dashboard_page.html
:start-at: {% extends "fairdm/dashboard.html" %}
:end-before: "{# example: work-component #}"
```

The stylesheet places each direct child of a column as a whole. A block filled with `{{ block.super }}` plus content of its own therefore puts both inside one element of its own.

## {py:class}`~fairdm.views.generic.FairDMHomeView`

- **Signature**: `FairDMHomeView(MVPHomeView)`
- **What it does**: Extends django-mvp's home view. Sends a signed-in person to `get_dashboard_context` and renders `dashboard_template_name`.

### Attributes

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `dashboard_template_name` | string | `fairdm/dashboard.html` | The template a signed-in person gets. |
| `dashboard_work_limit` | number | `5` | How many datasets, and how many projects, the work panels list. The counts of all of them are carried too. |

```{literalinclude} ../example/reference/dashboard_page.py
:language: python
:caption: reference/dashboard_page.py
:start-at: def home_view
```

### Methods

The context method gathers the panels' data, and one method feeds each panel.

#### {py:meth}`~fairdm.views.generic.FairDMHomeView.get_dashboard_context`

- **What it does**: Adds one entry, `dash`, to the context. It reads the work first and hands its counts to the greeting.
- **Returns**: The context, with `dash`. Each method below feeds one key of `dash`, and a subclass overrides one to change what a panel shows.

| Method | `dash` key | Returns |
|---|---|---|
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_welcome` `(holds_records)` | `welcome` | A dictionary of `title`, "Welcome back, <name>" for a person who holds a dataset or project and "Welcome, <name>" for one who does not, and `profile_url`. The name is the first name, else the full name, else the email address. |
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_work` | `work` | A dictionary of `datasets` and `projects`, each at most `dashboard_work_limit` records, newest change first, and `dataset_count` and `project_count`, how many the person holds in all. |
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_start` | `start` | A dictionary of `create_project` and `create_dataset`, each an address or `None` where the portal does not route it, and `importable`, every dataset the person may edit. |
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_memberships` | `organizations` | A list of dictionaries, each with the `organization`, the membership `type` as text and whether it is the person's `primary` affiliation. Primary comes first. |
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_tools` | `tools` | A dictionary of `tokens_url`, `docs_url`, `account_url` and `control_room_url`, each `None` where the portal does not route it. Only a superuser is offered the control room. |
| {py:meth}`~fairdm.views.generic.FairDMHomeView.get_setting_up` | `setting_up` | What `Onboarding.objects.status_for` returns, or `None`. The key is left out of `dash` when it is `None`. |

`get_setting_up` returns `None` for a visitor, for a person who never started setting up and for one who has confirmed with nothing left and no claim waiting. Otherwise it returns a dictionary of `parts`, each with a `label`, a `why` and the `url_name` of its step, and `done`, `total` and `waiting`, the profiles the person said are theirs that a community manager has yet to check.

### Record keys

| Key | On | Holds |
|---|---|---|
| `access` | each dataset and project | `manage`, `edit` or `view`, the highest level the person holds. |
| `state` | each dataset | `published`, `public` or `private`. |
| `state` | each project | `public` or `private`. |
| `n_samples`, `n_measurements` | each dataset | How many samples and measurements it holds. |
| `n_datasets` | each project | How many datasets it holds. |
| `name`, `project`, `url`, `search` | each entry of `importable` | The dataset's name, its project's name, the address of its imports page and the lower-cased names the import dialog narrows on. |

### Page title

- **What it does**: {py:meth}`~fairdm.views.generic.FairDMHomeView.get_page_title` titles a signed-in person's page "Dashboard", and {py:meth}`~fairdm.views.generic.FairDMHomeView.get_page_lead` leaves its lead empty because the greeting is the heading.

## Components

Each panel is a component that takes its data as attributes, so a template of a portal's own can draw one anywhere. A leading colon on an attribute passes the value as an expression. [Dashboard components](components.md#dashboard) lists every attribute.

| Component | Attribute | Takes |
|---|---|---|
| `c-dashboard.setting-up` | `setting_up`, `narrow` | `dash["setting_up"]`, and the narrow copy |
| `c-dashboard.start` | `start` | `dash["start"]` |
| `c-dashboard.work` | `work`, `start` | `dash["work"]`, and `dash["start"]` for the links shown when a panel is empty |
| `c-dashboard.organizations` | `organizations` | `dash["organizations"]` |
| `c-dashboard.tools` | `tools` | `dash["tools"]` |
| `c-dashboard.tile-title` | `icon`, `href` | The heading of a quick-start tile |

```{literalinclude} ../example/reference/templates/reference/dashboard_page.html
:language: django
:caption: reference/dashboard_page.html
:start-at: <c-dashboard.work
```
