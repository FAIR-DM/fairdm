# Components

FairDM ships the Cotton components its own pages are built from, and a portal's templates can use every one of them.

Each entry gives a component's attributes and slots exactly as its template's header comment declares them. A component is a tag named after its template path, with `/` turned into `.` and `_` turned into `-`: `overview/sheet.html` is `<c-overview.sheet>`, and `list/index.html` is `<c-list>`. An attribute that takes a Python value, such as a list, a dictionary or a record, is written with a leading colon: `<c-overview.people :people="people" />`. Most components also take `class`, which adds classes to the outer element, and pass any other attribute to it. A blank default means the attribute is not set. Entries are in alphabetical order within each group.

Components with no attribute table read what they need from the page's template context, and the entry names the keys.


## App shell

`fairdm/templates/cotton/app/` and `nav/` hold the pieces of the page frame that FairDM replaces or adds to.

### `c-app.dock`

- **What it does**: The mobile dock: Home, Projects, Datasets and Profile (Log in for a visitor), with the sidebar toggle last. It shows below the sidebar breakpoint and takes no attributes.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-app.dock #}"
:end-before: "{# example:"
```

### `c-app.dock-item`

- **What it does**: One dock item: a link, drawn with a second icon on every page of its section, or the button that opens the sidebar.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `section` | string |  | The URL namespaces and view names the item holds, separated by spaces, such as 'dataset-list dataset'. The item is current on a page whose view is named in it or sits in a namespace named in it. |
| `active` | boolean |  | Mark the item as current, for what a section cannot express. |
| `icon` | string |  | Name of the icon drawn above the label. |
| `current-icon` | string |  | Name of the icon drawn in place of icon while the item is current. |
| `label` | string |  | Text under the icon. |
| `href` | string |  | Link address. |
| `toggle` | boolean |  | Draw the button that opens and closes the sidebar, in place of a link. |
| `class` | string |  | Extra classes on the item. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-app.dock-item #}"
:end-before: "{# example:"
```

### `c-app.sidebar.footer`

- **What it does**: The sidebar's footer strip: the account button, or a log-in button for a visitor. It replaces django-mvp's component of the same name so the account menu links to the signed-in person's profile.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `bg` | string | `mvp-sidebar-bg` | Background class, matched to the sidebar's own bg. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-app.sidebar.footer #}"
:end-before: "{# example:"
```

### `c-nav.link`

- **What it does**: A navigation link that draws its slot, then an icon, then its text. It replaces the cotton-bs5 component of the same name so nav links can carry icons, and passes other attributes to the anchor.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `text` | string |  | Text shown after the icon. |
| `active` | boolean |  | Mark the link as the current page. |
| `disabled` | boolean |  | Mark the link as disabled. Ignored when the link is active. |
| `class` | string |  | Extra CSS classes for the anchor. |
| `icon` | string |  | The name of the icon shown before the text. |

| Slot | Holds |
|---|---|
| default | Content shown before the icon and text. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-nav.link #}"
:end-before: "{# example:"
```

## Overview components

`fairdm/templates/cotton/overview/` holds the panels and header parts of the overview pages. A panel carries a `data-card` attribute that tests and scripts find it by.

### `c-overview.coverage`

- **What it does**: Where a project's or dataset's samples were taken: every sample with a location on one map, clustered where they crowd. The page sets `has_map` in its context so MapLibre is loaded.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `map` | object |  | The page's sample_map: located, missing, bounds, area, points_url and, on a project, datasets. |
| `id` | string |  | The panel's id. |
| `title` | string | `Where the samples come from` | The heading. |
| `more_url` | string |  | The samples list, linked as See all. |
| `empty` | string |  | What to say when no sample has a location. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.coverage #}"
:end-before: "{# example:"
```

### `c-overview.descriptions`

- **What it does**: A record's descriptions: one under its own name, several as tabs in the panel heading. Long text folds after a few lines.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `descriptions` | list |  | [{label, value}], the abstract first. |
| `group` | string |  | A prefix that makes the tabs' ids unique on the page. |
| `edit_url` | string |  | The descriptions' editing page, for someone who may edit them. |

| Slot | Holds |
|---|---|
| default | What to show when the record has none. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.descriptions #}"
:end-before: "{# example:"
```

### `c-overview.edit`

- **What it does**: The small Edit control a panel carries. It draws nothing when `href` is empty, so a page passes an address only to someone who may edit that part.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `href` | string |  | The editing page. |
| `text` | string | `Edit` | The visible text. |
| `icon` | string | `edit` | The icon. |
| `label` | string |  | The accessible name, when the text alone does not say what is edited. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.edit #}"
:end-before: "{# example:"
```

### `c-overview.figure`

- **What it does**: One headline figure along the foot of an overview page's header, linked to its list when it has an address.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `value` | string |  | The figure. |
| `label` | string |  | What it counts. |
| `href` | string |  | The list it counts. |
| `record` | select |  | One of `project`, `dataset`, `sample`, `measurement`. Draws the record type's colour beside the label. |
| `note` | string |  | A line under the label. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.figure #}"
:end-before: "{# example:"
```

### `c-overview.formats`

- **What it does**: The header's Metadata button. It opens the viewer of every format the record can be read in, and without the script it links to the first format.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `formats` | list |  | The record's formats, as fairdm.contrib.formats.viewer.viewer_tabs gives them. |
| `name` | string |  | The record's name, shown under the viewer's title. |
| `note` | string |  | The citation's note, such as why it points at this page, shown with the citation formats. |
| `note_url` | string |  | A link the note ends with. |
| `note_link` | string |  | The link's text. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.formats #}"
:end-before: "{# example:"
```

### `c-overview.formats-dialog`

- **What it does**: The metadata and citation viewer: a tab per format with its purpose, the address it is served from and the record in that format, with Copy, Open and Download. Any element with `data-rf-open` opens it, and so does a `#metadata-<key>` fragment.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `formats` | list |  | The record's formats, as fairdm.contrib.formats.viewer.viewer_tabs gives them. |
| `name` | string |  | The record's name, shown beside the title. |
| `note` | string |  | Shown under a citation format's description. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.formats-dialog #}"
:end-before: "{# example:"
```

### `c-overview.history`

- **What it does**: The steps in a record's life, oldest first: when, what, who and a note. A date recorded only to the year or month is shown as recorded.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The heading, such as History. |
| `steps` | list |  | [{label, date, day, people, note}]. Day is set when the date is a full day. |
| `empty` | string |  | What to say when no step is recorded. |
| `edit_url` | string |  | The key dates' editing page, for someone who may edit them. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.history #}"
:end-before: "{# example:"
```

### `c-overview.location`

- **What it does**: Where a sample was taken or a measurement made: a map with the point marked and the coordinates as recorded. The page sets `has_map` in its context so MapLibre is loaded.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `location` | object |  | A point with x (longitude) and y (latitude) in WGS 84, or nothing. |
| `elevation` | string |  | Metres above sea level. |
| `uncertainty` | string |  | Metres. |
| `title` | string | `Location` | The heading. |
| `label` | string |  | The map's accessible name. Defaults to where the sample was taken. |
| `empty` | string |  | What to say when there is no location. With none given, the panel is left out. |
| `edit_url` | string |  | The editing page for the location, for someone who may edit it. |
| `id` | string |  | The panel's id, which the header's coordinates link to. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.location #}"
:end-before: "{# example:"
```

### `c-overview.mix`

- **What it does**: How many records of each type, as bars in the type's colour, with samples and measurements in their own groups.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `mix` | dict |  | {samples: [(label, n)], measurements: [(label, n)], max}. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.mix #}"
:end-before: "{# example:"
```

