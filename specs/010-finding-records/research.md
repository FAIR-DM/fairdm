# FS-010 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/042-site-search/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/research.md (the sections that bear on list filters: the maintainer's notes "Fields can be customised" and "Vocabulary concepts wait for their own field", and "What the sketch needs and what it faked"; all three are also in FS-002, which holds the rest of the file)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). FR, SC, US and AS numbers are those of the specification the topic came from, linked above.

## Finding a record from anywhere in the portal

Written at specification time. The build's research adds to it.

### Assumptions checked

Each item is something the specification takes as already working. Checked 2026-11-25 against
`main` at `ddf99b47` with django-mvp 0.37.0 installed, the version `pyproject.toml` requires, and
against the prototype branch served on the project's development server, which mounts the same search.

| Assumption | How it was checked | Result |
|---|---|---|
| django-mvp ships a results page, a dialog partial, a field, a button and a dialog | Read `mvp/search/urls.py`, `views.py` and the `cotton/mvp/search/` templates in the installed package | Present. `mvp.actions.search` draws the field, the button and the dialog |
| The search works for a signed-out visitor | Requested `/search/?q=alp` and `/search/panel/?q=` on the prototype, signed out | 200, results grouped by record type |
| An empty query lists the record types with their descriptions | Requested `/search/panel/?q=` | Lists each type with its description |
| A query that matches nothing says so | Requested `/search/panel/?q=zzzzqqq` | "Nothing found" state |
| Narrowing to one record type pages its results | Requested `/search/?q=alp&kind=samples` and read `SearchView` (20 a page) | Works |
| A record type that found nothing is left out of the dialog and counted as none on the results page | Read `search_panel` and `SearchView.get_context_data` | As stated |
| The query is stripped and cut before any kind sees it | Read `normalise_query` (100 characters) | As stated |
| The visitor's landing page has no app header, so no search | Read `fairdm/templates/fairdm/landing.html` (overrides `app.header`) and requested `/` signed out on the prototype | No search on the page |
| Every record type already has a list search naming the fields it matches | Read the `q` filters: project (`uuid`, `name`, `identifiers__value`), dataset (`name`, `uuid`, `identifiers__value`, …), sample (`name`, `local_id`, `uuid`), measurement (`name`, `uuid`), person and organization (`name`), literature (`literature/ui/filters.py`, `SEARCH_FIELDS`) | Present for all seven |
| The project and dataset lists show public records only, to everyone | Read `ProjectListView.get_queryset` (`get_visible()`) and `DatasetListView.get_queryset` (`Dataset.objects`, which excludes private, then `outside_private_projects()`) | As stated. Hence `decisions.md` D2 and D3 |
| Datasets, samples and measurements have a "may open" queryset | Read `DatasetQuerySet.visible_to` and the shared `visible_to` in `fairdm/core/managers.py` | Present. Projects have `accessible_to(user, level)` and `get_visible()`, no `visible_to` |
| django-mvp's model kind could search FairDM's records | Read `mvp/search/model_kind.py`: it filters `model._default_manager` by the visible primary keys | Would hide private datasets from everyone, because `Dataset.objects` excludes them. Hence `decisions.md` D1 |
| The people list leaves out superusers | Read `PersonListView` (`Person.objects.real()`) | As stated |
| Literature has a page per reference | Read `literature.models.Item.get_absolute_url` and `fairdm/conf/urls.py` (`literature/` mounted) | Present |

The host has no GDAL, so the portal's own `manage.py check` was not run outside its container. The
start-up checks the search adds (`mvp.E004` to `mvp.E009`) were read in `mvp/search/checks.py`.

### Build research (2026-11-25, against `main` at `ddf99b47`)

#### Planning notes answered

| Note | Answer |
|---|---|
| The prototype (`prototype-mobile-dock`, feature 1) | **Adopted as evidence.** Its seven kinds show what the design needs: the result line each type shows and the order. Its code is rebuilt test-first, not copied. |
| Built on django-mvp's search | **Adopted.** The results page, dialog, field and button are `mvp.search` as installed (0.37.0). FairDM adds one kind class, seven kinds and the mount. |
| The look this feature ports | **Adopted.** The `app.navbar.end` block of `base.html` gains `<c-mvp.search.field />`, `<c-mvp.search.button />` and `<c-mvp.search.dialog />` beside the existing "Create new" button. Copied from the prototype, not redrawn. The prototype's stylesheet rule for the results page icon is **not adopted**: django-mvp fixes it upstream. |
| One base kind replaces seven copies | **Adopted.** `RecordKind` takes the four things that differ: the model's visible records, the filter set whose `q` filter matches, the order, and the result line. |
| Fields to match come from each type's own list search | **Adopted.** A kind reads the `q` filter its filter set declares (`filterset_class.base_filters["q"]`) and applies its `filter()` to the visible records. No second list of field names, and no filter set is instantiated, so none of the list's other filters run. |
| Visibility per record type | **Adopted.** Projects: `get_visible()` joined with `accessible_to(user, VIEW)`. Datasets, samples, measurements: `visible_to(user)`. People: `Person.objects.real()`. Organizations and literature: every record. |

