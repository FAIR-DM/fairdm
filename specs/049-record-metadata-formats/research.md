# Research: Read a record's metadata in other formats

The full investigation is written when the feature is built. This file holds, for now, what the
specification assumes already works, checked on `main` before the specification was approved.

## Assumptions checked

Checked on 2026-12-11 against `main` at `3ecdd97a3`, with Django's test client on the test
settings, and by reading the code.

| Assumption | Result |
|---|---|
| A project or dataset's API address answers JSON, `?format=json` too | Holds: 200, `application/json` |
| The API answers a `?format=` key it has no renderer for with "not found" | Holds: 404 |
| The API answers an `Accept` header it cannot meet with "not acceptable" | Holds: 406 for `application/xml` |
| A browser asking the API gets the browsable page | Holds: 200, `text/html` |
| A private dataset answers a stranger "not found" on the API and on its page | Holds: 404 on both |
| A person's API address answers | Holds: 200 at `/api/v1/people/<portal ID>/` |
| A record's page answers `?format=json` and `Accept: application/json` with the page | Holds: 200, `text/html`. This feature changes it to a 303 |
| A record's page sends no `Link` header | Holds |
| A record's citation addresses (`cite/text/` and the rest) answer as a file to save | Holds: `Content-Disposition: attachment`, named after the record |
| `get_api_url` gives a sample or measurement type's API address | **Fails**: `NoReverseMatch` for every registered type, whose routes are `samples-<plural name>-detail` and `measurements-<plural name>-detail`. FR-010 fixes it |
| The sample and measurement overview pages show the record's API address | **Fails**: they reverse `api:sample-detail` and `api:measurement-detail`, which match no route, so `safe_reverse` gives nothing and the fact sheet shows no address. FR-010 fixes it |
| A person or organization has a `get_api_url` | **Fails**: `AttributeError`, contributors do not share the record base class. FR-010 gives them one API address |
| A credited project converts to DataCite | Holds: a project credited to a person and an organization converts, and its contributions give the real `Person` and `Organization`. #853 was closed as not reproducible |
| Project, dataset, person and organization pages carry schema.org in their head | Holds. Sample and measurement pages carry none. FR-018 adds it |
| Dataset publishing's DataCite XML is served at an address | It is not: `MetadataDownloadView` and `DatasetPackageDownloadView` have no route, as `docs/users/explanation/publication-and-dois.md` says. Only `build_metadata` and the data package's `metadata.xml` produce it |
| DataCite's kernel 4.4 has a resource type for a project | **Fails**: `Project` is in the current kernel-4 schema's resource types, not 4.4's. The output targets the current version |
| A withheld name reaches every reader as the placeholder | Holds by design: `Withholding` replaces the name on the profile itself, so every reader, a metadata export included, gives the placeholder |
