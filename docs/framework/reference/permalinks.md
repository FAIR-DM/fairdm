# Permalinks

A record's permalink is `/` followed by its portal ID, and it opens the record whatever the address of its pages is today.

A portal ID is the record's `uuid`, and the first letter says which kind of record it names. The route, the helper that builds the link and the pattern that matches it follow.

## The route

`fairdm/conf/urls.py` appends the route after every page the portal and its addons declare. It is a regular-expression route, because a path converter can be registered only once and the configuration is reloaded in tests. A root page that a portal or an addon declares always wins over the permalink, so a root page whose path has the shape of a portal ID hides the link of any record with that ID.

### `permalink`

- **Signature**: `^(?P<portal_id>PORTAL_ID_PATTERN)/$`
- **What it does**: Is the URL name of the route, which {py:class}`~fairdm.views.permalink.PermalinkView` answers.

### {py:data}`~fairdm.views.permalink.PORTAL_ID_PATTERN`

- **Type**: A string.
- **What it does**: Is the pattern a portal ID matches: one letter from the prefixes of the `uuid` fields of `Project`, `Dataset`, `Sample`, `Measurement` and `Contributor`, then the alphabet those fields generate from, at their length. It reads all three from the fields, so it follows them.

```{literalinclude} ../example/reference/permalinks.py
:language: python
:caption: reference/permalinks.py
:start-at: def matches_pattern
:end-before: def prefix_of_a_dataset
```

### {py:func}`~fairdm.core.portal_ids.portal_id_prefix`

- **Signature**: `portal_id_prefix(model_label)`
- **Accepts**: The model as `"app_label.ModelName"`, such as `"sample.Sample"`.
- **Returns**: The single letter that model's portal IDs start with.
- **Raises**: `ValueError` when the model is not one of the five that have a portal ID.
- **What it does**: Reads the letter from `fairdm.core.portal_ids.CORE_MAPPING`, the one place the letters are declared. The `uuid` fields of the core models call it for their `prefix`.

```{literalinclude} ../example/reference/permalinks.py
:language: python
:caption: reference/permalinks.py
:start-at: def prefix_of_a_dataset
:end-before: def follow_permalink
```

### `OVERVIEW_URL_NAMES`

- **Type**: A dict from the letter of a portal ID to the URL name of that kind of record's overview.
- **What it does**: Names the overview each letter leads to:

| Letter | URL name |
|---|---|
| `p` | `project:overview` |
| `d` | `dataset:overview` |
| `s` | `sample:overview` |
| `m` | `measurement:overview` |
| `c` | `contributor:overview` |

### {py:class}`~fairdm.views.permalink.PermalinkView`

- **What it does**: Is a `RedirectView` with `permanent = False` and `query_string = True`, so it answers 302 to the record's overview and carries the query string. It looks nothing up. The overview answers a record the visitor may not open and one that does not exist alike, so the link reveals nothing a page does not.
- **Returns**: A 302 redirect to the overview.

```{literalinclude} ../example/reference/permalinks.py
:language: python
:caption: reference/permalinks.py
:start-at: def follow_permalink
:end-before: def build_links
```

### {py:func}`~fairdm.views.permalink.get_permalink`

- **Signature**: `get_permalink(record, request=None)`
- **Default**: `request` is `None`.
- **What it does**: Builds the record's permalink.
- **Accepts**: A record, and optionally a request.
- **Returns**: The permalink as a path, or as an absolute link for the request's host when a request is given.

```{literalinclude} ../example/reference/permalinks.py
:language: python
:caption: reference/permalinks.py
:start-at: def build_links
```

### `permalink` tag

- **Signature**: Simple tag, `{% permalink record as permalink %}`, loaded with `{% load fairdm %}`.
- **What it does**: Returns `get_permalink(record, request)` for the request in the template context. The overview page calls it for the identifiers card and again for the Share menu, so a block that replaces `overview.details` or `overview.actions` without `{{ block.super }}` loses the Permalink row or the Share link unless it calls the tag.

```{literalinclude} ../example/reference/templates/reference/permalinks.html
:language: django
:caption: reference/templates/reference/permalinks.html
:start-at: "{# example: permalink-tag #}"
:end-before: "{# end of example #}"
```

### `<c-card.identifiers>`

- **What it does**: Draws the identifiers of a record, and takes the permalink from the tag above.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `permalink` | `str` | none | The absolute link. When set, a **Permalink** row beneath the Portal ID row shows it with a button that copies it. The card builds no address itself, and without the attribute it shows no Permalink row |
