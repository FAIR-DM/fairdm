# Recent activity

Every project and dataset page shows what has happened to it lately, drawn from the records' own dates and a few recorded actions.

`fairdm.contrib.activity` draws the Recent activity panel of a project or dataset page and each record's full list of activity, from the records' own dates and the actions it records for edits, publishing and contributors joining. The panel's component is [`c-overview.activity`](components.md#c-overviewactivity) and its block is `overview.activity` on [Overview page blocks](overview-page-blocks.md).

## What is recorded

`fairdm.contrib.activity.receivers` records three kinds of event as django-activity-stream actions, each with `public=False`. Additions are not recorded. A project or dataset created, and the samples and measurements added to a dataset, are worked out from each record's own `added` time when the page is drawn.

### `EDITED`

- **Signature**: `EDITED = "edited"`
- **What it does**: Marks an action recorded when a project or dataset is saved with a field changed other than `modified`, `visibility` and `published`, or when one of its descriptions, dates or identifiers is saved or deleted on its own. The actor is the project or dataset and there is no target.

### `PUBLISHED`

- **Signature**: `PUBLISHED = "published"`
- **What it does**: Marks an action recorded when a dataset is created published or its `published` flag is set. The actor is the dataset and there is no target.

### `JOINED`

- **Signature**: `JOINED = "joined"`
- **What it does**: Marks an action recorded when a contributor is credited on a project or dataset. The actor is the contributor and the target is the project or dataset.

### {py:func}`~fairdm.contrib.activity.receivers.record`

