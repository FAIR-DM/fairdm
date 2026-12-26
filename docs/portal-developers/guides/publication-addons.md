# Publication addons

An addon that submits datasets to a data repository can ask FairDM what a dataset still lacks, so a submission never fails at the repository for a gap the portal could have named.

FairDM registers no DOI and contacts no repository. A publication addon does that, and it needs three things from FairDM: the metadata to submit, the list of what a repository requires of it, and a place to keep the DOI the repository returns. This guide builds on the [API guide](the-api.md), which registers metadata formats, and adds a sediment core archive to the sediment portal.

## What an addon reads

A dataset's DataCite metadata is served as JSON, as the `datacite` format, and as XML, as the `datacite-xml` format. Both are written from one dictionary, so they always agree, and an addon reads whichever its repository accepts. An addon outside the portal asks for one at the dataset's API address, as `?format=datacite` or `?format=datacite-xml`. An addon running inside it gets the text from the format's writer, with the request it is working for, because the metadata is written for that request's reader:

```{literalinclude} ../example/sediments/publication.py
:language: python
:caption: sediments/publication.py
:start-at: def served_metadata
:end-before: def gaps_before_submitting
```

## What is reported missing

A publisher's schema lists the elements its repository requires. `what_is_missing()` writes the dataset's metadata in the schema's format, checks each element and returns the ones the dataset lacks, each against the dataset. A dataset that lacks nothing gives an empty list.

The `datacite` schema asks for DataCite's mandatory properties and for what a repository needs to take a dataset without help:

| Element | What is checked |
|---|---|
| `identifier` | An identifier, which is the dataset's address until a DOI is recorded |
| `creators` | At least one creator in the citation |
| `titles` | A title |
| `publisher` | A publisher |
| `publicationYear` | A publication year |
| `resourceType` | A resource type |
| `abstract` | An abstract |
| `methods` | A description of the methods |
| `contact` | A person credited as the contact |
| `rights` | A licence |
| `collected` | A collection period |

The portal shows the dataset's team the same gaps in its "Ready to publish?" checklist, which reads these requirements for the items they share: creators, abstract, methods, contact, licence and collection period. An addon and a person are told the same thing, and an addon that wants the requirements apart from a dataset gets the unmet ones from `unmet(schema, data)`, given the metadata dictionary a format serves. The checklist also asks for samples or measurements and recommends keywords and a related publication, which DataCite does not require, so an addon does not hear of them.

## A schema of your own

A repository with requirements of its own gets a schema of its own, built from the shipped one. The sediment core archive wants to know where the cores were taken as well, and the app registers it from `ready()`, beside the format it registered in the API guide:

```{literalinclude} ../example/sediments/apps.py
:language: python
:caption: sediments/apps.py
```

A `Requirement` is a key, a name for a person and a function that takes the served dictionary and says whether the element is there. A `PublisherSchema` collects them, and its `format_key` names a registered JSON format. `publisher_schemas`, a `SchemaList`, holds the schemas by key, and `what_is_missing()` returns its answers as `MissingElement` objects, each holding the dataset, the schema's key, the element's key and its name. Registering a schema with a key another schema has, or with a format that is not registered or is not JSON, stops the portal at start-up with a message that says why.

The addon asks for what is missing by the schema's key:

```{literalinclude} ../example/sediments/publication.py
:language: python
:caption: sediments/publication.py
:start-at: def gaps_before_submitting
:end-before: def record_doi
```

For a dataset with no abstract and no geographic location it returns `["An abstract", "Where the cores were taken"]`, in the order the schema lists them. A key that no schema has raises a `ValueError` that names the schemas that are registered.

## Where the DOI is kept

The DOI a repository returns is recorded on the dataset's identifiers page, as an identifier of the type DOI. A dataset has at most one of each type, and the same value cannot name two records. Once it is there, the dataset's page links it, its citation points at it and its DataCite metadata uses it as the identifier in place of the address. An addon records it as a person would:

```{literalinclude} ../example/sediments/publication.py
:language: python
:caption: sediments/publication.py
:start-at: def record_doi
```

The function returns the DOI the way DataCite writes it, such as `10.1234/example`, without the `https://doi.org/` a person may have typed in front.
