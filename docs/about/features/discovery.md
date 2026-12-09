# Discovery

Findable is the first of the FAIR principles, and it applies to people browsing a portal as much
as to the software that searches it {cite:p}`wilkinson2016fair`. A FairDM portal makes every
record reachable from lists, search, maps and the links between records, and it never shows
anyone a record they aren't allowed to open.

## Browsing and searching

Projects and datasets each have their own list, and so does every sample and measurement type a
community registers. Each type also has a collection, a single table of all its published
records across the whole portal, so that someone interested in, say, rock samples can see every
one of them regardless of which dataset holds it. The filters on each list are generated from the
fields of the type, so a community's own fields can be filtered on without extra work.

Search covers the whole portal from the header. It finds projects, datasets, samples,
measurements, people, organisations and literature, matching names, portal identifiers and, for
projects and datasets, external identifiers such as DOIs. Dataset searches also match
descriptions and keywords. A record the person searching may not open is neither listed nor
counted. Search today matches text directly and doesn't rank its results. *(Planned)* Search
that ranks results and stays fast as a portal grows, and sorting that works the same way on
every list.

## Place

Samples, measurements and organisations can each carry a location, which the database stores
and queries spatially. Overview pages show records on a map, and a portal can find records
inside an area, within a distance of a point or nearest to one. A location is only ever shown to
someone who may see the record it belongs to, and a measurement with no location of its own
shows its sample's location only to people who may open that sample.

## Links between records

Records in a portal are connected, and the connections are a way of finding things. A sample
links to the measurements made on it and to related samples, such as the core a section was cut
from. A dataset links to the literature it is related to, using DataCite's relation types such
as "is cited by" or "is supplement to" {cite:p}`datacite2024schema`. Every credit links to the
person's or organisation's own page, from which the other records they are credited on can be
browsed. These are the
qualified references to other data that the FAIR principles ask for {cite:p}`wilkinson2016fair`.

## Found by machines

Every record is also reachable through the portal's REST API, under the same access rules as its
pages. [Data import and export](import-and-export.md) describes it. Dataset search engines find
datasets through structured metadata published in web pages, most commonly in the schema.org
vocabulary {cite:p}`brickley2019datasetsearch`. *(Planned)* Each record's page will carry that
metadata, together with listings that crawlers can walk, so that a portal's datasets appear in
dataset search services. *(Planned)* Other portals and services will be able to harvest a
portal's records through the protocols the research data community already uses, rather than by
exporting and importing files by hand.