### `c-overview.panel`

- **What it does**: A section of an overview page: a heading with an optional count, the panel's Edit control and a link to the full list, then its content.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The heading. |
| `count` | string |  | A count beside the heading. |
| `edit_url` | string |  | The editing page for what the panel shows, for someone who may edit it. |
| `edit_text` | string | `Edit` | The Edit control's text. |
| `edit_icon` | string | `edit` | The Edit control's icon. |
| `edit_label` | string |  | The Edit control's accessible name. |
| `more_url` | string |  | The full list, linked as See all. |
| `more_text` | string | `See all` | The full list link's text. |
| `sub` | string |  | A line under the heading. |
| `side` | boolean | `False` | A side-column panel, which is tighter. |
| `id` | string |  | The section's id. |
| `class` | string |  | Extra classes on the section. |

| Slot | Holds |
|---|---|
| default | The content. |
| `head` | Extra controls in the heading row. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.panel #}"
:end-before: "{# example:"
```

### `c-overview.people`

- **What it does**: Everyone credited on a record: the first few by name with their roles, then faces, then a count linked to the full list.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `people` | dict |  | {named: [{contributor, roles, more_roles, affiliation}], faces, more, total}. |
| `all_url` | string |  | The full list of contributors. |
| `manage_url` | string |  | Where the team changes who is credited, shown as Manage. |
| `title` | string | `People` | The heading. |
| `empty` | string | `No one is credited yet.` | The line shown when nobody is credited. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.people #}"
:end-before: "{# example:"
```

### `c-overview.prop`

- **What it does**: One field a type adds: its label and its value, or a dash when nothing is recorded.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `label` | string |  | The field's name. |
| `value` | string |  | The value. Without one the slot is drawn, and without either a dash. |
| `wide` | boolean | `False` | Spans the whole grid. |
| `text` | boolean | `False` | A longer piece of writing, set as text rather than a figure. |

| Slot | Holds |
|---|---|
| default | The value, when it needs markup. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.prop #}"
:end-before: "{# example:"
```

### `c-overview.props`

- **What it does**: The fields a sample or measurement type adds, label over value in a grid. Fill it with `c-overview.prop` entries.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The heading, such as Rock properties. |
| `edit_url` | string |  | The editing page for these fields, for someone who may edit them. |

| Slot | Holds |
|---|---|
| default | The fields. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.props #}"
:end-before: "{# example:"
```

### `c-overview.readiness`

- **What it does**: The ring and checklist for the record's team: how much is in place, what is missing with a link to fix each, and what is done folded away.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `readiness` | dict |  | {title, summary, about, done, total, ready, items: [{label, done, url, required}]}. required false marks an item as recommended. |

| Slot | Holds |
|---|---|
| default | An action the checklist leads to. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.readiness #}"
:end-before: "{# example:"
```

### `c-overview.result`

- **What it does**: A measurement's result along the foot of an overview page's header: the value large, its unit and notes beside it.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `label` | string |  | What the value is, such as Result or Concentration. |
| `value` | string |  | The value, already formatted. |
| `unit` | string |  | The value's unit. |

| Slot | Holds |
|---|---|
| default | Notes beside the value: a detection limit, an uncertainty, the instrument. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.result #}"
:end-before: "{# example:"
```

### `c-overview.row`

- **What it does**: One item of an overview page's record list: a mark, the record's title as a link, a line of facts and an optional figure at the end.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `kind` | string |  | The record's kind, which gives the item its record-<kind> class. |
| `icon` | string |  | The icon drawn as the mark. |
| `href` | string |  | The record's page, linked from the title. |
| `title` | string |  | The record's name. |

| Slot | Holds |
|---|---|
| `mark` | Replaces the icon, for an image or avatar. |
| `meta` | The line of facts under the title. |
| `end` | A figure at the end of the item. Nothing is drawn without it. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.row #}"
:end-before: "{# example:"
```

### `c-overview.sheet`

- **What it does**: The record's facts in one panel: details, identifiers and funding, each a section of label and value rows, with Delete last for whoever may. A row with no value shows a dash.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `rows` | list |  | The details: [{label, text, url, record, icon, date, until, note, badge, badge_variant, warning}]. |
| `edit` | dict |  | The editing pages the viewer may open, by the part each changes. |
| `kind` | string |  | The word for the record's kind, named in the Delete line. |
| `identifiers` | list |  | [{type, value, link}]. |
| `portal_id` | string |  | The record's portal ID. |
| `permalink` | string |  | Its permanent address. |
| `local_id` | string |  | The team's own ID. |
| `funding` | list |  | The awards. None leaves the section out. |
| `can_manage` | boolean |  | The viewer is on the team. With no funding, it then says why it matters. |

| Slot | Holds |
|---|---|
| default | Rows added to the details section. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.sheet #}"
:end-before: "{# example:"
```

### `c-overview.status`

- **What it does**: A status or access chip: a pill with a dot and a light fill in the status colour.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `variant` | select | `neutral` | One of `success`, `warning`, `error`, `info`, `neutral`. The status colour. |
| `icon` | string |  | An icon drawn in place of the dot. |
| `title` | string |  | What the status means, shown on hover. |

| Slot | Holds |
|---|---|
| default | The status. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.status #}"
:end-before: "{# example:"
```

### Maps and filters in `js/overview.js`

- **What it does**: The script every overview page loads reads these `data-` attributes.

| Attribute | On | Effect |
|---|---|---|
| `data-map`, `data-lon`, `data-lat` | an element | Draws a map with one marker in the record type's colour. |
| `data-map`, `data-points-url`, `data-bounds` | an element | Opens on the bounds, fetches GeoJSON points from the address and draws them clustered. A cluster zooms in and a point opens a popup listing the samples at that spot. |
| `data-filter-chips="<list id>"` | a group of buttons | Filters the list with that id. Each button shows only the rows whose `data-type` equals its `data-value`, and an empty `data-value` shows every row. |
| `data-filter-more="<list id>"` | a link | Hidden while a type is chosen in the matching group. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: html
:caption: reference/templates/reference/components.html
:start-after: "{# example: js/overview.js #}"
:end-before: "{# example:"
```

## Record cards

`fairdm/templates/cotton/card/` holds the cards the record pages draw beside the overview panels. Each carries a `data-card` attribute.

### `c-card.identifiers`

