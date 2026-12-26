# The API

Every portal has a REST API for its own records, and every registered type gets its own address in it. A script that uses the API can read what its person can read and change what they may change, and nothing more.

Researchers who analyse data in code, or feed a portal from an instrument, need more than pages. This guide builds on [registering a type](registering-a-type.md), and shapes the sediment portal's API: which fields the sediment sample returns, a serializer of its own for the grain size measurement, the address each type is served at, a metadata format of the portal's own and the limits that keep one script from crowding out the rest.

## What the API serves

The API lives under [`/api/v1/`](../../framework/reference/rest-api.md). It serves projects, datasets, samples, measurements, people and organizations, and each registered type at an address of its own:

```text
/api/v1/samples/sediment-samples/
/api/v1/samples/sediment-samples/{uuid}/
/api/v1/measurements/grain-size-measurements/
```

A list can be paged, ordered and filtered, with the same filters the type's listing offers. A script with the right level on a record can also create, change and delete projects, datasets, samples and measurements. People and organizations are read-only.

A script signs in with a token that a person [creates on their account pages](../../users/guides/using-the-api.md), lasting from 7 days to never expiring. A request made with it can do no more than that person can, and public records need no token at all. Each portal publishes an OpenAPI description of its API at `/api/v1/schema/`, with interactive documentation at `/api/v1/docs/` that works without an internet connection.

## The fields a type returns

Every sample returns the fields all samples share: its addresses, `uuid`, `name`, `local_id`, `status`, `dataset`, location and dates added and modified. Then come the type's own fields, then its descriptions, dates, identifiers, keywords and contributors. The type's own fields are its `fields`, unless the registration gives the API a list of its own:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: serializer_fields = [
:end-at: serializer_fields = [
:dedent: 4
```

`name` and the other shared fields are always returned, so there is no need to list them. A sediment sample returns them with the core number, depth, collection date and texture, and leaves out the image the form offers. A quantity comes back as `{"value": 1.2, "unit": "meter"}` in its base units, and a texture as its term's label, such as `Clay`.

:::{admonition} Every required field must be writable
:class: warning

A field that the model requires has to be in the list, or no record of the type can be created through the API. The portal refuses to start, and `docker compose exec django python manage.py check` names the field:

```text
sediments.SedimentSample: (fairdm.E600) The API serializer for sediments.SedimentSample does not
accept the required field 'core_number', so no record of this type can be created through the API.
```
:::

## A serializer of its own

When a list of names can't say what the API should return, write the serializer. The grain size measurement adds its result as text, written the way the portal shows it:

```{literalinclude} ../example/sediments/serializers.py
:language: python
:caption: sediments/serializers.py
```

A sample serializer extends `BaseSampleSerializer` and a measurement serializer `BaseMeasurementSerializer`. The bases decide which datasets and samples a caller may choose, credit the person who creates a record, and keep the location read-only. Extend the base's `Meta` so the shared fields stay. The registration names the class in `serializer_class`, [the way it names the classes of the other parts](forms-tables-filters-and-the-admin.md#naming-the-classes). A serializer on any other base stops the API from loading, with an error that names the base to use.

A relation you add needs a `RecordReferenceField` or a `StringRelatedField`. Left to Django REST Framework's default, it would come back as a database number, which the API shows nowhere else.

## The type's address

A type's address is its `verbose_name_plural` in lower case, with hyphens for spaces. The sediment sample's plural is set in the `Meta` of its model:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: from controlled_vocabularies
:end-at: verbose_name_plural = "sediment samples"
```

Without a `Meta`, Django makes the plural from the class name, so `XRFMeasurement` is served at `xrf-measurements`. Samples are served under `samples/` and measurements under `measurements/`, so a sample type and a measurement type with the same plural don't collide. The route names follow the address, so `reverse("api:samples-sediment-samples-list")` gives the list's address.

:::{admonition} A new plural moves the address
:class: warning

Changing `verbose_name_plural` moves the type to a new address, and the old one answers `404`. Nothing redirects, so every script that reads the type breaks. Tell the people who use a published type's API before you rename it, and give the change a migration, since Django records `verbose_name` in one.
:::

## A format of its own

A record can be written in several metadata formats, such as JSON, DataCite XML or BibTeX. A portal adds one when its community reads a standard the shipped formats don't cover. The sediment portal registers a short JSON summary of a dataset from its app's `ready()`, and the schema its publication addon asks about:

```{literalinclude} ../example/sediments/apps.py
:language: python
:caption: sediments/apps.py
```

The writer takes the record and the request and returns the text. `kinds` names the records the format is for, from `project`, `dataset`, `sample`, `measurement`, `person` and `organization`, and `family` is `json`, `xml` or `citation`, the group the format is listed in.

A dataset's API address now gives the summary when asked for it by key, as `?format=dataset-summary`, or by media type in an `Accept` header. A project's address answers `406`. The dataset's page lists the format too, and sends a program that asks for it to its address. A key or media type that another format already has stops the portal at start-up, with a message that names both formats.

## How callers are limited

Each caller has two limits, one over a minute that stops a burst and one over a day that stops steady heavy use. A caller over either is answered `429 Too Many Requests`, with a `Retry-After` header that says how many seconds to wait. An anonymous caller is counted by its network address and allowed 30 requests a minute and 2,000 a day. A signed-in caller is counted as the person, whatever address they use, and allowed 120 a minute and 20,000 a day. To change a rate, assign it after `fairdm.setup()`, as the sediment portal does to allow a signed-in caller 50,000 requests a day:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: REST_FRAMEWORK
:end-at: REST_FRAMEWORK
```

The scopes are `anon_burst`, `anon_day`, `user_burst` and `user_day`. The counts are kept in the portal's cache, so every worker process shares them. A cache that can't be reached turns the limits off rather than the API, and a development portal with no Redis keeps a count for each process.

:::{admonition} Behind a proxy, set the number of proxies
:class: warning

Behind a reverse proxy, every request arrives from the proxy. The portal can only find the caller's address in the `X-Forwarded-For` header if it knows how many proxies wrote to it. A production portal refuses to start until `NUM_PROXIES` is set (`fairdm.E601`). You set it by [counting the proxies in front of the portal](../how-to/count-api-callers-behind-a-proxy.md).
:::

The limits decide how often a caller may ask, never what it may see.
