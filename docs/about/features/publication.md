# Publication

A FairDM portal makes data public and prepares it for formal publication, and leaves formal
publication itself to the data publishers who already do it.

## Making data public

"Publication" means two different things for research data. A dataset can be made public, so
that anyone can find and read it, or it can be formally published, so that a data publisher
takes responsibility for keeping it and registers a DOI for it. A portal does the first itself.
A dataset is private while its team works on it. Its team can make its description public when
they choose, so it can be found, read and cited, while its samples and measurements stay held
back. Releasing the data itself is a separate step, taken in the portal's administration
interface, so that it is never a single click on the dataset's page. Every dataset names a
licence, and if its team doesn't choose one, the portal's default applies. Its page shows how to
cite it, in DataCite's form, using its address in the portal until it has a DOI
{cite:p}`datacite2024schema`. Each dataset will pass through a checked process on its way from
working state to visible *[planned]*.

While a dataset isn't yet public, the people who manage it see a checklist on its page headed
"Ready to publish?". It lists what a data publisher will need, drawn from
[DataCite's mandatory and recommended properties](../standards.md): an abstract, a description of the methods, at least one credited
creator, a named contact, a licence, the collection period, and samples or measurements in the
dataset, with keywords, related publications and public visibility as recommendations. Items with a
page that fixes them link to it.

## Formal publication

Formal publication belongs to the data publishers and repositories that do it already. DOIs for
research data are registered through DataCite, by its members: institutions that join directly,
consortia that coordinate membership for a group of organisations, and the organisations within
those consortia {cite:p}`datacite2026membership`. DataCite is run as a
membership organisation, and its members' fees sustain its infrastructure
{cite:p}`datacite2026membership`. Data publishers such as PANGAEA review and curate what they
accept and commit to keeping it for the long term {cite:p}`felden2023pangaea`.

FairDM doesn't take any part of that role. A portal doesn't register DOIs, doesn't connect to
DataCite, doesn't review datasets, doesn't promise long-term preservation and sets no
publication standard of its own. What it does is make the step to a publisher as short as
possible. A dataset's metadata is held in the shape DataCite asks for, credits carry the
properties of a DataCite creator, and the readiness checklist shows what is still missing. Once a
publisher has issued a DOI, the dataset records it as one of its identifiers, its citation uses
it, and its page can point to the published record.

## The publication addon

An addon, separate from the core, will prepare a dataset for submission to a data publisher
*[planned]*. It will export the dataset's tables as spreadsheets, a document that sets out its
description and metadata, and a DataCite XML file, ready to hand to whichever publisher its
authors choose. It hands over to
existing publishing services and doesn't replace them. Datasets will also carry versions, so that
a citation points to the exact state of the data that was cited, as comparable repositories
already do *[planned]*.
