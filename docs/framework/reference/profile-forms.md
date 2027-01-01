# Profile forms

A profile is edited with one of two forms, and a portal changes the fields a profile offers by naming its own subclass in a setting.

The module {py:mod}`fairdm.contributors.forms.profile` holds the two forms and the field their lists are typed into. The forms are the `form_class` of the `Update` plugin, the editing page of every contributor. The guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches how a portal swaps in its own form.

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def configured_forms(
:end-before: def shipped_person_form(
```

## FAIRDM_PROFILE_FORMS

- **Type**: A `dict`.
- **Default**: `person` is `fairdm.contributors.forms.profile.PersonProfileForm` and `organization` is `fairdm.contributors.forms.profile.OrganizationProfileForm`.
- **What it does**: Maps the kind of contributor to the form that edits it. A kind left out keeps the shipped form.
- **Accepts**: The keys `person` and `organization`, each with the dotted path of a form class.

```{literalinclude} ../example/loans/profile_settings.py
:language: python
:caption: loans/profile_settings.py
```

## Update

{py:class}`~fairdm.contributors.plugins.update.Update` is the editing page. It is an additional view of the overview plugin, so the navigation strip carries one entry for the whole collection.

| Attribute | Value | What it does |
|---|---|---|
| `url_path` | `"update"` | The page's place in the contributor's URLs |
| `model` | `Contributor` | The model it edits |
| `check` | `contributor_is_editable` | Asked on every request, so a right lost while the page is open refuses the save |
| `page_title` | "Edit profile" | The title for a person. An organization gets "Edit organization" |
| `success_message` | "Your changes were saved." | Shown after a save |
| `template_name` | `contributors/plugins/update.html` | The template |
| `shipped_forms` | `{"person": PersonProfileForm, "organization": OrganizationProfileForm}` | The form used for a kind the setting does not name |

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def shipped_person_form(
:end-before: def check_a_link(
```

### `Update.get_form_class`

- **Signature**: `get_form_class()`
- **What it does**: Imports the path `FAIRDM_PROFILE_FORMS` gives for the contributor's kind, else returns the shipped form.
- **Returns**: A form class.

### `Update.get_page_title`

- **Signature**: `get_page_title()`
- **What it does**: Gives the title in the table above.
- **Returns**: A string.

### `Update.get_success_url`

- **Signature**: `get_success_url()`
- **What it does**: Gives the contributor's own page.
- **Returns**: A URL.

### `Update.get_context_data`

- **Signature**: `get_context_data()`
- **What it does**: Adds `cancel_url` (the contributor's page), `account_centre_url` (the URL name `account-center`) and `is_own_profile`.
- **Returns**: The template context.

### {py:func}`~fairdm.contributors.plugins.update.contributor_is_editable`

- **Signature**: `contributor_is_editable(request, contributor)`
- **What it does**: Is the check of the page. A visitor is sent to sign in, and a signed-in user who may not edit gets a 403.
- **Accepts**: The `request` and the `contributor`, which may be `None`.
- **Returns**: `True` when the contributor is not `None` and its `is_editable_by()` accepts `request.user`.

## Module members

These names sit beside the forms in the module.

### `MAX_LINKS`

- **Type**: `int`
- **Default**: `3`
- **What it does**: Is the most links a profile offers rows for. More already stored are kept.

### `LINK_REFUSAL`

- **Type**: `str`
- **Default**: "Use the https:// address. Links on profiles must be secure."
- **What it does**: Is what a person is told when a link is not an `https://` address.

### `link_validator()`

- **Signature**: `link_validator()`
- **What it does**: Gives the validator every link on a profile passes.
- **Returns**: A `URLValidator` for `https` only, with the code `insecure`.

### `link_entry_error_messages()`

- **Signature**: `link_entry_error_messages()`
- **What it does**: Gives the `LinesField` messages for a refused link (`invalid_entry`) and one too many (`too_many`).
- **Returns**: A `dict`.

### `language_choices()`

- **Signature**: `language_choices()`
- **What it does**: Lists every ISO 639-1 language by name in the active language, sorted by name. A code Django has no name for is shown as written.
- **Returns**: A `list` of `(code, name)`.

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def check_a_link(
:end-before: def clean_lines(
```

## {py:class}`~fairdm.contributors.forms.profile.LinesField`

- **Signature**: `LinesField(*, entry_validator=None, max_entries=50, **kwargs)`
- **Default**: `entry_validator` is `None` and `max_entries` is `50`. `widget` is a `Textarea` with 4 rows.
- **What it does**: Is a `CharField` that takes a list of short entries typed one per line into a text area. Blank lines are dropped, surrounding spaces are trimmed and an entry typed twice is kept once, where it was first typed. `prepare_value()` shows a list one entry per line.
- **Accepts**: `entry_validator`, a callable or `None`, called with each entry. A `ValidationError` it raises is reported for the first entry at fault, with the entry in the error's `params`. `max_entries`, an `int`, the most entries the field accepts. Any other keyword argument goes to `CharField`.
- **Returns**: A list when cleaned.
- **Raises**: The codes below.

| Error code | Message |
|---|---|
| `required` | Django's, for an empty list when `required` is set |
| `invalid_entry` | “*entry*” is not valid. |
| `too_many` | Enter no more than *max* lines. |

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def clean_lines(
:end-before: def person_sections(
```

## {py:class}`~fairdm.contributors.forms.profile.ProfileForm`

The base of both forms. Subclass it for a profile form of your own. It draws no `<form>` tag, because the editing page supplies the tag and the buttons.

### `ProfileForm.sections`

- **Type**: A `tuple` of `(heading, rows)`.
- **Default**: `()`
- **What it does**: Groups the fields in page order. A row is a field name, or a tuple of names drawn side by side on a wide screen. A heading of `None` draws the rows with no fieldset and no heading.

### `ProfileForm.get_layout`

- **Signature**: `get_layout()`
- **What it does**: Builds the crispy layout. A field the form does not carry is left out, a section left with no field is not drawn and a field no section names follows the last section.
- **Returns**: A crispy layout.

### `ProfileForm.get_section`

- **Signature**: `get_section(heading, rows, placed)`
- **What it does**: Builds one section and adds the names it draws to `placed`.
- **Returns**: A fieldset, the bare rows when there is no heading, or nothing.

A stored record can fail the model's validation on a field the form does not carry, such as a malformed identifier. `ProfileForm` reports that error on the form as a whole, in `form.non_field_errors()`, and saves nothing.

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def person_sections(
:end-before: def insecure_link(
```

## {py:class}`~fairdm.contributors.forms.profile.PersonProfileForm`

A form on `Person`. The email, password, identifiers, affiliations, portal roles and account state are never on it.

| Field | Type | Required | Label | Help text |
|---|---|---|---|---|
| `image` | `ImageField` | No | Photo | JPEG, PNG or WebP, up to 5 MB. |
| `first_name` | Model field | No | Given name | Used with your family name in citations. |
| `last_name` | Model field | No | Family name | Used with your given name in citations. |
| `name` | Model field | Yes | Display name | The name you are publicly known by, as it appears on your credits. |
| `alternative_names` | `LinesField` | No | Alternative names | Other names you publish under, one per line. |
| `profile` | Model field | No | Biography | A few lines about your research. Markdown is supported. |
| `links` | `LinesField`, `https` only, at most 3 entries | No | Links | Web addresses of your other profiles, one per line. |
| `lang` | `MultipleChoiceField`, choices from `language_choices()` | No | Languages | The languages you work in. |

`image` accepts `jpg`, `jpeg`, `png` or `webp` within the size limit of 5 MB, and a clear box removes the photo. The form's `sections` are an unheaded group of `first_name` and `last_name` side by side, `name` and `alternative_names`, and a group "About you" of `image`, `profile`, `lang` and `links`.

### `PersonProfileForm.__init__`

- **Signature**: `__init__()`
- **What it does**: Sets the choices of `lang` and raises `links` to the number already stored when that is more than `MAX_LINKS`.

### `PersonProfileForm.clean_lang`

- **Signature**: `clean_lang()`
- **What it does**: Keeps each language once, in the order chosen.
- **Returns**: A `list` of codes.

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def insecure_link(
:end-before: def website_and_links(
```

A portal drops a field by subclassing the form and naming the subclass in `FAIRDM_PROFILE_FORMS`. This one leaves out `lang`.

```{literalinclude} ../example/loans/profile.py
:language: python
:caption: loans/profile.py
```

## {py:class}`~fairdm.contributors.forms.profile.OrganizationProfileForm`

A form on `Organization`. `website` and `links` are two fields over the one stored list `Organization.links`, the website first.

| Field | Type | Required | Label | Help text |
|---|---|---|---|---|
| `image` | `ImageField` | No | Logo | JPEG, PNG or WebP, up to 5 MB. |
| `name` | Model field | Yes | Name | The name the organization is publicly known by. |
| `alternative_names` | `LinesField` | No | Alternative names | Other names the organization is known by, one per line. |
| `type` | Model field | No | Type | The kind of institution this organization is, drawn from ROR's set of organization types. |
| `parent` | `OrganizationChoiceField` at the `edit` scope | No | Part of | The organization this one belongs to, if any. |
| `city` | Model field | No | City | The city where the organization is based. |
| `country` | Model field | No | Country | The country where the organization is based. |
| `location` | `LocationField` with `full=False` | No | Coordinates | Where the organization is based. Organizations added from ROR get the coordinates ROR publishes. |
| `profile` | Model field | No | Description | A few lines about what the organization does. Markdown is supported. |
| `website` | `CharField`, `https` only | No | Website | The organization's own web address. |
| `links` | `LinesField`, `https` only, at most 3 entries | No | Other links | Web addresses of other pages about the organization, one per line. |

The sections are an unheaded group of `image`, `name`, `alternative_names` and `type` beside `parent`, then "Location" with `city` beside `country` and `location`, then "About" with `profile`, then "Online" with `website` and `links`. `location` takes a latitude and a longitude in signed decimal degrees, and leaving both empty removes the point. The model's validation refuses a `parent` that is the organization itself or one beneath it, as an error on `parent`. A form that keeps `website` must keep `links` too. Without `website`, `links` shows every stored link.

### `OrganizationProfileForm.__init__`

- **Signature**: `__init__()`
- **What it does**: Offers as a parent the organizations the person editing keeps the record of and the parent already stored, or every organization to a community manager and to a form given no `user`. Shows the first stored link in `website` and the rest in `links`, and sets the number of links allowed to `MAX_LINKS` or the number already stored.

### `OrganizationProfileForm.clean_location`

- **Signature**: `clean_location()`
- **What it does**: Keeps the point of the cleaned location, which the model field takes.

### `OrganizationProfileForm.clean`

- **Signature**: `clean()`
- **What it does**: Stores the website first among the links and no link twice. The website counts among the links when they are limited, and one too many is the `too_many` error on `links`.

```{literalinclude} ../example/reference/profile_forms.py
:language: python
:caption: reference/profile_forms.py
:start-at: def website_and_links(
```
