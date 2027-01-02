# FS-015: Registering sample and measurement types

**Serves**: G2 (Registering a model is enough to get a working portal surface, with configuration needed only where a default is wrong), G1 (A core data model of projects, datasets, samples, measurements and contributors that domain schemas can extend and rely on), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G9 (Records in the core model can be searched, sorted and filtered from the portal)

A portal defines its own sample and measurement types, whatever its science: a rock sample with its mineral content, an XRF measurement with its element and concentration. The framework cannot know those types exist, so a portal developer declares each one by registering it: one configuration class naming the model and, where the defaults are wrong, the fields each part of the portal should use. From that registration alone the type gets its form, its table, its filter set, its API serializer and its admin entry, its listing and its place in the portal's navigation, its editing pages, its spreadsheet columns and its record pages, and a developer replaces any one of them without losing the rest. A mistake in a registration stops the portal at start-up with a message that names the type, the attribute and the value, rather than surfacing later as a broken page. A type inherits the form and filter behaviour every sample or measurement needs, and the bare `Sample` and `Measurement` bases can never be stored. A type can declare which of its fields search covers, and give its records a page of their own by providing one template. A visitor finds every type under Samples or Measurements in the navigation, moves between the listings of one kind from a row of tabs, and reads what the registry says about a type from its badge on a record's page.

## User stories

### US-1 — A developer registers a sample or measurement type and gets its components — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher has defined a `RockSample` model. They write a configuration class naming the model and the fields that matter, and the portal can store, show, filter, serve and administer rock samples with nothing else written.

**Acceptance scenarios**

1. **Given** a `RockSample` model subclassing `Sample` and a configuration declaring `fields = ["name", "location"]`, **When** the configuration class is decorated with `@register`, **Then** registration completes and the model is in the registry.
2. **Given** that registration, **When** `get_table_class()` is called, **Then** it returns a `django_tables2.Table` subclass with columns for `name` and `location`.
3. **Given** that registration, **When** `get_form_class()` is called, **Then** it returns a `ModelForm` subclass whose fields are `name` and `location`.
4. **Given** that registration, **When** `get_filterset_class()`, `get_serializer_class()` and `get_admin_class()` are called, **Then** each returns a subclass of its own base built from the same field list.
5. **Given** a configuration that declares no `fields` at all, **When** any component is requested, **Then** it is built from the model's own editable fields, leaving out `id`, polymorphic type columns, inheritance pointers, fields set automatically on save, fields marked not editable, reverse relations, many-to-many fields with an explicit through model, and a field named `password`.
6. **Given** a configuration declaring `table_fields` alongside `fields`, **When** the table and the form are requested, **Then** the table uses `table_fields` and the form uses `fields`.
7. **Given** a field list that groups names in tuples for layout, **When** a component is generated, **Then** it carries the same fields as the plain list would.
8. **Given** a field list naming a related path such as `dataset__name`, **When** the type is registered, **Then** every segment of the path is resolved, and each component library decides whether it can use it.
9. **Given** a component requested twice, **When** the class is built, **Then** it is generated again each time, no database is touched, and requesting all five components for one type takes under 5 ms. **Given** 100 registered types, **When** the portal starts, **Then** validating their configurations takes under 5 ms in total.
10. **Given** a registered type, **When** the portal starts, **Then** its admin class is registered with the Django admin site. **Given** a portal that registered its own admin class for the model, **Then** that one is kept.
11. **Given** a configuration that describes the type, **When** it is registered, **Then** it may carry a display name, a description, the authority that maintains its schema, keywords, a repository address, a citation for its protocol and a maintainer, and the registry returns them as declared.
12. **Given** a registered type, **When** the portal starts, **Then** the type also has a listing of its own, an entry in the navigation (US-13), the editing pages every record shares (FS-009), spreadsheet columns (FS-018) and its records in the API (FS-020), with nothing written for it beyond the registration.

