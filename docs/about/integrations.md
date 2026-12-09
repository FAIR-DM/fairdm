# Integrations

A FairDM portal draws on the registries and services that research already relies on, and uses
them with care, so that many portals running at once never become a burden on them.

## Using services responsibly

The services a portal draws on are shared by the whole research community, and most of them are
free to use. ROR, for example, asks nothing of the people who use
its API beyond staying within a limit on how many requests come from one address
{cite:p}`ror2026api`. A single portal asking about every person and organisation each time a
page is drawn would be wasteful. A hundred portals doing it at once would weigh on services that
everyone else depends on as well.

A FairDM portal therefore keeps its own copy of what it learns. When a person or organisation is
added from a registry, the portal stores the registry's record in its own database, and its
pages, search and exports work from that copy. Once a record is stored, the registry is asked
about it again only on a schedule, at a limited rate, and when a service asks for a pause, the portal waits as long as the service
asks before it tries again. Answers to searches are kept for a few minutes, so a repeated search
asks the registry once, and each person can only search the registries so many times a minute.
The portal reads a service in the ways its terms allow and stores what those terms let it keep.

## ORCID

ORCID is where researchers keep their own identifier and the record that goes with it
{cite:p}`haak2012orcid`. People can sign in to a portal with their ORCID iD. A portal offers
this through ORCID's public API, whose credentials any ORCID account holder can register for at
no cost {cite:p}`orcid2026publicapi`, so no membership or contract is needed. Signing in this
way also proves that the iD belongs to the person, which is one of the ways they can claim a
profile that already carries it.

Adding someone to a record draws on ORCID too. A person can be found in ORCID by name, narrowed
by an organisation on their record if the name is common, or by their iD. Only people whose name
is public on ORCID are offered. The portal then reads the organisations on their ORCID record,
past and present, and offers them as the organisation to name on the credit. ORCID names an
organisation by a ROR ID where it has one, or by a Funder Registry, Ringgold or GRID identifier,
and the portal looks those up in ROR, so that the organisation it records is the same one
another portal would record.

Once a week, the portal checks the profiles it holds against ORCID again and stores the latest
public record with the date it was fetched. The refresh fills in a name that is missing but never
overwrites one that someone has entered, and a profile whose details have been withheld at its
owner's request is never refreshed. The portal only reads from ORCID. It never writes to anyone's
ORCID record.

## ROR

The Research Organization Registry gives every research organisation an identifier and a public
record of its name, location and web domains {cite:p}`lammey2020ror`. When someone adds an
organisation to a portal, the portal searches ROR as they type and lists the organisations it
doesn't yet hold. Choosing one creates it from ROR's record, with its ROR ID, name, other names
and acronyms, location and website, so that most organisations in a portal are never typed in by
hand. The same weekly refresh keeps each organisation's location up to date.

ROR also lists the email domains an organisation uses, and a portal puts them to work. A person
who joins an organisation and has a verified email address at one of its domains becomes a
member straight away. Without one, and where the organisation already has people who manage it,
the membership waits for one of them to approve it. The same address lets someone become the
first manager of an organisation that has none.

## DataCite

FairDM doesn't register DOIs and doesn't submit datasets to DataCite. DOIs are registered by
DataCite's members, the data publishers, institutions and consortia that hold an agreement with
it {cite:p}`datacite2026membership`, and a researcher chooses which of them to publish with.
What a portal does is prepare a dataset so that it can go to any of them.

An addon will export a dataset in the forms a data publisher works with *[planned]*. A
researcher who wants to publish a dataset will receive every table of samples and measurements
in it as spreadsheets, a document that sets out its description, methods, key dates, references,
links and the rest of its metadata, and a metadata file in DataCite XML, ready to submit to the
DataCite member of their choice. The export a dataset already has in DataCite XML will move into
this addon. The addon will write standard DataCite XML in more than one version of the schema,
to suit different publishers.

FairDM directs no one to a particular publisher. A portal may, since many communities have a
publisher they prefer, and a portal can send its members there. If that publisher needs its XML
in a form of its own, the portal will be able to supply its own template for the file
*[planned]*.

## Scripts and software

Every system a community already runs can reach a portal through the same
[REST API](features/import-and-export.md) its members use from scripts. The API describes itself
in OpenAPI {cite:p}`openapi2021spec`, so a laboratory system, an analysis notebook or another
database can generate a client for it rather than having one written. It keeps the portal's
access rules, and it can return only what has changed since a client last asked, so another
system can stay in step with a portal without copying everything each time. A community that
needs a connection FairDM doesn't provide builds it on the API, without changing the framework.
Once the API is stable, a Python package will let scripts work with any FairDM portal in the
same way *[planned]*.

## Geographic data

Locations are stored the way geographic information systems expect them. A sample's location is
a point in WGS 84, the coordinate system of GPS, held in a spatial database, with its elevation
and uncertainty in metres where they are known. The API gives each location as a GeoJSON point
{cite:p}`butler2016geojson`, the open format for geographic data that most GIS software reads,
and spreadsheet exports give latitude and longitude in decimal degrees. Exports in formats that
GIS software can open directly, with the locations of a dataset's samples ready to map, will
follow *[planned]*.

A FairDM portal is not a place to store or share geographic files. It holds research data and
its metadata, and a location is one property of the records that need one, such as a sample
taken in the field. The only geographic form a portal stores is a point. It doesn't hold raster
images, lines, areas or collections of features, and support for them won't be added. Many
other tools exist to create maps and geographic files and to publish them online, each with its
own strengths, and FairDM doesn't compete with them. Their aims are different. A file deposited
with a general service is usually checked, at most, for whether it opens and is in the format
it claims to be, while a portal's records are entered field by field against a data model its
community has agreed, and each value is checked against what the model allows. Locations are
stored in standard form so that this data can be used in GIS software alongside the files those
other tools provide.

## Other FairDM portals

Every FairDM portal shares the same core records, the same controlled vocabularies and the same
identifiers for people and organisations, so records from two portals already mean the same
thing by the same words. Portals will be able to find and reuse each other's records through
the harvesting protocols that research data repositories already use to share metadata
*[planned]*.

## Wider research infrastructure

A portal also has a place among the services that research data infrastructure already runs,
although it exchanges nothing with them automatically. A portal that makes its data public can
be suggested for re3data, the registry researchers, funders and publishers use to find a
repository for their field {cite:p}`re3data2026about`, and its entry there can say which
standards it follows. Programmes such as NFDI in Germany and the European Open Science Cloud
connect services that communities already run, and these are only two examples among many
{cite:p}`hartl2021nfdi,budroni2019eosc`. A community's portal can take its place among them on
the same terms as any other domain resource, and its open standards and documented API make it
easier to connect.
