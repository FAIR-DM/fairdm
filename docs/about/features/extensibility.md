# Extensibility

FairDM keeps its core small and grows through extensions. A capability that every portal needs
belongs in the framework. One that only some portals need belongs in an addon or in the portal's
own code, and a portal adds it without changing FairDM itself.

## Addons and plugins

An addon is a Python package that adds apps, settings or middleware to any portal that names
it. When several portals need the same setup, such as a connection to an outside service, it is
written once as an addon and each portal enables it with one line of configuration. Capabilities
FairDM leaves out of its core, such as the planned addon for formal publication described in
[Publication](publication.md), are built this way. A community's sample and measurement types
are ordinary Python code too, so they can already be packaged and installed in another portal.
*(Planned)* Installing such a package will be all a receiving portal has to do, so that
communities working on similar material can share one data model and the portals built on it can
read each other's records.

A plugin adds a page to a kind of record. Registering one gives it an address under the record,
an entry in the record's tabs and the record itself to work with, and a plugin can be limited to
the people who should see it. A community could add an analysis page to every dataset, for
example, or a page that plots a sample's measurements. Plugins attach today to the core record
types. *(Planned)* Plugins that attach to any type a portal or an addon registers.

## Changing the defaults

Everything FairDM generates for a type can be replaced, one piece at a time: its form, its
filters, its table, its overview page, its API fields and its administration pages. Beyond the
types, a portal can change its theme, the sections of its home page and its entrance pages,
override any of FairDM's settings and define portal roles of its own. None of this is required.
A portal starts with the defaults and replaces only what doesn't fit its community, so the
effort it spends grows with what it actually needs.
