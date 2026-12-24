# Form and filter mixins

A portal's own form or filter set for a type builds on a mixin that FairDM ships for samples and for measurements. This page lists what each mixin provides.

FairDM ships a form mixin and a filter set for each of the two record kinds a portal adds types of: samples and measurements. A portal's own form or filter set for a type inherits from them, and the registry builds the form and filter set of a type that supplies neither on the same classes (see [ADR 0006](../../adr/0006-generated-components-carry-the-framework-mixins.md)). This page lists what each provides. For the tasks, see [Forms, tables, filters and the admin](../guides/forms-tables-filters-and-the-admin.md#a-form), [Forms, tables, filters and the admin](../guides/forms-tables-filters-and-the-admin.md#a-filter-set) and [How to use a sample form in a view](../../framework/how-to/forms-and-lists-in-code/use-a-sample-form-in-a-view.md).

## Form mixins

A form mixin is a plain class combined with `forms.ModelForm` in the form of a concrete type. It is not a `ModelForm` itself. The examples on this page are the sediment portal's, from the [forms, tables, filters and the admin guide](../guides/forms-tables-filters-and-the-admin.md).

### `SampleFormMixin`

Module: `fairdm.core.sample.forms`. Bases: `LocationFormMixin` and `ManagerOnlyFieldsMixin`.

| Argument | Type | Default | What it does | What it accepts |
|---|---|---|---|---|
| `request` | `HttpRequest` or `None` | `None` | Names the person the form is built for, and is kept as `self.request`. | The current request. It is removed from the arguments before `ModelForm` sees them. |

| Provides | When |
|---|---|
| Replaces `dataset` with a `DatasetChoiceField` at `edit` scope, keeping the label, `required` and help text | `dataset` is among the form's fields |
| Limits the dataset choices to the datasets the request's user holds at least the edit level on | The request has an authenticated user |
| Offers and accepts no dataset, and logs a warning | No request, or no authenticated user on it |
| Leaves `dataset` out for someone who cannot manage the sample | The form edits a saved sample |
| Draws `status` as a drop-down of the sample status concepts, `ConceptSelectField` with a `Select`, starting at the address of `unknown` | `status` is among the form's fields |
| Replaces `location` with a `LocationField` and removes `location_elevation` and `location_uncertainty` | `location` is among the form's fields |
| Sets `helper` to a crispy-forms `FormHelper` with `form_tag = False` | Always |

`manager_only_fields` is `("dataset",)`.

```{literalinclude} ../example/sediments/forms.py
:language: python
:caption: sediments/forms.py
:pyobject: SedimentSampleForm
:end-before: def __init__
```

### `MeasurementFormMixin`

Module: `fairdm.core.measurement.forms`. Bases: `LocationFormMixin` and `ManagerOnlyFieldsMixin`. It takes `request` as `SampleFormMixin` does.

| Provides | When |
|---|---|
| Replaces `dataset` with a `DatasetChoiceField` at `edit` scope, limited to the datasets the request's user holds at least the edit level on | `dataset` is among the form's fields |
| Leaves `dataset` out for someone who cannot manage the measurement | The form edits a saved measurement |
| Replaces `sample` with a `SampleChoiceField(prefer="dataset")`, which lists the chosen dataset's samples first and accepts any sample the person may view | `sample` is among the form's fields |
| Replaces `location` with a `LocationField`, and sets its help text to say that it is for a measurement made somewhere other than where its sample was taken | `location` is among the form's fields |
| Sets `helper` to a crispy-forms `FormHelper` with `form_tag = False` | Always |

`manager_only_fields` is `("dataset",)`.

```{literalinclude} ../example/sediments/forms.py
:language: python
:caption: sediments/forms.py
:pyobject: GrainSizeMeasurementForm
:end-before: def clean
```

### `ManagerOnlyFieldsMixin`

Module: `fairdm.core.forms`. It leaves the fields that decide who gets into a record out of the form of anyone who cannot manage it.

| Name | Type | Default | What it does |
|---|---|---|---|
| `manager_only_fields` | `tuple[str, ...]` | `()` | The names of the fields to leave out |
| `withhold_manager_only_fields(request)` | method | — | Removes those fields unless the form is for a new record or the request's user can manage the record |

```python
form = SedimentSampleForm(instance=sample, request=request)
"dataset" in form.fields  # False for someone who can't manage the sample
```

### `LocationFormMixin`

Module: `fairdm.utils.location.forms`. It gives a form the location input, which the [location reference](../../framework/reference/data-model/location.md) describes. Both mixins above include it. A `ModelForm` of any other model with the three location fields uses it directly:

```python
from fairdm.utils.location.forms import LocationFormMixin


class SiteForm(LocationFormMixin, forms.ModelForm):
    class Meta:
        model = Site
        fields = ["name", "location"]
```

## Filter sets

A filter set mixin is a `django_filters.FilterSet` subclass, because django-filter collects declared filters only from a class body or from a base that carries them. Its `Meta` names no `model`, so it can stand as a base for any concrete type. A subclass names its own `model` and must extend the mixin's `Meta`, or it loses the mixin's `fields` list.

```{literalinclude} ../example/sediments/filters.py
:language: python
:caption: sediments/filters.py
:pyobject: GrainSizeMeasurementFilter
```

### `SampleFilterMixin`

