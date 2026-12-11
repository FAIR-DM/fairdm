# Planning notes: Read a record's metadata in other formats

## The prototype

This feature is specified from the prototype on the `prototype-record-formats` branch, recorded in
https://github.com/FAIR-DM/fairdm/issues/847. Its hand-over is `PROTOTYPE.md` at the branch's root,
and this feature is the whole of its "The feature" section, as "The split, as approved" at its end
sets out. Read its files with `git show origin/prototype-record-formats:<path>`. The prototype's
`fairdm/contrib/formats/exporters.py` is evidence of what is needed, not code to copy.

## Built on what exists, not beside it

- `fairdm/contrib/contributors/utils/transforms.py`: the DataCite, schema.org, CSL, ORCID and ROR
  transforms of a person or organization.
- `fairdm/core/project/transforms.py`: a project as DataCite JSON and as schema.org.
- Dataset publishing's `build_metadata` in `fairdm/contrib/import_export/utils.py`, rendering
  `fairdm/core/dataset/templates/publishing/datacite44.xml`. Decided with Sam: the format list is
  the one place a format is built, and dataset publishing's DataCite XML is produced from it.
  https://github.com/FAIR-DM/fairdm/pull/852 (not this feature's) fixes that template's schema
  errors (issue 633). Read it: it may merge before this feature builds.
- The citation addresses, `CitationFile` in `fairdm/core/plugins.py`, serve the three citation
  formats as they are.

## The shared pieces, in the hand-over's words

Answer each by name.

1. **The record's API address, by kind, including sample and measurement types.** Where today:
   `fairdm/contrib/formats/registry.py` `api_detail_url` on the prototype; each overview plugin's
   own `api_url` (`core/sample/plugins.py:181` uses `api:sample-detail`, which matches no route, so
   samples have no API link today). Should become: one method on the record (`get_api_url` in
   `core/abstract.py:96` already exists and is wrong for typed samples and measurements).
2. **Credited contributors as their real class.** Where today: `formats/exporters.py`
   `_real`/`_credits` on the prototype. Should become: the contribution's own accessor. On `main`,
   `Contribution.contributor` already gives the real `Person` or `Organization`, and a project
   credited to both converts to DataCite JSON, so the build uses that accessor as it is and the
   prototype's helpers are not needed. https://github.com/FAIR-DM/fairdm/issues/853 was closed as
   not reproducible. A passing test for a project credited to a person and an organization sits
   uncommitted on the `fix/datacite-credited-project` branch's working tree, and the plan may
   reuse it.
3. **schema.org JSON-LD for the page head.** Where today: `core/dataset/plugins.py`
   `get_schema_org`, `core/project/transforms.py`, `formats/exporters.py` `schema_org` on the
   prototype. Should become: the exporter only. The page head reads the registry's JSON-LD.

Not this feature's: the citation's own format list (`get_citation_formats` in `core/plugins.py`)
and the single copy script shared with the identifier row belong to
https://github.com/FAIR-DM/fairdm/issues/855, which runs after this feature merges. This feature's
viewer carries its own copy for now, as the prototype's does.

## The look: files to port

Port these, never redraw them. The viewer is checked side by side against the prototype at 390 and
1280 pixels wide, signed out and as `regular.user@example.com`, on the screens `PROTOTYPE.md` lists.

| Prototype file | What it carries | Lands in `main` |
|---|---|---|
| `fairdm/templates/cotton/overview/formats.html` | the Metadata button (`c-button`) | the same path, new |
| `fairdm/templates/cotton/overview/formats_dialog.html` | the viewer: `c-modal`, `c-tabs` (boxed), `c-badge`, `c-loading`, `c-alert`, `c-button`, the identifier row's `.ov-id`/`.ov-copy` and the Cite panel's `.ov-cite__text` box | the same path, new |
| `fairdm/static/js/record-formats.js` | viewer behaviour, highlighting, `#metadata-` and `#cite` links, the last format used | the same path, new |
| `fairdm/static/css/fairdm.css`, the "record formats (prototype)" block at its end | the dialog's size, its three states, highlight colours, the phone layout | a block of the same rules at the end of `main`'s `fairdm/static/css/fairdm.css`, named for the viewer |
| `fairdm/templates/overview/page.html` | the Metadata button in the header actions, `<link rel="describedby">` in the head, the script | `main`'s `fairdm/templates/overview/page.html`: the button added **beside** Cite and Share (Cite stays until issue 855), the links and the script added. The prototype's removal of the Cite button and panel is not ported |
| `fairdm/contrib/contributors/templates/contributors/overview/person.html`, `organization.html` | the Metadata button in the header | the same files on `main`, the button added **beside** the "REST API" button, which stays until issue 855 |

Not ported here: the prototype's `cotton/overview/sheet.html` (the "For machines" section's
removal, issue 855) and its raised API rate limit in `config/settings.py`.

## The DataCite schemas in the tests

Sam decided: the tests check DataCite output against DataCite's published kernel-4 XML schema and
JSON schema, stored with the tests, adding `xmlschema` as a dev dependency (`jsonschema` is already
locked). The plan names the kernel version (the current one, which has the `Project` resource
type), where DataCite publishes the JSON schema, and how a person or organization's DataCite JSON
is checked as a creator rather than as a whole resource. Weigh the dependency against
Article VII's preference for the shared toolchain bundle in the plan's Complexity Tracking.

## schema.org for a sample

schema.org has no type for a physical specimen. The prototype made a sample a `Thing` with an
`additionalType`, and noted that a domain vocabulary may serve better. The plan decides.

## IGSN

Sam accepted a sample as DataCite `PhysicalObject`, as IGSN registers samples. IGSN is being
reworked, so this is checked again then. Leave a note in the code where the type is chosen.
