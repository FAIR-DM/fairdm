# ADR 0051 — The setting-up place holds one element and sits in the dashboard's body

**Status:** superseded by [ADR 0057](0057-the-setting-up-panel-has-a-place-in-each-column.md)

## Decision

`dashboard.setting_up` is a block that is a direct child of `.dash > .ov-body`, before the two
columns. It draws nothing at all, with no wrapper, when a person has nothing left to set up. The
dashboard's grid puts any such child above the columns on a narrow screen and in the first row of
the side column from `lg` up, and changes the grid only when one exists. The place holds one
element: a portal template that keeps the panel with `{{ block.super }}` puts both inside one
element of its own.

This is the one place on the dashboard that does not sit inside a column, and it is the exception
to the rule that a portal can add several elements to a place.

## Why

- A block inside the side column falls below the whole main column on a narrow screen, and the panel
  has to come first there.
- A block that draws a wrapper breaks the rule that an empty place leaves no space.
- With one element, a portal that replaces or empties the place removes the panel at every width.

## Revisit if

The dashboard can order its side column above its main column on a narrow screen. The place can then
move into the side column and hold any number of elements like the others.
