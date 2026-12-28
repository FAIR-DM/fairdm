# Sitemap

A portal lists its public records for crawlers in a sitemap at `/sitemap.xml`, built from the same queries the record pages use.

The entries below give the routes, the class that lists one kind of record and the view that writes each answer.

## The routes

| URL name | Address | View |
|---|---|---|
| `sitemap` | `/sitemap.xml` | {py:func}`~fairdm.sitemaps.index` |
| `sitemap-section` | `/sitemap-<section>.xml` | {py:func}`~fairdm.sitemaps.records` |

`fairdm/conf/urls.py` declares both. Both views write each address with the host the request used, so a portal needs no site domain set.

### {py:func}`~fairdm.sitemaps.index`

- **Signature**: `index(request)`
- **What it does**: Lists one sitemap for each key of `SITEMAPS`, and one more entry for each further page of a sitemap that holds more than 50,000 addresses, as `?p=2`. Answers `GET` and `HEAD` only.
- **Returns**: The index as XML, marked by `keep_out_of_search_results`.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def read_the_index(
:end-before: def read_a_section(
```

### {py:func}`~fairdm.sitemaps.records`

- **Signature**: `records(request, section)`
- **What it does**: Lists one page of the addresses of one kind of record. The page is the `p` parameter, `1` when it is absent.
- **Accepts**: A `section` that is a key of `SITEMAPS`.
- **Returns**: The page of addresses as XML, marked by `keep_out_of_search_results`.
- **Raises**: `Http404` for a section `SITEMAPS` lacks and for a page that does not exist.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def read_a_section(
:end-before: def sections(
```

## `SITEMAPS`

- **Type**: A dict from a section's key to the class that lists it. The key is the `<section>` of its address.
- **What it does**: Names what the sitemap lists:

| Key | Class | Lists |
|---|---|---|
| `projects` | {py:class}`~fairdm.sitemaps.PublicProjects` | `Project.objects.get_visible()` |
| `datasets` | {py:class}`~fairdm.sitemaps.PublicDatasets` | `Dataset.all_objects.visible_to(None)` |
| `samples` | {py:class}`~fairdm.sitemaps.PublicSamples` | `Sample.objects.visible_to(None)` |
| `measurements` | {py:class}`~fairdm.sitemaps.PublicMeasurements` | `Measurement.objects.visible_to(None)` |

Each queryset is what a visitor who is not signed in may open, so a private record, and a record a private project or an unpublished dataset hides, is not listed. People and organizations are not listed.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def sections(
:end-before: def public_projects(
```

## {py:class}`~fairdm.sitemaps.PublicRecords`

- **Type**: A `django.contrib.sitemaps.Sitemap`, the base of the four classes.
- **What it does**: Gives every entry the record's `get_absolute_url()` as its address and its `modified` time as `lastmod`. A subclass sets `items()` to the ordered queryset it lists. `get_latest_lastmod()` reads the newest `modified` time in one query, so the index does not load every record.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def public_projects(
:end-before: def index_entry(
```

## {py:class}`~fairdm.sitemaps.IndexEntry`

- **Type**: A dataclass of one address in the index.
- **What it does**: Holds `location`, the address, and `last_mod`, the time the sitemap it leads to last changed.
- **Default**: `last_mod` is `None`.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def index_entry(
:end-before: def mark(
```

## {py:func}`~fairdm.sitemaps.keep_out_of_search_results`

- **Signature**: `keep_out_of_search_results(response)`
- **What it does**: Sets `X-Robots-Tag: noindex, noodp, noarchive` on a response. Both views call it, so the lists are read by crawlers and never offered as pages.
- **Returns**: The same response.

```{literalinclude} ../example/reference/sitemap.py
:language: python
:caption: reference/sitemap.py
:start-at: def mark(
```
