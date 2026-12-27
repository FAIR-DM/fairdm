# Form and filter mixins

A portal's own form or filter set for a type builds on a mixin that FairDM ships for samples and for measurements.

FairDM ships a form mixin and a filter set for each of the two record kinds a portal adds types of: samples and measurements. A portal's own form or filter set for a type inherits from them, and the registry builds the form and filter set of a type that supplies neither on the same classes, as [ADR 0006](../../adr/0006-generated-components-carry-the-framework-mixins.md) records. The sections below give what each provides. [Forms, tables, filters and the admin](../guides/forms-tables-filters-and-the-admin.md) builds a form and a filter set for the sediment types, and [Views](../../framework/guides/views.md#forms-and-deletion) uses one in a view of a portal's own.

## Form mixins

A form mixin is a plain class combined with `forms.ModelForm` in the form of a concrete type. It is not a `ModelForm` itself. The examples on this page are the sediment portal's, and its forms for both record kinds are in one file:

```{literalinclude} ../example/sediments/forms.py
:language: python
:caption: sediments/forms.py
```

### {py:class}`~fairdm.core.sample.forms.SampleFormMixin`

- **Signature**: `SampleFormMixin(*args, request=None, **kwargs)`, in `fairdm.core.sample.forms`, with the bases `LocationFormMixin` and `ManagerOnlyFieldsMixin`.
- **Default**: `request` is `None`.
- **What it does**: Gives the form of a sample type its dataset, status and location inputs, as the table below lists. `manager_only_fields` is `("dataset",)`.
- **Accepts**: `request`, an `HttpRequest` or `None`. It names the person the form is built for, and is kept as `self.request`. It is removed from the arguments before `ModelForm` sees them.

| Provides | When |
|---|---|
| Replaces `dataset` with a `DatasetChoiceField` at `edit` scope, keeping the label, `required` and help text | `dataset` is among the form's fields |
| Limits the dataset choices to the datasets the request's user holds at least the edit level on | The request has an authenticated user |
| Offers and accepts no dataset, and logs a warning | No request, or no authenticated user on it |
| Leaves `dataset` out for someone who cannot manage the sample | The form edits a saved sample |
| Draws `status` as a drop-down of the sample status concepts, `ConceptSelectField` with a `Select`, starting at the address of `unknown` | `status` is among the form's fields |
| Replaces `location` with a `LocationField` and removes `location_elevation` and `location_uncertainty` | `location` is among the form's fields |
| Sets `helper` to a crispy-forms `FormHelper` with `form_tag = False` | Always |

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a sample form built for a request"
:end-before: "# Example: a measurement form built for a request"
```

### {py:class}`~fairdm.core.measurement.forms.MeasurementFormMixin`

- **Signature**: `MeasurementFormMixin(*args, request=None, **kwargs)`, in `fairdm.core.measurement.forms`, with the bases `LocationFormMixin` and `ManagerOnlyFieldsMixin`.
- **Default**: `request` is `None`.
- **What it does**: Gives the form of a measurement type its dataset, sample and location inputs, as the table below lists. `manager_only_fields` is `("dataset",)`.
- **Accepts**: `request`, as `SampleFormMixin` takes it.

| Provides | When |
|---|---|
| Replaces `dataset` with a `DatasetChoiceField` at `edit` scope, limited to the datasets the request's user holds at least the edit level on | `dataset` is among the form's fields |
| Leaves `dataset` out for someone who cannot manage the measurement | The form edits a saved measurement |
| Replaces `sample` with a `SampleChoiceField(prefer="dataset")`, which lists the chosen dataset's samples first and accepts any sample the person may view | `sample` is among the form's fields |
| Replaces `location` with a `LocationField`, and sets its help text to say that it is for a measurement made somewhere other than where its sample was taken | `location` is among the form's fields |
| Sets `helper` to a crispy-forms `FormHelper` with `form_tag = False` | Always |

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a measurement form built for a request"
:end-before: "# Example: the fields only a manager sees"
```

### {py:class}`~fairdm.core.forms.ManagerOnlyFieldsMixin`

- **What it does**: A mixin in `fairdm.core.forms` that leaves the fields that decide who gets into a record out of the form of anyone who cannot manage it.