- **What it does**: Every identifier a record carries, with the team's own ID and the portal ID, as labelled values. DOIs and IGSNs link to doi.org.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `identifiers` | list |  | [{type, value, link}]. `link` is set for DOIs and IGSNs. |
| `portal_id` | string |  | The record's portal ID, with a copy button. |
| `permalink` | string |  | The record's absolute permalink (the `{% permalink record as permalink %}` tag makes it). Shown beneath the portal ID with a button that copies the whole link, and left out when not given. |
| `local_id` | string |  | The team's own ID for the record, if it has one. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.identifiers #}"
:end-before: "{# example:"
```

### `c-card.location`

- **What it does**: A map with the point marked and the coordinates as recorded. With no location and no `empty` text the card is not drawn. The page sets `has_map` in its context so MapLibre is loaded.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `location` | point |  | A location with x (longitude) and y (latitude) in WGS 84, or nothing. |
| `elevation` | number |  | Metres above sea level, or nothing. |
| `uncertainty` | number |  | Metres, or nothing. |
| `title` | string | `Location` | The card's title. |
| `label` | string | `where the sample was taken` | The map's accessible name. |
| `empty` | string |  | What to say when there is no location. With none given, the card isn't shown. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.location #}"
:end-before: "{# example:"
```

### `c-card.people`

- **What it does**: Everyone credited on a record, as a grid of faces. Three rows show and the rest are counted, linked to the full list.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `people` | dict |  | {shown: [contributor], more: int, total: int}. |
| `all_url` | string |  | Where the full list lives, shown as "See all" and on the count. |
| `title` | string | `People` | The card's title. |
| `empty` | string | `No one is credited yet.` | What to say when nobody is shown. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.people #}"
:end-before: "{# example:"
```

### `c-card.placeholder`

- **What it does**: A card for something the portal can't show yet, with a "Coming soon" badge by the title and a line on what it will hold.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The card's title, as it will read once the feature exists. |
| `icon` | string |  | An icon for the empty area. |
| `message` | string |  | What the card will show. |
| `wide` | boolean | `False` | Keep the empty area at 16:9, for cards that will hold a map or a chart. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.placeholder #}"
:end-before: "{# example:"
```

### `c-card.readiness`

- **What it does**: For the record's team only: what is still missing before the record is complete enough to be found, trusted or published, with missing items first.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | E.g. "Ready to publish?". |
| `summary` | string |  | One line on the overall state. |
| `about` | string |  | One line on why the list matters. |
| `badge` | string | `Edit access only` | Who can see the card. |
| `readiness` | dict |  | {items: [{label, done, url, required}], done, total, ready} `required` false marks an item as recommended. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.readiness #}"
:end-before: "{# example:"
```

## Dashboard

`fairdm/templates/cotton/dashboard/` holds the tiles of the signed-in home page. Most take what a method of the home view returns.

### `c-dashboard.organizations`

- **What it does**: The organizations a person belongs to, primary first, or an offer to find theirs.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `organizations` | list |  | The person's memberships, as the home view's get_memberships() returns them: organization, type and primary. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.organizations #}"
:end-before: "{# example:"
```

### `c-dashboard.setting-up`

- **What it does**: What is left of setting up a profile: a progress bar, how many parts are done and a link to each part still to do. While a community manager checks a profile claim it also says so.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `setting_up` | dict |  | What the home view's get_setting_up() returns: parts (each a label, a why and the url_name of its step), done, total and waiting. |
| `narrow` | boolean | `false` | Draw the copy for a narrow screen: it is hidden from the large breakpoint up, and its ids end in -narrow so the page's two copies never share one. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.setting-up #}"
:end-before: "{# example:"
```

### `c-dashboard.start`

- **What it does**: The three ways work begins: start a project, create a dataset, import data. Import opens a dialog listing every dataset the person may import into.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `start` | dict |  | The addresses that start new work, as the home view's get_start() returns them: create_project, create_dataset and importable, a list of rows with name, project, url and search. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.start #}"
:end-before: "{# example:"
```

### `c-dashboard.tile-title`

- **What it does**: The heading of a quick-start tile: an icon, then the tile's name, which is a link when the tile leads somewhere.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `icon` | string |  | The name of the icon drawn before the heading. |
| `href` | string |  | Where the heading leads. Leave empty for a heading that is not a link. |

| Slot | Holds |
|---|---|
| default | The tile's name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.tile-title #}"
:end-before: "{# example:"
```

### `c-dashboard.tools`

- **What it does**: The places a person works with the portal outside its pages. A tool the portal does not route is left out.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `tools` | dict |  | The tools' addresses, as the home view's get_tools() returns them: tokens_url, docs_url, account_url and control_room_url. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.tools #}"
:end-before: "{# example:"
```

### `c-dashboard.work`

- **What it does**: The datasets and projects a person holds, most recently changed first, each with its state, what the person may do with it and its figures.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `work` | dict |  | The person's work: datasets, dataset_count, projects and project_count, as the home view's get_work() returns them. |
| `start` | dict |  | The addresses that start new work: create_dataset and create_project. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dashboard.work #}"
:end-before: "{# example:"
```

## Import and export

`fairdm/templates/cotton/import/` holds the parts of the import and export pages and menus.

### `c-import.alert`

- **What it does**: A message above the form it is about. An error is announced to screen readers.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `kind` | string |  | Error or warning. |

| Slot | Holds |
|---|---|
| default | The message. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.alert #}"
:end-before: "{# example:"
```

### `c-import.choice`

- **What it does**: One field of the options form, in a fieldset that names it.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `field` | BoundField |  | A field of the import options form. |
| `hide_legend` | boolean |  | Keep the name for screen readers only. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.choice #}"
:end-before: "{# example:"
```

### `c-import.downloads`

- **What it does**: A list of files to download.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `links` | list |  | Dicts with label, url and the name of an icon. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.downloads #}"
:end-before: "{# example:"
```

### `c-import.export-menu`

- **What it does**: The Export menu of a records table: one link per file format, for the rows a search shows and for every row of the type. It draws nothing without a menu.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `menu` | dict |  | What the export mixin puts in the page's export_menu: filtered, shown, type_name and formats, each format with label, hint, shown_url and all_url. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.export-menu #}"
:end-before: "{# example:"
```

### `c-import.guide`

- **What it does**: The guide to a record type's columns, laid out as one table per group: what each column holds, whether it is needed, how to write it and an example.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `schema` | TableSchema |  | The type's table schema, from its configuration's get_table_schema(). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.guide #}"
:end-before: "{# example:"
```

### `c-import.import-menu`

- **What it does**: An Import button that opens a dialog of the record types a file can be imported as, each linking to its import page.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `chooser` | object |  | From import_chooser: the dialog's id and title, and its groups of types. |
| `label` | string |  | The button's text. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.import-menu #}"
:end-before: "{# example:"
```

### `c-import.job-list`

- **What it does**: A list of imports, each linking to its page with the file, its size, who uploaded it and where it stands.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `jobs` | list |  | The import jobs to list. |
| `show_type` | boolean |  | Name the record type of each file. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.job-list #}"
:end-before: "{# example:"
```

### `c-import.outcome-badge`