### US-2 — A developer replaces one component of a type without touching the others — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A portal needs a table with a computed column that a field list cannot describe. The developer writes that one `Table` class, attaches it to the configuration, and every other component goes on being generated.

**Acceptance scenarios**

1. **Given** a configuration declaring `table_class = RockSampleTable`, **When** `get_table_class()` is called, **Then** it returns `RockSampleTable` unchanged.
2. **Given** that configuration, **When** `get_form_class()` is called, **Then** a generated form is returned, unaffected by the custom table.
3. **Given** a configuration declaring `admin_class` as the dotted path `"myapp.admin.RockSampleAdmin"`, **When** `get_admin_class()` is called, **Then** the class is imported and returned.
4. **Given** a configuration whose `table_class` does not subclass `django_tables2.Table`, **When** the type is registered, **Then** registration fails with a message naming the type, the attribute and the base class it should have subclassed.
5. **Given** a sample type registered with an admin class not built on `SampleChildAdmin`, or a measurement type with one not built on `MeasurementChildAdmin`, **When** it is registered, **Then** registration fails with a message naming the base it should have been built on.
6. **Given** a type whose configuration supplies its own table class, **When** its listing is shown, **Then** that class is used unchanged.

### US-3 — A developer's mistakes in a registration stop the portal at start-up — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a configuration declaring `fields = ["nam"]` on a model with a `name` field, **When** the type is registered, **Then** registration fails, and the message names the type, the attribute, the unknown field and `name` as a suggestion.
2. **Given** a configuration declaring `filterset_fields = ["dataset__nonexistent"]`, **When** the type is registered, **Then** registration fails, because every segment of a related path is resolved and not only the first.
3. **Given** a configuration declaring both `form_fields` and `form_class`, **When** the type is registered, **Then** registration fails with `ImproperlyConfigured` naming both attributes, because the field list could never take effect.
4. **Given** a model that is not a concrete subclass of `Sample` or `Measurement`, including the two bases themselves and an abstract model, **When** it is registered, **Then** registration fails and says what may be registered.
5. **Given** a type that is already registered, **When** it is registered a second time, **Then** registration fails with a message carrying the module and qualified name of the first registration.
6. **Given** a configuration class that names no model, **When** it is registered, **Then** registration fails naming the configuration class.
7. **Given** a model that was never registered, **When** its configuration is asked for, **Then** the call raises with a message naming the model, rather than returning nothing.
8. **Given** an admin class that cannot be built, **When** the type is registered, **Then** the error propagates, so a type whose admin failed is never mistaken for one with none.
9. **Given** two registered types whose listings would have the same address, **When** the portal starts, **Then** it stops with a message naming both, rather than one listing hiding the other.
10. **Given** any of these mistakes, **When** the portal starts under a production web server rather than a management command, **Then** it still stops, because the configuration is checked when the type is registered and not by Django's system checks.

### US-4 — A developer builds a component in code when a field list cannot say it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A portal needs a filter set chosen at start-up according to which optional dependency is installed. The developer overrides `get_filterset_class()` on the configuration and returns their own, and every part of the framework that needs a filter set for that type gets it.

**Acceptance scenarios**

1. **Given** a configuration overriding `get_form_class()` to return a hand-written class, **When** the framework asks that configuration for a form class, **Then** the overridden class is returned.
2. **Given** that same configuration, **When** any other component is requested, **Then** it is generated as normal.
3. **Given** an overridden accessor, **When** it is called twice, **Then** the override runs both times, because nothing is cached.
4. **Given** an overridden accessor, **When** any part of the framework needs that component, **Then** it reaches it through the accessor, so no part of the framework can receive the generated class in place of the override.

### US-5 — A developer finds out what a portal has registered — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A developer building a page across every sample type asks the registry which types exist and gets each one's configuration, without naming a model in their own code.

**Acceptance scenarios**

