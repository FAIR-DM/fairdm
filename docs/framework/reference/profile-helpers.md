# Profile helpers

A profile page is built from small functions that take plain values, so you can call one in a test or a template tag without a request.

The module {py:mod}`fairdm.contrib.contributors.profiles` holds the pure functions behind a profile page. None reads the database or a request. The person and organization overview pages build their figures, lists and checklists from these, and the contributor model calls two of them. Import them into a profile block of your own, as the guide to [overview pages](../guides/overview-pages.md) teaches for any block.

## Functions

Each function takes plain values and returns a new one, and leaves what it was given as it was.

### {py:func}`~fairdm.contrib.contributors.profiles.link_host`

- **Signature**: `link_host(url)`
- **What it does**: Names a link by the site it points at. `Contributor.get_links_display()` uses it.
- **Accepts**: `url`, a `str`, required: a link.
- **Returns**: A `str`: the host without a leading `www.`, or the link as written when it has no host.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def link_host(
:end-before: def language_names(
```

### {py:func}`~fairdm.contrib.contributors.profiles.language_names`

- **Signature**: `language_names(codes)`
- **What it does**: Names each ISO 639-1 code in the active language. `Contributor.get_language_names()` uses it.
- **Accepts**: `codes`, an iterable of `str` or `None`: language codes.
- **Returns**: A `list` with one name per code, in the order given. A code Django does not know is kept as written, and `None` gives an empty list.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def language_names(
:end-before: def ranked_shares(
```

### {py:func}`~fairdm.contrib.contributors.profiles.ranked_shares`

- **Signature**: `ranked_shares(counts)`
- **What it does**: Ranks counts, largest first, each with its share of the largest. Pair it with `Contributor.get_role_counts()` to draw the roles a person holds.
- **Accepts**: `counts`, a mapping of `str` to `int`, required: a count for each label.
- **Returns**: A `list` of `{"label", "count", "percent"}` entries in which the largest count is 100. An empty mapping gives an empty list.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def ranked_shares(
:end-before: def fill_slots(
```

### {py:func}`~fairdm.contrib.contributors.profiles.fill_slots`

- **Signature**: `fill_slots(items, slots, reserve=False)`
- **Default**: `reserve` is `False`.
- **What it does**: Fits a list into a fixed number of places.
- **Accepts**: `items`, a sequence, required: everything there is to show, in order. `slots`, an `int`, required: how many places there are. `reserve`, a `bool`: keeps the last place for a "+n more" entry when the items do not all fit, so the list never takes more than `slots` places.
- **Returns**: A `dict` with `shown` (the items that fit), `more` (how many do not) and `total`.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def fill_slots(
:end-before: def active_then_recent(
```

### {py:func}`~fairdm.contrib.contributors.profiles.active_then_recent`

- **Signature**: `active_then_recent(items, modified, active=None)`
- **Default**: `active` is `None`.
- **What it does**: Orders items with the active ones first, each group most recently updated first.
- **Accepts**: `items`, an iterable, required: the items to order. `modified`, a callable, required: takes one item and returns when it was last updated. `active`, a callable or `None`: takes one item and says whether it is active. `None` means the items have no such state, and only the date orders them.
- **Returns**: A `list`.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def active_then_recent(
:end-before: def checklist(
```

### {py:func}`~fairdm.contrib.contributors.profiles.checklist`

- **Signature**: `checklist(items)`
- **What it does**: Sums up a checklist.
- **Accepts**: `items`, a sequence of mappings, required: items that each carry a `done` flag.
- **Returns**: A `dict` with `items`, `done` (how many are done), `total` and `ready` (whether all of them are). An empty list is ready.

```{literalinclude} ../example/reference/profile_helpers.py
:language: python
:caption: reference/profile_helpers.py
:start-at: def checklist(
```
