# Template tags

FairDM ships three tag libraries: `fairdm` for markdown, units, the registry, fields and permissions, `plugin_tags` for plugin addresses and the viewer's level on a record, and `contributor_tags` for contributions, roles and names.

A template loads a library before it uses its tags:

```django
{% load fairdm plugin_tags contributor_tags %}
```

A tag is written `{% name … %}` and puts its value into the page. Add `as variable` to keep the value instead, as for any Django simple tag. A filter is written `{{ value|name }}` or `{{ value|name:"argument" }}`. Each entry names its form, what it takes, what it returns and what it raises. [Templates and components](../guides/templates-and-components.md) teaches how to use them in a page.

## The `fairdm` library

Entries are in the order of {py:mod}`fairdm.templatetags.fairdm`.

### `is_active`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.is_active`.

- **Takes**: `url`, a path prefix. It reads `request` from the context.
- **Returns**: `"active"` when the request's path starts with `url`, and `""` otherwise.
- **Raises**: `KeyError` when the context holds no `request`.

```django
<li class="{% is_active '/datasets/' %}">Datasets</li>
```

### `notation`

Filter, {py:func}`~fairdm.templatetags.fairdm.notation_filter`.

- **Takes**: a vocabulary concept, such as the `type` of a description, or `None`.
- **Returns**: the concept's `skos:notation`, or `""` when there is no concept or it has no notation.

```django
{{ description.type|notation }}
```

### `unit`

Filter, {py:func}`~fairdm.templatetags.fairdm.unit`.

- **Takes**: a unit string that the unit library understands, or a unit object.
- **Returns**: the unit as plain text in its symbols, with powers as superscript digits. `"g/cm**3"` gives `g/cm³`.
- **Raises**: `UndefinedUnitError` for a name the unit library does not know, and `UnboundLocalError` for a value that is neither a string nor a unit.

```django
{{ "g/cm**3"|unit }}
```

### `get_registry_info`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.get_registry_info`.

- **Takes**: a model class, a model instance or a queryset.
- **Returns**: the model's [registry](registry.md) configuration, or `None` when the model is not registered. Python code calls `registry.get_for_model()`, which raises for an unregistered model.

```django
{% get_registry_info object as info %}
```

### `display_url`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.display_url`.

- **Takes**: `url`, a string.
- **Returns**: the address with `https://`, `http://` and every `www.` removed. `https://www.example.org/data` gives `example.org/data`.

```django
{% display_url object.url %}
```

### `get_field`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.get_field`.

- **Takes**: `obj`, a model instance or class, and `fname`, a field name.
- **Returns**: the model field, or `None` when the model has no field of that name.

```django
{% get_field object "core_number" as field %}{{ field.verbose_name }}
```

### `get_field_and_value`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.get_field_and_value`.

- **Takes**: `obj`, a model instance, and `fname`, a field name.
- **Returns**: a dictionary with `field`, the model field, and `value`, the instance's value for it.
- **Raises**: `FieldDoesNotExist` when the model has no field of that name.

```django
{% get_field_and_value object "core_number" as pair %}{{ pair.field.verbose_name }}: {{ pair.value }}
```

### `get_fields`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.get_fields`.

- **Takes**: `obj`, a model instance, and `fields`, a list of field names from the context.
- **Returns**: a list of `(field, value)` pairs in the order of `fields`.
- **Raises**: `FieldDoesNotExist` for a name the model does not have.

```django
{% get_fields object field_names as pairs %}
{% for field, value in pairs %}{{ field.verbose_name }}: {{ value }}{% endfor %}
```

### `edit_url`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.edit_url`.

