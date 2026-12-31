# ADR 0052 — Withholding a name moves the details out of the profile and leaves a placeholder

**Status:** accepted

## Decision

When a person asks not to be named, a `WithheldProfile` record takes their name, first and last
names, other names, biography, links, image reference, synced registry data and personal
identifiers and affiliations, and the photo file is deleted. The profile row keeps the placeholder
name "Name withheld", and its credits, email and account state stay. Restoring copies the details
back, though not the photo, and refuses when another profile now holds one of the identifiers.
Erasing empties the kept details and clears the email for good, for a person who asks to be
forgotten. No retention period expires them.

A withheld profile is refused by joining and merging, because deleting it would delete the kept
details and joining would copy the placeholder into another person's other names. Duplicate
detection leaves withheld profiles out, since they all share one name, and the registry sync task
re-reads the contributor under a lock and saves nothing when its identifier is gone.

## Why

- Every reader of a person takes the name from the profile row: pages, lists, search, citations and
  their downloads, the API, the DataCite and CSL exports and anything an addon reads. A check in
  each reader leaves the next reader unprotected.
- Changing the row once protects every present and future reader at once.
- The credits stay, so the record's contributions still add up.

## Revisit if

Readers of a person stop taking the name from the profile row, for example if names move behind one
accessor that can apply a rule of its own.
