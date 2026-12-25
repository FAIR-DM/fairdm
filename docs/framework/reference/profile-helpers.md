# Profile helpers

The module {py:mod}`fairdm.contrib.contributors.profiles` holds the pure functions behind a profile page. None reads the database or a request, so each can be called with plain values in a test or in a template tag.

The person and organization overview pages build their figures, lists and checklists from these, and the contributor model calls two of them. Import them into a profile block of your own, as the guide to [overview pages](../guides/overview-pages.md) teaches for any block.

## link_host

{py:func}`~fairdm.contrib.contributors.profiles.link_host` `(url)` names a link by the site it points at.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `url` | `str` | None, required | A link |

It returns the host without a leading `www.`, or the link as written when it has no host. `Contributor.get_links_display()` uses it.

```python
from fairdm.contrib.contributors.profiles import link_host

link_host("https://www.github.com/someone")  # "github.com"
link_host("mailto:ada")  # "mailto:ada"
```

## language_names

{py:func}`~fairdm.contrib.contributors.profiles.language_names` `(codes)` names each ISO 639-1 code in the active language.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `codes` | An iterable of `str`, or `None` | None, required | Language codes |

It returns a `list` with one name per code, in the order given. A code Django does not know is kept as written, and `None` gives an empty list. `Contributor.get_language_names()` uses it.

```python
from fairdm.contrib.contributors.profiles import language_names

language_names(["en", "de", "xx"])  # ["English", "German", "xx"]
```

## ranked_shares

{py:func}`~fairdm.contrib.contributors.profiles.ranked_shares` `(counts)` ranks counts, largest first, each with its share of the largest.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `counts` | A mapping of `str` to `int` | None, required | A count for each label |

It returns a `list` of `{"label", "count", "percent"}` entries in which the largest count is 100. An empty mapping gives an empty list. Pair it with `Contributor.get_role_counts()` to draw the roles a person holds.

```python
from fairdm.contrib.contributors.profiles import ranked_shares

ranked_shares({"Collector": 4, "Preparer": 2})
# [{"label": "Collector", "count": 4, "percent": 100},
#  {"label": "Preparer", "count": 2, "percent": 50}]
```

## fill_slots

{py:func}`~fairdm.contrib.contributors.profiles.fill_slots` `(items, slots, reserve=False)` fits a list into a fixed number of places.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `items` | A sequence | None, required | Everything there is to show, in order |
| `slots` | `int` | None, required | How many places there are |
| `reserve` | `bool` | `False` | Keeps the last place for a "+n more" entry when the items do not all fit, so the list never takes more than `slots` places |

It returns a `dict` with `shown` (the items that fit), `more` (how many do not) and `total`.

```python
from fairdm.contrib.contributors.profiles import fill_slots

fill_slots(list(range(12)), 10, reserve=True)
# {"shown": [0, 1, 2, 3, 4, 5, 6, 7, 8], "more": 3, "total": 12}
fill_slots(list(range(12)), 10)
# {"shown": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], "more": 2, "total": 12}
```

## active_then_recent

{py:func}`~fairdm.contrib.contributors.profiles.active_then_recent` `(items, modified, active=None)` orders items with the active ones first, each group most recently updated first.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `items` | An iterable | None, required | The items to order |
| `modified` | A callable | None, required | Takes one item and returns when it was last updated |
| `active` | A callable or `None` | `None` | Takes one item and says whether it is active. `None` means the items have no such state, and only the date orders them |

It returns a `list`.

```python
from fairdm.contrib.contributors.profiles import active_then_recent

loans = [
    {"sample": "C-12", "returned": 1, "open": True},
    {"sample": "C-13", "returned": 3, "open": False},
    {"sample": "C-14", "returned": 2, "open": True},
]
[loan["sample"] for loan in active_then_recent(
    loans, lambda loan: loan["returned"], lambda loan: loan["open"]
)]
# ["C-14", "C-12", "C-13"]
```

## checklist

{py:func}`~fairdm.contrib.contributors.profiles.checklist` `(items)` sums up a checklist.

| Argument | Type | Default | What it accepts |
|---|---|---|---|
| `items` | A sequence of mappings | None, required | Items that each carry a `done` flag |

It returns a `dict` with `items`, `done` (how many are done), `total` and `ready` (whether all of them are). An empty list is ready.

```python
from fairdm.contrib.contributors.profiles import checklist

checklist([{"label": "Photo", "done": True}, {"label": "Biography", "done": False}])
# {"items": [...], "done": 1, "total": 2, "ready": False}
```
