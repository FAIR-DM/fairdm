# Model fields

FairDM and the vocabulary package it installs add fields to Django's own for quantities with units, dates known only in part and terms from a controlled vocabulary. A sample or measurement type declares them like any other model field, and the portal's forms, tables, filters and API know how to handle each one.

## Declaring a field

The quantity and partial-date fields sit beside Django's own in one `models` namespace, so a single import serves every field of a type. `ConceptField` and `MultiConceptField` are not part of FairDM. They come with the vocabulary package it installs, in `controlled_vocabularies.fields`. The sediment sample type declares a quantity, a partial date and a concept:

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: from controlled_vocabularies.fields import ConceptField
:end-before: class Meta
```

The examples for the field types the sediment portal does not use declare each one on an abstract model, which a sample or measurement type can extend.

## Quantity fields

A quantity field stores a number in the units you name as its base units and gives it back as a [pint](https://pint.readthedocs.io/) quantity. FairDM's classes extend the fields of [django-pint](https://github.com/CarliJoy/django-pint) and replace the form field, so that an edit form shows a stored value in the base units.

All five fields share these rules:

- `base_units` is required. It is the name of a unit that pint knows, such as `"meter"`, `"degC"` or `"microgram / liter"`. An unknown name raises `UndefinedUnitError` when the model is defined.
- `unit_choices` lists further units for the form. Each must measure the same dimension as `base_units`, or the model fails to load with a `DimensionalityError`. The base unit is always the first choice, whether or not you list it.
- A value is stored as a plain number in the base units. A quantity in another unit is converted when it is saved. A plain number is taken to be in the base units.
- A value read from the database is a quantity in the base units. A value you have only assigned to an unsaved instance stays as you assigned it until the record is read back.
- Validators run against the number, not the quantity. `MinValueValidator(0)` works.
- The form field is a number box with a unit list beside it. A value entered in any listed unit is converted to the base units.
- The REST API returns a quantity as `{"value": …, "unit": …}` in the base units and accepts it in any listed unit, with the request and response shapes given under [Quantities](../../framework/reference/rest-api.md#quantities) in the REST API reference.

The sediment sample's `depth` has the base units `meter`. A depth given in centimetres is read back in metres:

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# Quantity fields"
:end-before: "# QuantityField"
```

:::{admonition} A value is converted when it is saved
:class: note

A quantity you assign stays in the units you gave it until the record is saved and read back. Compare quantities rather than their numbers if a value might not have been saved yet.
:::

### {py:class}`~fairdm.db.fields.QuantityField`

- **Signature**: `QuantityField(base_units, *args, unit_choices=None, **kwargs)`
- **Default**: `unit_choices` is `None`, which offers only the base units.
- **What it does**: Holds a quantity as a float. You reach it as `fairdm.db.models.QuantityField`, and it is defined in `fairdm.db.fields`.
- **Accepts**: A pint quantity, or a number.
- **Stores**: A float, as a `FloatField`.
- **Form field**: `fairdm.forms.fields.QuantityFormField`

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# QuantityField"
:end-before: "# DecimalQuantityField"
```

### {py:class}`~fairdm.db.fields.DecimalQuantityField`

- **Signature**: `DecimalQuantityField(base_units, *args, unit_choices=None, verbose_name=None, name=None, max_digits=None, decimal_places=None, **kwargs)`
- **Default**: `unit_choices` is `None`. `max_digits` and `decimal_places` have no default.
- **What it does**: Holds a quantity as a decimal. Use it where the number of decimals matters, such as a result reported to a fixed precision. You reach it as `fairdm.db.models.DecimalQuantityField`.
- **Accepts**: A pint quantity, or a number. `max_digits` and `decimal_places` must be integers, with `max_digits` at least 1 and `decimal_places` between 0 and `max_digits`. Otherwise the field raises `ValueError`.
- **Stores**: A decimal, as a `DecimalField`.
- **Form field**: `fairdm.forms.fields.DecimalQuantityFormField`

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# DecimalQuantityField"
:end-before: "# IntegerQuantityField"
```

### {py:class}`~fairdm.db.fields.IntegerQuantityField`

- **Signature**: `IntegerQuantityField(base_units, *args, unit_choices=None, **kwargs)`
- **Default**: `unit_choices` is `None`.
- **What it does**: Holds a quantity as a whole number. You reach it as `fairdm.db.models.IntegerQuantityField`.
- **Accepts**: A pint quantity, or a whole number.
- **Stores**: An integer, as an `IntegerField`.
- **Form field**: `fairdm.forms.fields.IntegerQuantityFormField`

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# IntegerQuantityField"
:end-before: "# BigIntegerQuantityField"
```

### {py:class}`~fairdm.db.fields.BigIntegerQuantityField`

- **Signature**: `BigIntegerQuantityField(base_units, *args, unit_choices=None, **kwargs)`
- **Default**: `unit_choices` is `None`.
- **What it does**: Holds a quantity as a whole number too large for `IntegerQuantityField`, which stops at 2,147,483,647. You reach it as `fairdm.db.models.BigIntegerQuantityField`.
- **Accepts**: A pint quantity, or a whole number.
- **Stores**: An integer, as a `BigIntegerField`.
- **Form field**: `fairdm.forms.fields.IntegerQuantityFormField`

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# BigIntegerQuantityField"
:end-before: "# PositiveIntegerQuantityField"
```

