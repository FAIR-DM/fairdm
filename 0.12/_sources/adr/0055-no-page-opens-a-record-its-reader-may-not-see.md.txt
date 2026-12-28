# ADR 0055 — No page opens a record its reader may not see

**Status:** accepted

## Decision

Every plugin page of a project, dataset, sample or measurement applies the record's visibility
before its own `check` and `permission`. A reader who may not see the record is answered 404,
whatever the page states. A page's own rule can only narrow who gets in.

## Why

**A page that stated nothing was open over the records that are otherwise invisible.** The record
is read past the filtered manager, so that a reader with a level on a private record reaches it,
and the default `check` was `True`. ADR 0012 named the risk and asked every page to state its rule.
The starter plugin in the documentation stated none, and a page narrowed to one sample type with
`is_instance_of` replaced the visibility rule rather than adding to it. Both served private records
to anyone holding the address.

**Private by default is the principle.** The first thing a developer writes should be the safe
thing, and a page that forgets a rule should fail closed rather than open.

## Consequences

ADR 0012 still holds for everything beyond visibility: each page states the permission and any
narrowing rule it needs, and an additional view inherits nothing from its plugin. Stating the
record's visibility rule on a page is now unnecessary, though harmless.

A page has no way to open a record its reader may not see. A need for one would be a change to who
may see the record, not to the page.
