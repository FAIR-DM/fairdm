# CONTEXT.md — domain glossary

The vocabulary this codebase speaks. Use these terms, with these meanings, in issues, commit
messages, test names, specs and code. Where a term has a tempting synonym, the synonym to avoid
is named so that it does not creep back in.

Definitions here describe the code as it stands, not as it is planned to be.

## Core data model

### Project

The outermost container. A research initiative, grant or collaboration that groups related
datasets. Its schema is fixed, and portals do not extend it. In practice it is an administrative
grouping rather than a scientific one.

Implemented by `Project` in `fairdm/core/project/models.py`.

### Dataset

The unit of citation and distribution, aligned with DataCite. A discrete body of research data
(samples plus measurements) that can be formally published and attributed. Where one dataset ends
and the next begins is the research team's decision, not the framework's: they may split by
location, time, sample type, or any combination.

A dataset has a visibility of its own, which alone decides who may open it. Its project's
visibility has no bearing: a public dataset in a private project opens to everyone. A team keeps a
dataset private, for instance under embargo, by making the dataset private.

Implemented by `Dataset` in `fairdm/core/dataset/models.py`.

### Sample

The polymorphic base class every sample type inherits from. Portals define their own sample types
by subclassing it and registering them. `Sample` cannot be created at all — through the ORM, a
form, the admin, or a factory; every route refuses it. It is the shared schema, not a specimen.

Avoid "Base Sample" as a term. Earlier notes proposed renaming the class `BaseSample`; that rename
never happened, and the class is `Sample` in `fairdm/core/sample/models.py`.

### Measurement

A result or observation made on a sample. Also polymorphic, so portals define their own
measurement types. A measurement always references a sample, but may belong to a different dataset
than that sample does, which is what makes multi-team workflows possible.

Implemented by `Measurement` in `fairdm/core/measurement/models.py`.

### Location

Where a sample or a measurement is on the Earth: a point in WGS 84, an optional elevation in metres
above mean sea level and an optional uncertainty in metres. It is three fields on the one record
that holds it (`location`, `location_elevation` and `location_uncertainty`) and is never shared
between records. An organization holds a plain point and a person holds none.

Avoid "Point" for a model: there is no `Point` model, and a point is the value of the `location`
field. Avoid "coordinates" for the stored value, which is always WGS 84, as it was typed.

Declared on `Sample` and `Measurement` in `fairdm/core/sample/models.py` and
`fairdm/core/measurement/models.py`, with the input, lookups and import columns in
`fairdm/location/`.

### Table schema

The columns of the file that imports and exports a sample or measurement type, in the order a file
has them, worked out from the type's model and its configuration each time they are asked for.
Nothing is stored, and no stored record changes the result. It can describe itself as a
Frictionless Table Schema, which the portal publishes at `table-schemas/<name>/`.

Avoid "template" for the schema: the template is the empty file a person downloads.

Implemented by `TableSchema` and `build_table_schema` in `fairdm/contrib/import_export/schema.py`,
and offered as `ModelConfiguration.get_table_schema()`.

### Column

One column of a table schema: its heading, its kind, whether a new record needs a value, and the
unit, limits, allowed values and example that go with it. Its role says what it is for. The portal ID
finds a record, the Local ID matches one, and an export-only column is written but never read.

Implemented by `Column` in `fairdm/contrib/import_export/schema.py`.

### Import

One file of one sample or measurement type uploaded into one dataset, from the upload until it is
imported, undone, discarded or fails. It is checked before anything is written, and it can be
undone for as long as none of the records it touched has changed. A person needs the dataset's
`import_data` permission.

Avoid "upload" for the whole process and "job" for it in prose: `ImportJob` is the class.

Implemented by `ImportJob` and `ImportRow` in `fairdm/contrib/import_export/models.py`, run by
`ImportRun` in `fairdm/contrib/import_export/runner.py` and undone by `ImportUndo` in
`fairdm/contrib/import_export/undo.py`.

### Import definition

The name of a kind of file, the sample or measurement model its rows fill and the formats it is
offered in. FairDM makes one for every registered type, named after the model in lower case. A portal
adds its own with `register`.

Implemented by `ImportDefinition` in `fairdm/contrib/import_export/definitions.py`.

### Local ID

The creator's own identifier for a sample or a measurement within its dataset. Nothing makes it
unique, so a Local ID held by several records finds none of them. A file's row finds its record
by its portal ID first and by its Local ID in the dataset when it has none. It is not the portal
ID, which the portal gives and never changes.

