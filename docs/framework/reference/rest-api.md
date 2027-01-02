# REST API

The portal's HTTP API serves projects, datasets, people, organizations and every registered sample and measurement type under `/api/v1/`, in one shape, with the same visibility rules as its pages.

The examples use the sediment cores portal: `SedimentSample` is served as `sediment-samples`.

## Addresses

Every route name is in the `api` namespace, so it never clashes with a page of the portal such as `project-list`.

| Address | Methods | Route name | Serves |
|---|---|---|---|
| `/api/v1/` | GET | `api:api-root` | Links to every list the portal serves. |
| `/api/v1/projects/` | GET, POST | `api:project-list` | Projects. |
| `/api/v1/projects/{uuid}/` | GET, PUT, PATCH, DELETE | `api:project-detail` | One project. |
| `/api/v1/datasets/` | GET, POST | `api:dataset-list` | Datasets. |
| `/api/v1/datasets/{uuid}/` | GET, PUT, PATCH, DELETE | `api:dataset-detail` | One dataset. |
| `/api/v1/people/` | GET | `api:person-list` | People. |
| `/api/v1/people/{uuid}/` | GET | `api:person-detail` | One person. |
| `/api/v1/organizations/` | GET | `api:organization-list` | Organizations. |
| `/api/v1/organizations/{uuid}/` | GET | `api:organization-detail` | One organization. |
| `/api/v1/samples/{type}/` | GET, POST | `api:samples-{type}-list` | The samples of one registered type. |
| `/api/v1/samples/{type}/{uuid}/` | GET, PUT, PATCH, DELETE | `api:samples-{type}-detail` | One sample. |
| `/api/v1/measurements/{type}/` | GET, POST | `api:measurements-{type}-list` | The measurements of one registered type. |
| `/api/v1/measurements/{type}/{uuid}/` | GET, PUT, PATCH, DELETE | `api:measurements-{type}-detail` | One measurement. |
| `/api/v1/schema/` | GET | `api:api-schema` | The OpenAPI 3 schema, as YAML, or as JSON with `?format=json`. |
| `/api/v1/docs/` | GET | `api:api-docs` | Swagger UI, drawn from the schema. |

`{uuid}` is the record's short identifier. `{type}` is the lower-case plural name of the registered type with spaces replaced by hyphens, such as `sediment-samples`, and {py:func}`~fairdm.api.endpoints.model_to_slug` makes it. Registering a type adds its two addresses. HEAD and OPTIONS are answered like GET, and a request body is JSON, form-encoded or multipart.

```{literalinclude} ../example/reference/rest_api.py
:language: python
:start-at: def record_address
:caption: reference/rest_api.py
```

With a record's short identifier, `reverse` gives `/api/v1/samples/sediment-samples/smgvQVKcvohr7ManTzLJL8J/`.

## Records

A project, dataset, sample or measurement is returned whole, on its own address and in every row of its list.

| Kind | Fields of its own | Its parent |
|---|---|---|
| Project | `url`, `html_url`, `uuid`, `name`, `image`, `status`, `visibility`, `funding`, `added`, `modified` | `owner`, the organization that owns it. |
| Dataset | `url`, `html_url`, `uuid`, `name`, `image`, `visibility`, `published`, `added`, `modified` | `project`, and `license` as `{"name", "url"}`. |
| Sample | `url`, `html_url`, `uuid`, `name`, `local_id`, `status`, `location`, `location_uncertainty`, `added`, `modified`, then every field its type returns | `dataset`. |
| Measurement | `url`, `html_url`, `uuid`, `name`, `location`, `location_uncertainty`, `added`, `modified`, then every field its type returns, measured values included | `sample` and `dataset`. |

`url` is the record's address in the API and `html_url` is the absolute address of its page on the portal, or the path alone when there is no request to build an address from. A person and an organization carry both as well. [The fields a type returns](../../portal-developers/guides/the-api.md#the-fields-a-type-returns) says how a registration chooses them.

`visibility` and a project's `status` are stored numbers.

| Field | Value | Meaning |
|---|---|---|
| `visibility` | `0`, `1` | Private, Public. |
| `status` | `0` to `3` | Concept, Planning, In progress, Complete. |

Every record also carries metadata, which is read-only.

