---
myst:
  html_meta:
    "description lang=en": "Every FairDM API address a script calls, with its methods, main fields, filters, sort orders and status codes"
    "keywords": "FairDM, API, REST, endpoints, filters, status codes"
---

# API endpoints

Every address your script calls answers the same way, so once you've read one list you can read them all.

All addresses sit under `/api/v1/` on your portal. Each kind of record has a list address and an address for one record, which is the list address followed by the record's portal ID and a slash. Your script needs a [token](../guides/using-the-api.md#get-a-token) for anything beyond reading public records. You'll find the extra fields of the sample and measurement types only your portal has in its own API documentation, at `/api/v1/docs/`.

## What every address shares

- **Signing in**: Reading public records needs nothing. To read your private records, or to create, change or delete anything, send `Authorization: Token ` followed by your token.
- **Pages**: A list answers with `count`, `next`, `previous` and `results`. A page holds 100 records unless you send `page_size`, up to 1,000 with a token and 100 without. Send `page` for a page by number, or follow `next`, which keeps your filters.
- **Sorting**: Send `ordering` with a field's name, or with a hyphen before it for the reverse, such as `ordering=-modified`.
- **Changed since**: Every list takes `modified_after` and `modified_before`, each an ISO 8601 date or date and time, both counting the moment itself.
- **Search**: Every list takes `q`, the same search as the portal's own list of that kind, closest matches first.
- **References**: A link to another record, such as a sample's `dataset`, reads `{"uuid": …, "url": …}`, or `null` when you may not open that record. To set one, send the portal ID alone.
- **Every record carries**: `url`, its address in the API, `html_url`, the address of its page, `uuid`, its portal ID, `name`, and `added` and `modified`, when it was created and last changed. A project, dataset, sample or measurement also carries its `descriptions`, `dates`, `identifiers`, `keywords` and `contributors`, which you can read but not change through the API.
- **Limits**: Your portal limits how many requests you send in a minute and in a day, more generously with a token. Its API documentation lists the figures under **Limits**.

## API root

- **Address**: `/api/v1/`
- **Methods**: `GET`
- **What it gives**: The address of every list your portal serves, including each sample and measurement type.
- **Status codes**: `200`.

Example: `curl -s https://portal.example.org/api/v1/`

## Projects

- **Address**: `/api/v1/projects/`
- **Methods**: `GET`, `POST` on the list. `GET`, `PUT`, `PATCH`, `DELETE` on one project.
- **Main fields**: `name`, `status`, `visibility`, `funding`, `owner`, `image` (read only).
- **Field values**: `status` is `0` Concept, `1` Planning, `2` In progress, `3` Complete or `4` Searching for collaborators. `visibility` is `0` Private or `1` Public. `owner` is an organization's portal ID.
- **Filters**: `contributor`, a person's or organization's portal ID, which gives only the public projects they're credited on.
- **Ordering**: `name`, `added`, `modified`, `status`, `uuid`.
- **Who may write**: Anyone signed in may create a project. Changing one needs **Can edit**, and changing `visibility` or `owner` or deleting it needs **Can manage**.
- **Status codes**: `200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/projects/?q=aurelia&ordering=name"`

## Datasets

- **Address**: `/api/v1/datasets/`
- **Methods**: `GET`, `POST` on the list. `GET`, `PUT`, `PATCH`, `DELETE` on one dataset.
- **Main fields**: `name`, `project`, `visibility`, `published` (read only), `license` (read only), `image` (read only).
- **Field values**: `project` is a project's portal ID, or `null` for a dataset in no project. `visibility` is `0` Private or `1` Public.
- **Filters**: `contributor`, a person's or organization's portal ID, which gives only the public datasets they're credited on.
- **Ordering**: `name`, `added`, `modified`, `uuid`.
- **Who may write**: Anyone signed in may create a dataset, in a project they hold **Can edit** on or in none. Changing one needs **Can edit**, and changing `visibility` or `project` or deleting it needs **Can manage**.
- **Status codes**: `200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `429`.

Example: `curl -s -H "Authorization: Token $FAIRDM_TOKEN" "https://portal.example.org/api/v1/datasets/?modified_after=2024-06-01"`

## People

- **Address**: `/api/v1/people/`
- **Methods**: `GET` only.
- **Main fields**: In the list, `name`, `given_name`, `family_name`, `identifiers` and `primary_affiliation`. One person adds `alternative_names`, `profile`, `links`, `languages`, `image`, `affiliations`, `projects` and `datasets`.
- **Filters**: `organization`, an organization's portal ID, for its current verified members. `identifier`, an identifier such as an ORCID iD, given as the value or its address.
- **Ordering**: `name`, `last_name`, `added`, `modified`, `uuid`.
- **Status codes**: `200`, `404`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/people/?identifier=https://orcid.org/0000-0002-1825-0097"`

