# ADR 0056 — An installed schema package is found through an entry point group

**Status:** accepted

## Decision

A package that holds a community's schema declares itself in the `fairdm.schemas` entry point
group of its `pyproject.toml`, naming its addon package. `fairdm.setup()` reads that group and
loads every package it finds as an addon, after the addons the portal names in `addons=`. A
package that both is named and declares itself is loaded once, where the portal named it. A
portal that wants only what it names sets the environment variable `FAIRDM_DISCOVER_SCHEMAS` to
`false`.

What an addon may rely on is written down once, in `fairdm.conf.contract.ADDON_CONTRACT`: a
list of public modules and the names each one offers. A start-up system check, `fairdm.W900`,
reads every addon `fairdm.setup()` loaded, found or named, and warns for each FairDM name it
imports that the contract does not list.

## Why

A community that packages its schema should not have to ask every receiving portal to edit its
configuration, and a portal's maintainer should be able to refuse a package they did not
choose. An entry point is Python's own way for an installed package to announce itself, it is
read without importing the package, and one switch turns it off.

The contract is a warning because an addon that reaches further still works today. The warning
names the module and the name, so its author can move to a listed name or ask for the name to
be listed.

Loading code from an installed package at start-up is a trust decision. Anyone who can install
a package into the portal's environment could already run code in it, so discovery adds no new
privilege, and that variable is the way to decline it.

## Revisit if

A portal needs to refuse one discovered package and keep the others, or an addon needs more of
FairDM than a stable list can promise.