| Field | Holds |
|---|---|
| `descriptions` | `{"type", "value"}` for each description, `type` being the address of the description type. |
| `dates` | `{"type", "value"}` for each key date, as a year, a month or a day, `type` being the address of the date type. |
| `identifiers` | `{"type", "value"}` for each external identifier, such as a DOI, `type` being the address of the identifier type. |
| `keywords` | `{"uri", "name", "label", "vocabulary"}` for each controlled keyword: its address, its notation, its name in the reading language and the address of its vocabulary. |
| `contributors` | One [credit](#credits) for each person or organization credited, in the order the record's team set. |

A sediment sample with a location:

```json
{
  "url": "https://portal.example.org/api/v1/samples/sediment-samples/s8RsFS5V7YrS8cwYMY8Yn5m/",
  "html_url": "https://portal.example.org/samples/s8RsFS5V7YrS8cwYMY8Yn5m/",
  "uuid": "s8RsFS5V7YrS8cwYMY8Yn5m",
  "name": "Core C-14",
  "local_id": "SAMPLE-7695",
  "status": "Unknown",
  "dataset": {
    "uuid": "dJhE4LCQzdJ4MebXabqAE28",
    "url": "https://portal.example.org/api/v1/datasets/dJhE4LCQzdJ4MebXabqAE28/"
  },
  "location": {"type": "Point", "coordinates": [9.17, 47.66, 395.0]},
  "location_uncertainty": null,
  "added": "2026-12-25T00:50:01.336768Z",
  "modified": "2026-12-25T00:50:01.342834Z",
  "core_number": "C-14",
  "depth": {"value": 29.8, "unit": "meter"},
  "collected_on": "2001",
  "texture": null,
  "descriptions": [],
  "dates": [],
  "identifiers": [],
  "keywords": [],
  "contributors": []
}
```

### Location

`location` is the record's own place as a [GeoJSON](https://datatracker.ietf.org/doc/html/rfc7946) `Point` in WGS 84, and [ADR 0032](../../adr/0032-a-location-is-a-value-on-each-record.md) records the design.

| Part | Holds |
|---|---|
| `coordinates` | Longitude, then latitude, then the elevation in metres above mean sea level when one is recorded. A negative elevation lies below it. A point with no elevation has two coordinates. |
| `location_uncertainty` | The distance in metres from the point within which the true place lies. |

- A record with no location returns `null` for both fields.
- A measurement returns the location it holds itself, and `null` when it has none, even where its sample has one.
- An organization's `location` is a point without an elevation or an uncertainty. A person has no `location`.
- `location`, `location_elevation` and `location_uncertainty` are read-only, and a value sent for one is ignored.

### Quantities

A field declared with one of the [quantity fields](../../portal-developers/reference/model-fields.md#quantity-fields) is an object holding the value and its unit.

```json
"depth": {"value": 29.8, "unit": "meter"}
```

- The value is in the field's base units, and it is always a JSON number, a `DecimalQuantityField`'s included. An empty quantity is `null`.
- A quantity is sent in the same shape, in any unit the field lists in `unit_choices`, and is converted to the base units when stored. A field in metres that lists `kilometer` among its units and is sent `{"value": 1.5, "unit": "kilometer"}` returns `{"value": 1500.0, "unit": "meter"}`.
- A bare number, an object without both `value` and `unit`, or a unit the field does not list is refused with `400`, as in `The unit must be one of: meter.` The field's limits and validators apply to the value in the base units.

{py:class}`~fairdm.api.serializers.QuantityValueField` serializes it, and {py:class}`~fairdm.api.schema.QuantityValueFieldExtension` describes it in the schema with the units it accepts.

### References

A record names another by its short identifier and its address in the API, never by a database number. No response contains an `id` or a `pk`, and no request carrying one is accepted.

```json
"dataset": {
  "uuid": "dJhE4LCQzdJ4MebXabqAE28",
  "url": "https://portal.example.org/api/v1/datasets/dJhE4LCQzdJ4MebXabqAE28/"
}
```

- A reference is `null` when the caller may not see the record it would name. That covers a dataset's project when the project is private, and a measurement's sample in another, private dataset, and both are named for a caller with at least the view level on the record.
- A contributor the people list leaves out, such as a superuser, reads `null` in a reference to them.
- A parent is sent as a bare string or as the `{"uuid", "url"}` object a response carries.
- A list of references, such as a sample's related samples, holds every related record, private ones included, and reads `null` in place of each the caller may not see. `RecordReferenceField` with `many=True` builds it as a `RecordReferenceListField`, which reads the relation through `every_related(record, name)` (`fairdm.api.serializers`) rather than through the related model's default manager, which leaves out what is not released.

### Credits

A credit holds what a harvester needs to attribute a record, in the properties DataCite asks of a creator or contributor.

```json
{
  "uuid": "cLBrpvMLpvBDYAg9xkbt9Z",
  "url": "https://portal.example.org/api/v1/people/cLBrpvMLpvBDYAg9xkbt9Z/",
  "name": "Lovelace, Ada",
  "type": "Personal",
  "given_name": "Ada",
  "family_name": "Lovelace",
  "name_identifiers": [
    {
      "name_identifier": "https://orcid.org/0000-0002-1825-0097",
      "name_identifier_scheme": "ORCID",
      "scheme_uri": "https://orcid.org/"
    }
  ],
  "affiliation": {
    "uuid": "cK3mT9xQwPzV7aUe2nRfHs",
    "url": "https://portal.example.org/api/v1/organizations/cK3mT9xQwPzV7aUe2nRfHs/",
    "name": "Institute of Limnology",
    "affiliation_identifier": "https://ror.org/03yrm5c26",
    "affiliation_identifier_scheme": "ROR",
    "scheme_uri": "https://ror.org/"
  },
  "roles": [
    {
      "uri": "https://w3id.org/fairdm/vocabularies/contributor-roles/data-collector",
      "name": "DataCollector",
      "label": "Data Collector"
    }
  ]
}
```

| Credit field | DataCite property |
|---|---|
| `name` | `creatorName` or `contributorName`. A person is written "Family, Given" or by the one name they have, and an organization by its name. |
| `type` | `nameType`, either `Personal` or `Organizational`. |
| `given_name`, `family_name` | `givenName` and `familyName`. Both are `null` for an organization, and each is `null` for a person who has not recorded it. |
| `name_identifiers[].name_identifier` | `nameIdentifier`, the address the identifier resolves to, or its value where the scheme has no resolver. |
| `name_identifiers[].name_identifier_scheme` | `nameIdentifierScheme`, such as `ORCID`. |
| `name_identifiers[].scheme_uri` | `schemeURI`, or `null` where the scheme has no resolver address. |
| `affiliation.name` | `affiliation`, the name of the organization. |
| `affiliation.affiliation_identifier` | `affiliationIdentifier`, the organization's ROR ID where it has one and otherwise its first identifier. |
| `affiliation.affiliation_identifier_scheme` | `affiliationIdentifierScheme`. |
| `affiliation.scheme_uri` | `schemeURI` of the affiliation. |
| `roles` | `{"uri", "name", "label"}` for each role: its address, its notation and its name. The notation is DataCite's `contributorType`. |
| `uuid`, `url` | None. The short identifier and the API address of the person or organization. |
| `affiliation.uuid`, `affiliation.url` | None. The same for the organization. |

- A record keeps one list of credits and does not separate creators from other contributors. An export decides which roles make a creator, from `roles`.
- `affiliation` is the one organization recorded on that credit, never the one on the person's profile. It is `null` on a credit that records none and on one whose organization has been deleted.
- A credit whose person or organization has been deleted is left out. A credit held by an account the people list leaves out is returned with its name, identifiers and roles, and its `uuid` and `url` are `null`.
- A credit carries no biography, link, language, image, email address or access level.

## People

`/api/v1/people/` lists the people the portal's own lists show, read-only. Superusers and the anonymous account are left out and are answered as a person that does not exist when requested directly. Organizations are not in it, and a profile nobody has claimed is listed like any other.

A list entry holds these fields.

| Field | Holds |
|---|---|
| `url`, `html_url`, `uuid` | The person's address in the API, their page on the portal and their short identifier. |
| `name`, `given_name`, `family_name` | The name they are known by, and their given and family name. |
| `identifiers` | `{"type", "value", "link"}` for each identifier, such as an ORCID iD, `type` being the address of the identifier type. |
| `primary_affiliation` | `{"uuid", "url", "name"}` for the organization of their primary affiliation, or `null` when that affiliation is unverified or has ended. |

`added` and `modified` are not returned, though a list can be ordered by either and narrowed with `modified_after` and `modified_before`. `/api/v1/people/{uuid}/` returns every field of a list entry and adds these.

| Field | Holds |
|---|---|
| `alternative_names` | Other names the person is known by, as a list of strings. |
| `profile` | The biography as the person wrote it. |
| `links` | The web addresses on the person's page, as a list of strings. An address that is not `http` or `https` is left out. |
| `languages` | The names of their languages in the active language, as a list of strings. |
| `image` | The address of their picture, or `null`. |
| `affiliations` | Every verified affiliation, the current ones first and the past ones after them. |
| `projects`, `datasets` | The address of the project list or the dataset list narrowed to this person, as [`contributor`](#records-by-contributor) does. |

An entry of `affiliations` holds these fields.

| Field | Holds |
|---|---|
| `organization` | `{"uuid", "url", "name"}` for the organization. |
| `type` | `member`, `admin` or `owner`. |
| `start`, `end` | When the affiliation began and ended, as a year, a month or a day as recorded, or `null`. |
| `is_primary` | Whether it is the person's primary affiliation. |

Among the current affiliations the primary one comes first and the rest follow by the organization's name. The past ones come with the most recently ended first. An affiliation that has not been verified is never returned. No response about a person has an email address, a credential, a flag about their account, a portal role, a sign-in date or a preference, and [ADR 0029](../../adr/0029-people-and-organizations-have-their-own-api-endpoints.md) records why people and organizations have endpoints of their own.

{py:class}`~fairdm.api.serializers.ContributorReferenceSerializer` writes every `{"uuid", "url", "name"}` reference to a person or an organization, and {py:class}`~fairdm.api.serializers.ContributorDetailMixin` gives a single person or organization its `links`, `projects` and `datasets`.

## Organizations

`/api/v1/organizations/` lists the organizations the portal holds, read-only. People are not in it. A list entry holds these fields.

| Field | Holds |
|---|---|
| `url`, `html_url`, `uuid` | The organization's address in the API, its page on the portal and its short identifier. |
| `name` | The name it is known by. |
| `type` | The kind of organization as its stored code, such as `education`, or `null`. |
| `country` | The two-letter country code, or `null`. |
| `location` | The organization's point as a GeoJSON `Point`, longitude first, or `null`. |
| `identifiers` | `{"type", "value", "link"}` for each identifier, such as a ROR ID. |

`added` and `modified` are not returned and are available for ordering and for `modified_after` and `modified_before`. `/api/v1/organizations/{uuid}/` returns every field of a list entry and adds these.

| Field | Holds |
|---|---|
| `alternative_names` | Other names the organization is known by, as a list of strings. |
| `profile` | The description as the organization wrote it. |
| `city` | The city it is based in, or `null`. |
| `links` | The web addresses on its page, as a list of strings. An address that is not `http` or `https` is left out. |
| `image` | The address of its picture, or `null`. |
| `parent_organization` | `{"uuid", "url", "name"}` for the organization it is part of, or `null`. |
| `sub_organizations` | `{"uuid", "url", "name"}` for each organization that is part of it, by name. |
| `members` | `{"person", "type"}` for each member, `person` as `{"uuid", "url", "name"}` and `type` as `member`, `admin` or `owner`. Only verified, current members are listed, owners first, then administrators, then the rest, each group by name. |
| `projects`, `datasets` | The address of the project list or the dataset list narrowed to this organization. |

## Metadata formats

A record's own address answers in each metadata format its kind has, chosen by `?format=<key>` or by the media type in `Accept`. The shipped keys are `json`, `jsonld`, `datacite`, `dataset-summary` and `datacite-xml`, and a format written for a kind adds its own.

`FormatsViewSetMixin` in {py:mod}`fairdm.contrib.formats.rendering` is on `BaseViewSet`, `PersonViewSet` and `OrganizationViewSet`, so every generated viewset has it. A portal's own viewset adds it before the DRF viewset class in its bases.

- It adds one `FormatRenderer` per format to the retrieve action only. A list answers JSON alone and a format key on a list is `404`. The `json` format adds none, because the API's own JSON renderer answers it.
- A renderer matches the format's media type without its profile, so a request that names the profile finds the same format as one that does not.
- A format the record's kind lacks raises `FormatNotAvailable`, answered `406` in JSON with a message such as `A person has no datacite format.` A key no format has is `404`.
- With `download=1` the answer is an attachment named by {py:func}`~fairdm.core.citation.file_stem` and the format's extension: the record's name as a lower-case slug cut at 60 characters, or its short identifier.

### A record's page

The overview page of each of the six kinds of record sends a program to the record's formats through `FormatRedirectMixin` in {py:mod}`fairdm.contrib.formats.negotiation`, which `RecordOverviewPlugin` and the contributors' overview carry. A portal's own plugin that serves a record's page adds it before the plugin's own view class.

| Request to the page | Answer |
|---|---|
| `?format=<key>`, or an `Accept` that names a format's media type and does not name HTML | `303 See Other` through `SeeOther`, to the format's address. `?format=` wins over `Accept`. |
| Anything else | The page, with a `Link` header. |

- The choice is made in `get()` after the permission check, so a stranger asking for a private record's format gets the page's `404` and no `Location` header.
- Every answer carries `Vary: Accept`. The page's `Link` header, written by `link_header`, has one `rel="describedby"` entry per format with its `type` and, when it has one, its `profile`, and a `rel="cite-as"` entry with the record's permalink.
- `get_format_links()` gives the same entries to the template as `format_links`, and `overview/page.html` draws them as `<link rel="describedby">` elements in the head.
- {py:func}`~fairdm.contrib.formats.addresses.format_address` `(record, metadata_format, download=False)` gives the address that answers in a format: the record's API address with `?format=<key>` and `download=1`, or for the three citation formats the citation address beside the page. It returns `None` for a record with no API address, which leaves that record's entries out of the header and the head.

```text
GET /datasets/dJhE4LCQzdJ4MebXabqAE28/?format=datacite
HTTP/1.1 303 See Other
Location: /api/v1/datasets/dJhE4LCQzdJ4MebXabqAE28/?format=datacite
```

## Query parameters

| Parameter | On | Takes |
|---|---|---|
| `page` | Every list | A page number, starting at 1. |
| `page_size` | Every list | The number of records in a page. |
| `ordering` | Every list | A field name, with `-` in front for descending order. |
| `modified_after`, `modified_before` | Every list | An ISO 8601 date or date-time. |
| `q` | Every list | Words to search for, matched as [searching a list](#searching-a-list) sets out. |
| `dataset` | Sample and measurement lists | A dataset's short identifier. |
| `sample` | Measurement lists | A sample's short identifier. |
| `format` | A record's address | The key of a metadata format. |
| `download` | A record's address | `1` to receive the format as a file. |
| `contributor` | Project and dataset lists | A person's or organization's short identifier. |
| `organization` | People | An organization's short identifier. |
| `identifier` | People, organizations | An identifier's value or the address it resolves to. |
| `type` | Organizations | The stored code of an organization type, such as `education`, `company` or `government`. |
| `country` | Organizations | A two-letter country code in capitals. |
| `parent_organization` | Organizations | An organization's short identifier. |
| `top_level` | Organizations | `true` or `false`. |
| Filters a type declares | That type's list | Whatever the filter takes. |

A value that cannot be read answers `400` and names the parameter. Filters combine, and a record must match every one that is sent.

### Paging

Every list is paged by {py:class}`~fairdm.api.pagination.FairDMPagination`.

| Key | Holds |
|---|---|
| `count` | The number of records the caller may see. |
| `next`, `previous` | The addresses of the pages either side, or `null`. |
| `results` | The records of this page. |

A page holds `REST_FRAMEWORK["PAGE_SIZE"]` records, `100` by default, unless `?page_size=` asks for another number, and no page holds more than `FAIRDM_API_MAX_PAGE_SIZE`, `1000` by default, whatever the caller asks, or more than `FAIRDM_API_ANON_MAX_PAGE_SIZE`, `100` by default, when the caller is not signed in and that is the lower. All are read when a request is answered.

### Ordering

`?ordering=name` sorts ascending and `?ordering=-name` descending. Relations and metadata cannot be sorted on.

| List | Sortable fields |
|---|---|
| Projects | `name`, `added`, `modified`, `status`, `uuid` |
| Datasets | `name`, `added`, `modified`, `uuid` |
| People | `name`, `last_name`, `added`, `modified`, `uuid` |
| Organizations | `name`, `added`, `modified`, `uuid` |
| A sample or measurement type | The stored fields of the type that its serializer returns, such as `name`, `added`, `modified` and the fields the type declares. |

### Searching a list

`q` sends the search the portal's own list runs, so the same words find the same records in the same order. A record matches when a word sent starts like, or is close to, a word in one of the fields below, which finds a word cut short or with a letter wrong. The closest matches come first, and `ordering` replaces that order. The answer holds only the records the caller may see, and `page`, `page_size` and the other filters narrow and page it.

| List | Fields `q` matches |
|---|---|
| Projects | Name, short identifier and external identifiers. |
| Datasets | Name, short identifier, external identifiers, descriptions and keywords. |
| Samples, measurements | Name, local ID and short identifier, and the fields a type names in `search_fields`. |
| People, organizations | Name and alternative names. |

The portal's filter sets define it once: `search_filter` in `fairdm.api.filters` builds the parameter, `ProjectRecordsFilterSet` and `DatasetRecordsFilterSet` carry it on the project and dataset lists, and the people and organization filter sets carry it too.

A short identifier and a local ID match only when they contain the words sent, so one letter wrong names no other record. Each list's entry in the interactive documentation describes `q` in the same words.

### Records of one parent

A sample list takes `?dataset=<short identifier>`, and a measurement list takes that and `?sample=<short identifier>`. A database number, an unknown identifier and the identifier of a dataset the caller may not see are all answered `400`.

```text
GET /api/v1/samples/sediment-samples/?dataset=dJhE4LCQzdJ4MebXabqAE28
GET /api/v1/measurements/grain-size-measurements/?sample=s8RsFS5V7YrS8cwYMY8Yn5m
```

### A type's own filters

The filters a type's registration declares apply as well, for example `?core_number=C-14`. They match what the portal's list pages accept, with two differences. A filter on a relation, such as a project or a contributor, takes the related record's short identifier and refuses a database number. A filter on a relation whose model has no short identifier, such as a content type, is not offered by the API.

### Records by contributor

The project list and the dataset list take `?contributor=` with the short identifier of a person or an organization, and then hold the records that contributor is credited on.

```text
GET /api/v1/datasets/?contributor=cXq7Lw0eR2sNn4KcJ8VdZb3
```

- The answer holds public records only, whoever asks. A private project and a private dataset are never returned or counted, and a public dataset is returned whatever its project's visibility.
- A project an organization owns but is not credited on is not in its list.
- An identifier that names nobody, the identifier of a superuser or of the anonymous account, and a database number all give an empty list with status `200`.

### People and organization filters

`organization` keeps the people with a verified affiliation to that organization that has not ended. A pending or ended affiliation does not match, and a database number or an identifier that names no organization is answered `400`.

`identifier` returns the person or organization that holds it. Give the value, such as `0000-0002-1825-0097`, or the address it resolves to, such as `https://orcid.org/0000-0002-1825-0097`. The address of any scheme the portal knows is accepted with `http` or `https` and with or without a trailing slash. An identifier nobody holds, and one held by an account the list leaves out, gives an empty list.

- `type` takes a stored code, and any other value is answered `400`.
- `parent_organization` keeps the organizations that are part of the one named, and answers `400` for a database number or an identifier that names no organization.
- `top_level=true` keeps the organizations that are part of no other, and `false` keeps those that are part of one.

```text
GET /api/v1/people/?identifier=https://orcid.org/0000-0002-1825-0097
GET /api/v1/organizations/?type=education&country=DE&top_level=true
```

### Records changed in a period

`?modified_after=` keeps the records last changed at or after the moment and `?modified_before=` those changed at or before it, each compared with the record's `modified` time. A date alone means the start of that day, and a time without an offset is read in the portal's time zone. A deleted record is not listed, so a deletion cannot be found this way.

```text
GET /api/v1/samples/sediment-samples/?modified_after=2026-10-01&modified_before=2026-11-01
```

## Authentication

The API knows who is calling in one of two ways. Nothing else identifies a caller.

| Way | How it is sent |
|---|---|
| Token | `Authorization: Token <token>` on every request. |
| Session | The portal's sign-in cookie, from a page of the portal. |

- A person creates a token at `/account/tokens/`, the page the [Using the API guide](../../users/guides/using-the-api.md) walks through. The token is shown once and only a digest is stored. django-rest-knox stores it, with `TOKEN_LIMIT_PER_USER` set to `10` and `AUTO_REFRESH` to `False`, so a token does not renew when used.
- A token lasts 7 days, 30 days, 90 days, 1 year or never expires, as its creator chose. A revoked, expired or unknown token is answered `401`.
- A request with a token is treated as coming from the person who holds it, with the levels they hold when the request is made, so removing a level takes effect on their next request.
- A write made with a session must carry Django's CSRF token and is refused with `403` without it. A request with a token needs none.
- No address of the API exchanges a password for a token, signs a caller out, resets or changes a password, or edits an account.

[Restrict API tokens to some people](../how-to/restrict-api-tokens-to-some-people.md) limits who may create one.

## Permissions

{py:class}`~fairdm.api.permissions.FairDMObjectPermissions` is the default permission class. For a project, dataset, sample or measurement, the level a person holds on the record, or on a record above it, decides what they may do.

| Level | May |
|---|---|
| View | Read a private record. |
| Edit | Change the record and create records inside it. The edit level on a dataset creates its samples and measurements, and on a project creates its datasets. |
| Manage | Everything the edit level may, and delete the record, change its visibility and move it. |

Any signed-in person may create a project. The answer to a caller who holds no level, or too low a level, depends on whether they can see the record.

| Request | Answer |
|---|---|
| Anonymous GET of a public record | `200` |
| Anonymous GET of a private record | `404` |
| Anonymous POST, PUT, PATCH or DELETE | `401` |
| Signed-in GET of a private record without the view level | `404` |
| Signed-in change or delete of a public record without the level it needs | `403` |
| Signed-in change or delete of a private record at the view level | `403` |
| Signed-in change or delete of a private record without any level | `404` |
| Change, or create inside, at the edit level | `200` or `201` |
| Delete, change visibility or move at the manage level | `200` or `204` |

The `404` for a private record is deliberate, so a caller cannot tell a private record from one that does not exist. A project or dataset is public when its own visibility is public, and a sample or measurement when its own dataset is public and published. The project above a dataset has no bearing. A public dataset that is not yet published answers to everyone for its own record, while its samples and measurements are listed, counted and returned only to a person with a level on them.

Four rules about what a request may change apply to projects, datasets, samples and measurements, as they do to the portal's update forms.

- **Visibility and a record's parent need the manage level.** A `PUT` or `PATCH` that sets `visibility`, `owner`, or a `project`, `dataset` or `sample` field to a value different from the stored one answers `403` and stores nothing, unless the caller can manage the record. Sending the stored value is not a change. The serializers carry the fields in `manager_only_fields`.
- **A published dataset cannot be made private.** A `PUT` or `PATCH` that sets a published dataset's `visibility` to private answers `400` on `visibility`, with `A published dataset stays public: other people may cite it. Only a granted takedown request can withdraw it.`
- **A move that would leave the record with nobody to manage it answers `400`.** The error is on the parent field and reads `Nobody who can sign in would be able to manage this sample there. Choose another, or give someone the “Can manage” level on it first.`
- **A record is created only inside a parent the caller holds the edit level on.** The `project`, `dataset` and `sample` fields accept only records the caller can edit, so a `POST` naming any other answers `400`.

The person who creates a record is listed on it at the manage level, which makes them its creator. A superuser who creates one is not listed, because a superuser cannot be a contributor. No django-guardian permission is stored.

### {py:class}`~fairdm.api.filters.FairDMVisibilityFilter`

- **Signature**: A filter backend, first in `DEFAULT_FILTER_BACKENDS`.
- **What it does**: Narrows a project, dataset, sample or measurement list to `all_objects.visible_to(user)`. People, organizations and affiliations are listed to everyone. Any other model raises `ImproperlyConfigured`, so a portal's own viewset, such as the loans example, names its own `filter_backends`.

### {py:func}`~fairdm.api.filters.get_public_filter`

- **Signature**: `get_public_filter(model)`
- **Returns**: The condition for the rows of `model` that anyone may see, as a `Q`: the released condition for a project, dataset, sample or measurement, and an empty `Q` for people, organizations and affiliations.
- **Raises**: `ImproperlyConfigured` for any other model.

### {py:meth}`~fairdm.api.permissions.FairDMObjectPermissions.can_see`

- **Signature**: `can_see(request, view, obj)`
- **What it does**: Decides a read of one object. For a project, dataset, sample or measurement it asks `obj.is_visible_to(request.user)`, and for any other model it asks for the stored guardian `view` permission.
- **Returns**: `True` when the caller may see the object.

### `DatasetSerializer.validate_visibility`

- **Signature**: `validate_visibility(value)`
- **What it does**: Refuses a `visibility` other than public on a published dataset, with `Dataset.published_stays_public_message()`.
- **Raises**: A `ValidationError` on `visibility`, which the API answers as `400`.

```{literalinclude} ../example/reference/rest_api.py
:language: python
:caption: reference/rest_api.py
:start-at: def who_may_see
```


## Writing records

Projects, datasets and every registered sample and measurement type accept `POST`, `PUT`, `PATCH` and `DELETE` on the addresses they are read from. A record's own fields, its visibility and its parent are writable, and everything else is read-only.

| Kind | Writable | Read-only |
|---|---|---|
| Project | `name`, `status`, `visibility`, `funding`, `owner` | `image`, `url`, `html_url`, `uuid`, `added`, `modified` and the metadata |
| Dataset | `name`, `visibility`, `project` | `image`, `published`, `license`, `url`, `html_url`, `uuid`, `added`, `modified` and the metadata |
| Sample | `name`, `local_id`, `status`, `dataset` and every field its type declares | `url`, `html_url`, `uuid`, `location`, `location_elevation`, `location_uncertainty`, `added`, `modified` and the metadata |
| Measurement | `name`, `sample`, `dataset` and every field its type declares, measured values included | `url`, `html_url`, `uuid`, `location`, `location_elevation`, `location_uncertainty`, `added`, `modified` and the metadata |

A value sent for a read-only field is ignored, not refused, and the field keeps the value it had. `created_by` is not a field of the API and is ignored the same way, because the creator is always the person who sent the request.

| Method | Sends | Answer |
|---|---|---|
| `POST` to a list | A new record. A measurement names its `sample` and `dataset`, and a dataset its `project`. | `201`, the complete new record and a `Location` header. A project or dataset is private unless the body sets `visibility`. |
| `PATCH` to a record | Only the fields to change. | `200` and the record as it stands. |
| `PUT` to a record | Every required field. An optional field left out keeps its stored value. | `200` and the record as it stands. |
| `DELETE` to a record | Nothing. | `204`, and a later request is `404`. |

```text
PATCH /api/v1/samples/sediment-samples/s8RsFS5V7YrS8cwYMY8Yn5m/
Content-Type: application/json

{"core_number": "C-15"}
```

Two writes that reach the same record at once are applied in turn and the later one wins. {py:class}`~fairdm.api.viewsets.DeleteRefused` answers `409` with a `detail` that gives the reason, and nothing is deleted, in two states the portal also refuses. A published dataset is answered `A published dataset cannot be deleted.`, a sample or measurement in one `The samples and measurements of a published dataset cannot be deleted.`, a project that holds one `This project holds a published dataset, which cannot be deleted.` and a record other records depend on, such as a sample with measurements made on it, `Other records depend on this one. Delete or move them first.` The reason names no other record, because the caller may not be allowed to see them.

## Status codes

| Code | Meaning |
|---|---|
| `200` | A read or a change succeeded. The body is the record or the page. |
| `201` | A record was created. The body is the record. |
| `204` | A record was deleted. There is no body. |
| `303` | A record's page was asked for a format and redirects to it. |
| `400` | The body cannot be parsed, a required field is missing, a value is not acceptable or a query parameter cannot be read. The answer names each field at fault and says why, and nothing is saved. |
| `400` on a parent field | The parent does not exist or the caller may not add to it, answered alike so the API does not confirm that a private record exists. A move that would leave nobody able to manage the record says so in its message. |
| `401` | No token and no session, or a token that is revoked, expired or unknown. |
| `403` | The caller can see the record and holds too low a level to do this. |
| `404` | The caller cannot see the record, or it does not exist. |
| `406` | The record's kind has no such metadata format, or no format has the media type in `Accept`. |
| `409` | A delete the portal refuses. |
| `429` | The caller is past a limit. A `Retry-After` header gives the seconds to wait. |

## Limits and origins

Four throttles in {py:mod}`fairdm.throttling` limit each caller over a minute and over a day, and a signed-in caller is allowed more than an anonymous one. Every rate is read from `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` under the scope on its class.

| Throttle class | Scope | Default rate |
|---|---|---|
| `AnonBurstThrottle` | `anon_burst` | `30/minute` |
| `AnonDailyThrottle` | `anon_day` | `2000/day` |
| `UserBurstThrottle` | `user_burst` | `120/minute` |
| `UserDailyThrottle` | `user_day` | `20000/day` |

A portal changes the rates by following [Change the API rate limits](../how-to/change-the-api-rate-limits.md). Pages on other websites may call the API under `/api/` and nowhere else, because `CORS_ALLOW_ALL_ORIGINS` is on, `CORS_URLS_REGEX` is `^/api/.*$` and credentials stay off, so a browser sends no sign-in cookie from another site and such a page must send a token. A portal narrows the list through `CORS_ALLOWED_ORIGINS` by following [Allow only some sites to call the API](../how-to/allow-only-some-sites-to-call-the-api.md).

## Configuration checks

| Check | Raised when |
|---|---|
| `fairdm.E600` | A registered sample or measurement type's serializer leaves out a required field, so no record of the type can be created through the API. One error per field. |
| `fairdm.E601` | `REST_FRAMEWORK["NUM_PROXIES"]` is not a whole number of zero or more, so the request limits would count callers by a header the caller controls. A deploy check. |

## Interactive documentation

`/api/v1/docs/` is Swagger UI, generated by [drf-spectacular](https://drf-spectacular.readthedocs.io/) from the routes the portal is running. A type a portal registers appears in it with the fields its serializer carries.

- The schema names two ways of authenticating: `tokenAuth`, the `Authorization` header, and `cookieAuth`, the session cookie.
- A list in the schema offers the filters the API applies, and none the API refuses, such as a content-type filter or a relation filter that takes a database number.
- The documentation has six headings: **Projects**, **Datasets**, **People**, **Organizations**, **Samples** and **Measurements**. Every sample type's operations are under **Samples** and every measurement type's under **Measurements**.
- Each operation of a type is titled with the type's plural name and what it does: `sediment samples: list`, `read`, `create`, `replace`, `change` and `delete`.
- The description at the top ends with sections on authentication, limits and paging, which {py:func}`~fairdm.api.schema.describe_api` writes from the portal's settings when the schema is generated. `SPECTACULAR_SETTINGS["TITLE"]` and `["DESCRIPTION"]` default to `FAIRDM_API_TITLE` and `FAIRDM_API_DESCRIPTION`.
- Schema component names drop the `Serializer` suffix, so a type's record is `SedimentSample` and its `PATCH` body is `PatchedSedimentSample`.

[Customise the API documentation](../how-to/customise-the-api-documentation.md) changes the text.
