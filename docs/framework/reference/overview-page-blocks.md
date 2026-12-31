# Overview page blocks

One template, `overview/page.html`, draws the overview of every project, dataset, sample, measurement, person and organization from named blocks.

The entries below name the block that holds each part of the page. The context each block draws comes from the plugins in [Overview plugins](overview-plugins.md). A block that wraps other blocks, such as `overview.main`, `overview.side` and `overview.details`, keeps its content when a template adds `{{ block.super }}` and replaces it when the template does not.

## Templates

| Page | Template |
|---|---|
| Project | `project/project_detail.html` |
| Dataset | `dataset/dataset_detail.html` |
| Sample | `sample/sample_overview.html`, or the sample type's own template |
| Measurement | `measurement/measurement_overview.html`, or the measurement type's own template |
| Person | `contributors/overview/person.html` |
| Organization | `contributors/overview/organization.html` |

A sample type or measurement type's own template is named `<app_label>/<model_name>_overview.html`, and `TypedOverviewPlugin` finds it by that name. A sediment sample's is `sediments/sedimentsample_overview.html`.

## Anatomy

A page has, in order, notices, a header band in the record's colour, and a wide content column beside a narrow side column. Below the `lg` breakpoint the two columns stack, content first.

The header carries the record's badges, its name, the people behind it, a line of key facts, its keywords and its actions, with the headline figures along its foot. A record with an image shows it filling the header's trailing side, and on a phone as a banner above the header. Pressing it opens the image at full size. A record without an image shows its icon, with the sign-in pages' ruled grid on the trailing side.

The side column draws, in order: the readiness checklist, how to cite the record, one fact sheet (details, identifiers, funding and how a machine reaches it), the key dates where a record shows them there, the people credited, then what is particular to the record.

