# ADR 0059 — The core never imports a contrib app

**Status:** accepted

## Decision

`fairdm.contrib` holds apps that ship with FairDM and are installed in every portal. A contrib app
may import `fairdm.core`. `fairdm.core` never imports a contrib app.

An app that the core cannot run without does not belong in `fairdm.contrib`. It moves up to
`fairdm/`, next to `fairdm.core`, or the core reaches it through a hook the app fills in.

An import-linter contract in `pyproject.toml` holds the rule, and the Code Quality check runs it.
The core's imports of contrib apps that predate the rule are listed in the contract as exceptions,
one app at a time. An exception goes when its app moves or is reached through a hook. None is added.

## Why

**Always installed is not the same as part of the core.** Every contrib app is installed, so an
import from the core into one never fails at runtime and nothing showed the dependency. A contrib
app starts there because it is useful to most portals. One that turns out not to be needed to run a
portal can then move to an addon of its own, and that is only possible while the core does not
import it.

**The other reading was weighed and set aside.** Contrib could mean "removable", with every app
the core uses turned into a plug-in point. Nobody has asked to run FairDM without contributors,
plugins or autocomplete, and inverting each of those is a large change with nothing to show a
portal developer. Moving them up to `fairdm/` names what they already are.

**A rule nothing checks drifts.** The core imported six contrib apps when this was decided, and the
contributors app imported the core back, so the two could only be read and changed together. A
contract in CI fails the pull request that adds a seventh.

## Consequences

Code added to `fairdm.core` that needs a contrib app goes through a hook, or the app moves first.

Moving an app out of `fairdm.contrib` changes its import path, and a portal that imports from it
has to change its imports. Each move is listed in the changelog. The Django app label stays the
same, so migrations and database tables are untouched.
