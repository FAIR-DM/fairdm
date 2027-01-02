# Record editing pages

A project, a dataset, a sample and a measurement are edited through the same six pages, and a sample type or measurement type a portal registers receives them with no further work.

Each page is a plugin class in `fairdm/core/editing.py`, registered on all four record models. Researchers learn to use them from [the user guide on editing records](../../users/guides/editing-and-deleting.md).

## The pages

Each page is registered with `menu=False`, so the tab strip beside the overview never lists it. The plugin name is the last segment of the address and the URL name in the namespace of the record's kind: `project`, `dataset`, `sample` or `measurement`.

| Class | Plugin name | `part` | `access` | Address of a sample |
|---|---|---|---|---|
| {py:class}`~fairdm.core.editing.EditDetails` | `edit` | `details` | `change` | `/samples/<uuid>/edit/` |
| {py:class}`~fairdm.core.editing.EditDescriptions` | `descriptions` | `descriptions` | `change` | `/samples/<uuid>/descriptions/` |
| {py:class}`~fairdm.core.editing.EditKeywords` | `keywords` | `keywords` | `change` | `/samples/<uuid>/keywords/` |
| {py:class}`~fairdm.core.editing.EditKeyDates` | `key-dates` | `dates` | `change` | `/samples/<uuid>/key-dates/` |
| {py:class}`~fairdm.core.editing.EditIdentifiers` | `identifiers` | `identifiers` | `change` | `/samples/<uuid>/identifiers/` |
| {py:class}`~fairdm.core.editing.DeleteRecord` | `delete` | `delete` | `delete` | `/samples/<uuid>/delete/` |

The other record types swap `/samples/` for `/projects/`, `/datasets/` or `/measurements/`. The name resolves the same whatever the sample's type.

```{literalinclude} ../example/reference/record_editing_pages.py
:language: python
:caption: reference/record_editing_pages.py
:start-at: def key_dates_address(
:end-before: def viewer_edit_links(
```

For a sample the call returns the address with the sample's own `uuid`.

```text
/samples/0b8f1c2e-…/key-dates/
```

Every page ends by returning to the record's own page with the message `Saved <name>.` Delete says which record was deleted.

## {py:class}`~fairdm.core.editing.RecordEditingPage`

- **What it does**: Holds who may open a page and where it leads afterwards. A plugin has one `permission` attribute and a page is registered on four record types, so the rule that reads `access` lives here.
- **Accepts**: Nothing on its own. Each of the six pages inherits it.

These attributes are declared on the class.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `access` | `str` | `"change"` | `"change"` for the pages that edit, `"delete"` for the one that removes |
| `part` | `str` | `""` | The part of the record the page changes, which keys its link in `edit_links` |
| `PERMISSIONS` | `dict` | | For each `access`, the permission of each core model, such as `project.change_project` |
| `OPEN`, `MISSING`, `REFUSED` | `str` | `"open"`, `"missing"`, `"refused"` | The three answers of `verdict` |

A page has these methods.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.permission_for`

- **Signature**: `permission_for(record)`
- **Returns**: The permission that opens the page on a record.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.overview_for`

- **Signature**: `overview_for(record)`
- **Returns**: The overview plugin class of the record's kind, whose `check` decides who may see the record.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.verdict`

- **Signature**: `verdict(request, record, may_see=None)`
- **Returns**: `OPEN`, `MISSING` or `REFUSED`.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.may_be_used_by`

- **Signature**: `may_be_used_by(request, record, may_see=None)`
- **Returns**: `True` when the verdict is `OPEN`.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.name_of`

- **Signature**: `name_of(record)`
- **Returns**: The record's name, or the portal ID of a measurement with no name.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.without_form_tag`

- **Signature**: `without_form_tag(form)`
- **Returns**: The form with its crispy helper's form tag and buttons removed.

### {py:meth}`~fairdm.core.editing.RecordEditingPage.get_success_message`

- **Signature**: `get_success_message(cleaned_data)`
- **Returns**: `Saved <name>.`

### {py:meth}`~fairdm.core.editing.RecordEditingPage.get_success_url`

- **Signature**: `get_success_url()`
- **Returns**: The record's own page.

A page opens for whoever holds the permission `access` names on the record, at the level held on the record, on a record above it or through a portal role. Every request is answered in this order, on a view and again on a save:

| Reader | Answer |
|---|---|
| May neither see the record nor hold the permission | 404 |
| A visitor who may see the record | Sent to sign in |
| A signed-in person who may see the record and may not use the page | 403 |