Each part of the record is edited from the panel that shows it, through the `edit` links on [Record editing pages](record-editing-pages.md#edit-links), and a control is drawn only for someone who may use its page.

## Blocks of `overview/page.html`

The blocks are listed in page order.

### `overview.notices`

- **Signature**: `{% block overview.notices %}`
- **What it does**: Alerts above the header, so they are read first.

### `overview.image`

- **Signature**: `{% block overview.image %}`
- **What it does**: Header: the record's icon, drawn when the record has no image. A record with an image shows the image instead and draws no `overview.image`.

### `overview.badges`

- **Signature**: `{% block overview.badges %}`
- **What it does**: Header: the type, status and access badges.

### `overview.name`

- **Signature**: `{% block overview.name %}`
- **What it does**: Header: the name inside the heading. Defaults to `record_title`, else `record.name`.

### `overview.byline`

- **Signature**: `{% block overview.byline %}`
- **What it does**: Header: the people behind the record, from `header_people`, each linked to their page. The first four are named and the rest counted.

### `overview.facts`

- **Signature**: `{% block overview.facts %}`
- **What it does**: Header: a line of key facts, each an `<li>` with a label and a value. Empty on the shared page.

### `overview.keywords`

- **Signature**: `{% block overview.keywords %}`
- **What it does**: Header: the record's keywords, with their Edit, or Add keywords when there are none and the viewer may add them.

### `overview.actions`

- **Signature**: `{% block overview.actions %}`
- **What it does**: Header: the buttons. Metadata and Share, then `overview.manage`. The Metadata button and the viewer it opens are [`c-overview.formats`](components.md#c-overviewformats), fed by `record_formats`. A record with no API address has neither. The Share menu is given the record's [permalink](permalinks.md) from the `permalink` tag, so a block that replaces this one without `{{ block.super }}` has to call the tag itself.

### `overview.manage`

- **Signature**: `{% block overview.manage %}`
- **What it does**: Inside the actions: the header's Edit, which opens the record's details.

### `overview.figures`

- **Signature**: `{% block overview.figures %}`
- **What it does**: The foot of the header: the headline figures, drawn with [`c-overview.figure`](components.md#c-overviewfigure). Empty on the shared page.

### `overview.main`

- **Signature**: `{% block overview.main %}`
- **What it does**: The wide column. Empty on the shared page.

### `overview.side`

- **Signature**: `{% block overview.side %}`
- **What it does**: The side column, which holds the blocks below.

### `overview.readiness`

- **Signature**: `{% block overview.readiness %}`
- **What it does**: [`c-overview.readiness`](components.md#c-overviewreadiness), drawn when `readiness` is set.

### `overview.cite`

- **Signature**: `{% block overview.cite %}`
- **What it does**: Empty on the shared page, since the citation is in the Metadata viewer. A template that fills it draws what it writes.

### `overview.details`

- **Signature**: `{% block overview.details %}`
- **What it does**: [`c-overview.sheet`](components.md#c-overviewsheet), fed by `details`, `edit`, `record_kind`, `identifiers`, `record.uuid`, `record.local_id`, the record's [permalink](permalinks.md) from the `permalink` tag, `funding` and `can_manage`. A block that replaces it without `{{ block.super }}` loses the Permalink row unless it calls the tag.

### `overview.details_extra`

- **Signature**: `{% block overview.details_extra %}`
- **What it does**: Inside the fact sheet: rows a record adds to the details, each written as `<div><dt>…</dt><dd>…</dd></div>`.

### `overview.timeline`

- **Signature**: `{% block overview.timeline %}`
- **What it does**: Key dates, where a record shows them in the side column. Empty on the shared page.

### `overview.people`

- **Signature**: `{% block overview.people %}`
- **What it does**: [`c-overview.people`](components.md#c-overviewpeople), fed by `people` and `people_url`, with Manage for the team.

### `overview.record_facts`

- **Signature**: `{% block overview.record_facts %}`
- **What it does**: Panels particular to the record. Empty on the shared page.

### `overview.chart_library`

- **Signature**: `{% block overview.chart_library %}`
- **What it does**: The ECharts script, loaded only when `has_charts` is true from the copy FairDM ships (`libs/echarts/echarts.min.js` in its static files). Replace it to serve a different build.

### `overview.map_library`

- **Signature**: `{% block overview.map_library %}`
- **What it does**: MapLibre's script and stylesheet, loaded only when `has_map` is true from the copies FairDM ships (`libs/maplibre-gl/` in its static files). Replace it to serve a different build.

The template also fills the shell's `head`, `page.title`, `page.content` and `extra_js` blocks, with `overview.notices` to `overview.figures` inside `page.title` and the columns inside `page.content`: `head` carries the schema.org description from `json_ld`, and `extra_js` loads `js/overview.js`, which runs the description tabs, folds long text, copies identifiers and the citation, opens the image at full size, filters a list by type and draws the maps (see [Maps and filters](components.md#maps-and-filters-in-jsoverviewjs)).

The loans addon fills `overview.manage` to put **Request a loan** beside the header's **Edit**:

```{literalinclude} ../example/loans/templates/loans/sample_overview.html
:language: django
:caption: loans/templates/loans/sample_overview.html
```

### Context the shared blocks read

| Entry | Read by |
|---|---|
| `record` | `overview.keywords`, `overview.actions`, `overview.details`. |
| `request` | `overview.actions`, `overview.details`: the `permalink` tag reads it to build the absolute link. |
| `overview_icon` | The record's colour, and `overview.image`. |
| `cover_image` | The header: the record's image, set by `RecordOverviewPlugin`. A page without it draws `overview.image`. |
| `record_title` | `overview.name`. |
| `header_people`, `header_people_label`, `people_url` | `overview.byline`. |
| `edit` | Every Edit control: `overview.keywords`, `overview.manage`, `overview.details`. |
| `record_kind` | `overview.details`, which names it in the Delete line. |
| `readiness` | `overview.readiness`. Its `title`, `summary` and `about` are set by the plugin. |
| `record_formats` | `overview.actions`: one entry per format the record has, from `viewer_tabs()` (`fairdm.contrib.formats.viewer`), in family order. |
| `citation` | The Metadata viewer: `text` and `work`, and optionally `note`, `note_url` and `note_link`. |
| `api_url` | No block. The record's API address, or `None` when it has none, for a template to use. |
| `details`, `identifiers`, `funding`, `can_manage` | `overview.details`. `funding` set to `None` leaves the Funding section out. |
| `people`, `people_url`, `can_manage` | `overview.people`. |
| `json_ld` | The page head. A project, dataset, sample or measurement overview gets it from the [JSON-LD writer](jsonld.md). |
| `has_charts` | `overview.chart_library` and the chart scripts. |
| `has_map` | `overview.map_library`. |

## Blocks the record templates add

| Page | Fills | Adds, in the wide column | Adds, in the side column |
|---|---|---|---|
| Project | `overview.badges`, `overview.facts`, `overview.notices`, `overview.figures`, `overview.main`, `overview.details_extra` | `overview.about`, `overview.datasets`, `overview.charts`, `overview.map`, `overview.activity` | |
| Dataset | `overview.badges`, `overview.facts`, `overview.readiness`, `overview.notices`, `overview.figures`, `overview.main`, `overview.record_facts` | `overview.about`, `overview.lifecycle`, `overview.data`, `overview.charts`, `overview.map`, `overview.activity` | `overview.publications`, inside `overview.record_facts` |
| Sample | `overview.badges`, `overview.facts`, `overview.notices`, `overview.figures`, `overview.main`, `overview.side` | `overview.properties`, `overview.notes`, `overview.history`, `overview.measurements` | `overview.location` after `overview.cite`, and `overview.samples` after `overview.details` |
| Measurement | `overview.badges`, `overview.facts`, `overview.notices`, `overview.figures`, `overview.main`, `overview.side` | `overview.properties`, `overview.procedure`, `overview.notes`, `overview.sample`, `overview.siblings` | `overview.location`, between `overview.cite` and `overview.details` |
| Person | `overview.notices`, `overview.image`, `overview.badges`, `overview.name`, `overview.byline`, `overview.actions`, `overview.figures`, `overview.main`, `overview.side` | `overview.about`, `overview.records`, `overview.roles`, `overview.future` | |
| Organization | `overview.image`, `overview.badges`, `overview.name`, `overview.byline`, `overview.actions`, `overview.figures`, `overview.main`, `overview.side` | `overview.about`, `overview.members`, `overview.records`, `overview.future` | `overview.location`, `overview.hierarchy` |

A sample or measurement type fills `overview.properties`, which is empty on the shared page and is where a type draws its own fields. A measurement type that records its result without a single `value` fills `overview.result`, which sits inside `overview.figures`.

The person and organization pages define `overview.side` themselves and put these blocks inside it:

| Page | Blocks in `overview.side` |
|---|---|
| Person | `overview.readiness`, `overview.identifiers`, `overview.links`, `overview.affiliations`, `overview.people`, `overview.activity` |
| Organization | `overview.readiness`, `overview.identifiers`, `overview.links`, `overview.location`, `overview.hierarchy`, `overview.activity` |

The person page's `overview.future` holds the publications and map cards and the organization page's holds its members map. The activity blocks hold [`c-card.placeholder`](components.md#c-cardplaceholder) cards.

`overview.map` on the project and dataset pages draws [`c-overview.coverage`](components.md#c-overviewcoverage) from `sample_map` when the viewer may open at least one sample.

`overview.activity` on the project and dataset pages draws [`c-overview.activity`](components.md#c-overviewactivity) from `activity`, which the block sets with the [`recent_activity`](template-tags.md#recent-activity-tag) tag, `{% recent_activity project as activity %}` or `{% recent_activity dataset as activity %}`: `days`, the newest 8 lines the viewer may see grouped by day, and `more_url`, the record's full list at `<record address>activity/` (`project:activity`, `dataset:activity`) when there are more. A template that overrides the block loads `recent_activity_tags` and calls the tag itself.

`overview.data` on the dataset page draws the empty card while the viewer may see the records and the dataset holds none. For the team it carries Import data, [`c-import.import-menu`](components.md#c-importimport-menu) drawn from `import_chooser`, which the block sets with the [`import_chooser`](template-tags.md#import-chooser-tag) tag, `{% import_chooser dataset as import_chooser %}`. The tag gives `None` to a viewer who may not import, and then the button is left out.

The project page's datasets panel carries Add dataset beside "See all" for the team, and its timeline row in the fact sheet carries the key dates' Edit. The dataset page's timeline panel carries the key dates' Edit and its readiness panel carries Publish.