#### What the list searches match, read in code

| Record type | Filter set | Fields its `q` matches |
|---|---|---|
| Project | `ProjectFilter` | `uuid`, `name`, `identifiers__value` |
| Dataset | `DatasetFilter` | `name`, `uuid`, `identifiers__value`, `descriptions__value`, `keywords__search_text` |
| Sample | `SampleFilter` | `name`, `local_id`, `uuid` |
| Measurement | `MeasurementFilter` | `name`, `uuid` |
| Person | `PersonFilter` | `name` |
| Organization | `OrganizationFilter` | `name` |
| Literature | `ItemFilterSet` | `SEARCH_FIELDS`, with DOI prefixes stripped |

The dataset list also matches descriptions and keywords. SC-004 says every record a list search
finds is found by the site search, so the dataset kind matches those too. FR-004 is corrected to
say so (`decisions.md` D9).

#### What already exists

| Piece the plan would write | First place the search stopped |
|---|---|
| Result page, dialog, field, button, shortcut, panel view, URLs | Installed package: `mvp.search` and `c-mvp.search.*` |
| Matching text | This repo: each list's `q` `SearchFilter` (django-mvp's `mvp.filters.SearchFilter`) |
| Visibility | This repo: `visible_to`, `accessible_to`, `get_visible`, `Person.objects.real()` |
| Counting, slicing, 20 to a page, narrowing to one type | Installed package: `Kind.group` and `SearchView` |
| Kind registration | Installed package: `mvp.search.register` |
| One kind class over a queryset | **New code**: `RecordKind`, about 40 lines, which the package's model kind cannot be (D1) |
| Seven kinds | **New code**: each only names its model, filter set, order and result line |

## Filtering a list by a related record

Read against `origin/main` at 7d020a36, with the approved sketch at 7a4f2e4d on top.

### The maintainer's planning notes

#### Fields can be customised

**Adopted**, as four arguments on each field and nothing else (FR-003, FR-004, FR-009):

- `scope`: `"public"`, `"view"` or `"edit"`, the access a private record needs to be offered.
- `owner`: a person whose own records are offered privately only to that person (FR-009).
- `type`: a registered sample or measurement model the field is narrowed to.
- `depends_on`: the name of another field on the form whose value narrows this one.

Each scope is its own view class behind its own address, so neither a request nor validation can
reach a wider one (FR-011, review finding SEC-001).

#### Vocabulary concepts wait for their own field

**Adopted.** The keyword filters and the contribution roles field move to
`mvp_forms.widgets.TomSelectMultiple` with `counted=True`, which needs no view: the choices are a
vocabulary's concepts, a few hundred at most. `fairdm.contrib.autocomplete.fields.ConceptSelect`
and `ConceptMultiSelect` are removed with django-autocomplete-light.

### What the sketch needs and what it faked

| From `sketch.md` | Met by |
|---|---|
| An address per scope | One URL per kind and scope in `fairdm/contrib/autocomplete/urls.py` |
| Group, name, detail, badge, picture | Each view draws a result on the server from a template, and FairDM's copy of django-tomselect's `render/option.html` shows that HTML. Drawn with Django's autoescaping, so nothing typed by a user reaches the page raw |
| Order: own, public, role-wide, exact identifier first | `RecordAutocompleteView.order_queryset`, from annotations on the visible queryset |
| Sample field narrowed by the dataset | `depends_on="dataset"` → django-tomselect's `filter_by`, with the lookup on the view's allow-list |
| Public filters offer public records to everyone | Filters default to `scope="public"` |
| Collaborators counted on records the person may open | `Person.get_collaborators()` counts the person's own credits, every one of which they may open, since a credit gives at least view. A test pins it (US 5 scenario 7) |
| Publication search reads the CSL item | `title__icontains`, `item__DOI__iexact` and `item__author__icontains` on `LiteratureItem`. No index: literature tables in a portal are hundreds of rows, and SC-002 is measured on samples |
| `__init_subclass__` empties the lists of a shared base | Each concrete view sets its own `search_lookups` and `value_fields`. The shared base sets none, so nothing is lost and no helper class is needed |
| Request-set page size | Ignored, as above |
| Count copied for django-tomselect widgets | FairDM's `django_tomselect/tomselect.html`, as above |
| Throttled-search message in the theme | Not built. See "Gaps in dependencies" |
| Fake views, fields and stand-in pages | Rebuilt test-first. The stand-in create pages, `sketch_pages.py` and `seed_autocomplete_sketch` are deleted |
| Request limits, length and page caps | Built, as above |
| Stored link to an unseen private record | Built in the field (FR-012), see below |
| Profile list filter (FR-009) | The `owner` argument and its `profile` address are built and tested. No profile page has a filter today, so none is wired |
| ROR lookup | A view over the existing `fairdm.contrib.contributors.services.registries.Ror.search`, behind the same limits (FR-025) |
| Keyword filters still on django-autocomplete-light | Moved as above |
| Old libraries installed | Removed (FR-032) |
