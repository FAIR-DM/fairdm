# FS-007 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/034-record-short-links/planning-notes.md (one-to-one)

Each note keeps its own N-number. The note is answered by name in research.md.

## The portal ID and its permalink

From 034. Suggestions from the maintainer for whoever plans and builds this feature, in his words where he
gave them. Each one is answered by name when the build is researched.

### N1. Look samples and measurements up on the base table

There should be no issue with samples or measurements as long as the lookup is performed on the
base table. django-polymorphic returns the subtype automatically.
