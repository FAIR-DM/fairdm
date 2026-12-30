# ADR 0060 — Every record kind's default manager holds what everyone may see

**Status:** accepted. Supersedes [ADR 0018](0018-publication-is-a-queryset-method-not-a-default-manager.md).

## Decision

`Project.objects`, `Dataset.objects`, `Sample.objects` and `Measurement.objects`, and the `objects`
of every registered sample and measurement type, hold only the records anyone may see: public
projects, public datasets, and the samples and measurements whose own dataset is public and
published. `all_objects` holds every row of each kind.

Every surface that asks who may see a record asks one question: `all_objects.visible_to(user)` for
a list, `record.is_visible_to(user)` for one record. A project's visibility has no bearing on its
datasets or their records.

## Why

**The query a developer writes first is the safe one.** With only `Dataset.objects` filtered, a
developer who reached for `Sample.objects` got every private sample, and each page, the API, the
pickers and the site search restated the rule by hand to undo that. Each restatement was a place
for the rule to drift, and the review found several that had.

**One question removes the class of bug, not its instances.** The pages, the plugin check, the API
filter and its object permission, the pickers and the site search each decided visibility their
own way. They now all read `visible_to(user)` or `is_visible_to(user)`, so a change to the rule is
made once.

**The cost ADR 0018 named is paid once, here.** Narrowing the default changes every call site that
read through it, and reverse relations such as `dataset.samples` follow the default manager. Every
call site in FairDM was moved to `all_objects` or kept on `objects` on purpose in the same change.
A portal's own code that needs every row says `all_objects`, as it already did for datasets.

## Consequences

Code that forgets returns too little rather than too much: a team member's own unreleased samples
are missing from a query on `objects`, which shows up in use, where a leak would not.

`visible_to(user)`, `accessible_to(user, level)` and `with_level(user, level)` are called on
`all_objects`, because no queryset method widens a query the default manager has already narrowed.

The REST API's visibility filter decides the four record kinds and lists people and organisations
to everyone. It raises for any other model, so a portal's own endpoint names its own filters rather
than listing every row to every caller.