Avoid "name" for it: a name never finds a record.

Declared as `local_id` on `Sample` and `Measurement`.

### Export

The file a person downloads from the Export menu of a records table: the table's rows, or every row
of the table, as CSV, Excel, OpenDocument, TSV or JSON, with the columns of the type's table schema
and the portal ID first. Rows are in record order, never the table's sort.

Avoid "download" for the feature and "report" for the file.

Implemented by `TableExport` in `fairdm/contrib/import_export/exports.py` and `RecordExportMixin` in
`fairdm/contrib/import_export/mixins.py`. The menu is `<c-import.export-menu>`.

### Column guide

The page section that explains a table schema to the person filling in a file: one table for each
group of columns, giving each column's heading, what it holds, how to write it and an example. It
is drawn from the schema and never written by hand.

Drawn by `<c-import.guide>` in `fairdm/templates/cotton/import/guide.html`.

### Spatial coverage

The smallest box, in WGS 84 degrees, that holds the locations of a dataset's or a project's samples
and measurements the viewer may open. A box across the 180th meridian has its western bound east of
its eastern one, as DataCite writes it. It is `None` when nothing is located. A measurement counts
at its effective location, so one placed only by a sample the viewer may not open adds nothing.

Avoid "bounding box" for the stored value of a dataset: nothing stores it, and it differs by viewer.

Implemented by `spatial_coverage` in `fairdm/location/coverage.py`, and offered as
`Dataset.spatial_coverage(user)` and `Project.spatial_coverage(user)`.

### Portal ID

The identifier every project, dataset, sample, measurement and contributor receives when it is
created: one letter for the kind of record (`p`, `d`, `s`, `m` or `c`) followed by 22 characters.
It is the record's `uuid` field, it never changes and it is unique across a portal. A portal ID
is not a DOI or an IGSN, which an outside service issues and which outlive the portal.

### Permalink

A record's address built from its portal ID alone: the portal's root followed by the portal ID,
such as `/p3xK...Wq/`. It answers with a temporary redirect to the record's overview page, so it
keeps working when the pages of a kind of record move. It looks nothing up, so the overview page
decides who may open the record. Built by `get_permalink` in `fairdm/views/permalink.py`.

### Contributor, Person, Organization

`Contributor` is the polymorphic base for everyone credited on FairDM content, with two concrete
subclasses: `Person` and `Organization`. It holds publicly visible attribution information,
following the DataCite contributor schema.

There is no separate "contributor profile" entity. A profile is the public-facing view of a
`Person` or `Organization` record, not a record of its own.

`Person` also subclasses Django's `AbstractUser`, so one model covers both the credited individual
and the portal account.

### Contribution

The link between a contributor and a specific project, dataset, sample or measurement. There is one
row per contributor per object, enforced by a uniqueness constraint on content type, object id and
contributor. Roles accumulate on that single row rather than producing duplicates.

A contribution carries a **level** for a person, which is what they may do on that record. There
are three, and each includes the one before it: **view** opens the record, even while it is
private; **edit** also changes the record and the data in it; **manage** also changes its
contributors and their levels, changes its visibility and deletes it. A new person starts at view.
`RecordLevelBackend` answers every permission question about a project, dataset, sample or
measurement from these levels, and permissions stored in django-guardian for them grant nothing.
The level is empty for an organization, which holds no access. A level on a project applies to its datasets, and a
level on a dataset applies to its samples and measurements, so rights flow from the record above
to the records beneath it and never the other way. Where a person holds a level on a record and
another from above, the higher applies. A contribution role carries no level and changes none.

A contribution carries the organization a person is credited from on that record, or none. It is
chosen when the person is added, defaults to their primary affiliation, and is kept with the record:
a later change to the person's affiliations does not change it. The organization is listed on the
record once, as its own contribution.

### Collaborator

Another contributor credited on the same project, dataset, sample or measurement as a given
contributor. Collaborators are ranked by how many records they share with that contributor, and
only records the viewer may open count: someone who shares nothing but a private record is not a
collaborator on a profile page. A collaborator may be a person or an organization.

Implemented by `Contributor.get_collaborators()` in `fairdm/contributors/models.py`.

### Profile maintainer

Whoever may edit a profile in the portal. For a person it is that person, and any person holding the
Community Manager role, except for a superuser, another holder of a shipped role or themselves. For
an organization it is its owner and administrators with a current affiliation, and any Community
Manager. A superuser and the other portal roles are not profile maintainers.

