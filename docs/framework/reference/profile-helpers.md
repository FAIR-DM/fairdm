# Profile helpers

`fairdm.contrib.contributors.profiles` holds the pure functions behind a profile page. None reads the database or a request.

## Functions

| Function | Returns | What it does |
|---|---|---|
| `link_host(url)` | `str` | The host without a leading `www.`, or the link as written when it has no host |
| `language_names(codes)` | `list` of `str` | One name per ISO 639-1 code in the active language, in the order given. An unknown code is kept as written |
| `ranked_shares(counts)` | `list` of `dict` | Ranks a mapping of counts, largest first, as `{"label", "count", "percent"}` where the largest is 100 |
| `fill_slots(items, slots, reserve=False)` | `dict` | Fits a list into `slots` places and returns `shown`, `more` and `total`. With `reserve`, the last place is kept for a "+n more" entry when the list overflows |
| `checklist(items)` | `dict` | Sums up items that each carry a `done` flag: `items`, `done`, `total` and `ready` |
| `active_then_recent(items, modified, active=None)` | `list` | Orders items with the active ones first, each group most recently updated first. `modified` and `active` take one item |

## Example

```python
from fairdm.contrib.contributors.profiles import fill_slots, link_host, ranked_shares

link_host("https://www.github.com/someone")  # "github.com"
ranked_shares({"Creator": 4, "Editor": 2})
# [{"label": "Creator", "count": 4, "percent": 100},
#  {"label": "Editor", "count": 2, "percent": 50}]
fill_slots(list(range(12)), 10, reserve=True)
# {"shown": [0, 1, 2, 3, 4, 5, 6, 7, 8], "more": 3, "total": 12}
```
