# FairDM Portal API

This screen lists every address the portal's API serves, with its fields and filters, and lets you send a request and read the answer.

A portal's API is the way a script reads and writes records without a browser. This screen is generated from the portal's own settings and registered types, so it describes what your portal does today, including the sample and measurement types only your portal holds. Your portal's developers can change the title and the introduction, so the heading may read differently on your portal.

## Where to find it

You do not need to sign in. Open it in any of these ways:

- Choose **API** in the **Documentation** group of the sidebar.
- Choose **API docs** in the landing page's footer, or its **API docs** button, or **API documentation** among the **Tools** on your [dashboard](../home.md).
- Go to `/api/v1/docs/` on your portal.

Tools read the same description at `/api/v1/schema/`, and `?format=json` gives it as JSON.

## The introduction

The top of the screen shows the API's title and version, and a description of the kinds of record the API serves and how to filter and sort a list. Three sections written from the portal's settings follow, so they always match what the portal does:

- **Authentication** says how to identify yourself, with a token or from a page of the portal.
- **Limits** lists how often you may send requests. Each line names a limit and its rate, such as `anon_burst: 30/minute`. Names that start with `anon` apply to requests without a token, and names that start with `user` to requests with one. `burst` limits a minute and `day` limits a day.
- **Paging** gives the number of records in a page and the most you may ask for with `page_size`.

## The Authorize button

The **Authorize** button opens a box for your token. Enter `Token`, a space and your token, such as `Token 1a2b3c…`, then choose **Authorize**. Requests you send from the screen then carry it, as you. Without it they are sent as a visitor.

## Groups of operations

Under the introduction, the operations are grouped under a heading for each kind of record, in this order:

- **Projects**
- **Datasets**
- **People**
- **Organizations**
- **Samples**, which holds every sample type
- **Measurements**, which holds every measurement type

A portal with no sample types or no measurement types has no heading for them. People and organizations can only be read, so each lists two operations. A project, a dataset, a sample type and a measurement type list operations to list, read, create, replace, change and delete. In **Samples** and **Measurements** each operation is titled with the type's plural name and what it does, such as "Rock Samples: list". A type's list operation also carries the description your portal gives the type and, where it has them, the authority behind it, how to cite it, its keywords and a link to its repository.

## An operation

Choose an operation to open it. It shows:

- the address and the method
- the parameters it takes, which for a list are its filters, `ordering`, `page` and `page_size`
- for an operation that sends data, the fields of the request, with the required ones marked and the read-only ones marked as such
- the answers it can give, each with an example

A list shows only the filters that work on it. A type with no filters of its own takes the ones every list takes.

## Try it out

**Try it out** turns an operation's parameters into a form. Fill them in and choose **Execute**, and the screen shows the request it sent, the answer and the status code.

```{admonition} Requests change real records
:class: warning

A request sent from the screen is a real request. Create, change and delete operations change the portal's records for the account whose token you entered. Try them on records you can afford to lose.
```

## What you can do here

- [Get a token](api-tokens.md#get-a-token) so the screen and your scripts act as you.
- [Read records with a script](reading-records.md), or only what changed.
- [Create, change or delete records](changing-records.md) with a script.
- [Ask for a record in another metadata format](../metadata-formats.md).
