# Forms, tables, filters and the admin

A registered type gets a generated form, table, filter set and admin page. When one of them needs something a field list can't say, you write that part as a class of your own and the others stay generated.

This guide builds on [registering a type](registering-a-type.md), which describes the five parts and the field lists that shape them. It replaces four of them in the sediment portal: a form for the sediment sample with its own layout and validation, and a form, table, filter set and admin page for the grain size measurement. Each class builds on a [base that FairDM provides](../reference/form-and-filter-mixins.md), so it keeps what every sample or measurement form, table or filter set needs.

## Naming the classes

A class takes over a part once the type's configuration names it. The configuration imports the classes and names them:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: from .admin import
:end-at: from .tables import
```

The grain size measurement names four:

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
:start-at: form_fields = None
:end-at: serializer_class =
:dedent: 4
```

Each class option also takes a dotted path, such as `"sediments.forms.GrainSizeMeasurementForm"`. A part can have a field list or a class, never both, because the list would never take effect. `BaseMeasurementConfiguration` declares lists for the form, table and filter set, so a measurement type sets each of those to `None` beside its class. Left in place, the portal refuses to start with an error that names the part. `BaseSampleConfiguration` declares no part lists, so the sediment sample sets only `form_class`.

## A form

A sample form combines `SampleFormMixin` with Django's `ModelForm`. The file holds the sample's form and the measurement's:

```{literalinclude} ../example/sediments/forms.py
:language: python
:caption: sediments/forms.py
```

The mixin sets up each of its fields only when the form has it, which is why `dataset`, `status` and `location` are in `Meta.fields`:

- `dataset` becomes a search box over the datasets the person may edit, and is left out for someone who can't manage a sample that already exists.
- `status` becomes a drop-down of the few custody states, starting at "Unknown".
- `location` becomes the location input from the [fields guide](fields.md#a-place-on-the-map).

The form draws its fields in the order of `Meta.fields`. `clean_core_number()` stores every core number in capitals, so "c-14" and "C-14" are one core. A form is a Django `ModelForm` in every other way, with `Meta.widgets`, `clean()` and the rest.

### A layout

The mixin gives the form a crispy-forms helper with `form_tag = False`, so the page supplies the `<form>` tag. Setting `self.helper.layout` after `super().__init__()` groups the fields under legends, as `SedimentSampleForm` does with `Fieldset` and `Layout` from `crispy_forms.layout`. A layout draws only the fields it names, so name every one.

### Validation across fields

`GrainSizeMeasurementForm` is built the same way on `MeasurementFormMixin`. Validation that compares fields goes in `clean()`, which here refuses an uncertainty larger than the value. Both values are quantities, so the comparison respects their units. Besides the dataset, the measurement mixin turns `sample` into a search box that lists the chosen dataset's samples first.

:::{admonition} A form needs the request
:class: warning

The dataset field offers only what the person may edit, so it needs to know who they are. The portal's own pages pass the request. A view of your own must pass it too, as in `SedimentSampleForm(request.POST, request=request)`. A form built without one offers no dataset and logs a warning.
:::

## A table

A listing's table extends `SampleTable` or `MeasurementTable`. Extend the base's `Meta` too, so the table keeps its styling, its column order and its default sorting:

```{literalinclude} ../example/sediments/tables.py
:language: python
:caption: sediments/tables.py
```

The table is a [django-tables2](https://django-tables2.readthedocs.io/) table. `Meta.fields` lists its columns. Keep `id` among them. It is a hidden column that the base sorts by when two rows tie, so that pages never overlap. `render_value()` shows each result as the measurement writes it, such as `48.25 ± 0.50 μm`, in [the way the measurement writes it](measurement-types.md#how-a-result-is-shown). The latitude and longitude columns come from the base.

## A filter set

The filters above a listing are a [django-filter](https://django-filter.readthedocs.io/) filter set. This one adds a filter by method and a range of grain sizes:

```{literalinclude} ../example/sediments/filters.py
:language: python
:caption: sediments/filters.py
```

Extend the mixin's `Meta`, or the filter set loses the mixin's field list. The measurement mixin brings filters by dataset, sample and measurement type, a search box over the name, local ID and UUID, a filter on description text and a date range that takes partial dates. The dataset, description and date filters come from `DatasetRecordFilterSet`, which both mixins extend. The sample mixin brings those filters and the same search over the name, local ID and UUID, with status and sample type in place of the measurement ones.

`finer_than` and `coarser_than` compare the stored number, which is in micrometres, the field's base unit. Filters combine, so each one a visitor sets narrows the list further. A filter that no field holds takes a `method`, which names a method of the filter set that receives the queryset, the filter's name and the value.

:::{admonition} Search lives in the filter set
:class: note

The listing's search box is a filter named `q`. A generated filter set builds it from the type's [`search_fields`](registering-a-type.md#searching-more-fields), and so do the mixins, from the default paths. A filter set of your own ignores `search_fields`. To search more paths, declare `q` in the filter set:

```{literalinclude} ../example/guides/forms_tables_filters_and_the_admin.py
:language: python
:start-at: from mvp.filters
```
:::

:::{admonition} Sorting a list of cards
:class: note

A table sorts by its column headers. A list of cards sorts by a filter named `o`. `record_sort()` builds it with the sorts every list of records offers: name and date added each way. Pass `updated=True` to add most recently updated first, and `extra` for a sort only your records have. Each option is a `(key, label, columns)` triple, and each sort ends with the primary key so records that tie keep one order:

```{literalinclude} ../example/guides/card_sort.py
:language: python
:caption: guides/card_sort.py
:start-at: from django.utils.translation
```
:::

Outside the listing, pass the request as with a form, as in `GrainSizeMeasurementFilter(request.GET, queryset=queryset, request=request)`, so filters over records offer only what the viewer may see.

## The admin page

The admin page for a type extends `SampleChildAdmin` or `MeasurementChildAdmin`:

```{literalinclude} ../example/sediments/admin.py
:language: python
:caption: sediments/admin.py
```

Start each list from the [base's](../reference/measurement.md#admin-form-and-filter-bases), so the columns, filters and search every measurement has stay in place. The base's dataset filter offers private datasets as well, so keep it rather than writing `"dataset"` yourself. The base also adds inlines for descriptions, dates, identifiers and credits. They come from `fairdm.core.inlines`, which a type's admin can reuse for rows of its own: `OneRowPerTypeInline` allows one row for each type in the row model's collection, `ContributionInline` lists a record's credits, and `DatasetListFilter` is the `dataset` list filter that offers private datasets.

```python
from fairdm.core.inlines import OneRowPerTypeInline


class SedimentSampleNoteInline(OneRowPerTypeInline):
    model = SedimentSampleNote
```

A subclass names its `model`, and `fk_name` where the model has more than one foreign key to the record. `fieldsets` lays out the add and change form, and a field it leaves out is not shown. Without `fieldsets`, the form shows the shared fields first, then the type's own.

An `admin_class` must extend the child admin for its kind, or the portal refuses to start with a `ConfigurationError`. The registry registers the class with Django's admin. A model already registered with `@admin.register` is left alone, but naming the class in `admin_class` keeps every choice about the type in its configuration.