| Name | Type | Default | What it does |
|---|---|---|---|
| `manager_only_fields` | `tuple[str, ...]` | `()` | The names of the fields to leave out |
| `withhold_manager_only_fields(request)` | method | — | Removes those fields unless the form is for a new record or the request's user can manage the record |

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: the fields only a manager sees"
:end-before: "# Example: the location input on its own"
```

### {py:class}`~fairdm.contrib.location.forms.LocationFormMixin`

- **What it does**: A mixin in `fairdm.contrib.location.forms` that gives a form the location input, the field that [Location fields](../../framework/reference/location.md) documents. Both mixins above include it.
- **Accepts**: A `ModelForm` of any model with the three location fields. A form that needs the location input and none of the rest uses it directly, as this form of a sediment sample's name and location does.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: the location input on its own"
:end-before: "# Example: a sample filter set"
```

## Filter sets

A filter set mixin is a `django_filters.FilterSet` subclass, because django-filter collects declared filters only from a class body or from a base that carries them. Its `Meta` names no `model`, so it can stand as a base for any concrete type. A subclass names its own `model` and must extend the mixin's `Meta`, or it loses the mixin's `fields` list.

```{literalinclude} ../example/sediments/filters.py
:language: python
:caption: sediments/filters.py
```

### {py:class}`~fairdm.core.sample.filters.SampleFilterMixin`