Implemented by `Contributor.is_editable_by()` in `fairdm/contributors/models.py`.

### Member

A person with a verified affiliation to an organization that has not ended. A pending request and a
former member are not members. Owner and administrator are kinds of member.

Implemented by the `Affiliation` model: a type of member or above, with no end date.

## People, in three contexts

These are not three roles. They are three contexts in which the same `Person` record is discussed,
and conflating them is the most common source of confusion in this domain.

- **Person** — the record itself. Exists for attribution whether or not anyone ever logs in.
- **Portal user** — a person with an account on a running portal. May never have contributed data.
- **Contributor** — a person linked to a specific object through a `Contribution`. May never log in.

None of these is a **framework contributor** or a **portal developer**, the two kinds of people
who write code with FairDM. Those terms describe who builds with the framework, never anyone in a
portal's research community, and never appear in discussion of portal data.

## Who builds with FairDM

Two kinds of people write code with FairDM, and the documentation serves them separately. Telling
them apart decides where a page belongs and how much it may assume.

### Portal developer

A person who builds and runs one research community's portal on FairDM, in a repository of their
own. Usually a researcher who writes some Python and may never have used Django. A portal developer
declares sample and measurement types as models, registers them, adjusts their forms, filters and
tables, sets the portal's settings, shapes its home page and deploys it. They use what FairDM
provides and never change it.

What a portal developer writes is limited to models, registration classes, forms, filters and admin
classes for their own types, settings, templates for the portal's own pages and a deployment. A
task that needs FairDM's services, views, plugin interface or permission system is beyond it.

Their documentation is `docs/portal-developers/`.

### Framework contributor

An experienced Django developer who works on FairDM itself, or extends it in ways a portal developer
does not: plugins, addons, new services and changes to the framework's views, permissions or API.
They are expected to know their way around a large Django codebase.

Avoid "developer" alone, which says neither which of the two is meant nor matches the Developer
portal role.

Their documentation is `docs/framework/`, which also holds the generated API reference and the
reference for FairDM's internals. The reference for what a portal developer writes is in
`docs/portal-developers/reference/`.

## Roles

Two more terms both use the bare word "role", and neither is the other:

- **Portal role** — one of the four named rights a person can hold on a portal: Portal
  Administrator, Data Curator, Community Manager or Developer. Declared once, in code, on
  `PortalRoles` (`fairdm/portal_roles.py`), and installed into every portal's `auth.Group` table
  automatically every time its database is brought up to date. Avoid the bare word "role" for
  this; say "portal role".
- **Contribution role** — the credit a `Contribution` records for how a contributor took part in
  a project, dataset, sample or measurement (e.g. "Data Collector", "Editor"). It carries no
  rights of any kind and decides nothing about what its holder can do. What a person may do on one
  record is their **level** on it (view, edit or manage), which is a different thing.

A **rights-carrying role** is a portal role that holds at least one permission — today, the Portal
Administrator, Data Curator and Community Manager roles. Holding one gives access to the
administration interface; the Developer role holds no permissions and is not rights-carrying, so
holding only it does not.

## Framework mechanisms

### Registry

How portal-specific models tell FairDM about themselves in order to receive generated admin
pages, forms, filters, list views and API endpoints. Registration happens through
`ModelConfiguration` classes and the `@register` decorator.

The split of responsibility is the point: the registry owns the plumbing, and the research team
owns the model class, its fields and its validation.

### Plugin

A unit of behaviour attached to a model's detail view, registered against one or more models. The
public API is what `fairdm/plugins/__init__.py` exports: `Plugin`, `register`, `registry`,
`is_instance_of`, `reverse` and `slugify`.

A plugin is shown as a tab on its record's page. Plugin groups were removed from this system. Do
not reintroduce the term.

### Addon

A Python package a portal switches on by naming it in `fairdm.setup(addons=[...])`. It defines
`__fdm_setup_module__`, the dotted path of a setup module that FairDM runs with the portal's
settings in scope, so the addon brings its own apps, settings, pages and addresses without the
portal copying them. A capability that only some portals need is an addon, in a repository of its
own, rather than part of FairDM.

Loaded by `fairdm/conf/addons.py`.

### Schema package

An addon that holds one community's sample types, measurement types and pages, and announces
itself in the `fairdm.schemas` entry point group, so a portal that installs it has it without
naming it. Domain schemas belong in schema packages and portals, never in FairDM.