- **What it does**: The badge that names what an import does with a row, or did with it.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `outcome` | string |  | One of new, update, unchanged, skipped or problem. |
| `done` | boolean |  | True once the import has written the row, so the badge speaks in the past. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.outcome-badge #}"
:end-before: "{# example:"
```

### `c-import.panel`

- **What it does**: A bordered panel with a heading. A `tone` turns it into the highlighted panel that opens an outcome.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The heading. |
| `heading_id` | string |  | An id for the heading, which then labels the panel. |
| `size` | string |  | Side for the narrow column, flush for a panel whose content runs edge to edge. Empty for the usual panel. |
| `tone` | string |  | Info, error, ready or done for the highlighted panel. Empty for a plain one. |
| `icon` | string |  | The name of an icon drawn before the heading. |
| `count` | int |  | A number drawn beside the heading. |

| Slot | Holds |
|---|---|
| `action` | A link drawn at the end of the heading's row. |
| default | The panel's content. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.panel #}"
:end-before: "{# example:"
```

### `c-import.progress`

- **What it does**: The progress of a check or an import. It asks its address for itself every second, and the address answers with a page refresh once the run is over.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `percent` | int |  | How much of the bar is filled, from 0 to 100. |
| `done` | int |  | How many rows are finished. |
| `total` | int |  | How many rows the file has. |
| `url` | string |  | The address that answers this component. |
| `importing` | boolean |  | True for an import, false for a check. Changes only the wording. |
| `undoing` | boolean |  | True for an undo. Changes only the wording and takes the place of importing. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.progress #}"
:end-before: "{# example:"
```

### `c-import.steps`

- **What it does**: The steps of an import with the current one marked and those before it done.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `steps` | list |  | Pairs of key and label, in the order the person takes them. |
| `current` | int |  | The position of the current step, counting from 0, or -1 when none is current. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.steps #}"
:end-before: "{# example:"
```

### `c-import.tag`

- **What it does**: A small tag beside a name.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `kind` | string |  | Ok, key or required. Empty for a plain tag. |

| Slot | Holds |
|---|---|
| default | The tag's text. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-import.tag #}"
:end-before: "{# example:"
```

## Landing page

`fairdm/templates/cotton/landing/` holds the sections of the visitor home page.

### `c-landing.about`

- **What it does**: What the portal is, in its own words, beside what a visitor can count on from any FairDM portal. The words come from the saved portal identity or the `PORTAL_DESCRIPTION` setting.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `name` | string |  | The portal's name. |
| `description` | string |  | The portal's description. Left out, the heading stands alone. |
| `keywords` | string |  | The portal's keywords, shown as badges. |
| `authority` | string |  | Who runs the portal. |
| `authority_url` | string |  | Their website. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.about #}"
:end-before: "{# example:"
```

### `c-landing.api`

- **What it does**: The API, for a visitor who wants the data in a script: one request and where the documentation is.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `api_url` | string |  | Address of the dataset endpoint, shown in the example request. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.api #}"
:end-before: "{# example:"
```

### `c-landing.community`

- **What it does**: The people and organizations credited on the portal's records, most credited first. It draws nothing until somebody is credited.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `people` | string |  | People to show, most credited first. |
| `people_count` | number |  | How many people the portal lists in all, for the count after the faces. |
| `organizations` | string |  | Organizations to show, most credited first. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.community #}"
:end-before: "{# example:"
```

### `c-landing.datasets`

- **What it does**: The public datasets changed most recently, as the cards the dataset listing draws. It draws nothing when no dataset is public.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `datasets` | string |  | Up to three datasets, loaded with DatasetQuerySet.with_list_data(). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.datasets #}"
:end-before: "{# example:"
```

### `c-landing.footer`

- **What it does**: The landing page's footer: the logo and a line about the portal, the places a visitor can go and the copyright line.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `name` | string |  | The portal's name. |
| `authority` | string |  | Who runs the portal, named in the copyright line in place of the portal. |
| `allow_registration` | boolean |  | List account creation among the links. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.footer #}"
:end-before: "{# example:"
```

### `c-landing.hero`

- **What it does**: The landing page's opener, as tall as the window. With a picture it is dimmed and the copy turns light, without one it draws the theme's colours.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `eyebrow` | string |  | Short line above the title. |
| `title` | string |  | The page's heading. |
| `lead` | string |  | The sentence under the title. |
| `image` | string |  | URL of a background picture. Left out, the hero draws the theme's colours. |
| `logo` | boolean |  | Show the portal's logo above the title. Only without a picture: the logo is drawn for a light surface. |
| `allow_registration` | boolean |  | Offer account creation under the buttons. |

| Slot | Holds |
|---|---|
| `actions` | Replaces the two buttons. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.hero #}"
:end-before: "{# example:"
```

### `c-landing.join`

- **What it does**: The closing invitation to contribute. With registration closed it asks members to sign in.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `name` | string |  | The portal's name. |
| `allow_registration` | boolean |  | Offer account creation. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.join #}"
:end-before: "{# example:"
```

### `c-landing.projects`

- **What it does**: The public projects added most recently, as the cards the project listing draws. It draws nothing when no project is public.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `projects` | string |  | Up to three projects, loaded with ProjectQuerySet.with_list_data() and with_contributors(). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.projects #}"
:end-before: "{# example:"
```

### `c-landing.stats`

- **What it does**: The portal in figures: one count per kind of public record, counting up as the band scrolls into view. It draws nothing when there is nothing to count.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `counts` | string |  | A list of figures, each with a title, a whole-number value and an icon name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.stats #}"
:end-before: "{# example:"
```

### `c-landing.type-list`

- **What it does**: One list of record types on the landing page: a row per type, linking to its table.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | What the list holds: Samples or Measurements. |
| `icon` | string |  | The icon drawn on each row. |
| `types` | string |  | The types, each with a name, description, count and url. |
| `more` | number |  | How many types were left off the list, named in a last row. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.type-list #}"
:end-before: "{# example:"
```

### `c-landing.types`

- **What it does**: What the portal collects: every registered sample and measurement type, with how many are public and a link to each listing. It draws nothing when no type is registered.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `sample_types` | string |  | A dict with shown, the sample types to list (each with a name, description, count and url), and more, how many were left out. |
| `measurement_types` | string |  | Registered measurement types, in the same shape. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-landing.types #}"
:end-before: "{# example:"
```

## Entrance pages

`fairdm/templates/cotton/entrance/` holds the text beside the sign-in and sign-up forms.

### `c-entrance.aside`

- **What it does**: What the entrance pages say beside the form: which portal this is, what it holds and who runs it. Decoration only.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `name` | string |  | The portal's name. |
| `description` | string |  | What the portal says about itself. |
| `authority` | string |  | Who runs the portal. |
| `authority_url` | string |  | Where the authority can be read about. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-entrance.aside #}"
:end-before: "{# example:"
```

## General components

`fairdm/templates/cotton/` holds the components that belong to no one page.

### `c-actions.pending`

- **What it does**: A disabled button for something the portal does not offer yet. It never submits or links, and the reason sits in its title and in a line for screen readers.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `label` | string |  | The button's text. |
| `icon` | string |  | An icon before the text. |
| `reason` | string |  | What the button will do once it exists. |
| `variant` | string | `outlined` | "primary" for a filled button. |
| `size` | string | `sm` | "xs" or "sm". |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-actions.pending #}"
:end-before: "{# example:"
```

### `c-components.object-card`

