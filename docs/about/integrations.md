# Integrations

A FairDM portal takes who people are and where they work from the registries research already
trusts, rather than keeping its own version, and opens its own data to any system that wants to
read it.

## ORCID

ORCID is where researchers keep their own identifier and the record that goes with it
{cite:p}`haak2012orcid`, so a portal asks ORCID rather than asking people to type their details
again. People can sign in with their ORCID iD. A portal offers this through ORCID's public API,
whose credentials any ORCID account holder can register for at no cost
{cite:p}`orcid2026publicapi`, so no membership or contract is needed. Signing in this way also
proves that the iD belongs to the person, which is one of the ways they can claim a profile that
already carries it.

Adding someone to a record works the same way. A person can be found in ORCID by name, narrowed
by an organisation on their record if the name is common, or by their iD. Only people whose name
is public on ORCID are offered. The portal then reads the organisations on their ORCID record, past and
present, and offers them as the organisation to name on the credit. ORCID names an
organisation by a ROR ID where it has one, or by a Funder Registry, Ringgold or GRID identifier,
and the portal looks those up in ROR, so that the organisation it records is the same one
another portal would record.

Once a week, every profile with an ORCID iD is checked against ORCID again and its public record
stored with the date it was fetched. The refresh fills in a name that is missing but never
overwrites one that someone has entered, and a profile whose details have been withheld at its
owner's request is never refreshed. The portal only reads from ORCID. It never writes to anyone's
ORCID record.

## ROR

The Research Organization Registry gives every research organisation an identifier and a public
record of its name, location and web domains {cite:p}`lammey2020ror`. Its API needs no
registration {cite:p}`ror2026api`. When someone adds an organisation to a portal, the portal
searches ROR as they type and lists the organisations it doesn't yet hold. Choosing one creates
it from ROR's record, with its ROR ID, name, other names and acronyms, location and website, so
that most organisations in a portal are never typed in by hand. The same weekly refresh keeps each organisation's place up to date from ROR.

ROR also lists the email domains an organisation uses, and a portal puts them to work. A person
who joins an organisation and has a verified email address at one of its domains becomes a
member straight away. Without one, and where the organisation already has people who manage it,
the membership waits for one of them to approve it. The same address lets someone become the
first manager of an organisation that has none.

## Data publishers

A portal has no connection to DataCite and doesn't register DOIs. A dataset reaches DataCite
through a data publisher, which registers the DOI as a DataCite member
{cite:p}`datacite2026membership`. What passes from a portal to a publisher today is a file. The
portal holds a dataset's metadata in the shape the [DataCite Metadata Schema](standards.md)
describes and exports it as DataCite XML, for the publisher to check and register. An addon will
package a dataset and its DataCite XML together, ready to submit *[planned]*. When the publisher
has issued a DOI, it is added to the dataset as an identifier, and from then on the dataset's
citation and page use it.

## Scripts and software

Every system a community already runs can reach a portal through the same
[REST API](features/import-and-export.md) its members use from scripts. The API describes itself
in OpenAPI {cite:p}`openapi2021spec`, so a laboratory system, an analysis notebook or another
database can generate a client for it rather than having one written. It keeps the portal's
access rules, and it can return only what has changed since a client last asked, so another
system can stay in step with a portal without copying everything each time. A community that
needs a connection FairDM doesn't provide builds it on the API, without changing the framework.

## Maps

Maps of where samples were taken are drawn in the reader's browser with MapLibre, an open-source
map library, on tiles from OpenFreeMap. OpenFreeMap serves maps of OpenStreetMap data with no
registration, no API keys and no cookies {cite:p}`openfreemap2026`. A reader's browser fetches
the map from these services when a page shows one. A portal can serve the map library from its
own server instead.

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
