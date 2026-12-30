# Using the API

Let a script do the work you would otherwise repeat by hand, such as pulling every sample of a dataset into your analysis or loading a lab system's output into the portal.

Your scripts can get the same records you see in the portal, as JSON, and make the same changes you could make on the pages. They have the same access you have, so a script can never do more than you could do yourself. Reading public records needs no account. To read your private records, or to change anything, your script needs a token. The examples use a dataset of Lake Aurelia sediment cores and a sample type called sediment samples. Replace the portal address, the portal IDs and the field names with your own, from the [addresses, fields and filters](../reference/api-endpoints.md) your portal serves.

## Get a token

A token is a long string that lets a script act as you without your password. Make one for each script or computer, so you can take one back without stopping the others.

1. Open the Account Center and select the **API tokens** card. If you see no such card, your portal doesn't give tokens to your account. Ask its administrators.
2. Select **Create token**. If you haven't signed in for a while, you're asked for your password first.
3. Under **Expires after**, choose **7 days**, **30 days**, **90 days**, **1 year** or **Never expires**. Pick the shortest time your script needs, because a token that expires does less harm if it leaks.
4. Select **Create token**.
5. Under **Your new token**, select **Copy** and keep the token somewhere private, as you would a password.
6. Select **I have copied it**.

```{admonition} You see the token once
:class: warning
You can't see the whole token again, because only its first few characters are kept. If you lose it, revoke it and create another.
```

You can hold up to ten tokens unless your portal sets another number. At the limit, **Create token** disappears until you revoke one.

Keep the token out of your scripts by putting it in an environment variable. In a Linux or macOS terminal, run `export FAIRDM_TOKEN="paste-your-token-here"`. In Windows PowerShell, run `$env:FAIRDM_TOKEN = "paste-your-token-here"`. Then check that it works:

```bash
curl -s -o /dev/null -w "%{http_code}\n" \
  -H "Authorization: Token $FAIRDM_TOKEN" \
  https://portal.example.org/api/v1/
```

The same check in Python:

```python
import os

import requests

response = requests.get(
    "https://portal.example.org/api/v1/",
    headers={"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"},
    timeout=30,
)
print(response.status_code)
```

You see `200`. A `401` means the token was copied incompletely, has expired or was revoked. Install `requests` with `python -m pip install requests` if you don't have it.

A token carries all the access you have, and it can't be narrowed to part of it. It doesn't renew when you use it. It stops working on its end date and drops off your list.

## Revoke a token

Revoke a token when a laptop goes missing, a script is retired, or you think someone else has seen it. Anything that uses the token stops working at once, and a revoked token can't be brought back.

1. Open the Account Center and select **API tokens**.
2. Under **Your tokens**, find the row whose first characters match the start of the token. The **Created** and **Expires** dates help when two look alike.
3. Select **Revoke** on that row.
4. Select **Revoke token**.

You're back at the list, with a message such as **Token ab12cd34… was revoked.** Your other tokens keep working.

## Read a dataset's samples

You get every list from the API one page at a time. Each page holds 100 records unless you ask for another number with `page_size`, up to 1,000 with a token and 100 without. The page's `next` holds the address of the following page, or `null` on the last one, and it already carries your filters.

This script reads every sample of one dataset into a list. Find your dataset's portal ID at the end of its page address, such as `dV4DYUk6ohGJdizhxJotoZ8` in `https://portal.example.org/datasets/dV4DYUk6ohGJdizhxJotoZ8/`.

```python
import os
import time

import requests

PORTAL = "https://portal.example.org"
DATASET = "dV4DYUk6ohGJdizhxJotoZ8"  # your dataset's portal ID

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"


def get_all(path, **params):
    """Return every record of a list, following its pages."""
    url, records = f"{PORTAL}{path}", []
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


samples = get_all("/api/v1/samples/sediment-samples/", dataset=DATASET, ordering="name")
print(len(samples), "samples")
```

Each sample comes with the fields every sample has, such as `uuid`, `name`, `local_id` and `dataset`, the fields of its type, and its descriptions, dates, identifiers, keywords and contributors. Measurements read the same way from `/api/v1/measurements/grain-size-measurements/`, and that list also takes a `sample` filter.

The same request with `curl`, for one page of 50:

```bash
curl -s -H "Authorization: Token $FAIRDM_TOKEN" \
  "https://portal.example.org/api/v1/samples/sediment-samples/?dataset=dV4DYUk6ohGJdizhxJotoZ8&page_size=50"
```

Your portal limits how often you may send requests, more generously with a token than without. A request past the limit gets `429` and a `Retry-After` header with the seconds to wait, which the script above honours. A reference that reads `null`, such as a measurement's `sample`, points at a record you're not allowed to open.

## Read only what changed

To keep a local copy up to date, ask only for the records added or changed since you last read. Every list takes `modified_after` and `modified_before`, each a date such as `2024-06-30` or a date and time such as `2024-06-30T14:00:00Z`. A date alone means the start of that day. A time without an offset is read in your portal's time zone.

This script saves the moment each run starts and sends it next time. It uses the `get_all` helper from the script above, so paste the two together.

