# Template tags

A template reaches FairDM's markdown, units, registry, fields, permissions, contributor names, recent activity and import dialog through five tag libraries.

The `fairdm` library holds the general tags, `plugin_tags` the plugin addresses and the viewer's level on a record, and `contributor_tags` the contributions, roles and names. `recent_activity_tags` comes with `fairdm.contrib.activity` and `import_tags` with `fairdm.contrib.import_export`. A template loads a library before it uses its tags:

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: load #}"
:end-before: "{# example: is-active #}"
:caption: reference/templates/reference/tags.html
```

A tag is written `{% name … %}` and puts its value into the page. Add `as variable` to keep the value instead, as for any Django simple tag. A filter is written `{{ value|name }}` or `{{ value|name:"argument" }}`. Each entry gives its form in the signature and then what it accepts, returns and raises.

## The `fairdm` library

Entries are in the order of {py:mod}`fairdm.templatetags.fairdm`.

### {py:func}`~fairdm.templatetags.fairdm.is_active`

- **Signature**: `{% is_active url %}`, a simple tag.
- **Accepts**: `url`, a path prefix. It reads `request` from the context.
- **Returns**: `"active"` when the request's path starts with `url`, and `""` otherwise.
- **Raises**: `KeyError` when the context holds no `request`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: is-active #}"
:end-before: "{# example: notation #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.notation_filter`

- **Signature**: `{{ concept|notation }}`, a filter.
- **Accepts**: A vocabulary concept, such as the `type` of a description, or `None`.
- **Returns**: The concept's `skos:notation`, or `""` when there is no concept or it has no notation.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: notation #}"
:end-before: "{# example: unit #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.unit`

- **Signature**: `{{ value|unit }}`, a filter.
- **Accepts**: A unit string that the unit library understands, or a unit object.
- **Returns**: The unit as plain text in its symbols, with powers as superscript digits. `"g/cm**3"` gives `g/cm³`.
- **Raises**: `UndefinedUnitError` for a name the unit library does not know, and `UnboundLocalError` for a value that is neither a string nor a unit.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: unit #}"
:end-before: "{# example: get-registry-info #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.get_registry_info`

- **Signature**: `{% get_registry_info model_or_queryset %}`, a simple tag.
- **Accepts**: A model class, a model instance or a queryset.
- **Returns**: The model's [registry](registry.md) configuration, or `None` when the model is not registered. Python code calls `registry.get_for_model()`, which raises for an unregistered model.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: get-registry-info #}"
:end-before: "{# example: display-url #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.display_url`

- **Signature**: `{% display_url url %}`, a simple tag.
- **Accepts**: `url`, a string.
- **Returns**: The address with `https://`, `http://` and every `www.` removed. `https://www.example.org/data` gives `example.org/data`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: display-url #}"
:end-before: "{# example: get-field #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.get_field`

- **Signature**: `{% get_field obj fname %}`, a simple tag.
- **Accepts**: `obj`, a model instance or class, and `fname`, a field name.
- **Returns**: The model field, or `None` when the model has no field of that name.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: get-field #}"
:end-before: "{# example: get-field-and-value #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.get_field_and_value`

- **Signature**: `{% get_field_and_value obj fname %}`, a simple tag.
- **Accepts**: `obj`, a model instance, and `fname`, a field name.
- **Returns**: A dictionary with `field`, the model field, and `value`, the instance's value for it.
- **Raises**: `FieldDoesNotExist` when the model has no field of that name.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: get-field-and-value #}"
:end-before: "{# example: get-fields #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.get_fields`

- **Signature**: `{% get_fields obj fields %}`, a simple tag.
- **Accepts**: `obj`, a model instance, and `fields`, a list of field names from the context.
- **Returns**: A list of `(field, value)` pairs in the order of `fields`.
- **Raises**: `FieldDoesNotExist` for a name the model does not have.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: get-fields #}"
:end-before: "{# example: edit-url #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.edit_url`