- **What it does**: A filter set in `fairdm.core.sample.filters` that extends [`DatasetRecordFilterSet`](#datasetrecordfilterset), which gives it `dataset`, `description`, `date_after` and `date_before`, and declares the rest, so a filter set built on it has them all whatever the sample type.

| Filter | Type | What it does |
|---|---|---|
| `status` | `ModelChoiceFilter` over the sample status concepts, chosen by slug | Filters by custody status |
| `dataset` | `RecordMultipleFilter` at `public` scope | Keeps the samples of any chosen dataset |
| `polymorphic_ctype` | Generated by django-filter from `Meta.fields` | Filters by sample type, once the subclass's `Meta` names a model |
| `q` | `SearchFilter` over `name`, `local_id` and `uuid` | Searches by any word of the text |
| `description` | `CharFilter` on the description text, contains | Searches the descriptions |
| `date_after`, `date_before` | `PartialDateFilter` on the dates' values | Keeps the samples with a date on or after, or on or before, a year, a year and month, or a day |

`Meta.fields` is `["status", "dataset", "polymorphic_ctype"]`. There is no filter for whether a sample has an image.

`toolbar_filters` is `("q", "status", "dataset")`. A table of samples draws those filters in its toolbar and every other filter, including a type's own, in the filter panel. A filter set that does not set `toolbar_filters` has only its search in the toolbar. The [table views](../../framework/reference/base-views.md) read `toolbar_filters` to place each filter.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a sample filter set"
:end-before: "# Example: the filter set of every sample"
```

### {py:class}`~fairdm.core.sample.filters.SampleFilter`

- **Signature**: `SampleFilter(data=None, queryset=None, *, request=None, prefix=None)`, in `fairdm.core.sample.filters`.
- **What it does**: Filters `Sample` itself, built on `SampleFilterMixin`. It takes every filter from the mixin and declares only `polymorphic_ctype`, a `RecordTypeFilter` that offers the registered sample types. Its `Meta.fields` adds `date_after` and `date_before`.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: the filter set of every sample"
:end-before: "# Example: a measurement filter set in use"
```

### {py:class}`~fairdm.core.measurement.filters.MeasurementFilterMixin`

- **What it does**: A filter set in `fairdm.core.measurement.filters` that extends [`DatasetRecordFilterSet`](#datasetrecordfilterset), which gives it `dataset`, `description`, `date_after` and `date_before`, and declares the rest. Its `Meta.fields` is `["dataset", "sample", "polymorphic_ctype"]`. Its `toolbar_filters` is `("q", "dataset", "sample")`, drawn in the toolbar of a table of measurements.

| Filter | Type | What it does |
|---|---|---|
| `dataset` | `RecordMultipleFilter` at `public` scope | Keeps the measurements of any chosen dataset |
| `sample` | `RecordMultipleFilter` at `public` scope | Keeps the measurements of any chosen sample |
| `polymorphic_ctype` | `RecordTypeFilter`, labelled "Measurement Type" | Offers the registered measurement types |
| `q` | `SearchFilter` over `name`, `local_id` and `uuid` | Searches by any word of the text |
| `description` | `CharFilter` on the description text, contains | Searches the descriptions |
| `date_after`, `date_before` | `PartialDateFilter` on the dates' values | Keeps the measurements with a date on or after, or on or before, a year, a year and month, or a day |

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a measurement filter set in use"
:end-before: "# Example: the filter set of every measurement"
```

### {py:class}`~fairdm.core.measurement.filters.MeasurementFilter`

- **Signature**: `MeasurementFilter(data=None, queryset=None, *, request=None, prefix=None)`, in `fairdm.core.measurement.filters`.
- **What it does**: Filters `Measurement` itself. Every filter comes from `MeasurementFilterMixin`, and `Meta.fields` adds `date_after` and `date_before`.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: the filter set of every measurement"
:end-before: "# Example: a filter by the type of a row"
```

### {py:class}`~fairdm.core.filters.DatasetRecordFilterSet`

- **What it does**: A filter set in `fairdm.core.filters` that declares once the filters a sample and a measurement have in common: `dataset` (a `RecordMultipleFilter` at `public` scope), `description` (a `CharFilter` on the description text, contains) and `date_after` and `date_before` (`PartialDateFilter` on the dates' values). `SampleFilterMixin` and `MeasurementFilterMixin` extend it, and `sediments/filters.py` above builds on it through `MeasurementFilterMixin`.

### {py:class}`~fairdm.core.filters.ConceptTypeFilter`

- **Signature**: `ConceptTypeFilter(*args, row_model, **kwargs)`, in `fairdm.core.filters`.
- **Default**: The empty choice is labelled "Any type".
- **What it does**: Draws a drop-down filter over the `type` of a typed row. It offers the concepts the row's collection holds, in the collection's order, each shown by name in the reading language. The value in the address is the concept's address.
- **Accepts**: The row model as `row_model`, such as `DatasetDate`, and the path to the row's type as `field_name`, such as `dates__type`.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a filter by the type of a row"
:end-before: "# Example: a filter by record type"
```

### {py:class}`~fairdm.core.filters.RecordTypeFilter`

- **Signature**: `RecordTypeFilter(**kwargs)`, in `fairdm.core.filters`, taking the arguments of django-filter's `ModelChoiceFilter`.
- **What it does**: A `ModelChoiceFilter` over content types whose field, `RecordTypeChoiceField`, labels each option with the model's verbose name, such as "XRF Measurement" rather than "Demo | XRF Measurement".
- **Accepts**: Its `queryset`, the content types to offer. Calling `offer_types(models)` with the model classes, such as `registry.samples`, offers exactly those.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a filter by record type"
:end-before: "# Example: a filter by partial date"
```

### {py:class}`~fairdm.core.filters.PartialDateFilter`

- **Signature**: `PartialDateFilter(**kwargs)`, in `fairdm.core.filters`, taking the arguments of django-filter's `CharFilter`.
- **What it does**: A `CharFilter` whose form field, `PartialDateFilterField`, checks the value before the database sees it.
- **Accepts**: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. It refuses anything else as a form error.

```{literalinclude} ../example/reference/form_and_filter_mixins.py
:language: python
:start-after: "# Example: a filter by partial date"
```

### Dataset filters

A `RecordMultipleFilter` at `public` scope offers the same public datasets to a visitor and to a signed-in researcher. A filter set that uses one must be built with the request, as `GrainSizeMeasurementFilter(request.GET, queryset=..., request=request)`. A filter set built without a request offers and accepts nothing. [Record fields](../../framework/reference/record-fields.md) decide what each one offers.

## Generated components

The registry builds a form for a sample or measurement type on a class made from the matching form mixin and `ModelForm`, and a filter set on the matching filter set mixin. For a type that supplies neither, these are the forms and filter sets the portal gets. A type's [field lists and component classes](model-configuration.md) change them, and [the registry](../../framework/reference/registry.md) returns the result.
