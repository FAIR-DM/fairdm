# ADR 0061 — Publishing a dataset makes it public

**Status:** accepted. Supersedes in part [ADR 0014](0014-publication-is-a-separate-flag-from-visibility.md).

## Decision

Saving a dataset as published sets its visibility to public, and a published dataset can't be made
private again: its details page, the API and the administration interface refuse the change with
the reason. Only a granted takedown request unpublishes it. The two remain separate fields, and a
dataset published before this rule may still be private, so code that decides what may be shown
checks both.

## Why

**A published dataset is a citable record.** Its identifier is registered and cited, and a citation
that leads to a page nobody may open is a broken promise to the reader. ADR 0014 let the two vary
independently, and the one state that combination added, published and private, served no case:
an embargo is kept by leaving the dataset unpublished.

**One combination fewer means one rule fewer.** A sample or measurement is visible to everyone
once its own dataset is public and published. With publishing implying public, the published,
private dataset no longer arises, and no page has to decide what to show for it.

## Consequences

- `Dataset.save()` sets `visibility` when `published` changes to true. A queryset `update()`,
  `bulk_update()` or raw SQL skips `save()`, so setting `published` that way leaves the visibility
  as it was. Publish a dataset through `save()`.
- `Dataset.clean()` and the API serializer refuse a published dataset made private.
- Rows published before the rule keep their visibility; nothing migrates them.