- **Signature**: `{% edit_url obj fields %}`, a simple tag. `fields` is optional.
- **Accepts**: `obj`, a model instance with a `uuid`, and `fields`, an optional list of field names.
- **Returns**: The address of the URL named `<model name>-update`, followed by `?fields=` and the names joined by commas when `fields` is given.
- **Raises**: `NoReverseMatch` for every FairDM model, because FairDM defines no URL with a name of that form. [`plugin_url`](#plugin-tags-plugin-url) with an editing page's name reaches the pages FairDM does define, and [Record editing pages](record-editing-pages.md) lists them.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: edit-url #}"
:end-before: "{# example: avatar-url #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.avatar_url`

- **Signature**: `{% avatar_url contributor %}`, a simple tag.
- **Accepts**: `contributor`, a person or organization, or `None`.
- **Returns**: The address of the contributor's uploaded image. For `None` or a contributor without an image it returns the markup of the default person icon, an `<svg>` element, not an address. Other keyword arguments are ignored.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: avatar-url #}"
:end-before: "{# example: thumbnail-url #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.thumbnail_url`

- **Signature**: `{{ source|thumbnail_url:alias }}`, a filter.
- **What it does**: It replaces easy-thumbnails' filter of the same name, so load `fairdm` after `thumbnail` in a template that loads both.
- **Accepts**: An image field's file, and the name of a size in `THUMBNAIL_ALIASES`.
- **Returns**: The thumbnail's address, or `""` when there is no image or it cannot be read. A thumbnail that cannot be made logs a warning that names the file.
- **Raises**: The underlying error when [`THUMBNAIL_DEBUG`](../../portal-developers/reference/settings.md#thumbnail_debug) is on.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: thumbnail-url #}"
:end-before: "{# example: plugin-url-deprecated #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.plugin_url` (deprecated)

- **Signature**: `{% plugin_url view_name %}`, a simple tag.
- **What it does**: Repeats [`plugin_url`](#plugin-tags-plugin-url) of `plugin_tags`, which replaces it. Load the tag from `plugin_tags`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: plugin-url-deprecated #}"
:end-before: "{# example: safe-markdown #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.safe_markdown`

- **Signature**: `{{ content|safe_markdown }}`, a filter.
- **Accepts**: Markdown text.
- **Returns**: Sanitised HTML, marked safe so the template does not escape it again. The extensions are those in [`FAIRDM_MARKDOWN_EXTENSIONS`](../../portal-developers/reference/settings.md#fairdm_markdown_extensions). The editor's live preview calls the same function.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: safe-markdown #}"
:end-before: "{# example: has-perms #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.has_perms`

- **Signature**: `{{ permissions|has_perms:names }}`, a filter.
- **Accepts**: A collection of permission names, and permission names separated by commas with no spaces.
- **Returns**: `True` when the collection holds at least one of them.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: has-perms #}"
:end-before: "{# example: has-permission #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.has_permission`

- **Signature**: `{% has_permission names %}`, a simple tag.
- **Accepts**: Permission names separated by commas with no spaces.
- **Returns**: `True` when `user_permissions` in the context holds one of them, or failing that when `user` holds one for the whole portal. It never asks about a particular record, and [`holds_level`](#holds-level-tag) does.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: has-permission #}"
:end-before: "{# example: get-related-field #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.get_related_field`

- **Signature**: `{% get_related_field obj field_name %}`, a simple tag.
- **Accepts**: `obj`, a model instance, and `field_name`, attribute names joined by double underscores.
- **Returns**: A pair of the object that holds the last attribute and that attribute's name, not its value. It returns `(None, None)` when an object part-way along the path is `None`.
- **Raises**: `AttributeError` when a name before the last does not exist.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: get-related-field #}"
:end-before: "{# example: permalink #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.permalink`

- **Signature**: `{% permalink record %}`, a simple tag.
- **Accepts**: `record`, any record with a portal ID. It reads `request` from the context.
- **Returns**: The record's absolute [permalink](permalinks.md) for the current request.
- **Raises**: `KeyError` when the context holds no `request`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: permalink #}"
:end-before: "{# example: on-own-profile #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.on_own_profile`

- **Signature**: `{% on_own_profile %}`, a simple tag.
- **Accepts**: Nothing. It reads `request` from the context.
- **Returns**: `True` on a page of the signed-in person's own profile, and `False` on another person's profile, on any other page and for a visitor.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: on-own-profile #}"
:end-before: "{# example: on-menu-page #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.templatetags.fairdm.on_menu_page`

- **Signature**: `{% on_menu_page *sections %}`, a simple tag.
- **Accepts**: One or more `section` strings, each the URL namespaces and view names that one dock item holds.
- **Returns**: `True` when the page is in none of the sections and is not the signed-in person's own profile, and `False` otherwise. The mobile dock marks its Menu item current with it.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: on-menu-page #}"
:end-before: "{# example: plugin-url #}"
:caption: reference/templates/reference/tags.html
```

## The `plugin_tags` library

Entries are in the order of {py:mod}`fairdm.plugins.templatetags.plugin_tags`.

(plugin-tags-plugin-url)=
### {py:func}`~fairdm.plugins.templatetags.plugin_tags.plugin_url`

- **Signature**: `{% plugin_url view_name *args **kwargs %}`, a simple tag.
- **Accepts**: `view_name`, the URL name of a [plugin](plugins.md) page, then any positional or keyword arguments the address takes. The record is `non_polymorphic_object` in the context when it holds one, and `object` otherwise.
- **Returns**: The address of that page for the record, or `""` when the context holds neither. The arguments the record's addressing needs, such as its `uuid`, are filled in from the record.
- **Raises**: `NoReverseMatch` when the record's type has no page of that name.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: plugin-url #}"
:end-before: "{# example: holds-level #}"
:caption: reference/templates/reference/tags.html
```

(holds-level-tag)=
### {py:func}`~fairdm.plugins.templatetags.plugin_tags.holds_level`

- **Signature**: `{% holds_level level record %}`, a simple tag.
- **Accepts**: `level`, one of `"view"`, `"edit"` or `"manage"`, and `record`, a project, dataset, sample or measurement.
- **Returns**: `True` when the viewer holds that level or a higher one, through a contribution on the record, on a record above it or through a portal role. `False` for a visitor, for a record that is none of the four and when the context holds no `request`.
- **Raises**: `ValueError` for any other level.

The levels are defined in [Contribution levels and record access](contribution-levels-and-record-access.md).

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: holds-level #}"
:end-before: "{# example: by-role #}"
:caption: reference/templates/reference/tags.html
```

## The `contributor_tags` library

Entries are in the order of {py:mod}`fairdm.contributors.templatetags.contributor_tags`. A role's address is its concept's URI in the contributor roles vocabulary, such as `https://w3id.org/fairdm/vocabularies/contributor-roles/creator`.

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.by_role`

- **Signature**: `{{ contributions|by_role:roles }}`, a filter.
- **Accepts**: A queryset of contributions, and role addresses separated by commas or a list of addresses.
- **Returns**: The contributions that hold at least one of the roles. With no argument, the queryset unchanged.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: by-role #}"
:end-before: "{# example: has-role #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.has_role`

- **Signature**: `{{ contribution|has_role:roles }}`, a filter.
- **Accepts**: One contribution, and role addresses separated by commas or a list of addresses.
- **Returns**: `True` when the contribution holds one of the roles. With no argument it returns the contribution itself, which a template reads as true.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: has-role #}"
:end-before: "{# example: as-contributor #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.as_contributor`

- **Signature**: `{{ value|as_contributor }}`, a filter.
- **Accepts**: A contribution, a contributor or `None`.
- **Returns**: The person or organization behind a contribution, or the contributor itself turned into its person or organization. `None` for `None`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: as-contributor #}"
:end-before: "{# example: as-contributors #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.as_contributors`

- **Signature**: `{{ values|as_contributors }}`, a filter.
- **Accepts**: A list of contributions or contributors, or `None`.
- **Returns**: A list of persons and organizations. `None` gives an empty list, and a `None` among the values is dropped.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: as-contributors #}"
:end-before: "{# example: contributor-name #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.contributor_name`

- **Signature**: `{% contributor_name contributor name_format %}`, a simple tag. `name_format` is optional.
- **Accepts**: `contributor`, a person or organization, and `name_format`, an optional format as the `format` attribute of [`c-contributor.name`](components.md#c-contributor-name) accepts.
- **Returns**: The contributor's `name`, or with a format a person's name in that format. An organization ignores the format. `None` gives `""`.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: contributor-name #}"
:end-before: "{# example: split-contributors #}"
:caption: reference/templates/reference/tags.html
```

### {py:func}`~fairdm.contributors.templatetags.contributor_tags.split_contributors`

- **Signature**: `{% split_contributors values limit total %}`, a simple tag. `total` is optional.
- **Accepts**: `values`, contributions or contributors, `limit`, how many to show, where `0` shows everyone, and `total`, the real count when `values` is already cut short.
- **Returns**: A dictionary with `shown`, the contributors to name, `more`, how many are left out, and `total`. When only one would be left out, it is named too.

```{literalinclude} ../example/reference/templates/reference/tags.html
:language: django
:start-at: "{# example: split-contributors #}"
:caption: reference/templates/reference/tags.html
```

(recent-activity-tag)=
## The `recent_activity_tags` library

Entries are in the order of {py:mod}`fairdm.contrib.activity.templatetags.recent_activity_tags`. The project and dataset overview pages call it in their `overview.activity` block.

### {py:func}`~fairdm.contrib.activity.templatetags.recent_activity_tags.recent_activity`

- **Signature**: `{% recent_activity record %}`, a simple tag.
- **Accepts**: `record`, a project or dataset. It reads `request` from the context.
- **Returns**: The context of the record's Recent activity panel, as the `recent_activity` function on [Recent activity](recent-activity.md) builds it: `days`, the newest lines the viewer may see grouped by day, and `more_url`, the full list's address when there are more lines and an empty string otherwise.
- **Raises**: `KeyError` when the context holds no `request`.

```{literalinclude} ../example/reference/templates/reference/record_page_tags.html
:language: django
:start-at: "{# example: recent-activity #}"
:end-before: "{# example: import-chooser #}"
:caption: reference/templates/reference/record_page_tags.html
```

(import-chooser-tag)=
## The `import_tags` library

Entries are in the order of {py:mod}`fairdm.contrib.import_export.templatetags.import_tags`. The dataset overview page calls it in its `overview.data` block.

### {py:func}`~fairdm.contrib.import_export.templatetags.import_tags.import_chooser`

- **Signature**: `{% import_chooser dataset %}`, a simple tag.
- **Accepts**: `dataset`, a dataset or `None`. It reads `request` from the context.
- **Returns**: The data of the dialog that lists every sample and measurement type, as [`import_chooser`](records-import.md#import_chooser) builds it, for a viewer who holds `import_data` on the dataset. `None` for anyone else and when `dataset` is `None`.
- **Raises**: `KeyError` when the context holds no `request`.

```{literalinclude} ../example/reference/templates/reference/record_page_tags.html
:language: django
:start-at: "{# example: import-chooser #}"
:caption: reference/templates/reference/record_page_tags.html
```
