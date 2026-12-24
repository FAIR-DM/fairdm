# Profile forms

`fairdm.contrib.contributors.forms.profile` holds the forms behind the profile editing page and the field their lists are typed into.

## Editing page

The page is the `Update` plugin in `fairdm.contrib.contributors.plugins.update`. It reads `FAIRDM_PROFILE_FORMS` (see [Settings](../../../portal-developers/reference/settings.md)) for the kind of contributor, `person` or `organization`, and falls back to the shipped form when the setting names none. It declares its own `check`, `contributor_is_editable`, so a visitor is sent to sign in and a signed-in user who may not edit gets a 403. The check runs on every request, so a right lost while the page is open refuses the save.

## ProfileForm

`ProfileForm` is the base of the two shipped forms. A portal's own form can extend it. It draws no `<form>` tag, because the editing page supplies the tag and the buttons.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `sections` | `tuple` of `(heading, rows)` | `()` | Groups the fields in page order. A row is one field name, or a tuple of names drawn side by side on a wide screen. A heading of `None` draws the rows with no heading |

A field the form does not carry is left out of its section. A section left with no field is not drawn. A field that no section names is drawn after the last section.

A stored record can fail the model's validation on a field the form does not carry, such as an identifier stored in a malformed state. `ProfileForm` reports that failure as an error on the form as a whole, in `form.non_field_errors()`, and saves nothing.

## PersonProfileForm

| Field | Type | Accepts |
|---|---|---|
| `image` | `ImageField` | `jpg`, `jpeg`, `png` or `webp`, within the size limit. A clear box removes the photo |
| `first_name`, `last_name` | Model fields | The names that citations and exported metadata use |
| `name` | Model field | The display name. Required |
| `alternative_names` | `LinesField` | Other names, one per line |
| `profile` | Model field | The biography |
| `links` | `LinesField` | Web addresses, one per line. Only `http` and `https` are accepted |
| `lang` | `MultipleChoiceField` | ISO 639-1 codes, named in the active language. Each code is stored once |

The email, password, identifiers, affiliations, portal roles and account state are never on this form. Its `sections` are the unheaded group of `first_name` and `last_name` side by side, `name` and `alternative_names`, and the group "About you" with `image`, `profile`, `lang` and `links`.

## OrganizationProfileForm

| Field | Type | Accepts |
|---|---|---|
| `image` | `ImageField` | The logo, as for the person's photo |
| `name`, `alternative_names` | Model field, `LinesField` | As on the person form |
| `type`, `country` | Model fields | A value from their lists |
| `parent` | `OrganizationChoiceField` | An organization other than itself or one beneath it. The picker searches every organization by name, alternative name or ROR identifier |
| `city` | Model field | A city |
| `location` | `LocationField` | A latitude and a longitude as signed decimal degrees in WGS 84. Both empty removes the point. See [Location fields](../data-model/location.md) |
| `profile` | Model field | The description |
| `website` | `CharField` | An `http` or `https` address |
| `links` | `LinesField` | Other `http` or `https` addresses, one per line |

`website` and `links` are two fields over the one stored list `Organization.links`. The website is stored first and the other links follow it, and an address typed in both places is stored once. When the form opens, `website` shows the first stored link and `links` shows the rest. A form that keeps `website` must keep `links` as well. Without `website`, `links` shows every stored link.

The ROR identifier, the members and the owner are never on this form. Its `sections` are an unheaded group, "Location", "About" and "Online".

## LinesField

`LinesField(entry_validator=None, max_entries=50, **kwargs)` is a `CharField` on a text area whose cleaned value is a list. It trims each line, drops empty lines and keeps a repeated entry once, where it was first typed. A list given as the initial value is shown one entry per line.

| Argument | Type | Default | What it does |
|---|---|---|---|
| `entry_validator` | callable or `None` | `None` | Called with each entry. The first entry it rejects is reported with the code `invalid_entry`, and the entry is available to the message as `%(entry)s` |
| `max_entries` | `int` | `50` | The most entries accepted. More are refused with the code `too_many`, and `%(max)d` is available to the message |

```python
from django.core.validators import URLValidator

from fairdm.contrib.contributors.forms.profile import LinesField

websites = LinesField(
    required=False,
    entry_validator=URLValidator(schemes=["http", "https"]),
    error_messages={"invalid_entry": "%(entry)s is not a web address."},
)
websites.clean("https://example.org\n\nhttps://example.org\nhttps://example.net")
# ['https://example.org', 'https://example.net']
```

`language_choices()` in the same module returns the `(code, name)` pairs that `lang` offers, sorted by name.