- **What it does**: A horizontal card summarising a project, dataset, sample or measurement. It reads its inputs from the template context instead of declaring attributes: `object_type`, `object`, `image`, `title`, `date`, `subtitle`, `badge_text`, `description`, `tags`, `contributor` and `organization`.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-components.object-card #}"
:end-before: "{# example:"
```

### `c-date`

- **What it does**: A date shown at the precision the record holds: the year, the month and year, or the full date.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `date` | date or datetime |  | The date to show. |
| `precision` | number | `0` | How much of the date to show: 0 for the year, 1 for the month and year, 2 for the full date. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-date #}"
:end-before: "{# example:"
```

### `c-icons.orcid`

- **What it does**: The ORCID iD icon. It takes no attributes.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-icons.orcid #}"
:end-before: "{# example:"
```

### `c-link`

- **What it does**: A link in one of the Bootstrap link colour variants, underlined only on hover when `subtle` is set. Other attributes go to the anchor.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `href` | string |  | The link target. |
| `subtle` | boolean |  | Underline the link only when it is hovered. |
| `variant` | string | `default` | The Bootstrap link colour variant, applied as the class `link-<variant>`. |
| `class` | string |  | Extra CSS classes for the anchor. |

| Slot | Holds |
|---|---|
| default | The link content. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-link #}"
:end-before: "{# example:"
```

### `c-list`

- **What it does**: Rows of like records, each laid out the same way (daisyUI `list`). An optional title is the first, non-row item.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | Small heading row above the items. |
| `label` | string |  | Accessible name for the list, when there's no visible title. |
| `class` | string |  | Extra classes on the <ul>. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-list #}"
:end-before: "{# example:"
```

### `c-list.row`

- **What it does**: One row of a `c-list`. Its children sit side by side: the child with `list-col-grow` takes the remaining width and one with `list-col-wrap` drops onto its own line.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `class` | string |  | Extra classes on the <li>. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-list.row #}"
:end-before: "{# example:"
```

### `c-list.type-tabs`

- **What it does**: The row of tabs above a listing of one sample or measurement type, with the record count in a badge. Choosing a tab swaps the page's `<main>` in place.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `kind` | string |  | "sample" or "measurement", which names the row for assistive technology. |
| `entries` | list |  | The types offered, as dicts of name, url, count and is_current. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-list.type-tabs #}"
:end-before: "{# example:"
```

### `c-missing`

- **What it does**: What a card says when it has nothing to show, set in an alert so it can't be mistaken for text somebody wrote. The default slot is the text and anything after it, such as a fixing button.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `class` | string |  | Extra classes on the outer element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-missing #}"
:end-before: "{# example:"
```

### `c-more-link`

- **What it does**: The link from a card or panel heading to the full list behind it: plain text with an arrow after it.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `href` | string |  | Where the full list lives. |
| `text` | string |  | The link's text, such as View all. |
| `class` | string |  | Extra classes on the link. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-more-link #}"
:end-before: "{# example:"
```

### `c-progress`

- **What it does**: A progress bar (daisyUI `progress`). `label` is the bar's accessible name, so say what is measured and how far along it is.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `value` | number or string |  | Current amount. |
| `max` | number | `100` | Total. |
| `label` | string |  | Accessible name, e.g. "Year 2 of 4". |
| `variant` | string |  | Primary, secondary, accent, info, success, warning, error. |
| `class` | string |  | Extra classes on the <progress>. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-progress #}"
:end-before: "{# example:"
```

### `c-stats`

- **What it does**: Several figures read as one group (daisyUI `stats`). `cols` and `lg` turn the single scrolling row into a wrapping grid.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `cols` | number |  | Grid columns below `lg` (1–4). Unset keeps daisyUI's single row. |
| `lg` | number |  | Grid columns from `lg` up (1–6). |
| `class` | string |  | Extra classes on the root. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-stats #}"
:end-before: "{# example:"
```

### `c-stats.item`

- **What it does**: One figure inside `c-stats`: a title, the value, a qualifying line and an icon tile coloured by the record type or a theme colour.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | What is being counted, above the figure. |
| `value` | number or string |  | The figure. |
| `desc` | string |  | One qualifying line under the figure (or the `desc` slot). |
| `href` | string |  | Makes the title a link to where the figure comes from. |
| `record` | string |  | The record type counted (project, dataset, sample, measurement): its colour on the icon tile, while the figure stays in the text colour. |
| `variant` | string |  | Colours the figure and its icon with a theme colour, for a figure that is not a record type. Without either both stay neutral. |
| `icon` | string |  | An icon for what is counted, drawn in a tinted tile at the end of the stat. |
| `class` | string |  | Extra classes on the root. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-stats.item #}"
:end-before: "{# example:"
```

## Listing cards

The cards a listing draws live with their record type, in `fairdm/core/project/`, `dataset/` and `sample/`.

### `c-dataset.card`

- **What it does**: The card a dataset is drawn as in a listing: banner, type and counts, title, contributors, abstract, keywords and identifier, the whole card one link.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `object` | string |  | The dataset, loaded with DatasetQuerySet.with_list_data(). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-dataset.card #}"
:end-before: "{# example:"
```

### `c-project.card`

- **What it does**: The card a project is drawn as in a listing: banner, type and status, title, contributors, abstract, keywords and identifier, the whole card one link.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `object` | string |  | The project, loaded with ProjectQuerySet.with_list_data() and with_contributors(). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-project.card #}"
:end-before: "{# example:"
```

### `c-project.create-button`

- **What it does**: A link to the create-project page that swaps only the page's main content. It reads `create_url` from the template context, not from an attribute.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `create_url` | string |  | The URL of the create page. Passed through the template context, not as an attribute. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-project.create-button #}"
:end-before: "{# example:"
```

### `c-sample.card`

- **What it does**: The card a sample of any type is drawn as in a listing: image or icon, type, name, dataset and identifiers, the whole card one link.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `object` | string |  | The sample, loaded with its dataset (`select_related('dataset')`). |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-sample.card #}"
:end-before: "{# example:"
```

## Activity

`fairdm/contrib/activity/` holds the overview panel for recent activity and the row it draws. The actions behind it are recorded as not public and read back through each record's own access rules.

### `c-mvp-community.activity.entry`

- **What it does**: One day of a record's recent activity as a list row: the day, and a line for each thing that happened, coloured by the kind of record. It replaces the community package's row of the same name.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `action` | string |  | The day to draw, with its lines. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-mvp-community.activity.entry #}"
:end-before: "{# example:"
```

### `c-overview.activity`

- **What it does**: The recent activity of a project or dataset: its newest lines grouped by day in the community package's list, or that package's empty state.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `days` | string |  | The days to draw, newest first, each with its lines. |
| `more_url` | string |  | The full list, linked as See all. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-overview.activity #}"
:end-before: "{# example:"
```

## Contributor page cards

`fairdm/contrib/contributors/templates/cotton/card/` holds the cards of the person and organization pages.

### `c-card.affiliations`

- **What it does**: Where a person works and has worked: current affiliations first with the primary one marked, then earlier ones.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `affiliations` | dict |  | {current: [affiliation], past: [affiliation]}. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.affiliations #}"
:end-before: "{# example:"
```

### `c-card.affiliations.row`

- **What it does**: One affiliation inside the Affiliations card: the organization, the period and whether it is the primary one.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `affiliation` | Affiliation |  | An Affiliation. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.affiliations.row #}"
:end-before: "{# example:"
```