A person whose level is removed while a page is open is refused when they save. The levels are on [contribution levels and record access](contribution-levels-and-record-access.md).

```{literalinclude} ../example/reference/record_editing_pages.py
:language: python
:caption: reference/record_editing_pages.py
:start-at: def page_permission(
:end-before: def key_dates_address(
```

For a sample the permission is `sample.change_sample`, and the second value is `True` when the viewer may open the page.

## Edit links

The edit links are what an overview page draws its controls from. `RecordOverviewPlugin` adds them to every overview's context as `edit`, and [`c-overview.edit`](components.md#c-overviewedit) draws a control and nothing when its address is empty.

### {py:func}`~fairdm.core.editing.edit_links`

- **Signature**: `edit_links(request, record)`
- **What it does**: Leaves out a page the viewer may not open, so a visitor gets an empty dict. `EDITING_PAGES` lists the six pages it asks.
- **Accepts**: The request and a record.
- **Returns**: The address of each page the viewer may open, keyed by the page's `part`.

The parts are drawn in these places.

| Part | Where the overview draws it |
|---|---|
| `details` | The header's Edit and the Edit on the Details panel |
| `keywords` | Beside the keywords in the header: Edit, or Add keywords when there are none |
| `descriptions` | The descriptions panel, and a sample's or measurement's Notes |
| `dates` | The project's timeline row, and the dataset's, sample's and measurement's key dates panel |
| `identifiers` | The Identifiers section of the Details panel |
| `delete` | The last line of the Details panel |

```{literalinclude} ../example/reference/record_editing_pages.py
:language: python
:caption: reference/record_editing_pages.py
:start-at: def viewer_edit_links(
:end-before: def project_date_inline(
```

The dict for a sample the viewer may change and delete starts like this.

```text
{'details': '/samples/0b8f1c2e-…/edit/', 'delete': '/samples/0b8f1c2e-…/delete/', …}
```

## {py:class}`~fairdm.core.editing.EditDetails`

- **What it does**: Edits the record's own fields. Dates and identifiers are not on this page.
- **Accepts**: The form below, by the kind of record.

| Record | Form |
|---|---|
| Project | `ProjectForm` |
| Dataset | `DatasetForm` |
| Sample, measurement | `get_form_class()` of the registered type's configuration, less the `dataset` and `sample` fields, so a record cannot be moved |
| A type that is not registered | A form of `name` and `image` |

`ProjectForm` and `DatasetForm` offer `visibility`, and the owner of a project or the project of a dataset, only to someone at the manage level, through the form's `manager_only_fields`. A sample or measurement type changes the page with `form_class` or `form_fields` on its configuration, in [Model configuration](../../portal-developers/reference/model-configuration.md). A form whose `__init__` names `request` or takes `**kwargs` receives the request, so a form that passes `**kwargs` on to `ModelForm` removes `request` first, as `SampleFormMixin` and `MeasurementFormMixin` do. A form's crispy helper loses its form tag and buttons, because the page draws one form element and its own Save buttons. The keywords page does the same.

## {py:class}`~fairdm.core.editing.EditDescriptions`

- **What it does**: Uses `VocabularyDescriptionsForm`, which makes one text area for each concept of the collection the record's description model offers, in the collection's order, named after the concept's address, labelled with its name and helped by its definition. A non-blank area becomes one row of its type on save, and a blank one, whitespace included, removes the row already stored.
- **Accepts**: The collection of the record's kind.

| Record | Collection |
|---|---|
| Project | `ProjectDescription.get_type_concepts()` |
| Dataset | `DatasetDescription.get_type_concepts()` |
| Sample | `SampleDescription.get_type_concepts()` |
| Measurement | `MeasurementDescription.get_type_concepts()` |

## {py:class}`~fairdm.core.editing.EditKeywords`

- **What it does**: Uses `KeywordForm`: one `tags` field where a person chooses a tag already in use or types a new one. Saving replaces the record's free keywords with the field's contents, and an empty field removes them. Vocabulary keywords a record carries are left as they are.
- **Accepts**: A tag already in use, or a new one.

## Dates and identifiers

{py:class}`~fairdm.core.editing.EditKeyDates` and {py:class}`~fairdm.core.editing.EditIdentifiers` each draw a set of rows with a `type` and a `value`, by the template `editing/rows.html`. The types on offer are those of the record's collection, as a drop-down in the collection's order, and a record holds at most one row of each type.

