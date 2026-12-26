# Reading records

A script reads a portal's records the way a browser does, one list at a time, and the portal answers in JSON.

Reading is useful when you want a dataset's samples in your own analysis, when you keep a local copy up to date, or when a program needs a record in the form a repository or a reference manager reads. Every list the portal serves works the same way, so once you can read one you can read them all. Public records need no token. For private records you hold a level on, send an [API token](api-tokens.md) in the environment variable `FAIRDM_TOKEN`. Each script below sets up the session the same way.

## How a list answers

A list lives at an address such as `/api/v1/datasets/` or `/api/v1/samples/rock-samples/`. The address of a sample or measurement type is the type's plural name in lower case, with hyphens for spaces. The [API documentation](api-documentation.md) screen lists the address of every kind your portal holds.

A list answers one page at a time:

```json
{
  "count": 240,
  "next": "https://portal.example.org/api/v1/samples/rock-samples/?page=2",
  "previous": null,
  "results": []
}
```

`results` holds the records, and `next` is the address of the following page, or `null` on the last one. A page holds 100 records unless you send `page_size`. The most you may ask for is 1,000, and 100 when you send no token. The address in `next` already carries your filters, so you send them with the first request only.

A reference to another record, such as a sample's `dataset`, gives that record's `uuid`, which is its portal ID, and its address in the API as `url`. A reference that reads `null` names a record that is private and that you may not see. A request past a limit gets `429` and a `Retry-After` header, and the scripts here wait for the seconds it names.

## Read a dataset's samples

This reads every sample of one dataset into a list. Change the three names marked with a comment.

```python
import os
import time

import requests

PORTAL = "https://portal.example.org"  # your portal's address
DATASET_NAME = "Rock chemistry of the north face"  # the name of your dataset
SAMPLE_TYPE = "rock-samples"  # the sample type to read

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"


def get_all(path, **params):
    """Return every record of a list, following the pages."""
    url = f"{PORTAL}{path}"
    records = []
    while url:
        response = session.get(url, params=params, timeout=30)
        if response.status_code == 429:
            time.sleep(int(response.headers["Retry-After"]))
            continue
        response.raise_for_status()
        body = response.json()
        records.extend(body["results"])
        url, params = body["next"], None
    return records


datasets = [d for d in get_all("/api/v1/datasets/") if d["name"] == DATASET_NAME]
if len(datasets) != 1:
    raise SystemExit(f"Found {len(datasets)} datasets named {DATASET_NAME!r}")

samples = get_all(
    f"/api/v1/samples/{SAMPLE_TYPE}/",
    dataset=datasets[0]["uuid"],
    ordering="name",
)
print(f"{len(samples)} samples")
```

The script finds the dataset by name, then asks for the samples whose `dataset` is its `uuid`. Each sample has the fields every sample has, such as `uuid`, `name`, `status` and `dataset`, the fields its type records, and its descriptions, dates, identifiers, keywords and credited people. Measurements read the same way from `/api/v1/measurements/<type>/`, and a measurement list also takes a `sample` filter.

The same read with `curl`, for one page:

```bash
curl -s -H "Authorization: Token $FAIRDM_TOKEN" \
  "https://portal.example.org/api/v1/samples/rock-samples/?dataset=dV4DYUk6ohGJdizhxJotoZ8&ordering=name&page_size=50"
```

