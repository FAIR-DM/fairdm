# Publication and DOIs

This page explains what "published" means for a dataset in a FairDM portal, what a portal does and does not do about DOIs, and how a portal describes a dataset in the DataCite metadata schema so that an external service can publish it. It covers the design and its limits. It does not walk through recording an identifier or exporting metadata, which are tasks for the dataset's team and for the portal's developers.

## Two meanings of "published"

The word is used in two senses, and a portal only does one of them.

- **Released inside the portal.** A dataset has a `published` flag, set in the administration interface. It decides whether the samples and measurements held in the dataset may be shown to people outside its team. This is what the portal means by "published" in its listings and in its API.
- **Formally published with a DOI.** A data repository, such as a service that registers DOIs with DataCite, accepts the dataset, assigns it a persistent identifier and commits to keeping it. A FairDM portal does not do this.

The flag is separate from the dataset's visibility, which decides whether its own page can be read. The two flags and the reasons for keeping them apart are explained in [Record access](record-access.md). The flag is set in the administration interface and nowhere a researcher can reach, so that releasing data is never a single click on the dataset page. Putting the control with administrators is deliberate: a control on the researcher's own page is where they would look for it, and that is the argument against placing it there. Every dataset starts unpublished. See [ADR 0014](../../adr/0014-publication-is-a-separate-flag-from-visibility.md).

## What a portal does about DOIs

A FairDM portal does not register or assign DOIs. It does not contact DataCite or any other registration agency. A DOI is an identifier issued by a registry after a repository has accepted the dataset, so a portal can neither create one nor promise that a dataset will receive one.

What a portal does is hold and use a DOI that someone else has issued:

- **A dataset can carry a DOI as one of its identifiers.** The team records it on the dataset's identifiers page. Identifiers of type DOI link to the DOI resolver on the dataset's page.
- **A citation uses the DOI when there is one.** The citation on a dataset's page is written in DataCite's form: creators, year, title, publisher and identifier. The identifier is the DOI link if the dataset has one, and the dataset's own page address if it does not.
- **A dataset can point at its own data publication.** A dataset can name a literature item as its data reference. When it does, the page cites that publication instead of itself, because a published data paper or repository record is the thing to cite.
- **Changing a licence on a dataset that has a DOI triggers a warning in the administration interface.** The metadata held by the registry, such as DataCite or Crossref, may then need updating.

The reason a portal stops here is that formal publication is a commitment by a repository, and a portal is not one. A portal organises data for a research group or community. A repository takes responsibility for preserving a dataset and keeping its identifier resolving over the long term. Treating the two as one would let a portal imply a preservation promise that nobody has made.

## Helping a dataset reach a repository

Because the step to a repository happens elsewhere, the portal helps a team get ready for it, and gives the repository what it needs.

### The readiness checklist

On a dataset's page, people who manage the dataset see a checklist while the dataset is not yet public and published. It is headed "Ready to publish?" and lists what a data repository needs before it can accept the dataset. The list is drawn from DataCite's mandatory and recommended properties and from what a formal submission needs to go in unaided. It marks some items as required and some as recommended.

| Item | Required |
|---|---|
| An abstract describes the data | Yes |
| The methods are described | Yes |
| At least one creator is credited | Yes |
| Someone is named as the contact | Yes |
| A licence is chosen | Yes |
| The dataset holds samples or measurements | Yes |
| The collection period is recorded | Yes |
| Keywords make it findable | No |
| A related publication is linked | No |
| The dataset is public | No |

Items with a page that fixes them link to it.

### Credits in DataCite's shape

A credit on a record carries the properties DataCite defines for a creator or contributor: a name, whether it is a personal or organizational name, given and family names for a person, identifiers with their scheme, and the organization the person was credited from. The reasoning is in [Contributor credit](contributor-credit.md) and [ADR 0030](../../adr/0030-a-credit-carries-what-datacite-asks-of-a-creator.md).

Which credits are creators and which are contributors is decided by the export, not by the credit. The portal's roles are finer than DataCite's contributor types, and a portal can add its own. In the exports a portal ships, a credit with the Creator role becomes a DataCite creator. Any other role becomes a contributor.

