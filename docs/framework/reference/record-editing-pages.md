# Record editing pages

A project, a dataset, a sample and a measurement are edited through the same six pages, each a plugin class in `fairdm/core/editing.py` registered on all four record models. Reach for this page to find a page's address, who may open it and the building blocks behind it.

A sample type or measurement type a portal registers receives the pages with no further work. The [views guide](../guides/views.md#editing-pages) teaches how a portal changes what a page offers, [ADR 0026](../../adr/0026-a-records-editing-pages-are-six-shared-pages.md) records the design, and the user guides show the screens, starting with [Edit details](../../users/projects/edit-details.md).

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

The other record types swap `/samples/` for `/projects/`, `/datasets/` or `/measurements/`. The name resolves the same whatever the sample's type:

```pycon
>>> from fairdm.plugins import reverse
>>> reverse(sample, "key-dates")
'/samples/0b8f1c2e-…/key-dates/'
```

Every page ends by returning to the record's own page with the message `Saved <name>.` Delete says which record was deleted.

## `RecordEditingPage`

The class every page inherits, a `Plugin` that holds who may open a page and where it leads afterwards. A plugin has one `permission` attribute and a page is registered on four record types, so the rule that reads `access` lives here.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `access` | `str` | `"change"` | `"change"` for the pages that edit, `"delete"` for the one that removes |
| `part` | `str` | `""` | The part of the record the page changes, which keys its link in `edit_links` |
| `PERMISSIONS` | `dict` | | For each `access`, the permission of each core model, such as `project.change_project` |
| `OPEN`, `MISSING`, `REFUSED` | `str` | `"open"`, `"missing"`, `"refused"` | The three answers of `verdict` |

| Method | Returns |
|---|---|
| `permission_for(record)` | The permission that opens the page on a record |
| `overview_for(record)` | The overview plugin class of the record's kind, whose `check` decides who may see the record |
| `verdict(request, record, may_see=None)` | `OPEN`, `MISSING` or `REFUSED` |
| `may_be_used_by(request, record, may_see=None)` | `True` when the verdict is `OPEN` |
| `name_of(record)` | The record's name, or the portal ID of a measurement with no name |
| `without_form_tag(form)` | The form with its crispy helper's form tag and buttons removed |
| `get_success_message(cleaned_data)` | `Saved <name>.` |
| `get_success_url()` | The record's own page |

A page opens for whoever holds the permission `access` names on the record, at the level held on the record, on a record above it or through a portal role. Every request is answered in this order, on a view and again on a save:

| Reader | Answer |
|---|---|
| May neither see the record nor hold the permission | 404 |
| A visitor who may see the record | Sent to sign in |
| A signed-in person who may see the record and may not use the page | 403 |

A person whose level is removed while a page is open is refused when they save. The levels are on [contribution levels and record access](contribution-levels-and-record-access.md).

```python
from fairdm.core.editing import EditDetails
from fairdm.plugins import can_open

EditDetails.permission_for(sample)
# 'sample.change_sample'
EditDetails.may_be_used_by(request, sample)
```

## The edit links

{py:func}`~fairdm.core.editing.edit_links` `(request, record)` returns the address of each page the viewer may open, keyed by the page's `part`, and leaves out a page the viewer may not open, so a visitor gets an empty dict. `EDITING_PAGES` lists the six pages it asks. `RecordOverviewPlugin` adds the result to every overview's context as `edit`, and [`c-overview.edit`](components.md#c-overviewedit) draws a control and nothing when its address is empty.

| Part | Where the overview draws it |
|---|---|
| `details` | The header's Edit and the Edit on the Details panel |
| `keywords` | Beside the keywords in the header: Edit, or Add keywords when there are none |
| `descriptions` | The descriptions panel, and a sample's or measurement's Notes |
| `dates` | The project's timeline row, and the dataset's, sample's and measurement's key dates panel |
| `identifiers` | The Identifiers section of the Details panel |
| `delete` | The last line of the Details panel |

```python
from fairdm.core.editing import edit_links

edit_links(request, sample)
# {'details': '/samples/0b8f1c2e-…/edit/', 'delete': '/samples/0b8f1c2e-…/delete/', …}
```

## `EditDetails`

Edits the record's own fields. Dates and identifiers are not on this page.

| Record | Form |
|---|---|
| Project | `ProjectForm` |
| Dataset | `DatasetForm` |
| Sample, measurement | `get_form_class()` of the registered type's configuration, less the `dataset` and `sample` fields, so a record cannot be moved |
| A type that is not registered | A form of `name` and `image` |

`ProjectForm` and `DatasetForm` offer `visibility`, and the owner of a project or the project of a dataset, only to someone at the manage level, through the form's `manager_only_fields`. A sample or measurement type changes the page with `form_class` or `form_fields` on its configuration, in [Model configuration](../../portal-developers/reference/model-configuration.md). A form whose `__init__` names `request` or takes `**kwargs` receives the request, so a form that passes `**kwargs` on to `ModelForm` removes `request` first, as `SampleFormMixin` and `MeasurementFormMixin` do. A form's crispy helper loses its form tag and buttons, because the page draws one form element and its own Save buttons. The keywords page does the same.

## `EditDescriptions`

Uses `VocabularyDescriptionsForm` from `fairdm.core.descriptions`, which makes one text area for each concept of the collection the record's description model offers, in the collection's order, named after the concept's address, labelled with its name and helped by its definition. A non-blank area becomes one row of its type on save, and a blank one, whitespace included, removes the row already stored.

| Record | Collection |
|---|---|
| Project | `ProjectDescription.get_type_concepts()` |
| Dataset | `DatasetDescription.get_type_concepts()` |
| Sample | `SampleDescription.get_type_concepts()` |
| Measurement | `MeasurementDescription.get_type_concepts()` |

## `EditKeywords`

Uses `KeywordForm` from `fairdm.core.forms`: one `tags` field where a person chooses a tag already in use or types a new one. Saving replaces the record's free keywords with the field's contents, and an empty field removes them. Vocabulary keywords a record carries are left as they are.

## `EditKeyDates` and `EditIdentifiers`

Each is a set of rows with a `type` and a `value`, drawn by the template `editing/rows.html`. The types on offer are those of the record's collection, as a drop-down in the collection's order, and a record holds at most one row of each type.

| Record | Date collection | Identifier collection |
|---|---|---|
| Project | `ProjectDate` | `ProjectIdentifier` |
| Dataset | `DatasetDate` | `DatasetIdentifier` |
| Sample | `SampleDate` | `SampleIdentifier` |
| Measurement | `MeasurementDate` | `MeasurementIdentifier` |

A date is kept as precisely as it was entered: a year, a month or a full day. An identifier already recorded against any other record is refused, and so is the same value entered twice in one save. The `uuid` is the identifier the portal gives and is never a row here. A row set that fails validation saves none of its rows.

### Row sets

The row sets are in `fairdm.core.related_records`. `RelatedRecordInline` is the base, built on django-mvp's `InlineFormSet`, with `fields = ("type", "value")`, `extra = 0`, `type` drawn by `ConceptSelectField` and the set capped at one row for each type in the model's collection through `max_num` and `validate_max`. A subclass names only its `model`:

| Record | Dates | Identifiers |
|---|---|---|
| Project | `ProjectDatesInline` | `ProjectIdentifierInline` |
| Dataset | `DatasetDatesInline` | `DatasetIdentifierInline` |
| Sample | `SampleDateInline` | `SampleIdentifierInline` |
| Measurement | `MeasurementDateInline` | `MeasurementIdentifierInline` |

`ProjectDatesInline` and `DatasetDatesInline` add the ordering rule below to `ProjectDateInline` and `DatasetDateInline`. A sample or measurement type uses its base record's row sets.

```python
from fairdm.core.project.models import ProjectDate
from fairdm.core.related_records import RelatedRecordInline


class ProjectDateInline(RelatedRecordInline):
    model = ProjectDate
```

### Date ordering

{py:func}`~fairdm.core.formsets.date_ordering_formset` `(start_type, end_type, message)` returns a `BaseInlineFormSet` subclass that refuses an end earlier than its start across the whole formset, so it works when both rows are new in one submission. `message` is a sentence with `%(start)s` and `%(end)s` placeholders. A project refuses an end before its start and a dataset a collection end before its collection start. No other record type has an ordering rule.

```python
from fairdm.core.formsets import date_ordering_formset
from fairdm.core.project.models import ProjectDate
from fairdm.core.related_records import ProjectDateInline


class ProjectDatesInline(ProjectDateInline):
    formset = date_ordering_formset(
        ProjectDate.START_TYPE,
        ProjectDate.END_TYPE,
        ProjectDate.END_BEFORE_START_MESSAGE,
    )
```

The comparison behind every date rule is `a.relation_to(b) is Relation.BEFORE`. `relation_to` compares the periods two `PartialDate` values cover, so `2020` and `2020-03-14` overlap and neither is before the other. Compare with it and never with `<`, which gives only their sort order.

## `DeleteRecord`

Removes the record and everything recorded beneath it, with `require_confirmation = True`, `show_related_objects = True` and the template `editing/delete_record.html`. Nothing is deleted until the person types the record's name, or the portal ID of a measurement with no name.

| Record | Shown before confirming |
|---|---|
| Project, dataset | A count for each kind of record that goes with it, by concrete type, from `related_objects_summary()` |
| Sample, measurement | The rows that go with it, such as descriptions, dates and identifiers, never the record itself. A relationship that reaches a sample the viewer may not see is left out and counted in `related_unlisted` |

A record that cannot be deleted names what stands in the way and offers no way to confirm. A project with a public dataset lists those datasets. A sample with measurements made on it, and a dataset whose samples another dataset measures, list the measurements, and a measurement the viewer may not see is counted in `protected_unlisted` and never named. The protection is checked again when the deletion is confirmed. If the record became protected after the page opened, nothing is deleted and the page is drawn again in its protected state.

After a deletion a sample or a measurement leads to its dataset, or to the dataset list when the person may not open that dataset. A dataset leads to the dataset list and a project to the project list.
