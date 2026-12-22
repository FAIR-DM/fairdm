# Dashboard page

The address `/` shows two pages. A signed-in user gets the dashboard (`fairdm/dashboard.html`), which this page describes: its places, the template blocks that hold them and the view that feeds them. Everyone else gets the landing page, described in [Home page](../../../portal-developers/reference/home-page.md). What a signed-in person sees on the screen is described in [the home screen](../../../users/home.md).

The dashboard is drawn by `fairdm.views.generic.FairDMHomeView`, the same view as the landing page, routed at `/` in `fairdm.conf.urls`. The page's heading greets the person and links to their public profile.

## Places

The page has a wide column of the person's work and a side column of the community. Below the `lg` breakpoint the columns stack, work first. One place, `dashboard.setting_up`, comes before the columns. Each place is a template block named `dashboard.<place>`. A place with nothing in it draws nothing, not even an empty wrapper.

FairDM fills five of the places. The others are empty, for a portal to fill.

The place before the columns, first in the page:

| Block | FairDM puts there today | Component |
|---|---|---|
| `dashboard.setting_up` | What the person has left of setting up their profile, and the profiles they said are theirs that a community manager has yet to check, only while either is left | `c-dashboard.setting-up` |

`dashboard.setting_up` is a direct child of the page's body, ahead of the wide column and the side column, so below `lg` it comes first on the page. From `lg` up it takes the first row of the side column and the wide column runs beside it. A page that draws nothing there is laid out as before. The place holds one element: a template that keeps the panel with `{{ block.super }}` and adds content of its own puts both inside one element of its own, because the stylesheet places each direct child of the body as a whole. A place that draws nothing leaves no wrapper.

The wide column, in page order:

| Block | FairDM puts there today | Component |
|---|---|---|
| `dashboard.getting_started` | Nothing | none |
| `dashboard.start` | Three ways to start new work: start a project, create a dataset and import data | `c-dashboard.start` |
| `dashboard.pick_up` | Nothing | none |
| `dashboard.attention` | Nothing | none |
| `dashboard.roles` | Nothing | none |
| `dashboard.work` | The person's datasets and projects, in two panels | `c-dashboard.work` |
| `dashboard.in_use` | Nothing | none |
| `dashboard.main_end` | Nothing | none |

The side column, in page order:

| Block | FairDM puts there today | Component |
|---|---|---|
| `dashboard.news` | Nothing | none |
| `dashboard.this_month` | Nothing | none |
| `dashboard.organizations` | The organizations the person currently belongs to | `c-dashboard.organizations` |
| `dashboard.people` | Nothing | none |
| `dashboard.tools` | Links to API tokens, the API documentation, account settings and, for a superuser, the control room | `c-dashboard.tools` |
| `dashboard.side_end` | Nothing | none |

Every panel FairDM draws carries a `data-card` attribute naming it: `setting_up`, `start`, `datasets`, `projects`, `organizations` and `tools`. A panel of your own can carry one too. To change the places, see [How to add a panel to the dashboard](../../how-to/extending-pages/add-a-panel-to-the-dashboard.md).

Two more blocks belong to the page and come from the layout it extends: `page.heading`, which holds the greeting, and `page.actions`, which holds the link to the public profile.

## `FairDMHomeView`

### Attributes

| Attribute | Default | What it limits |
|---|---|---|
| `dashboard_work_limit` | `5` | Datasets, and projects, listed in the work panel. The panel shows the newest changes first and the context carries the count of all of them. |
| `dashboard_template_name` | `fairdm/dashboard.html` | The template a signed-in user gets. |

### Methods

`get_dashboard_context(context)` adds one entry, `dash`, to the context of a signed-in person. It reads the work first and hands its counts to the greeting. Override it to add data of your own, or to change a key.

The methods it calls each feed one key of `dash`:

| Method | Returns | `dash` key |
|---|---|---|
| `get_welcome(holds_records)` | A dictionary of `title`, which names the person by first name, else full name, else email address, and `profile_url`. | `welcome` |
| `get_work()` | A dictionary of `datasets` and `projects`, each at most `dashboard_work_limit` records, newest change first, and `dataset_count` and `project_count`, how many the person holds in all. | `work` |
| `get_setting_up()` | `None` for a visitor, for a person who never started setting up and for one who has confirmed with nothing left and no claim waiting. Otherwise a dictionary of `parts` (each with a `label`, a `why` and the `url_name` of its step; once the person has confirmed, only the ORCID iD, where they work and any step they skipped), `done`, `total` and `waiting` (the claims a community manager has yet to check), as `Onboarding.objects.status_for` returns them. The key is left out of `dash` when it is `None`. | `setting_up` |
| `get_start()` | A dictionary of `create_project` and `create_dataset`, each an address or `None` where the portal does not route it, and `importable`, every dataset the person may import into. | `start` |
| `get_memberships()` | A list of dictionaries, each with the `organization`, the membership `type` as text and whether it is the person's `primary` affiliation. | `organizations` |
| `get_tools()` | A dictionary of `tokens_url`, `docs_url`, `account_url` and `control_room_url`, each `None` where the portal does not route it. The control room is offered to a superuser only. | `tools` |

A dataset in `work["datasets"]` carries `access` (`manage`, `edit` or `view`), `state` (`published`, `public` or `private`), `n_samples` and `n_measurements`. A project carries `access`, `state` (`public` or `private`) and `n_datasets`. Each entry of `importable` is a dictionary of the dataset's `name`, its `project` name, the `url` of its imports page and `search`, the lower-cased names the import window narrows on.

The page and its title come from `get_page_title`, which names a signed-in person's page "Dashboard", and `get_page_lead`, which leaves the lead empty because the greeting is the heading.

## What the dashboard shows

The work panels list every dataset and project the person holds a level on, whether it is public or private. The import window lists every dataset the person may edit. The organizations panel lists current memberships only. None of the panels is cached.

## Components

Each panel is a component that takes its data as attributes, so a template of your own can draw one anywhere:

| Component | Attributes |
|---|---|
| `c-dashboard.setting-up` | `setting_up`: the `dash["setting_up"]` dictionary |
| `c-dashboard.start` | `start`: the `dash["start"]` dictionary |
| `c-dashboard.work` | `work`: the `dash["work"]` dictionary, and `start`: the `dash["start"]` dictionary, for the create links shown when a panel is empty |
| `c-dashboard.organizations` | `organizations`: the `dash["organizations"]` list |
| `c-dashboard.tools` | `tools`: the `dash["tools"]` dictionary |

Write each attribute with a leading colon, as in `<c-dashboard.tools :tools="dash.tools" />`.

## Tasks

- [How to add a panel to the dashboard](../../how-to/extending-pages/add-a-panel-to-the-dashboard.md)
- [A section of your own](../../../portal-developers/guides/home-page-and-look.md#a-section-of-your-own)