```python
from datetime import datetime, timezone
from pathlib import Path

STATE = Path("last-read.txt")

started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
params = {"dataset": DATASET}
if STATE.exists():
    params["modified_after"] = STATE.read_text().strip()

changed = get_all("/api/v1/samples/sediment-samples/", **params)
print(len(changed), "samples are new or changed")
STATE.write_text(started)
```

The first run reads every sample. Each later run reads the samples changed since the previous run began. Because the time is taken before reading, a record changed during the run comes back next time rather than being missed. A record can therefore arrive twice, so match your copy on `uuid` and replace the old version.

```{admonition} Deleted records don't show up
:class: note
A deleted record is in no list, so this script never learns about it. Now and then, read the whole list and drop the local records that are no longer in it.
```

## Ask for another format

A single record can come back as DataCite, JSON-LD, BibTeX or one of the other [metadata formats](../reference/metadata-formats.md) rather than the portal's own JSON. Add `format` and the format's key to the record's address:

```python
import os

import requests

response = requests.get(
    "https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/",
    params={"format": "bibtex"},
    headers={"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"},
    timeout=30,
)
response.raise_for_status()
print(response.text)
```

Or send the format's media type in an `Accept` header, the way a harvester or a reference manager does:

```bash
curl -s -H "Accept: application/ld+json" \
  https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/
```

Add `download=1` to get the text as a file named after the record, such as `lake-aurelia-sediment-cores.bib`. A list answers in JSON only, and asking one for another format gets `404`, as does a format key that doesn't exist. A format the record's kind doesn't have, such as BibTeX for a person, gets `406`.

## Create a record

You can add a sample to any dataset you hold **Can edit** on, and a measurement to a dataset and sample you hold **Can edit** on. Anyone signed in may create a project or a dataset. Send the new record's fields as JSON, naming its parent by portal ID.

```python
import os

import requests

response = requests.post(
    "https://portal.example.org/api/v1/samples/sediment-samples/",
    headers={"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"},
    json={
        "name": "Core 14 at 150 cm",
        "local_id": "C-14-150",
        "dataset": "dV4DYUk6ohGJdizhxJotoZ8",  # your dataset's portal ID
        "core_number": "C-14",  # a field of the sediment sample type
        "depth": {"value": 1.5, "unit": "meter"},
    },
    timeout=30,
)
if response.status_code == 400:
    raise SystemExit(response.json())
response.raise_for_status()
print(response.json()["html_url"])
```

You get `201` back with the whole new record, and you're credited on it at **Can manage**. A value with a unit is sent as an object with `value` and `unit`. A `400` means nothing was saved, and the answer names each field at fault: a required field left out, a value the field can't take, or a parent that doesn't exist or that you may not add to. A project or dataset you create stays private until you send `visibility` as `1`.

The same request with `curl`:

```bash
curl -s -X POST -H "Authorization: Token $FAIRDM_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Core 14 at 150 cm", "dataset": "dV4DYUk6ohGJdizhxJotoZ8", "core_number": "C-14"}' \
  https://portal.example.org/api/v1/samples/sediment-samples/
```

To load a whole spreadsheet, [importing it](importing-records.md) on the dataset's page is usually quicker, and it shows you what each row would do before anything is saved.

## Change a record

You need **Can edit** on the record. Send only the fields you want to change, with `PATCH`, and every other field keeps its value.

```python
import os

import requests

response = requests.patch(
    "https://portal.example.org/api/v1/samples/sediment-samples/sxXGUGgXRVStFw3jbpBWQeM/",
    headers={"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"},
    json={"depth": {"value": 1.55, "unit": "meter"}},
    timeout=30,
)
if response.status_code == 400:
    raise SystemExit(response.json())
response.raise_for_status()
print(response.json()["modified"])
```

You get `200` back with the record as it now stands. `PUT` replaces the whole record and needs every required field.

Changing `visibility`, a project's `owner`, or the parent a record sits in needs **Can manage**. Without it you get `403`. A move that would leave nobody able to manage the record is refused with `400`.

```{admonition} Some changes need the record's pages
:class: note
You can't change a record's descriptions, dates, identifiers, keywords or contributors, a project's or dataset's image, a dataset's licence or published state, or a sample's or measurement's location through the API. Those fields are ignored when you send them, so make those changes on the record's pages.
```

## Delete a record

You need **Can manage** on the record. A deleted record can't be brought back, and the API doesn't ask you to confirm.

```python
import os

import requests

response = requests.delete(
    "https://portal.example.org/api/v1/samples/sediment-samples/sxXGUGgXRVStFw3jbpBWQeM/",
    headers={"Authorization": f"Token {os.environ['FAIRDM_TOKEN']}"},
    timeout=30,
)
if response.status_code == 409:
    raise SystemExit(response.json()["detail"])
response.raise_for_status()
print("Deleted")
```

You get `204` back, and the record is gone from every list. You get `409` for the deletions the pages refuse too, and `detail` says why: a published dataset, a project holding a published dataset, the samples and measurements of a published dataset, or a sample that measurements are made on. The [rules are the same](editing-and-deleting.md#why-its-refused) wherever you delete from.

## Explore in the browser

You can see every address your portal serves, with its fields and filters, in its API documentation at `/api/v1/docs/`, including the sample and measurement types only your portal has. Select **Authorize**, enter `Token`, a space and your token, and you can send requests from the page before you write a script. Those requests change real records.