| Record | Date collection | Identifier collection |
|---|---|---|
| Project | `ProjectDate` | `ProjectIdentifier` |
| Dataset | `DatasetDate` | `DatasetIdentifier` |
| Sample | `SampleDate` | `SampleIdentifier` |
| Measurement | `MeasurementDate` | `MeasurementIdentifier` |

A date is kept as precisely as it was entered: a year, a month or a full day. An identifier already recorded against any other record is refused, and so is the same value entered twice in one save. The `uuid` is the identifier the portal gives and is never a row here. A row set that fails validation saves none of its rows.

## Row sets

The row sets are in `fairdm.core.related_records`. `RelatedRecordInline` is the base, built on django-mvp's `InlineFormSet`, with `fields = ("type", "value")`, `extra = 0`, `type` drawn by `ConceptSelectField` and the set capped at one row for each type in the model's collection through `max_num` and `validate_max`. A subclass names only its `model`:

| Record | Dates | Identifiers |
|---|---|---|
| Project | `ProjectDatesInline` | `ProjectIdentifierInline` |
| Dataset | `DatasetDatesInline` | `DatasetIdentifierInline` |
| Sample | `SampleDateInline` | `SampleIdentifierInline` |
| Measurement | `MeasurementDateInline` | `MeasurementIdentifierInline` |

`ProjectDatesInline` and `DatasetDatesInline` add the ordering rule below to `ProjectDateInline` and `DatasetDateInline`. A sample or measurement type uses its base record's row sets.

```{literalinclude} ../example/reference/record_editing_pages.py
:language: python
:caption: reference/record_editing_pages.py
:start-at: def project_date_inline(
:end-before: def project_dates_inline(
```

## Date ordering

A project refuses an end before its start and a dataset a collection end before its collection start. No other record type has an ordering rule.

### {py:func}`~fairdm.core.formsets.date_ordering_formset`

- **Signature**: `date_ordering_formset(start_type, end_type, message)`
- **What it does**: Refuses an end earlier than its start across the whole formset, so it works when both rows are new in one submission.
- **Accepts**: The start type, the end type, and `message`, a sentence with `%(start)s` and `%(end)s` placeholders.
- **Returns**: A `BaseInlineFormSet` subclass.

```{literalinclude} ../example/reference/record_editing_pages.py
:language: python
:caption: reference/record_editing_pages.py
:start-at: def project_dates_inline(
```

The comparison behind every date rule is `a.relation_to(b) is Relation.BEFORE`. `relation_to` compares the periods two `PartialDate` values cover, so `2020` and `2020-03-14` overlap and neither is before the other. Compare with it and never with `<`, which gives only their sort order.

## {py:class}`~fairdm.core.editing.DeleteRecord`

- **What it does**: Removes the record and everything recorded beneath it, with `require_confirmation = True`, `show_related_objects = True` and the template `editing/delete_record.html`.
- **Accepts**: The record's name, or the portal ID of a measurement with no name, typed by the person. Nothing is deleted until they do.

| Record | Shown before confirming |
|---|---|
| Project, dataset | A count for each kind of record that goes with it, by concrete type, from `related_objects_summary()` |
| Sample, measurement | The rows that go with it, such as descriptions, dates and identifiers, never the record itself. A relationship that reaches a sample the viewer may not see is left out and counted in `related_unlisted` |

A record that cannot be deleted names what stands in the way and offers no way to confirm. A project with a published dataset lists those datasets, and a sample or measurement of a published dataset names the dataset that protects it. A sample with measurements made on it, and a dataset whose samples another dataset measures, list the measurements, and a measurement the viewer may not see is counted in `protected_unlisted` and never named. The protection is checked again when the deletion is confirmed. If the record became protected after the page opened, nothing is deleted and the page is drawn again in its protected state.

After a deletion a sample or a measurement leads to its dataset, or to the dataset list when the person may not open that dataset. A dataset leads to the dataset list and a project to the project list.

## Adding a sample

A sample is added to a dataset from the dataset's page and its Samples tab, through two pages in `fairdm/core/sample/adding.py` registered on the dataset with `menu=False`. Researchers learn to use them from [the user guide on samples](../../users/guides/samples.md#add-samples).

| Class | Plugin name | Address of a dataset |
|---|---|---|
| {py:class}`~fairdm.core.sample.adding.ChooseSampleType` | `add-sample` | `/datasets/<uuid>/add-sample/` |
| {py:class}`~fairdm.core.sample.adding.AddSample` | `add-sample-type` | `/datasets/<uuid>/add-sample/<type>/` |

