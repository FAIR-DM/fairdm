# Attribution

Every record in a FairDM portal says who made it, in what role and for which organisation. That
record of credit is part of the data, not an afterthought, and it is designed to travel: to the
dataset's citation, to the metadata handed to a data publisher and to the identifiers people and
institutions use everywhere else.

## Why credit matters

Credit is one of the conditions researchers set for sharing their data, alongside control over
when it is released {cite:p}`tenopir2011sharing,wallis2013share`. The Joint Declaration of Data
Citation Principles asks that data be cited with the same importance as a publication
{cite:p}`datacitation2014`, and work on contributor roles has argued that a list of authors says
too little about who actually did what. That work led to the CRediT taxonomy, which records each
contributor's specific role in a piece of research {cite:p}`allen2014credit,brand2015beyond`. Much of
the work behind a dataset, such as fieldwork, sample preparation, curation and data management,
never appears in a publication's author list. A portal that records it makes that work visible.

Organisations need credit too. Universities, institutes and funders support the work behind
every dataset, and they need to show what their staff and their funding produced. A FairDM
portal credits organisations in their own right, alongside people, and records the funding of a
project in the shape DataCite uses for funding references {cite:p}`datacite2024schema`.

## How credit is recorded

A person or organisation is attached to a record through a credit. A credit names the
contributor, the roles they held, and, for a person, the organisation they were working for at
the time. Roles come from a controlled vocabulary of contribution roles, such as creator, data
collector, data curator, project leader or supervisor, so that two portals mean the same thing by
the same word. A contributor appears on a record once, with all their roles gathered on one
credit. People and organisations are separate kinds of contributor, and organisations can belong
to other organisations, such as a department within a university.

The organisation on a credit is fixed when the credit is made. A person's profile records where
they work now, but a dataset collected at one institute stays credited to that institute after
its author moves to another, and nothing changes on a record without someone editing it. Each
credit carries the properties DataCite defines for a creator or contributor: a name, whether it
is a personal or organisational name, given and family names, identifiers with their scheme,
and the affiliation {cite:p}`datacite2024schema`. Credits can therefore be handed to a data
publisher without being rewritten.

## Identifiers that follow people and institutions

Names are ambiguous and change. Persistent identifiers solve this. ORCID gives each researcher
an identifier that stays with them across institutions and name changes
{cite:p}`haak2012orcid`, and the Research Organization Registry does the same for institutions
{cite:p}`lammey2020ror`. A FairDM portal uses both. People can sign in with their ORCID iD and
be added to a record from ORCID, and organisations are found in the ROR registry when they are
added. Profiles are kept current from ORCID and ROR, so a portal's record of a person or an
institution doesn't fall behind the source. Organisations can carry other identifiers too, such
as a Crossref Funder ID or a Wikidata entry.

## Credit for people without an account

A community's data is often older than its portal, and many of the people credited on it will
never sign in. A portal can credit anyone, whether or not they have an account, and keeps a
profile for each of them. When one of them joins, they can claim their profile, and the credits
that were already recorded become theirs. A claim needs proof, such as signing in with the ORCID
iD on the profile, confirming its email address or answering an invitation sent to it. Where
the same person has ended up with two profiles, a Community Manager can merge them, and every
credit is kept.

## Citing a dataset

Each dataset's page shows how to cite it, in DataCite's form: its creators, the year, the title,
the publisher and an identifier {cite:p}`datacite2024schema`. The identifier is the dataset's
DOI once it has one, and its permanent address in the portal until then. A dataset that has been
described in a data paper or published in a repository can point to that publication, and its
page then cites the publication instead. [Publication](publication.md) describes how a dataset
reaches a data publisher.