1. **Given** three registered sample types and two measurement types, **When** `registry.samples` is read, **Then** it returns the three sample models and no measurement model.
2. **Given** the same, **When** `registry.measurements` is read, **Then** it returns the two measurement models.
3. **Given** the same, **When** `registry.models` is read, **Then** it returns all five, and `registry.get_all_configs()` returns their five configurations.
4. **Given** a registered type, **When** `registry.get_for_model()` is called with the model class or with the string `"app_label.model_name"`, **Then** the same configuration is returned for both.
5. **Given** a model that is not registered, **When** `registry.is_registered()` is asked about it, **Then** it answers `False` without raising. **Given** a template that asks what the registry knows about such a model, **Then** it gets nothing and no error.

### US-6 — A developer relies on the sample and measurement bases — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** two registered sample types holding records, **When** samples are queried without naming a type, **Then** each comes back as its own type, carrying that type's fields. The same holds for measurements.
2. **Given** an attempt to create a bare `Sample` or a bare `Measurement`, **When** it is made through validation, a form, the administration interface, the manager, a direct save or loading a fixture, **Then** every route refuses it.
3. **Given** the framework's own test factories, **When** a test needs a sample or a measurement, **Then** it builds one through a concrete type's factory, because the framework's own sample and measurement factories are abstract and never create a bare record.
4. **Given** registered types, **When** an administrator adds a sample or a measurement in the administration interface, **Then** it asks which type, offers every registered type of that kind and nothing else, and opens that type's own admin page.

### US-7 — A developer builds a type on the framework's base configuration — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** a sample type whose configuration inherits `BaseSampleConfiguration` and declares no field list, **When** its components are generated, **Then** they carry the fields every sample has (its name, dataset, local ID, status, location and image), without the developer restating them.
2. **Given** a sample type on that base that declares `fields`, **When** its components are generated, **Then** that list is used for every component.
3. **Given** a measurement type whose configuration inherits `BaseMeasurementConfiguration` and lists its own `fields`, **When** its form, table and filter set are generated, **Then** each carries the fields every measurement has, followed by the type's own.
4. **Given** the demo portal, **When** its types are read, **Then** at least three sample types and two measurement types are registered, most of them on these bases, and between them they cover a bare field list, per-component field lists, a custom component class and an overridden accessor.

### US-8 — A developer builds a measurement type on the framework's base and still replaces one component — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1011 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/898

**Acceptance scenarios**

1. **Given** a measurement type whose configuration inherits `BaseMeasurementConfiguration` and declares `table_class`, `form_class` or `filterset_class`, **When** it is registered, **Then** it is accepted, the supplied class is used, and the other components still carry the fields every measurement has with the type's own.
2. **Given** a configuration on that base that declares the same component's field list and class itself, **When** it is registered, **Then** it is refused as in US-3.

### US-9 — A developer's type is named and described by its own model unless its configuration says otherwise — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1011 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/899

**Acceptance scenarios**

1. **Given** a configuration of any type, on any of the framework's bases, that declares no display name, **When** the type's display name is asked for, **Then** it is the model's verbose name. A measurement type on `BaseMeasurementConfiguration` is not named "Measurement".
2. **Given** a configuration that declares no description, **When** the type's description is asked for, **Then** it falls back to the model's verbose name.
3. **Given** a configuration that declares a display name or a description, **When** it is asked for, **Then** the declared one is returned.

### US-10 — A developer's type inherits the form and filter behaviour every sample or measurement needs — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A developer writing a form or a filter set for a type inherits the common behaviour rather than restating it, and a type that supplies neither gets the same behaviour from what the registry generates.

**Acceptance scenarios**

