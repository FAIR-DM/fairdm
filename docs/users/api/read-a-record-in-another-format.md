# How to read a record in another metadata format

This guide gets one record from the API as DataCite, JSON-LD, a BibTeX entry or one of the other formats the portal writes, instead of the portal's own JSON. Use it when a program needs a record in the form a repository, a search engine or a reference manager reads.

## Before you start

- Know the record's address in the API. A dataset's is `/api/v1/datasets/<uuid>/`, where `uuid` is the record's short identifier. The [API documentation](api-docs.md) lists the address of every kind of record, including each sample type and measurement type.
- Public records need no token. For a private record, have an [API token](get-an-api-token.md) in the environment variable `FAIRDM_TOKEN`.
- Pick the format from the [formats table](#formats-the-portal-offers). A record has only the formats of its kind.

## Steps

1. Ask for the format by its key, in the address:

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

   Or ask for it by its media type, in the `Accept` header, which is how a harvester or a reference manager asks:

   ```python
   headers["Accept"] = "application/ld+json"
   response = requests.get(f"{PORTAL}{RECORD}", headers=headers, timeout=30)
   ```

   Both give the same text. The `Content-Type` of the answer is the format's media type.

2. To save the answer as a file, add `download=1`. The portal names the file after the record, with the format's extension:

   ```python
   response = requests.get(
       f"{PORTAL}{RECORD}",
       params={"format": "bibtex", "download": "1"},
       headers=headers,
       timeout=30,
   )
   print(response.headers["Content-Disposition"])
   ```

   The name is the record's name in lower case with hyphens, cut at 60 characters, such as `seismic-survey.bib`. A record whose name has no letters or digits is named by its short identifier.

3. Handle the three refusals:

   - `406 Not Acceptable` when the record's kind does not have the format, such as `datacite-xml` for a person. The answer names the format and the kind.
   - `404 Not Found` when no format has the key you gave, or the record is private and you may not see it. A private record answers every format alike.
   - `429 Too Many Requests` when you have sent too many requests. Format requests count towards the limits. Wait for the seconds in the `Retry-After` header.

A browser or a request with no format still gets the portal's JSON or its browsable page. `?format=json` gives the same JSON. A list of records answers JSON only, and a format key on a list is `404 Not Found`.

## Formats the portal offers

| Key | Name | Media type | Extension | Kinds |
|---|---|---|---|---|
| `json` | JSON | `application/json` | `json` | project, dataset, sample, measurement, person, organization |
| `jsonld` | JSON-LD | `application/ld+json` | `jsonld` | project, dataset, sample, measurement, person, organization |
| `datacite` | DataCite JSON | `application/vnd.datacite.datacite+json` | `json` | project, dataset, sample, measurement, person, organization |
| `datacite-xml` | DataCite XML | `application/vnd.datacite.datacite+xml` | `xml` | project, dataset, sample, measurement |
| `text` | Citation | `text/x-bibliography` | `txt` | project, dataset, sample, measurement |
| `bibtex` | BibTeX | `application/x-bibtex` | `bib` | project, dataset, sample, measurement |
| `ris` | RIS | `application/x-research-info-systems` | `ris` | project, dataset, sample, measurement |

## Why the formats have bare media types

The JSON-LD format is written for schema.org, and a request may name that in a `profile` parameter, as in `application/ld+json; profile="https://schema.org/"`. The portal matches the media type without the profile, so both forms are answered.

The three citation formats give the same text as the citation file beside a record's page, with the same `Content-Type`.
