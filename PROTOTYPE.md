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
| The project list takes the same toolbar, panel and width as the dataset list. Status moves into the panel | `fairdm/core/project/views.py`, `fairdm/static/css/fairdm.css` | `/projects/`, and a person's Projects tab |
| Every project and dataset list has an introduction under its title that says what it shows in that place: the portal's lists, a person's or an organisation's tabs (worded for the viewer on their own profile), and a project's datasets | `fairdm/core/project/views.py`, `fairdm/core/dataset/views.py`, `fairdm/core/project/plugins.py`, `fairdm/contrib/contributors/plugins/person.py` | `/projects/`, `/datasets/`, a person's and an organisation's Projects and Datasets tabs, a project's Datasets tab |
| A list at the top of the navigation draws no breadcrumb trail | `fairdm/views/base.py` | `/datasets/`, `/projects/`, `/people/`, `/organizations/` |
| A record's active tab underline sits on the header's bottom line | `fairdm/static/css/fairdm.css` | any record page |

## The look

- The one-row toolbar is a stylesheet rule scoped to `.record-list`, the class both lists set. It belongs in django-mvp's list toolbar once the look is settled.
- The lists inside a record (a person's projects and datasets, a project's datasets) inherit the same views, so they take the same layout.
- The breadcrumb rule belongs in django-mvp: https://github.com/django-mvp/django-mvp/issues/804. Once that is released, fairdm's own rule in `FairDMListView.get_breadcrumbs()` goes.

## Faked or skipped

- No tests. The dataset filter tests naming `description_type` and `date_type` need updating.

## Sam's decisions

- 2026-12-03: tables are left alone. Sam is reworking them in django-mvp-tables himself.
- 2026-12-03: the dataset list's new layout is liked. Projects get the same, everywhere a project list appears.
- 2026-12-03: each project and dataset list gets one or two sentences of introduction, worded for where it appears.
- 2026-12-03: which filters each list offers is a separate piece of work: https://github.com/FAIR-DM/fairdm/issues/828