1. **Given** a filter set for a type that inherits `SampleFilterMixin` or `MeasurementFilterMixin`, **When** its filters are read, **Then** every filter the mixin declares is present alongside the type's own.
2. **Given** a form for a type that inherits `SampleFormMixin` or `MeasurementFormMixin`, **When** it is drawn, **Then** the fields every record of that kind has carry the controls the mixin configures.
3. **Given** a form that inherits a form mixin and is given the request of a signed-in person, **When** its dataset choices are read, **Then** they are the datasets that person may add records to, and no others.
4. **Given** a form that inherits a form mixin and is given no signed-in person, **When** its dataset choices are read, **Then** it offers no dataset at all.
5. **Given** a registered type that supplies neither a form nor a filter set, **When** the registry generates them, **Then** both carry the mixins' behaviour rather than plain defaults.
6. **Given** a form that defines guidance text for a field, **When** the field is drawn, **Then** the guidance text is there. **Given** any control the form offers, **Then** every address it refers to resolves.

### US-11 — A developer declares which fields a type's search covers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A portal's rock samples are usually looked up by their rock type. The developer adds `search_fields = ["rock_type"]` to the configuration, and a word typed into the rock samples listing's search box also finds rock samples by their type.

**Acceptance scenarios**

1. **Given** a type whose configuration declares no search fields, **When** a word from a record's name is searched in its listing, **Then** that record is found and unrelated records are not. A sample is also found by its local ID, and any record by its portal ID.
2. **Given** a type whose configuration declares search fields, **When** a word held only by one of those fields is searched, **Then** the matching records are found, as well as any found by the fields searched by default.
3. **Given** a declared search field that follows a relation, such as the name of the dataset a sample belongs to, **When** a word from it is searched, **Then** it is honoured.
4. **Given** a word held only by a field that is neither declared nor searched by default, **When** it is searched, **Then** no record is found on the strength of it.
5. **Given** a declared search field that does not exist, or that is not a text field (`CharField` or `TextField`), **When** the type is registered, **Then** registration fails with a message naming the type and the field, rather than the search failing on a visitor's first word.

### US-12 — A developer gives a type its own record page with one template — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A portal that defines a rock sample type adds a panel of rock properties and a rock-type badge to its samples' pages by providing one template that fills the blocks it wants and keeps everything else.

**Acceptance scenarios**

1. **Given** a sample type that provides `<app_label>/<model_name>_overview.html`, **When** one of its samples is opened, **Then** the page uses that template, and the blocks it did not fill show the shared content.
2. **Given** a subtype of that type with no template of its own, **When** one of its samples is opened, **Then** its parent type's template is used.
3. **Given** a sample type with no template of its own anywhere in its ancestry, **When** one of its samples is opened, **Then** the shared sample page is used.
4. **Given** a measurement type with its own template, a subtype without one and a type with none in its ancestry, **When** a measurement of each is opened, **Then** the template is chosen the same way as for samples.
5. **Given** a type's template, **When** the portal starts, **Then** it is found by its name alone, with no registration step and no Python.
6. **Given** a type's template that adds a panel and changes the header's badges, **When** it is drawn with the shared overview components, **Then** the panel looks and behaves like the page's own (FS-009).
7. **Given** a project or a dataset, **When** its page is opened, **Then** no template is looked for by type; a portal changes those pages by overriding their template in the usual way.
8. **Given** a type whose model declares a plain manager of its own, **When** one of its records is opened by its dataset's team or by a visitor, **Then** the page opens for the team and answers "not found" to a visitor who may not see it, as for any other type (FS-008).
9. **Given** the demo portal, **When** its records are opened, **Then** one sample type and one measurement type have pages of their own, and one of each uses the shared page.

### US-13 — A user finds every sample and measurement type in the portal's navigation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

**Acceptance scenarios**

1. **Given** registered sample types, **When** any page is opened, **Then** each appears in the navigation under Samples, named by its plural name.
2. **Given** registered measurement types, **When** any page is opened, **Then** each appears under Measurements.
3. **Given** a newly registered type, **When** the portal starts, **Then** its entry is there with no navigation written for it.
4. **Given** a navigation entry, **When** it is selected, **Then** that type's listing opens.
5. **Given** a portal with no registered types of one kind, **When** the navigation is drawn, **Then** no empty heading is shown for that kind.
6. **Given** a portal that has not installed the collections application, or that has removed the Samples or Measurements heading, **When** any page is opened, **Then** the navigation is still drawn.

