# FS-020 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/011-restful-api/planning-notes.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/029-people-organizations-api/planning-notes.md (all of it)

The maintainer's notes for research and planning, in his words, grouped by topic. Each one was answered by name in [research.md](research.md) when the feature was planned. The old specifications are named by their numbers: 011 (the REST API) and 029 (people, organizations and a record's credits in the API), both now FS-020.

## Reading and writing records

From 011. Suggestions from the maintainer, in his words, given on 2026-10-08 when he approved the audit's
reading. Research answers each one by name before the plan is written.

### orjson as the default renderer

"Investigate orjson as the default json renderer which is far faster than the standard renderer."

## People, organizations and credits

From 029. Suggestions from the maintainer for research and planning, in his words. The plan answers each one
by name.

### Mirror DataCite for credits

"I would just probably try and mirror how DataCite does this, how they list contributors in their
metadata schema. From memory I think that they store first name, last name, probably an ORCID, a
primary affiliation I think in most cases. You can go online and find out what DataCite collects
exactly for these things. In essence, we want our records to be showing contributions that reflect
pretty much or pretty close to the DataCite standards. And we might throw in a few other things
there as well. We probably add in our own role types."

### Credits are for attribution only

"For contributions we don't want to show everything about the contributor. We don't need to show
their bio, we don't need to show their tags and their preferences and their keywords. For
serialising contribution data, we want to focus on what data is required to properly attribute
contributors and their affiliations."

### Lists stay light

"I don't think we should be including the full [profile]. Certainly not in the list views."

### Privacy is a later feature, and nothing private gets out before it

"We can't let any private information get out there. But what is considered private and what is
not considered private probably depends on each user. So we're going to have to raise an issue for
another feature enhancement that allows people to specify what information they're willing to
share through the API." That enhancement is #246.

## Tokens and sessions

From 011.

### Tokens through django-mvp-accounts

"Make sure to update django-mvp-accounts as it now supports token generation via drf rest knox
which will significantly help things."

## Limits, paging and other websites

From 011.

### Limits, access and paging for a small server

"Make sensible decisions on rate limiting, access, pagination, etc. That will benefit users while
being maintainable for a small server setup."
