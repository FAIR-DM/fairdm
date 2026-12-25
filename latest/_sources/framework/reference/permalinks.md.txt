# Permalinks

A record's permalink is `/` followed by its portal ID, and it opens the record whatever the address of its pages is today. Reach for this page to find the route, the helper that builds the link and the pattern that matches it.

The [records guide](../guides/records.md#permanent-links) teaches what a portal does with permalinks. A portal ID is the record's `uuid`, and the first letter says which kind of record it names.

## The route

| URL name | Pattern | View |
|---|---|---|
| `permalink` | `^(?P<portal_id>PORTAL_ID_PATTERN)/$` | {py:class}`~fairdm.views.permalink.PermalinkView` |

`fairdm/conf/urls.py` appends the route after every page the portal and its addons declare. It is a regular-expression route, because a path converter can be registered only once and the configuration is reloaded in tests. A root page that a portal or an addon declares always wins over the permalink, so a root page whose path has the shape of a portal ID hides the link of any record with that ID.

## `PORTAL_ID_PATTERN`

A string, the pattern a portal ID matches: one letter from the prefixes of the `uuid` fields of `Project`, `Dataset`, `Sample`, `Measurement` and `Contributor`, then the alphabet those fields generate from, at their length. It reads all three from the fields, so it follows them. {py:data}`~fairdm.views.permalink.PORTAL_ID_PATTERN` is the generated entry.

```pycon
>>> import re
>>> from fairdm.views.permalink import PORTAL_ID_PATTERN
>>> bool(re.fullmatch(PORTAL_ID_PATTERN, sample.uuid))
True
```

## `OVERVIEW_URL_NAMES`

A dict from the letter of a portal ID to the URL name of that kind of record's overview.

| Letter | URL name |
|---|---|
| `p` | `project:overview` |
| `d` | `dataset:overview` |
| `s` | `sample:overview` |
| `m` | `measurement:overview` |
| `c` | `contributor:overview` |

## `PermalinkView`

A `RedirectView` with `permanent = False` and `query_string = True`: it answers 302 to the record's overview and carries the query string. It looks nothing up. The overview answers a record the visitor may not open and one that does not exist alike, so the link reveals nothing a page does not.

```pycon
>>> client.get(get_permalink(sample)).headers["Location"]
'/samples/0b8f1c2e-…/'
```

## `get_permalink`

`get_permalink(record, request=None)` returns the record's permalink as a path, or as an absolute link for the request's host when a request is given. {py:func}`~fairdm.views.permalink.get_permalink` is the generated entry.

```python
from fairdm.views.permalink import get_permalink

get_permalink(sample)
# "/sMq3…/"
get_permalink(sample, request)
# "https://portal.example.org/sMq3…/"
```

## The `permalink` template tag

`{% permalink record as permalink %}`, loaded with `{% load fairdm %}`, returns `get_permalink(record, request)` for the request in the template context. The overview page calls it for the identifiers card and again for the Share menu, so a block that replaces `overview.details` or `overview.actions` without `{{ block.super }}` loses the Permalink row or the Share link unless it calls the tag.

```django
{% load fairdm %}
{% permalink record as permalink %}
<c-card.identifiers :identifiers="identifiers" portal_id="{{ record.uuid }}" permalink="{{ permalink }}" />
```

## `<c-card.identifiers>`

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `permalink` | `str` | none | The absolute link. When set, a **Permalink** row beneath the Portal ID row shows it with a button that copies it. The card builds no address itself, and without the attribute it shows no Permalink row |
