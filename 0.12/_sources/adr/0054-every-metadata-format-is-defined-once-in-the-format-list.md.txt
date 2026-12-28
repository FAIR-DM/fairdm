# ADR 0054 — Every metadata format is defined once, in the format list

**Status:** accepted

## Decision

A record's metadata formats (JSON, JSON-LD, DataCite JSON, DataCite XML, and the citation as text,
BibTeX and RIS) are entries of one list, `fairdm.contrib.formats.registry.formats`. An entry gives
the format's key, name, media type, file extension, summary, family, the kinds of record that have
it, and the function that writes a record in it. The API's renderers, the record page's redirect,
its `Link` header and `<link>` elements, the page head's schema.org description, dataset
publishing's DataCite XML and the metadata viewer all read that list and nothing else. A portal
developer adds a format by registering an entry from an app's `ready()`. A key or media type that
another entry has stops the portal at start-up, naming both entries.

## Why

Before the list, a format's name, media type and address were written wherever it was offered, so
adding one meant changing the API, the page and the viewer, and a format could be offered in one
place and missing from another. One list means a format added once appears everywhere, and the
places that disagree about a format (the citation's own list of formats, the head's schema.org
builder, dataset publishing's template) have one source to follow.

The list is code rather than a setting or a model because a format needs a writer function, and
nothing about it is stored: a record is written in a format on each request.

## Revisit if

A portal needs to turn a shipped format off, which the list does not support, or a format needs to
differ per portal in ways that a writer function cannot express.
