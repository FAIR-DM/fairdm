# ADR 0057: The setting-up panel has a place in each column

**Status:** accepted. Supersedes [ADR 0051](0051-the-setting-up-place-holds-one-element.md).

## Decision

The dashboard draws the setting-up panel twice, once at the top of each column:

- `dashboard.setting_up` is the first place of the side column (`.ov-side`).
- `dashboard.setting_up_narrow` is the first place of the wide column (`.ov-main`).

Both are filled alike, and both draw only when the person has something left to set up. The
stylesheet hides the copy that does not fit the screen, so a person sees the panel once at every
width: the narrow copy below `lg`, the side copy from `lg` up. The two copies use different element
ids, and the narrow one ends in `-narrow`.

Nothing sits in the page's body beside the two columns. A place draws no wrapper of its own, so an
empty place leaves no space.

A portal template that replaces or removes the panel fills or empties **both** blocks. One that
fills only `dashboard.setting_up` still shows FairDM's panel below `lg`.

## Why

- A block inside the side column falls below the whole wide column on a narrow screen, and the
  panel has to come first there. A copy at the top of the wide column puts it first without
  moving the side column.
- Each place is a block inside its own column, so the page needs no place that belongs to neither
  column.
- The stylesheet alone decides which copy shows, so nothing in the view depends on the screen's
  width.

## What changed from ADR 0051

ADR 0051 described one place, `dashboard.setting_up`, a direct child of the page's body before the
two columns, holding one element, so that replacing or emptying it removed the panel at every
width. The dashboard no longer has that place. Emptying `dashboard.setting_up` alone now removes the
panel from the side column only.

## Revisit if

The dashboard can order its side column above its wide column on a narrow screen. The panel can then
be drawn once, in the side column, and `dashboard.setting_up_narrow` removed.
