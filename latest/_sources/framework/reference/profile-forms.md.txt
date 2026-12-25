# Profile forms

The module {py:mod}`fairdm.contrib.contributors.forms.profile` holds the two forms a profile is edited with and the field their lists are typed into. A portal changes which fields a profile offers by subclassing one of the forms and naming the subclass in a setting.

```python
from django.conf import settings

settings.FAIRDM_PROFILE_FORMS["person"]
# "fairdm.contrib.contributors.forms.profile.PersonProfileForm"
```

The forms are the `form_class` of the `Update` plugin, the editing page of every contributor. The guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches how a portal swaps in its own form.

## FAIRDM_PROFILE_FORMS

The setting maps the kind of contributor, `person` or `organization`, to the dotted path of the form that edits it. A kind left out keeps the shipped form.

| Key | Default |
|---|---|
| `person` | `fairdm.contrib.contributors.forms.profile.PersonProfileForm` |
| `organization` | `fairdm.contrib.contributors.forms.profile.OrganizationProfileForm` |

```python
# settings.py
FAIRDM_PROFILE_FORMS = {
    "person": "sediments.forms.SedimentPersonProfileForm",
}
```

## Update

{py:class}`~fairdm.contrib.contributors.plugins.update.Update` is the editing page. It is an additional view of the overview plugin, so the navigation strip carries one entry for the whole collection.

| Attribute | Value | What it does |
|---|---|---|
| `url_path` | `"update"` | The page's place in the contributor's URLs |
| `model` | `Contributor` | The model it edits |
| `check` | `contributor_is_editable` | Asked on every request, so a right lost while the page is open refuses the save |
| `page_title` | "Edit profile" | The title for a person. An organization gets "Edit organization" |
| `success_message` | "Your changes were saved." | Shown after a save |
| `template_name` | `contributors/plugins/update.html` | The template |
| `shipped_forms` | `{"person": PersonProfileForm, "organization": OrganizationProfileForm}` | The form used for a kind the setting does not name |