- **Signature**: `record(actor, verb, target=None)`
- **Default**: `target` is `None`.
- **What it does**: Sends one action inside a savepoint. A failure is logged and never reaches the save that caused it.
- **Accepts**: The object the action is about, one of `EDITED`, `PUBLISHED` or `JOINED`, and the object the action was done to.
- **Returns**: `None`.

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def record_an_edit(
:end-before: def gather_the_lines(
```

### `UNREPORTED_FIELDS`

- **Signature**: `UNREPORTED_FIELDS = frozenset({"modified", "visibility", "published"})`
- **What it does**: Holds the fields whose change is not an edit.

:::{admonition} Leave `actstream.urls` out of a portal's URLs
:class: warning

Some of django-activity-stream's views show actions that are not public, to anyone.
:::

## Account care

A Community Manager or Portal Administrator changing another person's email address, deactivating or reactivating an account, merging a person into another and deciding a claim, and erasing the kept details of a withheld name are recorded too, with the person who acted as the actor and the person acted on as the target. The description names a profile only where neither of them does, such as the profile merged away. It never holds an email address.

The contributors app sends `fairdm.contributors.signals.account_care_done` for each of these through `AccountCare.record`, inside the transaction of the action. `fairdm.contrib.activity.receivers.record_account_care` listens and writes the action. Unlike the lines above, a failure to write it is not logged and forgotten: `AccountCare.record` raises `AccountCareNotRecorded` and the action is rolled back, so no account is changed without a record. A portal without `fairdm.contrib.activity` has no listener, and account care works with no history.

The verbs are the constants of `AccountCare`: `EMAIL_CHANGED`, `DEACTIVATED`, `REACTIVATED`, `MERGED`, `CLAIM_APPROVED`, `CLAIM_DECLINED` and `ERASED`.

## Gathering the lines

Everything in this section is in `fairdm.contrib.activity.lines`. Samples and measurements count only when the viewer may see them, by their managers' `visible_to()`, as the page's own figures do. A measurement counts in the dataset it belongs to.

### {py:class}`~fairdm.contrib.activity.lines.ActivityLines`

- **Signature**: `ActivityLines(record, user)`
- **What it does**: Holds the lines of a project or dataset for one viewer, newest first. A project covers itself and the datasets the viewer may see, a dataset itself. It is sliced and never indexed, and `len()` counts its lines in the database, so a `Paginator` can page it.
- **Accepts**: The project or dataset, and the viewer, or `None` for a visitor.

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def gather_the_lines(
:end-before: def group_the_newest_lines(
```

### {py:class}`~fairdm.contrib.activity.lines.Line`

A dataclass that holds one line.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `timestamp` | `datetime` | Required | The newest event the line covers. |
| `day` | `date` | Required | The portal's day the line falls on. |
| `kind` | string | Required | `project`, `dataset`, `sample` or `measurement`. |
| `html` | safe string | Required | The sentence, escaped and linked. |
| `count` | `int` | `1` | How many records the line adds up. |

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def read_the_newest_line(
:end-before: def fill_the_panel(
```

### {py:class}`~fairdm.contrib.activity.lines.Day`

A dataclass that holds one day's lines.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `day` | `date` | Required | The portal's day. |
| `lines` | tuple of `Line` | Required | The day's lines. |

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def group_the_newest_lines(
:end-before: def read_the_newest_line(
```

### {py:class}`~fairdm.contrib.activity.lines.Row`

A dataclass that holds what one source found before the records it names are fetched. `ActivityLines` uses it inside and a portal never builds one.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `timestamp` | `datetime` | Required | The newest event the row covers. |
| `day` | `date` | Required | The portal's day. |
| `source` | string | Required | Which source found it: `samples`, `measurements`, `datasets`, `project`, `edited`, `published` or `joined`. |
| `model` | string | Required | `project` or `dataset`, the record the row is about. |
| `record_id` | `int` | Required | The key of that record. |
| `count` | `int` | `1` | How many records the row adds up. |
| `contributor_id` | `int` or `None` | `None` | The key of the contributor, for `joined`. |

### {py:func}`~fairdm.contrib.activity.lines.group_days`

- **Signature**: `group_days(lines)`
- **What it does**: Groups the lines, which stay in order, into `Day` items.
- **Accepts**: A sequence of `Line`.
- **Returns**: A list of `Day`.

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def group_the_newest_lines(
:end-before: def read_the_newest_line(
```

### {py:func}`~fairdm.contrib.activity.lines.recent_activity`

- **Signature**: `recent_activity(record, request)`
- **What it does**: Builds the panel's context. Templates reach it through the [`recent_activity`](template-tags.md#recent-activity-tag) tag of `recent_activity_tags`, which the project and dataset overview pages call.
- **Accepts**: The project or dataset, and the request.
- **Returns**: A dictionary with `days`, the newest lines grouped by day, and `more_url`, the full list's address when there are more lines and an empty string otherwise.

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def fill_the_panel(
:end-before: def find_the_full_list(
```

### `PANEL_LINES`

- **Signature**: `PANEL_LINES = 8`
- **What it does**: Sets how many lines the panel shows.

## The full list

Everything in this section is in `fairdm.contrib.activity.plugins`. Each plugin is registered with `menu=False`, so it adds no tab.

### {py:class}`~fairdm.contrib.activity.plugins.ActivityList`

- **What it does**: Is the base class of the two below. It lists lines through the `ActivityLines` of the record and the viewer, answers 404 for a page number that does not exist, and applies the record page's own check, so a private record answers 404 wherever its page does. Its context holds `page_obj` and `days`.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `paginate_by` | `int` | `25` | Lines to a page. |
| `template_name` | string | `"activity/activity_list.html"` | The page. |

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def a_longer_page(
```

### `ProjectActivity` and `DatasetActivity`

- **What it does**: Registers the list on `Project` and on `Dataset`. The project's list is at the project's address followed by `activity/` under the URL name `project:activity`, checked by `record_is_visible`. The dataset's is at the dataset's address followed by `activity/` under `dataset:activity`, checked by `record_is_visible`.

```{literalinclude} ../example/reference/recent_activity.py
:language: python
:caption: reference/recent_activity.py
:start-at: def find_the_full_list(
:end-before: def a_longer_page(
```