Module: `fairdm.core.sample.filters`. It extends [`DatasetRecordFilterSet`](#datasetrecordfilterset), which gives it `dataset`, `description`, `date_after` and `date_before`, and declares the rest, so a filter set built on it has them all whatever the sample type.

| Filter | Type | What it does |
|---|---|---|
| `status` | `ModelChoiceFilter` over the sample status concepts, chosen by slug | Filters by custody status |
| `dataset` | `RecordMultipleFilter` at `public` scope | Keeps the samples of any chosen dataset |
| `polymorphic_ctype` | Generated by django-filter from `Meta.fields` | Filters by sample type, once the subclass's `Meta` names a model |
| `q` | `SearchFilter` over `name`, `local_id` and `uuid` | Searches by any word of the text |
| `description` | `CharFilter` on the description text, contains | Searches the descriptions |
| `date_after`, `date_before` | `PartialDateFilter` on the dates' values | Keeps the samples with a date on or after, or on or before, a year, a year and month, or a day |

`Meta.fields` is `["status", "dataset", "polymorphic_ctype"]`. There is no filter for whether a sample has an image.

`toolbar_filters` is `("q", "status", "dataset")`. A table of samples draws those filters in its toolbar and every other filter, including a type's own, in the filter panel. A filter set that does not set `toolbar_filters` has only its search in the toolbar. The [table views](../../framework/reference/record-pages/base-views.md) read `toolbar_filters` to place each filter.

### `SampleFilter`

Module: `fairdm.core.sample.filters`. The filter set for `Sample` itself, built on `SampleFilterMixin`. It takes every filter from the mixin and declares only `polymorphic_ctype`, a `RecordTypeFilter` that offers the registered sample types.

### `MeasurementFilterMixin`

Module: `fairdm.core.measurement.filters`. It extends [`DatasetRecordFilterSet`](#datasetrecordfilterset), which gives it `dataset`, `description`, `date_after` and `date_before`, and declares the rest. Its `Meta.fields` is `["dataset", "sample", "polymorphic_ctype"]`. Its `toolbar_filters` is `("q", "dataset", "sample")`, drawn in the toolbar of a table of measurements.

| Filter | Type | What it does |
|---|---|---|
| `dataset` | `RecordMultipleFilter` at `public` scope | Keeps the measurements of any chosen dataset |
| `sample` | `RecordMultipleFilter` at `public` scope | Keeps the measurements of any chosen sample |
| `polymorphic_ctype` | `RecordTypeFilter`, labelled "Measurement Type" | Offers the registered measurement types |
| `q` | `SearchFilter` over `name` and `uuid` | Searches by any word of the text |
| `description` | `CharFilter` on the description text, contains | Searches the descriptions |
| `date_after`, `date_before` | `PartialDateFilter` on the dates' values | Keeps the measurements with a date on or after, or on or before, a year, a year and month, or a day |

```python
GrainSizeMeasurementFilter({"q": "Run", "date_after": "2025"}, queryset=queryset, request=request).qs
```

### `MeasurementFilter`

Module: `fairdm.core.measurement.filters`. The filter set for `Measurement` itself. Every filter comes from `MeasurementFilterMixin`, and `Meta.fields` adds `date_after` and `date_before`.

### `DatasetRecordFilterSet`

Module: `fairdm.core.filters`. The filters a sample and a measurement have in common, declared once: `dataset` (a `RecordMultipleFilter` at `public` scope), `description` (a `CharFilter` on the description text, contains) and `date_after` and `date_before` (`PartialDateFilter` on the dates' values). `SampleFilterMixin` and `MeasurementFilterMixin` extend it.

### `ConceptTypeFilter`

Module: `fairdm.core.filters`. A drop-down filter over the `type` of a typed row. Pass the row model as `row_model`, such as `DatasetDate`, and the path to the row's type as `field_name`, such as `dates__type`. It offers the concepts the row's collection holds, in the collection's order, each shown by name in the reading language. The value in the address is the concept's address.

```python
from fairdm.core.filters import ConceptTypeFilter
from fairdm.core.measurement.models import MeasurementDate

date_type = ConceptTypeFilter(row_model=MeasurementDate, field_name="dates__type")
```

### `RecordTypeFilter`

Module: `fairdm.core.filters`. A `ModelChoiceFilter` over content types whose field, `RecordTypeChoiceField`, labels each option with the model's verbose name, such as "XRF Measurement" rather than "Demo | XRF Measurement". Set its `queryset` to the content types to offer, or call `offer_types(models)` with the model classes, such as `registry.samples`, to offer exactly those.

```python
from django.contrib.contenttypes.models import ContentType

from fairdm.core.filters import RecordTypeFilter

kind = RecordTypeFilter(
    field_name="polymorphic_ctype",
    queryset=ContentType.objects.filter(app_label="sediments"),
)
```

### `PartialDateFilter`

Module: `fairdm.core.filters`. A `CharFilter` whose form field, `PartialDateFilterField`, accepts `YYYY`, `YYYY-MM` or `YYYY-MM-DD` and refuses anything else as a form error.

```python
from fairdm.core.filters import PartialDateFilter

collected_after = PartialDateFilter(field_name="collected_on", lookup_expr="gte")
```

### Dataset filters

A `RecordMultipleFilter` at `public` scope offers the same public datasets to a visitor and to a signed-in researcher. A filter set that uses one must be built with the request, as `GrainSizeMeasurementFilter(request.GET, queryset=..., request=request)`. A filter set built without a request offers and accepts nothing. [Record fields](../../framework/reference/forms-and-filters/record-fields.md) decide what each one offers.

## Generated components

The registry builds a form for a sample or measurement type on a class made from the matching form mixin and `ModelForm`, and a filter set on the matching filter set mixin. For a type that supplies neither, these are the forms and filter sets the portal gets. A type's [field lists and component classes](model-configuration.md) change them, and [the registry](../../framework/reference/registering-types/registry.md) returns the result.
