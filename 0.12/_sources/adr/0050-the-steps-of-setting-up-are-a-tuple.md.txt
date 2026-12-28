# ADR 0050 — The steps of setting up are a tuple that each feature adds to

**Status:** accepted

## Decision

`fairdm.contrib.onboarding.steps.STEPS` is a tuple of `Step` values in the order a person meets
them. The agreed order of all six steps is your name, where you work, personal identifiers, is this
you, about you and confirm, and the developer reference states it. The feature that builds a step
adds its `Step` to the tuple at its place in that order, in the same change that builds its view.
Nothing else names a step by its position, and no step is listed before its view exists.

## Why

- The run of steps reverses each listed step's address, so a step listed before its view exists
  breaks every page of the steps.
- A registration mechanism would need a second user to justify it. Every later step is built in this
  same package, so the tuple does the same job with less machinery.

## Revisit if

A step is supplied by a package that is not part of the portal, so that steps can no longer be
added by editing the tuple.