- **Takes**: `obj`, a model instance with a `uuid`, and `fields`, an optional list of field names.
- **Returns**: the address of the URL named `<model name>-update`, followed by `?fields=` and the names joined by commas when `fields` is given.
- **Raises**: `NoReverseMatch` for every FairDM model, because FairDM defines no URL with a name of that form. [`plugin_url`](#plugin_url) with an editing page's name reaches the pages FairDM does define, and [Record editing pages](record-editing-pages.md) lists them.

```django
{% edit_url object %}
```

### `avatar_url`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.avatar_url`.

- **Takes**: `contributor`, a person or organization, or `None`.
- **Returns**: the address of the contributor's uploaded image. For `None` or a contributor without an image it returns the markup of the default person icon, an `<svg>` element, not an address. Other keyword arguments are ignored.

```django
{% avatar_url person %}
```

### `thumbnail_url`

Filter, {py:func}`~fairdm.templatetags.fairdm.thumbnail_url`. It replaces easy-thumbnails' filter of the same name, so load `fairdm` after `thumbnail` in a template that loads both.

- **Takes**: an image field's file, and the name of a size in `THUMBNAIL_ALIASES`.
- **Returns**: the thumbnail's address, or `""` when there is no image or it cannot be read. A thumbnail that cannot be made logs a warning that names the file.
- **Raises**: the underlying error when [`THUMBNAIL_DEBUG`](../../portal-developers/reference/settings.md#thumbnail_debug) is on.

```django
<img src="{{ project.image|thumbnail_url:'core_small' }}" alt="">
```

### `plugin_url` (deprecated)

Simple tag, {py:func}`~fairdm.templatetags.fairdm.plugin_url`. It repeats [`plugin_url`](#plugin_url) of `plugin_tags`, which replaces it. Load the tag from `plugin_tags`.

```django
{% load plugin_tags %}
{% plugin_url "loans" %}
```

### `safe_markdown`

Filter, {py:func}`~fairdm.templatetags.fairdm.safe_markdown`.

- **Takes**: markdown text.
- **Returns**: sanitised HTML, marked safe so the template does not escape it again. The extensions are those in [`FAIRDM_MARKDOWN_EXTENSIONS`](../../portal-developers/reference/settings.md#fairdm_markdown_extensions). The editor's live preview calls the same function.

```django
{{ project.description|safe_markdown }}
```

### `has_perms`

Filter, {py:func}`~fairdm.templatetags.fairdm.has_perms`.

- **Takes**: a collection of permission names, and permission names separated by commas with no spaces.
- **Returns**: `True` when the collection holds at least one of them.

```django
{% if perms_list|has_perms:"project.change_project,project.delete_project" %}…{% endif %}
```

### `has_permission`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.has_permission`.

- **Takes**: permission names separated by commas with no spaces.
- **Returns**: `True` when `user_permissions` in the context holds one of them, or failing that when `user` holds one for the whole portal. It never asks about a particular record, and [`holds_level`](#holds_level) does.

```django
{% has_permission "dataset.change_dataset" as may_edit %}
```

### `get_related_field`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.get_related_field`.

- **Takes**: `obj`, a model instance, and `field_name`, attribute names joined by double underscores.
- **Returns**: a pair of the object that holds the last attribute and that attribute's name, not its value. It returns `(None, None)` when an object part-way along the path is `None`.
- **Raises**: `AttributeError` when a name before the last does not exist.

```django
{% get_related_field sample "dataset__project__name" as found %}
```

### `permalink`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.permalink`.

- **Takes**: `record`, any record with a portal ID. It reads `request` from the context.
- **Returns**: the record's absolute [permalink](permalinks.md) for the current request.
- **Raises**: `KeyError` when the context holds no `request`.

```django
{% permalink sample as link %}
```

### `on_own_profile`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.on_own_profile`.

- **Takes**: nothing. It reads `request` from the context.
- **Returns**: `True` on a page of the signed-in person's own profile, and `False` on another person's profile, on any other page and for a visitor.

```django
{% on_own_profile as on_profile %}
```

### `on_menu_page`

Simple tag, {py:func}`~fairdm.templatetags.fairdm.on_menu_page`.

- **Takes**: one or more `section` strings, each the URL namespaces and view names that one dock item holds.
- **Returns**: `True` when the page is in none of the sections and is not the signed-in person's own profile, and `False` otherwise. The mobile dock marks its Menu item current with it.

```django
{% on_menu_page "home" "project-list project-create project" as on_menu %}
```

## The `plugin_tags` library

Entries are in the order of {py:mod}`fairdm.contrib.plugins.templatetags.plugin_tags`.

### `plugin_url`

Simple tag, {py:func}`~fairdm.contrib.plugins.templatetags.plugin_tags.plugin_url`.

- **Takes**: `view_name`, the URL name of a [plugin](plugins.md) page, then any positional or keyword arguments the address takes. The record is `non_polymorphic_object` in the context when it holds one, and `object` otherwise.
- **Returns**: the address of that page for the record, or `""` when the context holds neither. The arguments the record's addressing needs, such as its `uuid`, are filled in from the record.
- **Raises**: `NoReverseMatch` when the record's type has no page of that name.

```django
{% plugin_url "loans" %}
```

### `holds_level`

Simple tag, {py:func}`~fairdm.contrib.plugins.templatetags.plugin_tags.holds_level`.

- **Takes**: `level`, one of `"view"`, `"edit"` or `"manage"`, and `record`, a project, dataset, sample or measurement.
- **Returns**: `True` when the viewer holds that level or a higher one, through a contribution on the record, on a record above it or through a portal role. `False` for a visitor, for a record that is none of the four and when the context holds no `request`.
- **Raises**: `ValueError` for any other level.

[Contribution levels and record access](contribution-levels-and-record-access.md) lists what each level allows.

```django
{% holds_level "edit" object as can_edit %}
```

## The `contributor_tags` library

Entries are in the order of {py:mod}`fairdm.contrib.contributors.templatetags.contributor_tags`. A role's address is its concept's URI in the contributor roles vocabulary, such as `https://w3id.org/fairdm/vocabularies/contributor-roles/creator`.

### `by_role`

Filter, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.by_role`.

- **Takes**: a queryset of contributions, and role addresses separated by commas or a list of addresses.
- **Returns**: the contributions that hold at least one of the roles. With no argument, the queryset unchanged.

```django
{{ dataset.contributors.all|by_role:"https://w3id.org/fairdm/vocabularies/contributor-roles/creator" }}
```

### `has_role`

Filter, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.has_role`.

- **Takes**: one contribution, and role addresses separated by commas or a list of addresses.
- **Returns**: `True` when the contribution holds one of the roles. With no argument it returns the contribution itself, which a template reads as true.

```django
{% if contribution|has_role:"https://w3id.org/fairdm/vocabularies/contributor-roles/contact-person" %}…{% endif %}
```

### `as_contributor`

Filter, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.as_contributor`.

- **Takes**: a contribution, a contributor or `None`.
- **Returns**: the person or organization behind a contribution, or the contributor itself turned into its person or organization. `None` for `None`.

```django
{% with person=contribution|as_contributor %}{{ person.name }}{% endwith %}
```

### `as_contributors`

Filter, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.as_contributors`.

- **Takes**: a list of contributions or contributors, or `None`.
- **Returns**: a list of persons and organizations. `None` gives an empty list, and a `None` among the values is dropped.

```django
{% for contributor in dataset.contributors.all|as_contributors %}…{% endfor %}
```

### `contributor_name`

Simple tag, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.contributor_name`.

- **Takes**: `contributor`, a person or organization, and `name_format`, an optional format as the `format` attribute of [`c-contributor.name`](components.md#c-contributor-name) accepts.
- **Returns**: the contributor's `name`, or with a format a person's name in that format. An organization ignores the format. `None` gives `""`.

```django
{% contributor_name person "family_given" %}
```

### `split_contributors`

Simple tag, {py:func}`~fairdm.contrib.contributors.templatetags.contributor_tags.split_contributors`.

- **Takes**: `values`, contributions or contributors, `limit`, how many to show, where `0` shows everyone, and `total`, the real count when `values` is already cut short.
- **Returns**: a dictionary with `shown`, the contributors to name, `more`, how many are left out, and `total`. When only one would be left out, it is named too.

```django
{% split_contributors dataset.contributors.all 3 as split %}
{% if split.more %}and {{ split.more }} more{% endif %}
```