## Organizations

- **Address**: `/api/v1/organizations/`
- **Methods**: `GET` only.
- **Main fields**: In the list, `name`, `type`, `country`, `location` and `identifiers`. One organization adds `alternative_names`, `profile`, `city`, `links`, `image`, `parent_organization`, `sub_organizations`, `members`, `projects` and `datasets`.
- **Filters**: `type`, one of `education`, `funder`, `healthcare`, `company`, `archive`, `nonprofit`, `government`, `facility` or `other`. `country`, a two-letter code. `parent_organization`, an organization's portal ID, for the organizations that are part of it. `top_level`, `true` for organizations that are part of no other. `identifier`, such as a ROR ID, given as the value or its address.
- **Ordering**: `name`, `added`, `modified`, `uuid`.
- **Status codes**: `200`, `404`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/organizations/?country=DE&type=education"`

## Sample types

- **Address**: `/api/v1/samples/` followed by the type's plural name in lower case, with hyphens for spaces, such as `/api/v1/samples/sediment-samples/`.
- **Methods**: `GET`, `POST` on the list. `GET`, `PUT`, `PATCH`, `DELETE` on one sample.
- **Main fields**: `name`, `local_id`, `status`, `dataset`, then the fields of the type. `location` and `location_uncertainty` are read only.
- **Field values**: `dataset` is a dataset's portal ID. A value with a unit, such as a depth, reads and is sent as `{"value": 0.35, "unit": "meter"}`, in any unit the field allows.
- **Filters**: `dataset`, a dataset's portal ID, plus any filters the type defines.
- **Ordering**: The type's own stored fields, such as `name`, `local_id`, `added` and `modified`.
- **Who may write**: Creating a sample needs **Can edit** on its dataset. Changing one needs **Can edit**, and moving it to another dataset or deleting it needs **Can manage**.
- **Status codes**: `200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/samples/sediment-samples/?dataset=dV4DYUk6ohGJdizhxJotoZ8&ordering=name"`

## Measurement types

- **Address**: `/api/v1/measurements/` followed by the type's plural name in lower case, with hyphens for spaces, such as `/api/v1/measurements/grain-size-measurements/`.
- **Methods**: `GET`, `POST` on the list. `GET`, `PUT`, `PATCH`, `DELETE` on one measurement.
- **Main fields**: `name`, `sample`, `dataset`, then the fields of the type. `location` and `location_uncertainty` are read only.
- **Field values**: `sample` and `dataset` are portal IDs. The sample may sit in another dataset.
- **Filters**: `dataset` and `sample`, each a portal ID, plus any filters the type defines.
- **Ordering**: The type's own stored fields, such as `name`, `added` and `modified`.
- **Who may write**: Creating a measurement needs **Can edit** on its dataset and its sample. Changing one needs **Can edit**, and moving it or deleting it needs **Can manage**.
- **Status codes**: `200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/measurements/grain-size-measurements/?sample=sxXGUGgXRVStFw3jbpBWQeM"`

## One record's formats

- **Address**: Any single record's address above, with `format` and a key, or an `Accept` header naming a media type.
- **Methods**: `GET`
- **What it gives**: The record in one of the [metadata formats](metadata-formats.md). Add `download=1` to receive it as a file.
- **Status codes**: `200`, `404`, `406`, `429`.

Example: `curl -s "https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=datacite"`

## Status codes

| Code | Meaning |
|---|---|
| `200` | Done. The body holds the record or the page of the list. |
| `201` | Created. The body holds the whole new record, and you're credited on it at **Can manage**. |
| `204` | Deleted. No body. |
| `400` | Nothing was saved. The body names each field at fault and why, or the filter whose value can't be read. |
| `401` | A change was sent without a token, or a request carried a token that was mistyped, has expired or was revoked. |
| `403` | Your level on the record is too low for this change. |
| `404` | No such record, or one that's private and you may not open it. The answer is the same for both. |
| `406` | The record's kind doesn't have the format you asked for. |
| `409` | A deletion the portal refuses. `detail` gives the reason. |
| `429` | Too many requests. Wait the seconds in the `Retry-After` header. |

For example, deleting a published dataset answers `409` with `{"detail": "A published dataset cannot be deleted."}`.
