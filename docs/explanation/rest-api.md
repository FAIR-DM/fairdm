# REST API

Everything you can read or change on a portal's pages, a script can read or change through its API.
That includes every sample and measurement type a portal adds, which gets its own address with no
extra work.

## What it covers

The API serves projects, datasets, samples, measurements, people and organizations. A list can be
paged, ordered and filtered, for example to the samples of one dataset or the records changed since
a date. With the right level on a record, a script can also create, change and delete it.

## Who may do what

A script signs in with a token. A person creates a token on their account pages and chooses how
long it lasts. A request made with it can do exactly what that person can do on the pages, no
more. The API answers by the same rules as the pages, so a private record stays private.

## Documentation for every portal

Each portal publishes an OpenAPI 3 description of its own API, with interactive documentation
beside it. The documentation works without an internet connection, which suits a portal inside an
institute's network. To start, see
[how to read a dataset's samples with a script](../users/api/read-a-datasets-samples-with-a-script.md).
The [REST API reference](../developers/reference/rest-api.md) lists every address.