### `c-card.hierarchy`

- **What it does**: Where an organization sits: its parent at the top, the organization among its siblings, then its direct children.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `organization` | Organization |  | The organization the page is about. |
| `hierarchy` | dict |  | {parent, siblings: [organization], children: [organization]}. Siblings include the organization itself. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.hierarchy #}"
:end-before: "{# example:"
```

### `c-card.hierarchy.node`

- **What it does**: One organization in the hierarchy tree: the building icon and its name linked to its page. The current organization is highlighted and not a link.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `node` | Organization |  | The organization. |
| `current` | boolean | `False` | Marks the organization the page is about, which is highlighted and not a link. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.hierarchy.node #}"
:end-before: "{# example:"
```

### `c-card.links`

- **What it does**: A contributor's links elsewhere on the web, each named by its site.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `links` | list |  | [{url, host}]. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.links #}"
:end-before: "{# example:"
```

### `c-card.records`

- **What it does**: The projects or datasets a contributor is behind: active ones first, then the most recently updated.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `title` | string |  | The card's title. |
| `records` | dict |  | {shown: [{record, owned}], more: int, total: int}. |
| `kind` | string |  | "project" or "dataset", which picks the icon and what each row says. |
| `all_url` | string |  | Where the full list lives, shown as "View all" and on the count. |
| `empty` | string |  | What to say when there are none. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.records #}"
:end-before: "{# example:"
```

### `c-card.roles`

- **What it does**: The contribution roles a contributor holds, most held first, with how many records each is held on.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `roles` | list |  | [{label, count, percent}], percent being the share of the most held role. |
| `class` | string |  | Extra classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-card.roles #}"
:end-before: "{# example:"
```

## Contributor components

`fairdm/contrib/contributors/templates/cotton/` holds the components that draw a person or an organization. Every one takes a contributor, a contribution or a list of either.

### `c-contributor-card`

- **What it does**: The person card for a contribution's contributor. It reads `obj`, the contribution, from the context.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor-card #}"
:end-before: "{# example:"
```

### `c-contributor.affiliation`

- **What it does**: The organization a person is shown with: its icon, then its name linked to its page.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `organization` | string |  | The Organization to show. Nothing is drawn without one. |
| `class` | string |  | Extra CSS classes on the root element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.affiliation #}"
:end-before: "{# example:"
```

### `c-contributor.avatar`

- **What it does**: A contributor's photo or logo through `c-avatar`: round for a person, a rounded box for an organization, initials when there is no image. It is decorative unless `link` or `label` is passed.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, an Organization, or a Contribution crediting one. |
| `size` | select | `md` | One of `xs`, `sm`, `md`, `lg`, `xl`, `xxl`. The c-avatar size. |
| `link` | boolean |  | Wrap the avatar in a link to the contributor's page, named for them. |
| `label` | boolean |  | Name the avatar for assistive technology without linking it. |
| `class` | string |  | Extra CSS classes on the avatar. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.avatar #}"
:end-before: "{# example:"
```

### `c-contributor.byline`

- **What it does**: Contributors in a row, each with avatar and name, as the header of a record page. Past `max` the rest are counted.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributors` | string |  | Contributions or contributors, as a list or queryset. |
| `max` | number | `6` | People shown before the count. 0 shows everyone. |
| `total` | number |  | The real total, when contributors was already cut short. |
| `size` | select | `xs` | One of `xs`, `sm`. The avatar size. |
| `identifier` | boolean | `False` | Follow each name with its ORCID iD or ROR icon. |
| `more_url` | string |  | Where the full list lives. |
| `label` | string |  | The list's accessible name. Defaults to Contributors. |
| `class` | string |  | Extra CSS classes on the list. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.byline #}"
:end-before: "{# example:"
```

### `c-contributor.card`

- **What it does**: The card a contributor calls for: `c-contributor.card.person` for a person, `c-contributor.card.organization` for an organization.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, an Organization, or a Contribution crediting one. |
| `class` | string |  | Extra CSS classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.card #}"
:end-before: "{# example:"
```

### `c-contributor.card.organization`

- **What it does**: An organization's card for the organization listing: logo, name with ROR ID, type and place, the roles on a credit when given one, and its member and credit counts.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | An Organization, or a Contribution crediting one. |
| `class` | string |  | Extra CSS classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.card.organization #}"
:end-before: "{# example:"
```

### `c-contributor.card.person`

- **What it does**: A person's card for the people listing: photo, name with ORCID iD, affiliation and place, the roles on a credit when given one, and the portal roles they hold.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, or a Contribution crediting one. |
| `class` | string |  | Extra CSS classes on the card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.card.person #}"
:end-before: "{# example:"
```

### `c-contributor.card.person-alt`

- **What it does**: A person's card with the avatar filling it and the identifier and name at the bottom. It reads `obj` from the context, and takes `default` and `actions` slots.

| Slot | Holds |
|---|---|
| default | Content shown over the avatar, such as an actions menu. |
| `actions` | Content for the card footer. The footer is left out when there is none. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.card.person-alt #}"
:end-before: "{# example:"
```

### `c-contributor.icon`

- **What it does**: A link to a contributor's default identifier, as its icon with a tooltip saying whether the ORCID is authenticated. It reads `contributor` from the context and draws nothing without a default identifier.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.icon #}"
:end-before: "{# example:"
```

### `c-contributor.item`

- **What it does**: Avatar, name and one short line beneath: a person's affiliation, or an organization's type and place. Given a contribution, the roles on that credit follow as badges. Inside a `c-list`, use `c-contributor.row`.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, an Organization, or a Contribution. |
| `size` | select | `sm` | One of `sm`, `md`. The avatar size. |
| `secondary` | string |  | Text for the second line instead. none leaves the line out. |
| `link` | boolean | `true` | Link the name to the contributor's page. |
| `class` | string |  | Extra CSS classes on the root element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.item #}"
:end-before: "{# example:"
```

### `c-contributor.name`

- **What it does**: A contributor's name linked to their page, followed by their ORCID iD or ROR icon. Nothing is written outside the root element, so it can sit mid-sentence.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, an Organization, or a Contribution. |
| `format` | select |  | One of `family_given`, `family_initial`, `initials_family`. A citation-style name for a person. Empty shows the preferred name. |
| `link` | boolean | `true` | Link the name to the contributor's page. |
| `identifier` | boolean | `true` | Follow the name with its ORCID iD or ROR icon. |
| `class` | string |  | Extra CSS classes on the root element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.name #}"
:end-before: "{# example:"
```

### `c-contributor.names`

- **What it does**: Names in a row, as in "Ana Silva, Ben Wu and Chen Li". Past `max` the rest are counted.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributors` | string |  | Contributions or contributors, as a list or queryset. |
| `max` | number | `3` | Names shown before the count. 0 shows everyone. |
| `total` | number |  | The real total, when contributors was already cut short. |
| `format` | select |  | One of `family_given`, `family_initial`, `initials_family`. Name format, as for c-contributor.name. |
| `identifier` | boolean | `False` | Follow each name with its ORCID iD or ROR icon. |
| `link` | boolean | `true` | Link each name to the contributor's page. |
| `more_url` | string |  | Where the full list lives. |
| `empty` | string |  | Text shown when nobody is credited. Nothing is drawn without it. |
| `class` | string |  | Extra CSS classes on the root element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.names #}"
:end-before: "{# example:"
```

### `c-contributor.person.affiliation`

- **What it does**: A link to an organization with its icon and name, and optionally its city and country. It reads `org` from the context.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `show_location` | boolean | `False` | Add the organisation's city and country after its name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.person.affiliation #}"
:end-before: "{# example:"
```