A role is written as the DataCite contributor type of the same name, and any role DataCite has no type for becomes "Other". A person who holds several roles that become "Other" is listed once. A portal with its own roles can find that DataCite has no type of the same meaning, so it should decide how those roles map when it exports.

## What the portal can export

There are two ways to get DataCite-shaped metadata out of a portal.

- **A project, dataset, sample or measurement as DataCite JSON or DataCite XML.** The `datacite` and `datacite-xml` formats write the record from one dictionary, so the two carry the same values. They are checked against DataCite's published schemas: kernel 4.7 for the XML, and the 4.3 JSON schema with its lists of allowed values widened to those of 4.7 for the JSON. A person or organization has DataCite JSON only, written as a creator, because DataCite describes them only inside a record.

  Three values come from the record's citation, so the page, the citation and the metadata agree. The creators are the people and organizations the citation names, with their identifiers and affiliations. The publication year is the year the citation gives: for a dataset the Published date, else the Available date, else the year it was added. The publisher is the name of the current site, which is the name saved under Sites in the administration interface. A dataset that cites its own data publication takes the creators, year and publisher of that publication. A sample or measurement whose citation names nobody is credited to its dataset's creators. A record nobody is credited on gives the creator as `(:unav)`, DataCite's value for a required property that is not available.

  The identifier is the DOI recorded on the record's identifiers page, written as `10.1234/example` with the type `DOI`. A record with no DOI has its permalink, written as an address with the type `URL`. Every other identifier the record carries is written as an alternate identifier with its own type. The resource type is `Project` for a project and `Dataset` for a dataset. A sample is a `PhysicalObject` and a measurement a `Dataset`, and each gives its sample type or measurement type as the resource type. A credit with a role other than creator is written as a contributor with that role's contributor type. The dataset's dates use DataCite's own types: published becomes `Issued`, the collection start and end become one `Collected` range, and any type DataCite has no match for becomes `Other`. The Creative Commons 4.0 licences and CC0 are named by their SPDX identifiers, and any other licence is given by its address alone. The dataset's geographic box holds the locations the public may see. No email address and no account detail is written, and a person whose name is withheld is given by the placeholder name.

  `build_metadata` in `fairdm.contrib.import_export.utils` returns a dataset's `datacite-xml` text, and the metadata file in a dataset's download is that text. The shipped URL configuration registers no route to download it, so a portal that wants a download link adds a view that calls the function.
- **Projects as DataCite JSON.** The administration interface for projects has an action that exports the selected projects as DataCite JSON, and another that exports them as JSON. In the DataCite form, the resource type is "Project", a DOI becomes the primary identifier and every other identifier becomes an alternate identifier, and funding is carried as DataCite funding references.

Neither export submits anything. They produce a file for a person or a service to use.

### Where a dataset is on the map

The geographic section of the XML is a single box that holds the locations of the dataset's records. It is the box a visitor would see, whoever asks for the metadata, because published metadata is public. A location the public may not see does not count towards it, and a dataset with nothing a visitor may see located carries no geographic section. The [fields guide](../../portal-developers/guides/fields.md#where-a-measurement-is) explains why a measurement keeps its sample's location private.

## Limits

- A portal does not mint DOIs, check that a DOI resolves, or keep a DOI's registry record up to date.
- The `published` flag is a release decision inside the portal. It does not mean a dataset has been accepted by a repository.
- The XML export is a starting point. It does not fill in every DataCite property, and a repository may ask for more.
- The readiness checklist reports what is present in the portal. It cannot tell you whether a particular repository will accept the dataset.

## Where to go next

- [Datasets](../datasets/datasets.md) and [Identifiers](../editing-a-record/identifiers.md) describe the screens where a team records a DOI.
- [How to export projects as JSON or DataCite JSON](../../administrators/how-to/export-projects.md) covers the project export.
- [REST API](../../framework/reference/rest-api.md) lists how credits and identifiers appear in the API.