| Method | What it does |
|---|---|
| `get_form_class()` | Imports the path `FAIRDM_PROFILE_FORMS` gives for the contributor's kind, else returns the shipped form |
| `get_page_title()` | The title above |
| `get_success_url()` | The contributor's own page |
| `get_context_data()` | Adds `cancel_url` (the contributor's page), `account_centre_url` (the URL name `account-center`) and `is_own_profile` |

{py:func}`~fairdm.contrib.contributors.plugins.update.contributor_is_editable` `(request, contributor)` is the check. It returns `True` when the contributor is not `None` and its `is_editable_by()` accepts `request.user`. A visitor is sent to sign in, and a signed-in user who may not edit gets a 403.

```python
from fairdm.contrib.contributors.plugins.update import Update

Update.shipped_forms["person"]  # PersonProfileForm
```

## Module members

| Name | Value | What it is |
|---|---|---|
| `MAX_LINKS` | `3` | The most links a profile offers rows for. More already stored are kept |
| `LINK_REFUSAL` | "Use the https:// address. Links on profiles must be secure." | What a person is told when a link is not an `https://` address |
| `link_validator()` | A `URLValidator` for `https` only, code `insecure` | The validator every link on a profile passes |
| `link_entry_error_messages()` | `dict` | The `LinesField` messages for a refused link (`invalid_entry`) and one too many (`too_many`) |
| `language_choices()` | `list` of `(code, name)` | Every ISO 639-1 language by name in the active language, sorted by name. A code Django has no name for is shown as written |

```python
from fairdm.contrib.contributors.forms.profile import MAX_LINKS, link_validator

MAX_LINKS  # 3
link_validator()("https://orcid.org/0000-0002-1825-0097")  # accepted
link_validator()("http://orcid.org/0000-0002-1825-0097")  # raises ValidationError
```

## LinesField

{py:class}`~fairdm.contrib.contributors.forms.profile.LinesField` is a `CharField` that takes a list of short entries typed one per line into a text area. Its cleaned value is a list.

| Argument | Type | Default | What it does |
|---|---|---|---|
| `entry_validator` | A callable or `None` | `None` | Called with each entry. A `ValidationError` it raises is reported for the first entry at fault, with the entry in the error's `params` |
| `max_entries` | `int` | `50` | The most entries the field accepts |
| `**kwargs` | | | Passed to `CharField`. `widget` defaults to a `Textarea` with 4 rows |

Blank lines are dropped, surrounding spaces are trimmed and an entry typed twice is kept once, where it was first typed. `prepare_value()` shows a list one entry per line.

| Error code | Message |
|---|---|
| `required` | Django's, for an empty list when `required` is set |
| `invalid_entry` | “*entry*” is not valid. |
| `too_many` | Enter no more than *max* lines. |

```python
from fairdm.contrib.contributors.forms.profile import LinesField

LinesField(required=False).clean(" Ada Lovelace \n\nA. Lovelace\nAda Lovelace")
# ["Ada Lovelace", "A. Lovelace"]
```

## ProfileForm

{py:class}`~fairdm.contrib.contributors.forms.profile.ProfileForm` is the base of both forms. Subclass it for a profile form of your own. It draws no `<form>` tag, because the editing page supplies the tag and the buttons.

| Member | Type | Default | What it does |
|---|---|---|---|
| `sections` | `tuple` of `(heading, rows)` | `()` | Groups the fields in page order. A row is a field name, or a tuple of names drawn side by side on a wide screen. A heading of `None` draws the rows with no fieldset and no heading |
| `get_layout()` | Method | | Returns the crispy layout. A field the form does not carry is left out, a section left with no field is not drawn and a field no section names follows the last section |
| `get_section(heading, rows, placed)` | Method | | Builds one section and adds the names it draws to `placed`. It returns a fieldset, the bare rows when there is no heading, or nothing |

A stored record can fail the model's validation on a field the form does not carry, such as a malformed identifier. `ProfileForm` reports that error on the form as a whole, in `form.non_field_errors()`, and saves nothing.

```python
from fairdm.contrib.contributors.forms.profile import PersonProfileForm


class SedimentPersonProfileForm(PersonProfileForm):
    class Meta(PersonProfileForm.Meta):
        fields = [*PersonProfileForm.Meta.fields, "config"]
```

The field `config` is named by no section, so the layout draws it after the last section.

## PersonProfileForm

{py:class}`~fairdm.contrib.contributors.forms.profile.PersonProfileForm` is a form on `Person`. The email, password, identifiers, affiliations, portal roles and account state are never on it.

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

| Method | What it does |
|---|---|
| `__init__()` | Sets the choices of `lang` and raises `links` to the number already stored when that is more than `MAX_LINKS` |
| `clean_lang()` | Keeps each language once, in the order chosen |

```python
from fairdm.contrib.contributors.forms.profile import PersonProfileForm
from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
form = PersonProfileForm(
    {"first_name": "Ada", "last_name": "Lovelace", "name": "Ada Lovelace",
     "lang": ["en", "de", "en"], "links": "http://example.org/ada"},
    instance=ada,
)
form.is_valid()  # False
form.errors["links"]
# ["“http://example.org/ada” is not valid. Use the https:// address. Links on profiles must be secure."]
```

## OrganizationProfileForm

{py:class}`~fairdm.contrib.contributors.forms.profile.OrganizationProfileForm` is a form on `Organization`. `website` and `links` are two fields over the one stored list `Organization.links`, the website first.

| Field | Type | Required | Label | Help text |
|---|---|---|---|---|
| `image` | `ImageField` | No | Logo | JPEG, PNG or WebP, up to 5 MB. |
| `name` | Model field | Yes | Name | The name the organization is publicly known by. |
| `alternative_names` | `LinesField` | No | Alternative names | Other names the organization is known by, one per line. |
| `type` | Model field | No | Type | The kind of institution this organization is, drawn from ROR's set of organization types. |
| `parent` | `OrganizationChoiceField` | No | Part of | The organization this one belongs to, if any. |
| `city` | Model field | No | City | The city where the organization is based. |
| `country` | Model field | No | Country | The country where the organization is based. |
| `location` | `LocationField` with `full=False` | No | Coordinates | Where the organization is based. Organizations added from ROR get the coordinates ROR publishes. |
| `profile` | Model field | No | Description | A few lines about what the organization does. Markdown is supported. |
| `website` | `CharField`, `https` only | No | Website | The organization's own web address. |
| `links` | `LinesField`, `https` only, at most 3 entries | No | Other links | Web addresses of other pages about the organization, one per line. |

The sections are an unheaded group of `image`, `name`, `alternative_names` and `type` beside `parent`, then "Location" with `city` beside `country` and `location`, then "About" with `profile`, then "Online" with `website` and `links`. `location` takes a latitude and a longitude in signed decimal degrees, and leaving both empty removes the point. The model's validation refuses a `parent` that is the organization itself or one beneath it, as an error on `parent`.

| Method | What it does |
|---|---|
| `__init__()` | Offers every organization as a parent, shows the first stored link in `website` and the rest in `links`, and sets the number of links allowed to `MAX_LINKS` or the number already stored |
| `clean_location()` | Keeps the point of the cleaned location, which the model field takes |
| `clean()` | Stores the website first among the links and no link twice. The website counts among the links when they are limited, and one too many is the `too_many` error on `links` |

A form that keeps `website` must keep `links` too. Without `website`, `links` shows every stored link.

```python
from fairdm.contrib.contributors.forms.profile import OrganizationProfileForm
from fairdm.contrib.contributors.models import Organization

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
form = OrganizationProfileForm(
    {"name": gfz.name, "website": "https://gfz.de", "links": "https://gfz.de\nhttps://ror.org/04aj4c181"},
    instance=gfz,
)
form.is_valid()  # True
form.cleaned_data["links"]  # ["https://gfz.de", "https://ror.org/04aj4c181"]
```