### `c-contributor.person.affiliations`

- **What it does**: A person's primary affiliation as a link to its organization. It reads `contributor` from the context.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `show_location` | boolean | `False` | Add the organisation's city and country after its name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.person.affiliations #}"
:end-before: "{# example:"
```

### `c-contributor.person.identifier`

- **What it does**: A link to a contributor's default identifier, showing its icon and value. It reads `contributor` and `hide_url` from the context, `hide_url` hiding the value from sighted users, and draws nothing without a default identifier.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.person.identifier #}"
:end-before: "{# example:"
```

### `c-contributor.row`

- **What it does**: `c-contributor.item` as a list row, for use inside a `c-list`.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributor` | string |  | A Person, an Organization, or a Contribution. |
| `class` | string |  | Extra CSS classes on the row. |

| Slot | Holds |
|---|---|
| `actions` | Buttons at the end of the row. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.row #}"
:end-before: "{# example:"
```

### `c-contributor.stack`

- **What it does**: Overlapping faces, then a +N placeholder for the rest.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributors` | string |  | Contributions or contributors, as a list or queryset. |
| `max` | number | `5` | Faces shown before the count. |
| `total` | number |  | The real total, when contributors was already cut short. |
| `size` | select | `sm` | One of `xs`, `sm`, `md`, `lg`. The avatar size. |
| `more_url` | string |  | Where the full list lives. |
| `link` | boolean | `true` | Link each face to the contributor. Turn off inside another link. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.stack #}"
:end-before: "{# example:"
```

### `c-contributor.summary`

- **What it does**: An avatar group followed by the first names: the contributor line of a listing card.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `contributors` | string |  | Contributions or contributors, as a list or queryset. |
| `faces` | number | `4` | Faces in the group. |
| `names` | number | `2` | Names written out. |
| `total` | number |  | The real total, when contributors was already cut short. |
| `more_url` | string |  | Where the full list lives. |
| `link` | boolean | `true` | Link the names. Turn off inside a whole-card link. |
| `class` | string |  | Extra CSS classes on the root element. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.summary #}"
:end-before: "{# example:"
```

### `c-org.avatar`

- **What it does**: An organization's logo, or a placeholder icon, in a box with a fixed aspect ratio. Other attributes go to the box.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `aspect_ratio` | string | `66%` | The box's aspect ratio as a percentage. Empty for no fixed ratio. |
| `class` | string |  | Extra CSS classes for the outer element. |
| `organization` | string |  | The organisation to show. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-org.avatar #}"
:end-before: "{# example:"
```

### `c-organization-card`

- **What it does**: A centred card for an organization with its avatar, name, identifier icon and a link to its profile. It reads `contributor`, the organization, from the context.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-organization-card #}"
:end-before: "{# example:"
```

### `c-person-card`

- **What it does**: A borderless card for a person: avatar, an active or inactive badge, name and ORCID iD. It reads `object`, the person, from the context.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `class` | string |  | Extra CSS classes for the card. |
| `text_light` | boolean |  | Use light text for the name and the ORCID link, for dark backgrounds. |

| Slot | Holds |
|---|---|
| `footer` | Content for the card footer. The footer is left out when there is none. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-person-card #}"
:end-before: "{# example:"
```

## Contributors tab steps

`contributor/tab/` holds the partials of a record's Contributors tab. Each reads what it needs from the page the view renders and takes no attributes, apart from `tall` and `pick`.

### `c-contributor.tab.access-row`

- **What it does**: One person who holds access to the record from a record above, drawn like a people-list row with no actions.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.access-row #}"
:end-before: "{# example:"
```

### `c-contributor.tab.affiliation-results`

- **What it does**: The organizations to pick as someone's affiliation: from their ORCID record, from their profile, then the portal's, with the typed name as a New row.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.affiliation-results #}"
:end-before: "{# example:"
```

### `c-contributor.tab.foot`

- **What it does**: A sheet's foot: Back on a later step on the left and the step's main button filling the rest, with a right arrow when it leads to another step. There is no Cancel button.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.foot #}"
:end-before: "{# example:"
```

### `c-contributor.tab.levels-field`

- **What it does**: The access level to give a person on a record, as radios. A level below what they hold from a record above is disabled.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.levels-field #}"
:end-before: "{# example:"
```

### `c-contributor.tab.new-row`

- **What it does**: The name typed in a search as one more result row, for someone or something not in the portal yet, with a New badge.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.new-row #}"
:end-before: "{# example:"
```

### `c-contributor.tab.orcid-match-list`

- **What it does**: The ORCID matches of the "Do you mean?" step, answered again each time the name or affiliation changes.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.orcid-match-list #}"
:end-before: "{# example:"
```

### `c-contributor.tab.organization-form`

- **What it does**: The roles step for an organization: who it is when it is being added, and the roles to tick.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.organization-form #}"
:end-before: "{# example:"
```

### `c-contributor.tab.organization-results`

- **What it does**: What a search of the portal's organizations found, one pick each, or why nothing was found, then the typed name as a New row.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.organization-results #}"
:end-before: "{# example:"
```

### `c-contributor.tab.organization-row`

- **What it does**: One organization on the Contributors tab: avatar, name and roles, with Edit roles, and Remove when no credited person is affiliated through it.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.organization-row #}"
:end-before: "{# example:"
```

### `c-contributor.tab.organization-search`

- **What it does**: The search step of Add an organization, drawn inside the sheet when it opens and again when Back returns to it.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.organization-search #}"
:end-before: "{# example:"
```

### `c-contributor.tab.person-form`

- **What it does**: Edit a person: their affiliation on the record, their access and their roles.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.person-form #}"
:end-before: "{# example:"
```

### `c-contributor.tab.person-results`

- **What it does**: What a search of the portal's people found, one pick each, or why nothing was found, then the typed name or ORCID iD as a New row when it can be added.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.person-results #}"
:end-before: "{# example:"
```

### `c-contributor.tab.person-roles`

- **What it does**: The last step of Add a person: their roles. The sheet's head shows the person with the affiliation chosen before.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.person-roles #}"
:end-before: "{# example:"
```

### `c-contributor.tab.person-row`

- **What it does**: One person on the Contributors tab: avatar, name, affiliation and roles, with Edit, Reorder and Remove for someone who may change the record.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.person-row #}"
:end-before: "{# example:"
```

### `c-contributor.tab.person-search`

