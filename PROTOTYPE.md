# Prototype: the public pages' layout

Record: https://github.com/FAIR-DM/fairdm/issues/827

## What changes

All of this is resolve work: none of it gives anyone a new way to do something.

| Change | Files | Screen |
|---|---|---|
| The landing page draws no sidebar | `fairdm/templates/fairdm/landing.html` | `/` signed out, 1400 and 390 |
| The dataset list's toolbar holds the search, a sort menu and the Filters button, on one row | `fairdm/core/dataset/views.py`, `fairdm/static/css/fairdm.css` | `/datasets/` |
| The dataset filters open in a panel from the right at every width | `fairdm/core/dataset/views.py` | `/datasets/`, press Filters |
| The licence is a filter in the panel. The description type and date type filters are gone | `fairdm/core/dataset/filters.py` | `/datasets/` panel |
| The dataset list is one step narrower (`PageWidth.MEDIUM`) | `fairdm/core/dataset/views.py` | `/datasets/` |
| A list at the top of the navigation draws no breadcrumb trail | `fairdm/views/base.py` | `/datasets/`, `/projects/`, `/people/`, `/organizations/` |
| A record's active tab underline sits on the header's bottom line | `fairdm/static/css/fairdm.css` | any record page |

## The look

- The one-row toolbar is a stylesheet rule scoped to `.dataset-list`. If other lists take it, it belongs in django-mvp's list toolbar.
- The breadcrumb rule belongs in django-mvp: https://github.com/django-mvp/django-mvp/issues/804. Once that is released, fairdm's own rule in `FairDMListView.get_breadcrumbs()` goes.

## Faked or skipped

- No tests. The dataset filter tests naming `description_type` and `date_type` need updating.

## Sam's decisions

- 2026-12-03: tables are left alone. Sam is reworking them in django-mvp-tables himself.
- 2026-12-03: which filters each list offers is a separate piece of work: https://github.com/FAIR-DM/fairdm/issues/828
