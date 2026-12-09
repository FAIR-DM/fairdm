# Standards

The open standards a FairDM portal follows, so its data can be read beyond the portal. Each
section says what the standard is and what a portal does with it.

## Metadata

### DataCite Metadata Schema

- The schema DataCite uses to describe research outputs, and why it matters for data
  publication.
- Which parts of a portal's records follow it: credits, identifiers, descriptions, dates,
  licences, locations.
- What a portal exports in this schema today, and what is planned. See
  [Publication](features/publication.md).
- *Sources to check:* DataCite Metadata Schema 4.6.

### schema.org

- The vocabulary search engines read.
- Where a portal uses it today, and the planned structured metadata in each record's page.

## Persistent identifiers

### DOI

- For datasets and for literature. A portal records and links DOIs. It does not register them.

### ORCID iD

- For people. Used for sign-in, credit and keeping profiles current.

### ROR

- For organizations.

### IGSN

- For physical samples, now registered as DataCite DOIs.
- *Sources to check:* Klump et al. 2021.

### Other identifiers

- Crossref Funder IDs, Wikidata and the others a record can carry, chosen from a controlled list.

### The portal's own identifiers

- A short, stable identifier and a permanent address for every record.

## Controlled vocabularies

- What a controlled vocabulary is and why shared terms make data comparable.
- The vocabularies a portal uses: description, date and identifier types, contributor roles,
  sample status.
- The vocabularies are published as SKOS, and every term a record stores is the term's
  persistent web address, so anyone reading the data can look the term up.
- New terms reach a portal by importing the vocabulary again, with no new release of FairDM.
- Free keywords alongside vocabulary keywords.

## Licences

- Each dataset names its licence. Creative Commons licences, identified by their SPDX identifier
  in exported metadata.

## Units and uncertainties

- Quantities stored with their units.
- A measurement's result reported with its uncertainty.

## Locations

- Coordinates in WGS 84, stored and queried in a spatial database.

## Citation formats

- How literature references are imported and cited, and which formats are accepted.
- *To check:* the formats the literature package reads and writes.

## Describing the API

- The REST API described in OpenAPI, with interactive documentation in every portal.

## FAIR principles for research software

- FairDM itself as research software: open source, versioned releases, documentation.
- *Sources to check:* Lamprecht et al. 2020; Barker et al. 2022.
