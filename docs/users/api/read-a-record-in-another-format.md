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

## What a sample's or a measurement's DataCite carries

The DataCite JSON of every project, dataset, sample and measurement gives the address of its page, absolute, as `url`, and keeps its permalink as a related identifier whose `relationType` is `IsVariantFormOf`. DataCite XML has no element for the address.


A sample or a measurement with a location of its own gives it as one `geoLocationPoint` under `geoLocations`, in longitude and latitude. A measurement with no location of its own gives none, even when its sample has one, because the reader may not be allowed to open the sample. Both name the dataset they belong to with a related identifier whose `relationType` is `IsPartOf`: the dataset's DOI with the type `DOI` where it has one, else its permalink with the type `URL`. A dataset names its project the same way, when the reader may open the project. A measurement names its sample with `IsDerivedFrom` only when the reader may open the sample. A sample or measurement whose citation names nobody is credited to its dataset's creators. A credited contributor's `contributorType` is the DataCite type of their role, and `Other` for a role DataCite has no type for, such as a sample's collector.

```python
data = requests.get(
    f"{PORTAL}/api/v1/samples/rock-samples/ssBxxe75ez79rzUMWqPG3bG/",
    params={"format": "datacite"},
    timeout=30,
).json()
print(data.get("geoLocations"))  # [{"geoLocationPoint": {"pointLongitude": ..., "pointLatitude": ...}}]
print([r for r in data["relatedIdentifiers"] if r["relationType"] == "IsPartOf"])
```

## Why the formats have bare media types

The JSON-LD format is written for schema.org, and a request may name that in a `profile` parameter, as in `application/ld+json; profile="https://schema.org/"`. The portal matches the media type without the profile, so both forms are answered.

The three citation formats give the same text as the citation file beside a record's page, with the same `Content-Type`.

## Ask the record's page for a format

A record's page, such as `/datasets/<uuid>/`, sends a program to the format's address, so a program that only knows the page's address can still find the record in another format. Ask with `format` in the address or with the `Accept` header:

```python
response = requests.get(
    f"{PORTAL}/datasets/dh5RUmhtBDyHQzzJLaafbxn/",
    params={"format": "datacite"},
    allow_redirects=False,
    timeout=30,
)
print(response.status_code)  # 303
print(response.headers["Location"])  # the record's API address, with ?format=datacite
```

The page answers `303 See Other` and the `Location` header holds the address that gives the format. The three citation formats are sent to the citation address beside the page, such as `/datasets/<uuid>/cite/bibtex/`, and the others to the record's API address. A client that follows redirects ends at the text of the format.

The page answers with the page itself, and no redirect, when:

- the `format` is not one the portal has, or the record's kind does not have it;
- the `Accept` header names HTML, as a browser's does, or names no format, such as `*/*`.

When `format` and `Accept` are both given, `format` wins. Every answer from the page carries `Vary: Accept`, so a cache keeps the page and the redirect apart.

A private record answers a stranger `404 Not Found` for every way of asking, with no `Location` header, as its page does.

### Find the formats from the page

The page lists the record's permanent address as `cite-as` first in its `Link` header, then every format of the record, one `describedby` entry for each, at its absolute address:

```text
Link: <https://portal.example.org/dh5RUmhtBDyHQzzJLaafbxn/>; rel="cite-as",
  <https://portal.example.org/api/v1/datasets/dh5RUmhtBDyHQzzJLaafbxn/?format=jsonld>; rel="describedby"; type="application/ld+json"; profile="https://schema.org/",
  <https://portal.example.org/api/v1/datasets/dh5RUmhtBDyHQzzJLaafbxn/?format=datacite>; rel="describedby"; type="application/vnd.datacite.datacite+json"
```

The `type` is the format's media type, which is the `Content-Type` of its address without the `charset`. The `profile` is there when the format has one. The same addresses are `<link rel="describedby">` elements in the page's head, with the `profile` where the format has one, for a program that reads the HTML. A record without an API address has no entries for the formats the API gives, and keeps the citation formats.