### {py:class}`~fairdm.db.fields.PositiveIntegerQuantityField`

- **Signature**: `PositiveIntegerQuantityField(base_units, *args, unit_choices=None, **kwargs)`
- **Default**: `unit_choices` is `None`.
- **What it does**: Holds a quantity as a whole number of zero or more. You reach it as `fairdm.db.models.PositiveIntegerQuantityField`.
- **Accepts**: A pint quantity, or a whole number of zero or more.
- **Stores**: A non-negative integer, as a `PositiveIntegerField`.
- **Form field**: `fairdm.forms.fields.IntegerQuantityFormField`

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# PositiveIntegerQuantityField"
:end-before: "# PartialDateField"
```

(model-fields-partial-date-field)=
### How a quantity prints

FairDM sets {py:class}`~fairdm.utils.units.QuantityFormatter` as the formatter of the shared pint unit registry when it starts, so a quantity prints the same in a template, an export or the shell: two decimals and unit symbols, `12.50 m`. A measurement with an uncertainty prints without parentheses and with spaces round the sign, `1.20 ± 0.10 m`.

## {py:class}`~fairdm.db.fields.PartialDateField`

- **Signature**: `PartialDateField(*args, **kwargs)`
- **Default**: None. Django's field options apply.
- **What it does**: Holds a date known to the year, the month or the day. You reach it as `fairdm.db.models.PartialDateField`, and it is defined in `fairdm.db.fields`. Its value in Python is a [`partial_dates.PartialDate`](https://django-partial-dates.fairdm.org/developer/values.html) with `year`, `month`, `day`, `precision`, `start` and `end`. A part nobody recorded is `None`.
- **Accepts**: `None`, a `PartialDate`, or a string in one of the forms `YYYY`, `YYYY-MM` and `YYYY-MM-DD`. Any other value, a `datetime.date` included, raises a `ValidationError`, and in a query a `ValueError`.
- **Stores**: The ISO form of the date, `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, in one text column of ten characters. The database refuses any other text.
- **Form field**: `fairdm.forms.fields.PartialDateField`, a text box with the mask `yyyy-mm-dd`. Hyphens at either end of the entry are removed.

The sediment sample's `collected_on` is a partial date:

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# PartialDateField"
:end-before: "# ConceptField"
```

A year-only value is stored as the year alone and a year-and-month value as the year and the month, so nothing is stored that was not entered. You can filter with the same strings, such as `dates__value__gte="2020"`. [The querying guide](https://django-partial-dates.fairdm.org/developer/querying.html) says which dates each filter includes.

## `ConceptField`

- **Signature**: `ConceptField(vocabulary=None, collection=None, branch=None, **kwargs)`. Pass the arguments by keyword.
- **Default**: `vocabulary` is `None`, which admits a concept of any loaded vocabulary. `collection` and `branch` are `None`, which offer every concept of the vocabulary.
- **What it does**: Holds one concept of a controlled vocabulary. You import it from `controlled_vocabularies.fields`. Its value in Python is the `Record` the stored address names. `record.uri` is its address, `record.display_label()` its name in the reading language, and `record.first_value("skos:notation")` its notation.
- **Accepts**: A `Record`, or an address assigned to `<field name>_id`. `full_clean()` refuses a concept the field does not admit.
- **Stores**: The concept's address, in a foreign key to `controlled_vocabularies.Record` by its `uri`, with `on_delete=PROTECT`. The column is `<field name>_id`.
- **Form field**: A search box over the concepts the field admits. FairDM's own forms draw the description, date and identifier types and the sample status as a drop-down instead, through `fairdm.core.forms.ConceptSelectField`.

The sediment sample's `texture`, declared above, is a `ConceptField` on the example's sediment texture vocabulary:

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# ConceptField"
:end-before: "# MultiConceptField declared"
```

`vocabulary` is the address of a concept scheme, several addresses, or a `Vocabulary(uri)` from the same module. A slug raises `TypeError` when the field is declared. `collection` is the address of one of the vocabulary's collections and limits the field to its members, and `branch` is the address of a concept and limits the field to it and every concept below it. Each needs exactly one vocabulary.

The field adds `get_<field name>_label()` and `get_<field name>_uri()` to the model. Its migration records the addresses only. `docker compose exec django python manage.py sync_vocabularies` loads the vocabulary. [Controlled vocabularies](../../about/standards.md) lists the vocabularies FairDM uses.

## `MultiConceptField`

- **Signature**: `MultiConceptField(vocabulary=None, collection=None, branch=None, **kwargs)`, as `ConceptField`.
- **What it does**: Holds a set of concepts. You import it from `controlled_vocabularies.fields`. Its value in Python is a related manager of `Record` rows.
- **Accepts**: `Record` rows, through `add()` and `set()`. A concept the field does not admit is refused with a `ValidationError` before anything is written.
- **Stores**: A set of concepts, in a table that links each row to each concept's address. A concept a row holds cannot be deleted.

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# MultiConceptField declared"
:end-before: "# MultiConceptField used"
```

The field adds `get_<field name>_labels()` and `get_<field name>_uris()` to the model. The `keywords` of every record and `Contribution.roles` are this field. A sample's keywords admit a concept of any loaded vocabulary:

```{literalinclude} ../example/reference/model_fields.py
:language: python
:start-after: "# MultiConceptField used"
```