- **What it does**: The search step of Add a person, drawn inside the sheet when it opens and again when Back returns to it.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.person-search #}"
:end-before: "{# example:"
```

### `c-contributor.tab.pick`

- **What it does**: One row of a sheet's results: a button that loads the next step, with the contributor's avatar, name and a line under it, and a badge when it is new.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `attrs` | attributes |  | Any other attribute is put on the button. |
| `url` | string |  | Where the button goes. |
| `name` | string |  | The name shown. |
| `sub` | string |  | The muted line under the name. |
| `sub2` | string |  | A second muted line. |
| `badge` | string |  | A badge after the text, for example New. |
| `current` | boolean |  | Show the Current badge. |
| `icon` | string |  | The icon at the end of the row. Defaults to chevron-right. Plus for a row that adds. |

| Slot | Holds |
|---|---|
| default | The avatar drawn before the text. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.pick #}"
:end-before: "{# example:"
```

### `c-contributor.tab.region`

- **What it does**: The whole Contributors tab body, redrawn after every change: the people, the organizations beside them, a manager's list of people with access from a record above and the notice of what changed.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.region #}"
:end-before: "{# example:"
```

### `c-contributor.tab.roles-field`

- **What it does**: The roles to tick for a contributor on a record, as chips. Roles that cannot be unticked are drawn ticked and disabled.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.roles-field #}"
:end-before: "{# example:"
```

### `c-contributor.tab.ror-match-list`

- **What it does**: What ROR finds under a name: one pick each, or why nothing was found.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.ror-match-list #}"
:end-before: "{# example:"
```

### `c-contributor.tab.sheet`

- **What it does**: The sheet every step opens in: the step's body and the foot buttons below it. `tall` opens it at the full height of the screen.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `tall` | boolean |  | Open the sheet at the full height of the screen. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-contributor.tab.sheet #}"
:end-before: "{# example:"
```

## Onboarding

`fairdm/contrib/onboarding/templates/cotton/onboarding/` holds the parts of the profile set-up, claim and organization pages.

### `c-onboarding.affiliation-details`

- **What it does**: The organization picked in the "where you work" step and the little the portal asks about it, swapped in for the picker. Include it as a template rather than writing it as a tag, because it reads `organization`, `record`, `name`, `initials`, `form` and `foot` from the page and a tag does not see the page's context.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.affiliation-details #}"
:end-before: "{# example:"
```

### `c-onboarding.affiliation-search`

- **What it does**: The organization picker: the search kept at the top and the results under it. Picking a row swaps in the next step. It also reads `here` (the address with a query in it), `query` and `retry` from the page.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `label` | string |  | A visible label for the search. Without one the search has a magnifier and no label, as in the where you work step. |
| `placeholder` | string |  | The text in the empty search. Defaults to Search organizations. |
| `hint` | string |  | A line under the labelled search saying what it searches. |
| `organizations` | boolean |  | Draw the results as the organization pages do: portal organizations with their facts, then the registry's, and a link to add the typed name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.affiliation-search #}"
:end-before: "{# example:"
```

### `c-onboarding.claim-side`

- **What it does**: One side of a claim on the review page: who it is and what the portal knows of them, on a line or two under the name.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `label` | string |  | The small heading over the side, such as who asked. |
| `name` | string |  | The person's name. |
| `side` | dict |  | The `orcid`, `organizations` and `emails` that `Reviewing.side` returns. |
| `credited_under` | string |  | The email address the profile is credited under, shown after its organisations. Leave empty for none. |
| `emails` | boolean |  | Draw the side's confirmed email addresses on a line of their own. |

| Slot | Holds |
|---|---|
| default | What goes under the facts, such as the profile's credits. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.claim-side #}"
:end-before: "{# example:"
```

### `c-onboarding.credit-list`

- **What it does**: The records a profile is credited on, one line each with its kind, name and roles, and a count of the ones that are not public.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `credits` | dict |  | The `rows` and `hidden` count that `credits_of` returns. |
| `plain` | boolean |  | Draw each name as text, not as a link to the record. |
| `small` | boolean |  | Draw the list in the small text size. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.credit-list #}"
:end-before: "{# example:"
```

### `c-onboarding.evidence-alert`

- **What it does**: A success alert with a title, for a confirmed email address at an organization the claimed profile is credited at.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `name` | string |  | The claimant's name. |
| `email` | string |  | The confirmed email address. |
| `organization` | string |  | The organization's name. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.evidence-alert #}"
:end-before: "{# example:"
```

### `c-onboarding.orcid-body`

- **What it does**: The inside of the ORCID panel: the linked iD, or the reason to link one and the way to do it. It reads `orcid`, `orcid_account` and `orcid_available` from the page.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `card` | boolean | `false` | Draw the card's extras: the date the iD was linked and the Unlink link. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.orcid-body #}"
:end-before: "{# example:"
```

### `c-onboarding.orcid-panel`

- **What it does**: The person's ORCID iD: a link to orcid.org once linked, else why to link it and a button that signs in to ORCID to prove it. It reads `orcid`, `orcid_account` and `orcid_available` from the page.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `card` | boolean | `false` | Draw it as the bordered card of the identity page. Off, it is a plain section of a step, with no card inside the step's card. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.orcid-panel #}"
:end-before: "{# example:"
```

### `c-onboarding.organization-results`

- **What it does**: The results of the search for an organization on the pages that manage one: nothing until a name is typed, then the portal's organizations with their facts, the registry's and a link to add the typed name. It reads `query`, `portal`, `ror`, `ror_unavailable`, `new_row` and `pick_label` from the page.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.organization-results #}"
:end-before: "{# example:"
```

### `c-onboarding.organization-row`

- **What it does**: One organization in a list on an organization page: its two-letter mark, its name, a line of facts and buttons at the end. Use it inside a `c-list`.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `organization` | string |  | The Organization drawn as the row's mark and named. |
| `href` | string |  | Where the name leads. Leave empty for a name that is not a link. |

| Slot | Holds |
|---|---|
| `meta` | Short facts on the line under the name. |
| `actions` | The buttons at the end of the row. |
| default | Anything under the facts. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.organization-row #}"
:end-before: "{# example:"
```

### `c-onboarding.parent-chosen`

- **What it does**: The parent chosen for a new organization, held in the hidden parent field, with a way to choose again. It reads `here` and `chosen` (its value and name) from the page.

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.parent-chosen #}"
:end-before: "{# example:"
```

### `c-onboarding.person-row`

- **What it does**: One person on an organization's people page: avatar, name and a line of facts, with the buttons that act on them at the end. Use it inside a `c-list`.

| Attribute | Type | Default | Accepts |
|---|---|---|---|
| `person` | string |  | The Person drawn as the row's avatar. |
| `name` | string |  | The text of the row's heading, usually the person's name. |
| `avatar` | boolean | `true` | Draw the person's avatar before the name. Off, the text starts at the row's edge. |

| Slot | Holds |
|---|---|
| `meta` | Short facts on the line under the name. |
| `actions` | The buttons at the end of the row. |
| default | Anything under the facts. |

```{literalinclude} ../example/reference/templates/reference/components.html
:language: django
:caption: reference/templates/reference/components.html
:start-after: "{# example: c-onboarding.person-row #}"
:end-before: "{# example:"
```