### US-14 — A user moves between the listings of one kind — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A reader looking at the listing of rock samples sees a tab for every sample type the portal holds, each with how many records it lists, and opens the soil samples in one step.

**Acceptance scenarios**

1. **Given** a sample type's listing, **When** it is drawn, **Then** a row of tabs above the table offers every registered sample type's listing and no measurement type's. A measurement type's listing likewise offers only measurement types.
2. **Given** that row, **When** it is drawn, **Then** each tab counts the records its listing shows, the most numerous type comes first, and types with the same count are in order of name.
3. **Given** that row, **When** it is drawn, **Then** the listing being viewed is marked as current.
4. **Given** that row, **When** another type is chosen, **Then** that type's listing opens.
5. **Given** a portal with exactly one registered type of a kind, **When** its listing is drawn, **Then** the row holds that one tab, marked current, and offers no journey elsewhere.
6. **Given** a listing that has been searched and filtered, **When** another type is chosen, **Then** that listing opens unfiltered rather than carrying terms that mean nothing to it.

### US-15 — A user reads what the registry says about a record's type — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/900

A researcher opening a measurement wants to know what kind of measurement it is and the protocol it follows. They open the type badge in its header and read the type's description, its keywords, who maintains its schema and the protocol citation.

**Acceptance scenarios**

1. **Given** a sample or a measurement whose type the registry describes, **When** the type badge in its header is activated, **Then** a dialog shows the type's description, its keywords, the authority that maintains its schema and the protocol citation, whichever of those the registry has.
2. **Given** a protocol citation with a DOI, **When** the dialog is read, **Then** the citation links to the DOI's resolver.
3. **Given** a type the registry does not describe, **When** its record's page is opened, **Then** the badge is plain and opens nothing.
4. **Given** the dialog, **When** it is used by keyboard or assistive technology, **Then** it is announced by the type's name ("About <type>") and closes from its close control or by selecting outside it.

## Behaviour

### Registering a type

- A type is registered with the `@register` decorator (`fairdm.registry.register`, also `fairdm.register`) on a configuration class, a subclass of `ModelConfiguration` written as class attributes, the way `Meta` and `ModelAdmin` are. `SampleConfig` and `MeasurementConfig` are empty subclasses of it, named to read better at the call site. `registry` (`FairDMRegistry`) holds every registration: `register`, `get_for_model`, `is_registered`, `samples`, `measurements`, `models` and `get_all_configs`.
- The configuration's attributes: `model`; `fields` (shared by every component that names no list of its own) and `exclude`; one field list per component (`form_fields`, `table_fields`, `filterset_fields`, `serializer_fields`, `admin_list_display`); one class per component (`form_class`, `table_class`, `filterset_class`, `serializer_class`, `admin_class`), each a class or its dotted path; `search_fields`; `resource_fields`, the spreadsheet columns (FS-018); `metadata` (`ModelMetadata`: `description`, `authority` as an `Authority`, `keywords`, `repository_url`, `citation` as a `Citation`, `maintainer`, `maintainer_email`); `display_name` and `description`.
- Five components are generated, each by its factory in `fairdm/registry/factories.py` and listed in `COMPONENTS`: the form (`FormFactory`, built on `SampleFormMixin` or `MeasurementFormMixin`), the table (`TableFactory`, built on the collections app's `SampleTable` or `MeasurementTable`), the filter set (`FilterFactory`, built on `SampleFilterMixin` or `MeasurementFilterMixin`, with the type's search fields), the serializer (`SerializerFactory`, leaving out `options` and `tags` by default) and the admin class (`AdminFactory`, built on `SampleChildAdmin` or `MeasurementChildAdmin`). Each is reached through its accessor, `get_form_class()`, `get_table_class()`, `get_filterset_class()`, `get_serializer_class()` and `get_admin_class()`; `get_search_fields()` and `get_table_schema()` (FS-018) are accessors too. A component's own field list wins, then `fields`, then the default list (`FieldInspector.get_default_fields()` in `fairdm/utils/inspection.py`, the one implementation, which leaves out `password` by exact name through `NEVER_DEFAULT`); `exclude` applies last. Nothing is cached and generating touches no database.
- Every check runs when the configuration is built at registration, and raises at once: the model is required, a component's field list and class may not both be declared, every field path resolves segment by segment, every search field resolves to a text field, a supplied class subclasses its component's base, and a supplied admin is built on the child admin of its hierarchy. The registry adds that the model is a concrete subclass of `Sample` or `Measurement` and not registered already. The errors are `ConfigurationError`, `FieldValidationError` (naming the type, the attribute, the value and a close match), `DuplicateRegistrationError` (carrying where the first registration was made), `ImproperlyConfigured`, and `ValueError` for a class with no `model`; asking for a type that is not registered raises `NotRegisteredError`, which is a `KeyError`. The registry adds no Django system checks.
- Registering a type registers its admin class with the admin site, unless the model is there already, in which case the portal's own registration stands; any other failure propagates.
- `get_display_name()` and `get_description()` default to the model's verbose name; `get_slug()` is the model name, which a type's listing address and URL name are built from; `get_verbose_name_plural()` names its navigation entry and its tab. Templates ask the registry through the `get_registry_info` tag, which returns nothing for a model that is not registered.

