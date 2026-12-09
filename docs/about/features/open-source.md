# Open source

FairDM is free and open source, and so is everything it is built on, so any research community
can run, study, change and share it without asking anyone's permission or paying a fee.

## An open licence

FairDM is published under the MIT licence, one of the most permissive open-source licences in
use. Anyone may use it, copy it, change it and pass it on, for any purpose, including in
commercial settings, as long as the copyright notice travels with it. It meets the Open Source
Definition, which requires, among other things, that a licence allow free redistribution, give
access to the source code and permit modified versions {cite:p}`osi2024definition`. Its source
code is public, and every release is published on the Python Package Index.

This matters for research infrastructure in a way it may not for other software. A research
community that builds its portal on FairDM owns that portal and its code outright. It can host
the portal wherever it chooses, adapt any part of it, and keep running it if FairDM's own
development ever stops, because nothing in the licence ties it to the people who wrote it. The
FAIR principles for research software ask that software carry a clear and accessible licence
{cite:p}`barker2022fair4rs`, and a framework meant to support FAIR data should meet the same
standard it asks of the data. A licence for the software is separate from the licence for the
data, which each dataset in a portal names for itself.

## Open foundations

An open licence on the framework would mean little if it depended on closed software, so FairDM
is built only on open software. Every Python package it depends on is published under an open
licence, almost all of them permissive licences such as MIT, BSD and Apache 2.0. Many of those
packages were written alongside FairDM and share its MIT licence, among them django-mvp, which
draws the interface, django-controlled-vocabularies, django-literature and
django-content-license. The tools underneath are open too: Python under the Python Software
Foundation licence, Django and Celery under the BSD licence, PostgreSQL under its own permissive
licence and PostGIS under the GNU GPL. The
interface uses Tailwind CSS and daisyUI, both under the MIT licence, htmx under the Zero-Clause
BSD licence, MapLibre for maps under the BSD licence and Apache ECharts for charts under the
Apache 2.0 licence.

A portal also needs a Redis-compatible server for its cache and its task queue. Redis 8 and later
can be used under the GNU AGPL, an open-source licence, while the 7.4 series was released under
licences that are not {cite:p}`redis2026licenses`. Valkey, a community-maintained fork of Redis,
is available under the BSD licence. A portal that wants every part of its stack to be open source
runs one of these.