Every list also takes `q`, the [search of the portal's own lists](../lists-and-search.md). It matches words that start like, or are close to, each word you send, closest first.

## Read only what changed

To keep a local copy current, ask for the records added or changed since your last read. Every list takes `modified_after` and `modified_before`, each an ISO 8601 date or date and time. A date alone means the start of that day, and a time without an offset is read in the portal's time zone. A value the portal cannot read is refused with a `400` that names the parameter.

This saves the moment each run began and sends it back on the next run. It carries the same `get_all` helper as the script above.

```python
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

PORTAL = "https://portal.example.org"  # your portal's address
DATASET = "dV4DYUk6ohGJdizhxJotoZ8"  # the uuid of your dataset
SAMPLE_TYPE = "rock-samples"  # the sample type to read
STATE_FILE = Path("last-read.txt")

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"


def get_all(path, **params):
    """Return every record of a list, following the pages."""
    url = f"{PORTAL}{path}"
    records = []
    while url:
        response = session.get(url, params=params, timeout=30)
        if response.status_code == 429:
            time.sleep(int(response.headers["Retry-After"]))
            continue
        response.raise_for_status()
        body = response.json()
        records.extend(body["results"])
        url, params = body["next"], None
    return records


started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

params = {"dataset": DATASET}
if STATE_FILE.exists():
    params["modified_after"] = STATE_FILE.read_text().strip()

changed = get_all(f"/api/v1/samples/{SAMPLE_TYPE}/", **params)
print(f"{len(changed)} samples are new or changed")

STATE_FILE.write_text(started)
```

The first run has no earlier read to compare with, so it returns every sample. Later runs return the samples changed since the time the previous run began.

The script takes the time before it reads and saves it only after the read finishes, so a record changed while the script runs is read again next time and never missed. `modified_after` includes records changed at that exact moment, so a record can come back twice. Match your copy on `uuid` and replace the old version.

```{admonition} Deleted records do not appear
:class: note
A record someone deleted is in no list, so this finds new and changed records only. To notice deletions, read the full list now and then and drop the local records that are no longer in it.
```

To read only records changed before a moment, send `modified_before` with the same kind of value.

## Ask for another format

A record can come back as DataCite, JSON-LD, BibTeX or one of the other [metadata formats](../metadata-formats.md) instead of the portal's own JSON. Ask for the format by its key in the address, from the record's own address:

```python
import os

import requests

PORTAL = "https://portal.example.org"  # your portal's address
RECORD = "/api/v1/datasets/dh5RUmhtBDyHQzzJLaafbxn/"  # the record's address

headers = {"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"}
response = requests.get(
    f"{PORTAL}{RECORD}", params={"format": "datacite"}, headers=headers, timeout=30
)
response.raise_for_status()
print(response.headers["Content-Type"])
print(response.text)
```

Or ask by media type in the `Accept` header, which is how a harvester or a reference manager asks:

```bash
curl -s -H "Accept: application/ld+json" \
  https://portal.example.org/api/v1/datasets/dh5RUmhtBDyHQzzJLaafbxn/
```

Both give the same text, and the answer's `Content-Type` is the format's media type. The formats are `json`, `jsonld`, `datacite`, `datacite-xml`, `text`, `bibtex` and `ris`, with the media types `application/json`, `application/ld+json`, `application/vnd.datacite.datacite+json`, `application/vnd.datacite.datacite+xml`, `text/x-bibliography`, `application/x-bibtex` and `application/x-research-info-systems`. A request for JSON-LD may name its profile, as in `application/ld+json; profile="https://schema.org/"`, and is answered the same.

Add `download=1` to receive the text as an attachment. The `Content-Disposition` header names the file after the record, such as `seismic-survey.bib`:

```python
response = requests.get(
    f"{PORTAL}{RECORD}",
    params={"format": "bibtex", "download": "1"},
    headers=headers,
    timeout=30,
)
print(response.headers["Content-Disposition"])
```

A format request can be refused in three ways:

- `406 Not Acceptable` when the record's kind lacks the format, such as `datacite-xml` for a person. The answer names the kind and the format.
- `404 Not Found` when no format has the key you sent, when the record is private and you may not see it, or when you ask a list for a format, because a list answers JSON only.
- `429 Too Many Requests` when you have sent too many requests. Format requests count towards the limits.

A record's page, such as `/datasets/<uuid>/`, also answers for a program that knows only the page's address. Sent a `format` or an `Accept` that names a format, it answers `303 See Other` and a `Location` header with the address that gives the format. A browser's `Accept: text/html`, or `*/*`, gets the page itself.
