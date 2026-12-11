# REST API

A portal builds a REST API for its own records, so a script can read what a person reads and change what that person may change. Every sample and measurement type a portal adds gets its own address with no extra work.

Researchers who analyse data in code, or feed a portal from an instrument, need more than pages. The API is the way in for those scripts, and it holds them to the same permissions as the person whose token they use, so opening a portal to scripts opens nothing that was private.

## What it covers

The API serves projects, datasets, samples, measurements, people and organizations. A list can be
paged, ordered and filtered, for example to the samples of one dataset or the records changed since
a date. With the right level on a record, a script can also create, change and delete a project,
dataset, sample or measurement. People and organizations can be read and never changed.

## Who may do what

A script signs in with a token. A person creates a token on their account pages and chooses how
long it lasts, from 7 days to never. A request made with it can do no more than that person can.
The API answers by the permissions of the record, so a private record stays private and a person
who may not see one is told it does not exist. Public records can be read with no token at all. Each
caller is also held to [two limits on how often it may ask](how-api-callers-are-limited.md), so one
script cannot take the portal's capacity from the rest.

## Documentation for every portal

Each portal publishes an OpenAPI 3 description of its own API, with interactive documentation
beside it. The documentation works without an internet connection, which suits a portal inside an
institute's network. A script author can start from a task such as
[reading a dataset's samples with a script](../../users/api/read-a-datasets-samples-with-a-script.md),
and the [address of every endpoint](../reference/rest-api.md) is listed in the reference.
