# Sitemap

A portal lists its public records for crawlers in a sitemap at `/sitemap.xml`, built from the same queries the record pages use.

The entries below give the routes, the class that lists one kind of record and the view that writes each answer.

## The routes

| URL name | Address | View |
|---|---|---|
| `sitemap` | `/sitemap.xml` | {py:func}`~fairdm.sitemaps.index` |
| `sitemap-section` | `/sitemap-<section>.xml` | {py:func}`~fairdm.sitemaps.records` |

`fairdm/conf/urls.py` declares both. The index lists one sitemap for each key of `SITEMAPS`, and one more entry for each further page of a sitemap that holds more than 50,000 addresses, as `?p=2`. Both views write each address with the host the request used, so a portal needs no site domain set, and both set `X-Robots-Tag: noindex` so that search engines read the lists without offering them as pages.

## `SITEMAPS`

A dict from a section's key to the class that lists it. The key is the `<section>` of its address.

| Key | Class | Lists |
|---|---|---|
| `projects` | {py:class}`~fairdm.sitemaps.PublicProjects` | `Project.objects.get_visible()` |
| `datasets` | {py:class}`~fairdm.sitemaps.PublicDatasets` | `Dataset.all_objects.visible_to(None)` |
| `samples` | {py:class}`~fairdm.sitemaps.PublicSamples` | `Sample.objects.visible_to(None)` |
| `measurements` | {py:class}`~fairdm.sitemaps.PublicMeasurements` | `Measurement.objects.visible_to(None)` |

Each queryset is what a visitor who is not signed in may open, so a private record, and a record a private project or an unpublished dataset hides, is not listed. People and organizations are not listed.

## `PublicRecords`

The base of the four classes, a `django.contrib.sitemaps.Sitemap`. A subclass sets `items()` to the ordered queryset it lists, and every entry gets the record's `get_absolute_url()` as its address and its `modified` time as `lastmod`. `get_latest_lastmod()` reads the newest `modified` time in one query, so the index does not load every record.

## `IndexEntry`

A dataclass of one address in the index: `location`, and `last_mod`, the time the sitemap it leads to last changed.

## `keep_out_of_search_results`

{py:func}`~fairdm.sitemaps.keep_out_of_search_results` `(response)` sets `X-Robots-Tag: noindex, noodp, noarchive` on a response and returns it. Both views call it, so the lists are read by crawlers and never offered as pages.