### The sample and measurement bases

- `Sample` and `Measurement` are polymorphic bases. A query returns each record as its own type (FS-007). A bare base record is refused by the model's `clean()` (a validation error in a form or the admin) and by a `pre_save` receiver on each base (`refuse_base_record` in `fairdm/core/dataset/receivers.py`), which also covers the manager, a direct save and loading a fixture. `bulk_create` on the sample and measurement querysets refuses a row whose type is unset or the base itself, and refuses a row typed as a registered type unless the caller passes `child_rows_follow=True` to say it inserts the type's own rows straight after (the demo's large-dataset seed does); a registered type's own class is saved through `save()`. The framework's `SampleFactory` and `MeasurementFactory` are abstract; a portal's factories, and the demo's, are concrete.
- The admin's parent classes, `SampleParentAdmin` and `MeasurementParentAdmin`, take their child models from `registry.samples` and `registry.measurements`.
- `BaseSampleConfiguration` (`fairdm/core/sample/config.py`) declares `fields` only: name, dataset, local ID, status, location and image. `BaseMeasurementConfiguration` (`fairdm/core/measurement/config.py`) declares `fields` and, in `COMMON_FIELDS`, the fields every measurement's form, table and filter set carries, and appends a type's own `fields` to them. It declares no field list per component, so a type that supplies a form, table or filter set class is accepted and the other components are still generated. It declares no display name or description.

### The form and filter a type inherits

- `SampleFormMixin` and `MeasurementFormMixin` take the request as `request`. Their dataset field offers the datasets the person may edit (`Dataset.all_objects.accessible_to(user, ContributionLevel.EDIT)`), nothing when no one is signed in (with a logged warning), and on a record that already exists only to someone who may manage it (FS-008). They draw the location input (FS-017), and the sample mixin draws its status as a drop-down. The concrete `SampleForm` and `MeasurementForm` are the samples' and measurements' own (FS-013, FS-014).
- `SampleFilterMixin` and `MeasurementFilterMixin` are `FilterSet` subclasses with no model, so the filters they declare survive inheritance; a type's filter set extends their `Meta.fields`. The sample mixin declares a search (`q`), status, dataset, description and date range; the measurement mixin a search, dataset, sample, measurement type (the registered types only), description and date range. `toolbar_filters` names the ones a table draws in its toolbar. What their record filters offer is FS-010's rule.

### A type's search fields

- `search_fields` adds fields to what every record of its kind is searched by: the name, local ID and portal ID of a sample or a measurement (`SearchFields` in `fairdm/core/searching.py`). `get_search_fields()` returns both, and the generated filter set's `q` filter searches them; a type that supplies its own filter set decides its own `q`. Each entry is a field path that must end in a `CharField` or `TextField`, the same test the admin's own search fields use.
- Indexing a field a developer declares is the developer's to do. The fields searched by default, their index, and search itself are FS-010's.

### A type's place in navigation, and its listing

- The navigation (`fairdm/menus.py`, imported by `fairdm/apps.py`, so it does not depend on the collections app) declares Samples and Measurements headings, each hidden when nothing of its kind is registered. `CollectionsConfig.populate_data_collection_menu()` in `fairdm/contrib/collections/apps.py` adds one entry per registered type, named by its plural verbose name and leading to `<slug>-list`, and recreates a heading, with the same check, that a portal has removed.
- `DataTableView.get_urls()` in `fairdm/contrib/collections/views.py` gives every registered type a listing at `collections/samples/<slug>/` or `collections/measurements/<slug>/`, named `<slug>-list` like `project-list` and `dataset-list`, and raises `ImproperlyConfigured` naming both types when two would share an address. What a listing shows, which records and with which columns and filters, is FS-013's and FS-014's.
- Above each listing's table, `DataTableView.get_listing_entries()` builds the row of tabs, one per type of the listed kind with its count, ordered by count and then name, and `<c-list.type-tabs>` (`fairdm/templates/cotton/list/type_tabs.html`) draws it as links that swap the page's content in place. A link carries no search or filter. A record's Samples and Measurements tabs draw the same row (FS-013, FS-014).

### A type's own record page and its badge

- A sample's and a measurement's overview plugins subclass `TypedOverviewPlugin` (`fairdm/core/plugins.py`) with `base_model` set to `Sample` or `Measurement`. `get_template_names()` offers `<app_label>/<model_name>_overview.html` for each concrete class from the record's own type up to the base, then the shared `sample/sample_overview.html` or `measurement/measurement_overview.html`. A type's template extends the shared one and fills its `overview.` blocks (FS-009). Naming a `base_model` gives a subclass a check that reads through the base model's manager, so a type's own manager does not decide who may open the page; a subclass that names none refuses every record. Who may open a record is FS-008's.
- `TypedOverviewPlugin.get_type_info()` reads the registry: the description, the authority, the protocol citation (a bare DOI made a doi.org link) and the keywords, or nothing when the registry holds none. `overview/includes/type_badge.html` draws the badge as a button opening a `<dialog>` named by its `aria-label` when there is something to show, and as a plain tag when there is not.
- The demo's `demo/rocksample_overview.html` and `demo/xrfmeasurement_overview.html` are the worked examples.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **The registry is the one place a portal declares its types**, and a registration is enough to get every part of the portal a type needs.
- **The accessor is a method, `get_<component>_class()`, and it is the only way in**, so a portal can override it and nothing in the framework reaches around an override. Nothing is cached: generating costs a fraction of a millisecond.
- **Every mistake is refused at registration**, which runs at import on every start, production included, and never as a system check. A field list and a class for one component are refused together, following Django.
- **Validation checks that names exist and paths resolve, not whether a field suits a component.** A search field is the exception: it must be a text field, because any field accepts the lookup search uses and a lookup test would refuse nothing.
- **A portal's own admin registration wins**; every other admin failure propagates.
- **Generated components carry the framework's mixins**, so a type that writes no form or filter set still gets their behaviour, and the mixins are real bases whose filters survive inheritance.
- **The bare `Sample` and `Measurement` can never be stored**, by any route, and the framework's own factories are abstract.
- **A type's declared search fields add to what every record of its kind is searched by**; ranking and partial words belong to search itself (FS-010).
- **A listing is addressed and named apart from records**, under `collections/`, and named like the portal's other lists. Two types that would share an address stop the portal.
- **Every registered type appears in the navigation and may not decline it**, and moving to another type's listing never carries terms across.
- **A type's page is chosen by template name alone**, for samples and measurements only, because those are the records portals subclass.

## Out of scope

- What a sample or a measurement carries, its create page, what its page shows, its delete rules, what its listing shows and the concrete `SampleForm`, `SampleFilter`, `MeasurementForm` and `MeasurementFilter`: FS-013 (samples) and FS-014 (measurements). A measurement type nominating its value: FS-014.
- The editing pages a registered type receives, the overview page's blocks and shared panels: FS-009. Querying the bases and the portal ID: FS-007. Who may open, change or delete a record: FS-008.
- Search, sorting, filters, what a record filter offers, the indexes behind search, ranking and partial words: FS-010.
- A type's spreadsheet columns, `resource_fields` and `get_table_schema()`: FS-018. A type's records in the API: FS-020. Locations: FS-017.
- Plugins on a type's pages, and packaging a domain schema as an addon: FS-022.
- Caching generated components, carrying units in the registry, and letting a measurement type opt out of its own page.

## Code

- `fairdm/registry/` (`config.py`: `ModelConfiguration`, `SampleConfig`, `MeasurementConfig`, `ModelMetadata`, `Authority`, `Citation`, `COMPONENTS`, `flatten_fields`; `registry.py`: `FairDMRegistry`, `registry`, `register`; `factories.py`: `FormFactory`, `TableFactory`, `FilterFactory`, `SerializerFactory`, `AdminFactory`, `PublishedChoicesMixin`; `exceptions.py`), `fairdm/utils/inspection.py` (`FieldInspector`), `fairdm/templatetags/fairdm.py` (`get_registry_info`)
- `fairdm/core/sample/config.py` (`BaseSampleConfiguration`), `fairdm/core/measurement/config.py` (`BaseMeasurementConfiguration`)
- `fairdm/core/sample/forms.py` (`SampleFormMixin`), `fairdm/core/sample/filters.py` (`SampleFilterMixin`), `fairdm/core/measurement/forms.py` (`MeasurementFormMixin`), `fairdm/core/measurement/filters.py` (`MeasurementFilterMixin`), `fairdm/core/searching.py` (`SearchFields`, the fields each kind of record is searched by)
- `fairdm/core/sample/models.py` and `fairdm/core/measurement/apps.py` (the `pre_save` guards), `fairdm/core/sample/admin.py` (`SampleChildAdmin`, `SampleParentAdmin`), `fairdm/core/measurement/admin.py` (`MeasurementChildAdmin`, `MeasurementParentAdmin`), `fairdm/factories/core.py`
- `fairdm/menus.py`, `fairdm/apps.py`, `fairdm/contrib/collections/apps.py` (`CollectionsConfig`), `fairdm/contrib/collections/views.py` (`DataTableView.get_urls`, `get_listing_entries`), `fairdm/contrib/collections/templates/collections/listing.html`, `fairdm/templates/cotton/list/type_tabs.html`
- `fairdm/core/plugins.py` (`TypedOverviewPlugin`), `fairdm/templates/overview/includes/type_badge.html`, `demo/config.py`, `demo/templates/demo/rocksample_overview.html`, `demo/templates/demo/xrfmeasurement_overview.html`
- Docs: `docs/framework/reference/registering-types/`, `docs/portal-developers/guides/registering-a-type.md`, `docs/portal-developers/reference/form-and-filter-mixins.md`, `docs/framework/guides/templates-and-components.md`, `docs/framework/guides/the-registry.md`, `docs/portal-developers/guides/registering-a-type.md`, `add-a-sample-type.md`, `add-a-measurement-type.md`, `search-a-registered-type-by-more-than-its-name.md`, `give-a-sample-or-measurement-type-its-own-overview-page.md`, and `docs/adr/0006-generated-components-carry-the-framework-mixins.md`, `0016-the-framework-indexes-the-fields-it-searches-by-default.md`, `0017-listings-are-addressed-and-named-apart-from-records.md`, `0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md`
