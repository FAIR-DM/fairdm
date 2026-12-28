# Standards

A FairDM portal describes its data with open, widely used standards, so that software and
services that have never seen the portal can still find, read and reuse what it holds.

Standards are what let data outlive the system it was entered in. A record described in a shared
schema, with shared identifiers and shared terms, can be read by software written without any
knowledge of the portal, and moved to another system without being rewritten. The FAIR
principles ask for this directly. They call for metadata in a formal, shared language, for
vocabularies that are themselves FAIR, and for data that meets the standards of its community
{cite:p}`wilkinson2016fair`.

## Metadata

The DataCite Metadata Schema is the most widely used description of research datasets. It sets
out what a dataset's metadata should hold so that the dataset can be identified, cited and found,
and it is the schema data publishers use when they register DOIs
{cite:p}`datacite2024schema`. FairDM follows it closely. A dataset's descriptions, dates,
identifiers, licence and relations to literature use DataCite's types. Every credit carries the
properties DataCite defines for a creator or contributor, and a project's funding takes the shape
of a DataCite funding reference. A dataset can be exported as DataCite XML, written against
version 4.4 of the schema, and projects as DataCite JSON. The dataset export doesn't yet fill in
every property. As part of the work on [formal publication](features/publication.md), it will
become complete enough to hand to a data publisher unaided *[planned]*.

Search engines read a different vocabulary. Schema.org is a shared vocabulary for structured data
in web pages, created by the major search engines {cite:p}`guha2016schemaorg`, and dataset
search services find datasets through the schema.org metadata embedded in the pages that
describe them {cite:p}`brickley2019datasetsearch`. FairDM already describes people and
organisations in schema.org JSON-LD. Every record's page will carry the same kind of metadata,
so that a portal's datasets can be found through dataset search services *[planned]*.

## Persistent identifiers

A persistent identifier names one thing, permanently, and can be resolved to find out about it.
The first of the FAIR principles asks that data carry one {cite:p}`wilkinson2016fair`. A FairDM
record can carry identifiers issued elsewhere, each with its type taken from a controlled list.
Datasets and publications are identified by DOIs, and physical samples by IGSNs, which since
IGSN's partnership with DataCite are themselves registered as DataCite DOIs
{cite:p}`klump2021igsn`. People are identified by ORCID iDs {cite:p}`haak2012orcid`, along with
ISNI and ResearcherID where they have them, and organisations by ROR IDs
{cite:p}`lammey2020ror`, Crossref Funder IDs or Wikidata entries. A DOI or IGSN on a record links
straight to its resolver. A portal records and links these identifiers but never issues them.
That is done by the registries that own them.

Every record also has a short identifier of its own, starting with a letter that says what kind
of record it is: `p` for a project, `d` for a dataset, `s` for a sample and `m` for a
measurement. It gives the record an address in the portal and is how the API refers to it, but it
is deliberately not the database's key, and until a dataset is published its identifiers are
treated as provisional. The same physical sample, or the same field site, may be described in two
portals by people who don't know of each other. Where both records carry the same IGSN, they can
be recognised as one, merged, and given a single identifier that holds in both portals *[planned]*.
That is the reason a record's own identifier is kept free to change. It is not a global persistent identifier in the sense the FAIR
principles mean, and doesn't replace one.

## Controlled vocabularies

A controlled vocabulary fixes the terms a field may use, so that the same word means the same
thing in every record and every portal. The second interoperability principle asks for
vocabularies that are themselves FAIR {cite:p}`wilkinson2016fair`. FairDM's vocabularies cover
contributor roles, the types of description, date and identifier a record can carry, the types of
organisation, the status of projects and samples, and the relations between samples and between
records and literature. Each is published as a concept scheme in SKOS, the W3C standard for
representing vocabularies on the web {cite:p}`w3c2009skos`. They are released as Turtle, RDF/XML,
JSON-LD and N-Triples under the Creative Commons Attribution 4.0 licence.

Every term has its own persistent web address, and that address is what a portal stores. Anyone
reading a record, or the database behind it, can follow a value to find its label and
definition, and translations of a term are labels on the same address, so they never change what
was stored. Where an established vocabulary already publishes the same concept, the term links
to it, as the identifier types do to the DataCite ontology. New or corrected terms reach a
portal when it imports the vocabularies again, with no new release of FairDM. Keywords work the
same way, drawn from controlled vocabularies, with free tags alongside them for words a
vocabulary doesn't hold.

## Licences, dates and locations

Every dataset names its licence, from the Creative Commons licences and the CC0 public
domain dedication, and portals that don't choose otherwise default to CC BY 4.0. In DataCite
exports the licence carries its SPDX identifier, the standard short name that software uses to
recognise a licence.

Dates are written in the forms of ISO 8601 {cite:p}`iso2019dates`. A date can be partial, a year
or a year and month, because research records often know no more than that, and it is stored as
exactly what is known rather than padded to a false day. Locations are points in WGS 84, the
coordinate system of GPS, held in a spatial database with an elevation in metres and an
uncertainty in metres where they are known. Quantities can be stored with their units, so that
values recorded in different units can be compared and converted, and a measurement records its
uncertainty beside its value.

## Citations

A dataset's page shows how to cite it, in the form DataCite recommends: its creators, the year,
the title, the publisher and an identifier {cite:p}`datacite2024schema`. Published literature
linked to records can be imported from BibTeX and RIS files, the formats reference managers
export, and is held in the data model of the Citation Style Language, which reference managers
and citation processors share.

## Web standards

A portal's REST API speaks JSON over standard HTTP and describes itself in OpenAPI 3
{cite:p}`openapi2021spec`, the most widely used format for describing web APIs, so tools can
generate clients and documentation from it. People can sign in with ORCID through its standard
OAuth 2.0 sign-in, and scripts use tokens.

## Accessibility and language

The Web Content Accessibility Guidelines (WCAG) set out what makes a web page usable by people
with disabilities, from text alternatives and keyboard operation to colour contrast and readable
structure {cite:p}`w3c2024wcag22`. Many of the organisations that run research data portals are
required to meet them. In the European Union, the Web Accessibility Directive obliges the
websites of public sector bodies, a category that takes in many universities and research
institutes, to be accessible and to publish a statement of where they fall short
{cite:p}`eu2016wad`. FairDM aims for as much accessibility as it can achieve and treats any step
backwards as a bug. Much of this comes from django-mvp, the application shell that draws every
page, whose components render semantic HTML, can be operated from the keyboard and carry the
ARIA attributes that assistive technology needs. A region that scrolls on its own, such as a
wide table, can be reached by keyboard and is announced by name to screen readers. No framework
can promise that every portal built on it is fully accessible, since a portal's own pages,
content and colours are its own, but each starts from a base designed and tested with
accessibility in mind.

FairDM is also written to be translated. Its development rules require every piece of interface
text to be marked for translation with Django's standard translation system, and some of the
text a portal's administrators enter, such as the portal's name, can already be held in several
languages. The translations themselves will follow the 1.0 release, once the framework's text
has settled, and will bring the interface in contributors' own languages with their regional
conventions for dates and numbers *[planned]*.

## Research software

FairDM holds itself to the FAIR principles for research software {cite:p}`barker2022fair4rs`.
Its source code is public and [openly licensed](features/open-source.md), every release is
published on the Python Package Index, and its versions follow Semantic Versioning, under which,
from version 1.0 onwards, a change that could break a portal only arrives in a new major version
{cite:p}`preston2013semver`.
Every release is recorded in a changelog, and the reasoning behind its design decisions is kept
in published decision records.
