# Metadata formats

A portal describes its records in formats other systems already read. You never have to write
these descriptions yourself. The portal builds them from what people enter on its forms.

## DataCite

DataCite runs the best-known registry of DOIs for research data. A portal describes each dataset
in the DataCite metadata schema, so a service that registers DOIs can take the description as it
is. The portal itself registers no DOIs. [Publication and DOIs](publication-and-dois.md) explains
where that line sits.

## schema.org

Search engines and data catalogues read schema.org. Every overview page carries a schema.org
description of its record in the page head, which is how a dataset can turn up in a search for
data. Projects, people and organizations can also be exported as schema.org JSON.

## Citations

Every record offers a citation as plain text, BibTeX or RIS. BibTeX and RIS download as files that
reference managers such as Zotero and EndNote open directly.

## Locations

A location is a point in WGS 84, the system GPS uses. The API returns it as a GeoJSON point, which
mapping tools and GIS software read without conversion. [Location records](location-records.md)
explains how a location is kept and who sees it.

## Licences and languages

Licences are named by their SPDX identifiers, such as `CC-BY-4.0`, so a machine can tell exactly
which licence applies. Languages are ISO 639-1 codes.