Discovered by `fairdm/conf/addons.py`. `examples/fairdm-example-schema/` is a working one.

### Metadata format

One way to write a record for a reader or a program, such as JSON, JSON-LD, DataCite XML or
BibTeX. A format has a key used in addresses, a name, a media type, a file extension, a summary of
what it is for, a family (JSON, XML or citation), the kinds of record that have it and a writer.
The format list in `fairdm.contrib.formats` is the one place every format is defined; a portal
adds its own with `formats.register(...)` in its app's `ready()`. A key or media type that another
format already has stops the portal at start-up.

Not to be confused with an Export, which is a table's rows as a file.

### Polymorphic models

`Sample` and `Measurement` use django-polymorphic. Subtypes share one table and are distinguished
by `polymorphic_ctype`; queries return instances of the correct subtype without the caller asking.

### Released

A sample or measurement is released to everyone once its own dataset is public and published.
A project or dataset is released when it is public. `released()` on each kind's queryset returns
what is released, and each kind's default manager holds only that.

### Visibility

`Visibility` is a two-value choice, `PRIVATE` (0) and `PUBLIC` (1), defined in
`fairdm/utils/choices.py`.

Each dataset's own visibility decides who may see it, whatever its project's. Samples and
measurements follow their own dataset: they are released to everyone once it is public and
published. Publishing a dataset makes it public, and a published dataset cannot be made private.
Each kind's default manager (`objects`) holds only what everyone may see; `all_objects` holds every
row, and `all_objects.visible_to(user)` what one person may see. A
contributor's page names only public projects and public datasets, for every viewer, and the
samples and measurements the viewer may see. A person who holds a level on a record opens it whatever the visibility of the records
above it, and gains nothing over those records from it.

### Portal template

The Copier template a new portal is generated from, in `template/` with `copier.yml` at the root of
the repository. It asks for the portal's name, its Python package, its domain and its GitHub owner,
and generates a portal that pins FairDM at the release the template came from, with one example
sample type and measurement type, its development and production Compose stacks, its Dockerfile
and its CI. Its versions are FairDM's `v*` release tags: a portal moves to a newer FairDM with
`copier update --vcs-ref v<version>`, which brings the template of the same release.

Say "portal template", never bare "template": that word already means a Django template, and the
empty file a person downloads to import a table schema.

### Base image

An image FairDM publishes for portals to build their containers on. There are two, the runtime
image and the development image, and neither contains FairDM or any portal code. The portal's own
locked dependencies decide which FairDM it runs. Defined by `docker/Dockerfile`.

### Runtime image

The base image a portal's production container runs on: Python, uv, the PostgreSQL client library,
GDAL, GEOS and PROJ, a non-root `fairdm` user, `/app` as the working directory and the start
sequence. It carries no build tools. Built from the `runtime` target of `docker/Dockerfile`.

### Development image

The runtime image plus git and the tools that build Python packages which compile. A portal
installs its locked dependencies on it, then copies the result onto the runtime image. Developers
also run a local development server on it. Built from the `development` target of
`docker/Dockerfile`.

### Start sequence

What the runtime image does when a container starts in its default mode: apply migrations, collect
static files, then serve with gunicorn. A step that fails stops the start with its
exit status and the server never runs. Given `worker`, the same image starts a Celery worker
and runs none of those steps. Implemented by `docker/entrypoint.sh`.

### Autocomplete field

A form field, or a list filter, that chooses a project, dataset, sample, measurement, person or
organization by searching for it, and offers only what the person using it may reach. There are
two kinds, and the difference is what the choice does. A field that **places a record inside
another** (a sample's dataset, a dataset's project) changes who holds rights over the record, so it
offers only records the person may edit. A field that **links to** a record (a measurement's
sample, a dataset's data publication) only names it, so it offers the records the person may view.
A filter on a public list offers public records only, to everyone. Defined by
`fairdm.autocomplete.fields`.

## Standing principles

1. **Configuration over code.** The registry handles plumbing; research teams write model classes.
2. **The research team decides the science.** Dataset boundaries, sample subtypes and measurement
   schemas belong to the domain, not the framework.
3. **Provenance crosses dataset boundaries.** A measurement may reference a sample in another
   dataset.
4. **Publication constrains deletion.** Published datasets are protected, as are the links from
   samples to their measurements.
5. **One attribution per contributor per object.** Roles accumulate on that row.
