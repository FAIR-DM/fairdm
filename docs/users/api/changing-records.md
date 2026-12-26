# Changing records

A script can create, change and delete the records you may edit, with the same rules the portal's own pages apply.

Loading hundreds of samples from a lab system, correcting a value across a whole dataset and clearing out a batch loaded by mistake are all slow by hand. The API does each in a loop. It asks for the same access as the pages do, so a script can never do what you could not do yourself. Every request here needs an [API token](api-tokens.md) in the environment variable `FAIRDM_TOKEN`, and a request without one is answered `401`. The scripts create a sample and so use the `rock-samples` type of the examples. Projects, datasets and measurements work the same way at `/api/v1/projects/`, `/api/v1/datasets/` and `/api/v1/measurements/<type>/`. The [API documentation](api-documentation.md) marks the fields each one requires.

## Create a record

You need the edit level on the dataset the sample goes into, or on the dataset and sample a measurement goes into. Any signed-in person may create a project. Know the portal ID of the parent, which is the last part of its page address, such as `dV4DYUk6ohGJdizhxJotoZ8` in `https://portal.example.org/datasets/dV4DYUk6ohGJdizhxJotoZ8/`. Change the names marked with a comment.

```python
import os

import requests

PORTAL = "https://portal.example.org"  # your portal's address
SAMPLE_TYPE = "rock-samples"  # the sample type to create

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"

body = {
    "name": "RS-14",
    "dataset": "dV4DYUk6ohGJdizhxJotoZ8",  # the portal ID of your dataset
    # The fields your sample type records. These belong to the example type.
    "rock_type": "igneous",
    "collection_date": "2024-05-02",
}

response = session.post(
    f"{PORTAL}/api/v1/samples/{SAMPLE_TYPE}/", json=body, timeout=30
)
if response.status_code == 400:
    raise SystemExit(response.json())
response.raise_for_status()

sample = response.json()
print(sample["uuid"], sample["html_url"])
```

The portal answers `201` with the new record, complete, and the script prints its portal ID and the address of its page. You are credited on the record at the manage level. The same request with `curl`:

```bash
curl -s -X POST -H "Authorization: Token $FAIRDM_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "RS-14", "dataset": "dV4DYUk6ohGJdizhxJotoZ8", "rock_type": "igneous"}' \
  https://portal.example.org/api/v1/samples/rock-samples/
```

A `400` means nothing was saved, and the answer lists each field at fault and why: a missing required field, a value the field cannot take, or a parent that does not exist or that you may not add to.

A record is created inside a parent, named by its portal ID. A sample names its `dataset`, a measurement names its `dataset` and its `sample`, and a dataset may name its `project`. A project or dataset you create is private until you send `visibility` as `1`.

## Change a record

You need the edit level on the record. Send only the fields to change, with `PATCH`, and every other field keeps its value. Know the record's portal ID. A list in the API gives it, and so does the last part of its page address.

```python
import os

import requests

PORTAL = "https://portal.example.org"  # your portal's address
SAMPLE_TYPE = "rock-samples"  # the sample type of the record
SAMPLE = "sxXGUGgXRVStFw3jbpBWQeM"  # the portal ID of the record

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"

# Only the fields you send change. This one belongs to the example type.
changes = {"weight_grams": 12.5}

response = session.patch(
    f"{PORTAL}/api/v1/samples/{SAMPLE_TYPE}/{SAMPLE}/", json=changes, timeout=30
)
if response.status_code == 400:
    raise SystemExit(response.json())
response.raise_for_status()

sample = response.json()
print(sample["name"], sample["modified"])
```

The portal answers `200` and the record as it now stands, and `modified` shows the time of the change. To replace the record instead, use `session.put`, which needs every required field.

Two kinds of change need the manage level on the record: changing `visibility`, and moving a record by sending a different `dataset`, `sample` or `project`. Without it the portal answers `403`. Sending the parent or visibility the record already has is not a change. A move that would leave nobody who can sign in able to manage the record is refused with a `400`.

```{admonition} Some fields are never changed
:class: note
The API ignores some fields even when you send them, and answers as if it accepted them: a record's `uuid`, `url`, `html_url`, `added` and `modified`, a project's or dataset's `image`, a dataset's `published` and `license`, and the location of a sample or measurement. It cannot change the descriptions, key dates, identifiers, keywords or credited people of any record. Change those on the record's pages, as the [editing a record guide](../editing-a-record/editing-a-record.md) and the [contributors guide](../contributors/contributors.md) describe.
```

## Delete a record

You need the manage level on the record. Edit level is not enough.

```{admonition} Deleting cannot be undone
:class: warning

A deleted record cannot be brought back, and the API does not ask you to confirm.
```

```python
import os

import requests

PORTAL = "https://portal.example.org"  # your portal's address
SAMPLE_TYPE = "rock-samples"  # the sample type of the record
SAMPLE = "sxXGUGgXRVStFw3jbpBWQeM"  # the portal ID of the record

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"

response = session.delete(
    f"{PORTAL}/api/v1/samples/{SAMPLE_TYPE}/{SAMPLE}/", timeout=30
)
if response.status_code == 409:
    raise SystemExit(response.json()["detail"])
response.raise_for_status()
print("Deleted")
```

The portal answers `204` with no body, and the record is gone from every list. The API refuses the deletes the portal refuses, with `409`, nothing deleted, and the reason in `detail`:

- A published dataset, public or private, because it may be cited and its data reused. An unpublished dataset is deleted.
- A project that holds a published dataset, or that has public datasets. Make the datasets private or delete them first.
- A sample that has measurements made on it. Delete the measurements first.

Deleting works the same for every kind of record, and the portal's own way is taught once, in the [editing a record guide](../editing-a-record/editing-a-record.md).

## Reading the refusals

The same few answers come back from every write:

| Answer | Meaning |
| --- | --- |
| `400` | Nothing was saved. The body names each field at fault. |
| `401` | No token, or one the portal does not accept. |
| `403` | Your level on the record is too low for this change. |
| `404` | The record does not exist, or it is private and you may not see it. The portal says the same for both. |
| `409` | A delete the portal refuses. `detail` gives the reason. |
| `429` | Too many requests. Wait the seconds in `Retry-After`. |
