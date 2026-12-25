# Recent activity

The Recent activity panel of a project or dataset page, and each record's full list of activity, come from `fairdm.contrib.activity`. Reach for this page to find what the app records, the classes that gather the lines and the pages that draw the full list.

The [records guide](../guides/records.md#recent-activity) teaches how activity reaches a page, the panel's component is [`c-overview.activity`](components.md#c-overviewactivity) and its block is `overview.activity` on [Overview page blocks](overview-page-blocks.md). [ADR 0045](../../adr/0045-recent-activity-is-recorded-hidden-and-read-through-the-records-rules.md) records the design, including what is not recorded.

## What is recorded

`fairdm.contrib.activity.receivers` records three kinds of event as django-activity-stream actions, each with `public=False`:

| Verb | Constant | Recorded when | Actor | Target |
|---|---|---|---|---|
| `edited` | `EDITED` | A project or dataset is saved with a field changed other than `modified`, `visibility` and `published`, or one of its descriptions, dates or identifiers is saved or deleted on its own | The project or dataset | None |
| `published` | `PUBLISHED` | A dataset is created published, or its `published` flag is set | The dataset | None |
| `joined` | `JOINED` | A contributor is credited on a project or dataset | The contributor | The project or dataset |

{py:func}`~fairdm.contrib.activity.receivers.record` `(actor, verb, target=None)` sends one action inside a savepoint. A failure is logged and never reaches the save that caused it. `UNREPORTED_FIELDS` is the set of fields whose change is not an edit.

Additions are not recorded. A project or dataset created, and the samples and measurements added to a dataset, are worked out from each record's own `added` time when the page is drawn.

:::{admonition} Leave `actstream.urls` out of a portal's URLs
:class: warning

Some of django-activity-stream's views show actions that are not public, to anyone.
:::

## Gathering the lines

In `fairdm.contrib.activity.lines`:

| Name | Type | What it is |
|---|---|---|
| {py:class}`~fairdm.contrib.activity.lines.ActivityLines` `(record, user)` | class | The lines of a project or dataset for one viewer, newest first. A project covers itself and the datasets the viewer may see, a dataset itself. It is sliced and never indexed, and `len()` counts its lines in the database, so a `Paginator` can page it |
| {py:class}`~fairdm.contrib.activity.lines.Line` | dataclass | One line: `timestamp`, `day` (the portal's day), `kind` (`project`, `dataset`, `sample` or `measurement`), `html` (the sentence, escaped and linked) and `count` |
| {py:class}`~fairdm.contrib.activity.lines.Day` | dataclass | One day's lines: `day` and `lines` |
| {py:class}`~fairdm.contrib.activity.lines.Row` | dataclass | What one source found before the records it names are fetched: `timestamp`, `day`, `source`, `model`, `record_id`, `count` and `contributor_id`. Used inside `ActivityLines` |
| {py:func}`~fairdm.contrib.activity.lines.group_days` `(lines)` | function | The lines in order, grouped into `Day` items |
| {py:func}`~fairdm.contrib.activity.lines.recent_activity` `(record, request)` | function | The panel's context: `days`, the newest lines grouped by day, and `more_url`, the full list's address when there are more and an empty string otherwise |
| `PANEL_LINES` | `int` | How many lines the panel shows, `8` |

Samples and measurements count only when the viewer may see them, by their managers' `visible_to()`, as the page's own figures do. A measurement counts in the dataset it belongs to.

```python
from fairdm.contrib.activity.lines import recent_activity

panel = recent_activity(dataset, request)
panel["more_url"]
# "/datasets/<uuid>/activity/"
```

## The full list

In `fairdm.contrib.activity.plugins`. Each plugin is registered with `menu=False`, so it adds no tab:

| Class | Registered on | Address | URL name | `check` |
|---|---|---|---|---|
| {py:class}`~fairdm.contrib.activity.plugins.ActivityList` | Base class | | | |
| `ProjectActivity` | `Project` | the project's address followed by `activity/` | `project:activity` | `project_is_visible` |
| `DatasetActivity` | `Dataset` | the dataset's address followed by `activity/` | `dataset:activity` | `dataset_is_visible` |

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `paginate_by` | `int` | `25` | Lines to a page |
| `template_name` | `str` | `"activity/activity_list.html"` | The page |

`ActivityList` lists lines through the `ActivityLines` of the record and the viewer, answers 404 for a page number that does not exist, and applies the record page's own check, so a private record answers 404 wherever its page does. Its context holds `page_obj` and `days`.