`<type>` is the registered type's address name, which is its `get_slug()`. Both pages inherit {py:class}`~fairdm.core.sample.adding.AddingPage`, a `RecordEditingPage` with `access = "change"` and `part = "add-sample"`. It adds one rule to `verdict`: a published dataset answers `REFUSED` to everyone, as it takes no import.

### {py:class}`~fairdm.core.sample.adding.ChooseSampleType`

- **What it does**: Lists the registered sample types with the address of each one's form. It goes straight to the form when the portal registers one type, and answers 404 when it registers none.
- **Context**: `types`, a list of dicts with `name`, `description` and `url`.

### {py:class}`~fairdm.core.sample.adding.AddSample`

- **What it does**: Adds a sample of the type the address names, with the form the type's registration builds (`ModelConfiguration.get_form_class`), less the `dataset` field. The form is built on a sample already in the dataset, so the model's own checks run against it. A refused value saves nothing and the form keeps what was entered. A valid sample is saved, its page opens and the message `Added <name>.` is shown.
- **Answers**: 404 for an address name that is not a registered sample type, and for a person who may not see the dataset.

### {py:func}`~fairdm.core.sample.adding.add_sample_url`

- **Signature**: `add_sample_url(request, dataset)`
- **What it does**: Gives the address a dataset's page and its Samples tab draw as **Add a sample**.
- **Returns**: The address of `ChooseSampleType`, or `None` when the viewer may not add a sample to the dataset or the portal registers no sample type.

### {py:func}`~fairdm.core.sample.adding.registered_types`

- **Signature**: `registered_types()`
- **Returns**: The registered sample model classes, ordered by their display names.

### {py:func}`~fairdm.core.editing.takes_request`

- **Signature**: `takes_request(form_class)`
- **Returns**: `True` when the form's constructor names `request` or takes keyword arguments, so a page passes the request only to a form that accepts it. `EditDetails` and `AddSample` use it.

## Adding a measurement

A measurement is added from a dataset's Measurements tab and from a sample's page, through two pages in `fairdm/core/measurement/adding.py` registered on both the dataset and the sample with `menu=False`. Researchers learn to use them from [the user guide on measurements](../../users/guides/measurements.md#add-measurements).

| Class | Plugin name | Address of a dataset or a sample |
|---|---|---|
| {py:class}`~fairdm.core.measurement.adding.ChooseMeasurementType` | `add-measurement` | `/datasets/<uuid>/add-measurement/`, `/samples/<uuid>/add-measurement/` |
| {py:class}`~fairdm.core.measurement.adding.AddMeasurement` | `add-measurement-type` | `.../add-measurement/<type>/` |

`<type>` is the registered type's address name, which is its `get_slug()`. Both pages inherit {py:class}`~fairdm.core.measurement.adding.AddingPage`, which decides who may use them:

- **From a dataset**: a person who may change it, while it is not published. A published dataset answers `REFUSED` to everyone, as it takes no import.
- **From a sample**: a person who may open the sample and may change at least one unpublished dataset. Anyone who may not open the sample gets a 404.

### {py:class}`~fairdm.core.measurement.adding.ChooseMeasurementType`

- **What it does**: Lists the registered measurement types with the address of each one's form. It goes straight to the form when the portal registers one type, and answers 404 when it registers none.
- **Context**: `types`, a list of dicts with `name`, `description` and `url`.

### {py:class}`~fairdm.core.measurement.adding.AddMeasurement`

- **What it does**: Adds a measurement of the type the address names, with the form the type's registration builds (`ModelConfiguration.get_form_class`). From a dataset the `dataset` field is fixed to that dataset and the sample picker lists its samples first. From a sample the `sample` is chosen, and so is its dataset when the person may add to it. The dataset choices are the unpublished datasets the person may change. A refused value saves nothing and the form keeps what was entered. A valid measurement is saved, its page opens and the message `Added <name>.` is shown.
- **Answers**: 404 for an address name that is not a registered measurement type.

### {py:func}`~fairdm.core.measurement.adding.open_datasets`

- **Signature**: `open_datasets(user)`
- **Returns**: The datasets the person may change that are not published, which are the only ones a measurement is added to.

### {py:func}`~fairdm.core.measurement.adding.add_measurement_url`

- **Signature**: `add_measurement_url(request, record)`
- **What it does**: Gives the address a dataset's Measurements tab and a sample's page draw as **Add a measurement**.
- **Returns**: The address of `ChooseMeasurementType`, or `None` when the viewer may not add a measurement from the record or the portal registers no measurement type.
