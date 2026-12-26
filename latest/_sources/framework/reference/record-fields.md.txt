# Record fields

Record fields are form fields that choose a project, dataset, sample, measurement, person or organization by searching, and that offer a person only the records they may reach. Three more fields in the same module choose a publication, tags or a ROR entry.

All of them are in {py:mod}`fairdm.contrib.autocomplete.fields`, and each sends its searches to an address FairDM provides. A field offers only what the person may reach, for the reasons the [record fields guide](../guides/record-fields.md) gives.

## The fields

Each kind of record has a single field and a multiple field, both made by {py:func}`~fairdm.contrib.autocomplete.fields.record_fields`.

| Single field | Multiple field | Chooses | Scopes | Default scope |
|---|---|---|---|---|
| `ProjectChoiceField` | `ProjectMultipleChoiceField` | A project | `public`, `view`, `edit` | `view` |
| `DatasetChoiceField` | `DatasetMultipleChoiceField` | A dataset | `public`, `view`, `edit` | `view` |
| `SampleChoiceField` | `SampleMultipleChoiceField` | A sample | `public`, `view`, `edit` | `view` |
| `MeasurementChoiceField` | `MeasurementMultipleChoiceField` | A measurement | `public`, `view`, `edit` | `view` |
| `PersonChoiceField` | `PersonMultipleChoiceField` | A person | `public` | `public` |
| `OrganizationChoiceField` | `OrganizationMultipleChoiceField` | An organization | `public` | `public` |

```python
from django import forms

from fairdm.contrib.autocomplete.fields import (
    DatasetChoiceField,
    OrganizationMultipleChoiceField,
    PersonChoiceField,
    ProjectMultipleChoiceField,
    SampleChoiceField,
)
from sediments.models import SedimentSample


class CoreForm(forms.Form):
    dataset = DatasetChoiceField(scope="edit")
    projects = ProjectMultipleChoiceField(scope="public")
    core = SampleChoiceField(type=SedimentSample, depends_on="dataset")
    person = PersonChoiceField()
    organizations = OrganizationMultipleChoiceField()
```

## Arguments

A record field takes the arguments of Django's `ModelChoiceField` or `ModelMultipleChoiceField`, except `queryset`, and these five. They come from {py:class}`~fairdm.contrib.autocomplete.fields.RecordFieldMixin`.

| Argument | Type | Default | What it does | What it accepts |
|---|---|---|---|---|
| `scope` | string | The field's `default_scope` | What the person must be able to do with a record for the field to offer it. | `"public"`, `"view"` or `"edit"`. A person or organization field accepts `"public"` only. |
| `owner` | `Person` or primary key | None | Offers the records that person is credited on, and their private ones only when they are the person using the field. | A person or a person's primary key. Never with `scope`, and never for people or organizations. |
| `type` | model class | None | Offers and accepts that type only. | A subclass of the kind's model, for samples and measurements. |
| `depends_on` | string | None | Offers only the records that belong to the value chosen in the named field of the same form. | `"dataset"` or `"polymorphic_ctype"`, for samples and measurements. |
| `prefer` | string | None | Lists the records that belong to the named field's value first, in a group of their own. It narrows nothing. | The names `depends_on` accepts. |

A field raises `ValueError` when it is created if `scope` is not one the kind offers, if `owner` is given with `scope` or to a person or organization field, if `depends_on` or `prefer` names a field the kind's address does not allow, or if `type` is not a subclass of the kind's model or the kind is a project, dataset, person or organization.

```python
from fairdm.contrib.autocomplete.fields import SampleChoiceField

SampleChoiceField(scope="owner")
```

```pytb
ValueError: scope must be one of public, view, edit, not 'owner'
```

### Class attributes

A subclass of a field, or a field made by `record_fields`, sets these.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `view_class` | view class | None | The record view that decides what is offered. |
| `kind` | string | `""` | The kind of record, as it appears in the view's address. |
| `scopes` | tuple | `("public", "view", "edit")` | The scopes the kind offers. |
| `default_scope` | string | `"view"`, or the first scope when the kind has none | The scope used when none is given. |
| `multiple` | boolean | `False` | Whether the field chooses several records. |
| `label` | string | `""` | The label when none is given. |
| `placeholder` | string | `""` | The text shown before anything is chosen. |
| `count_text` | string | `""` | The plural word shown beside the number of records chosen. |
| `search_in_list` | boolean | `True` | Whether the open list carries a search box. A field drawn where the control itself is the search sets `False`, and the box then names the chosen records instead of counting them. |
| `given_request` | request | None | A request for a field whose form carries none, such as a filter's. |

### Dependent and preferred fields

With `depends_on`, the browser searches only the records of the value chosen in the other field and clears its own choice when that value changes. On submit the field reads the other field's value from the form's own data and refuses any record outside it with `invalid_choice`. The page's address plays no part. With no value in the other field, the field is not narrowed.

With `prefer`, the records of the other field's value are listed first under a heading of their own, such as "Samples in this dataset". The field accepts the same records whatever the other field holds.

## Scopes

| Scope | Offers |
|---|---|
| `public` | Public records, to everyone, signed in or not. |
| `view` | Public records, and the records the person may view. |
| `edit` | Only the records the person may edit. A person who is not signed in is offered nothing. |
| `profile` | The records one person, named by `owner`, is credited on. Set by giving `owner`, never by `scope`. |

A record is public when a project's visibility is public, a dataset's visibility is public and so is its project's, or it has no project, or a sample's or measurement's dataset is public and published and not in a private project. A person may view or edit a record when they hold that level on it, on the project above a dataset, or on the dataset or project above a sample or measurement, and a right the portal gives on every record, as the superuser and Data Curator roles have, offers all of them. The levels are defined in [Contribution levels and record access](contribution-levels-and-record-access.md).

## Validation

A field accepts a value only when it would have offered that record to the same person, and refuses any other with the error code `invalid_choice`.

- A record that already holds a link to a record the person cannot see keeps it. The field shows the stored link as "Private record", without a name, accepts it when the form is saved unchanged and never offers that record in a search.
- The person is the user on the form's `request` attribute, then the field's `given_request`, then the request django-tomselect's middleware holds for the current thread.
- A form built outside any request accepts what is in the field's `queryset` and nothing by default.

## People and organizations

A person and an organization are public information, so these fields offer them at the `public` scope only and take neither `owner`, `depends_on` nor `prefer`.

| Kind | Found by | Listed first when typed exactly | First group | Second group |
|---|---|---|---|---|
| Person | Name, alternative names | ORCID iD | "People you have worked with", the people credited on a record the searcher can open | "Everyone else" |
| Organization | Name, alternative names | ROR identifier | "Your organizations", where the searcher has a verified affiliation that has not ended | "Other organizations" |

A part of an identifier finds nothing. Superusers and the anonymous placeholder account are never offered, and an email address is never searched or part of a result. A person's row shows their picture or initials, their primary affiliation and their ORCID iD, and marks a person nobody has claimed. An organization's row shows its city and country and no identifier.

## `PublicationChoiceField`

{py:class}`~fairdm.contrib.autocomplete.fields.PublicationChoiceField` chooses one publication from the portal's literature. It takes Django's `ModelChoiceField` arguments except `queryset`, and has no `scope` because a publication carries no visibility. `label` defaults to "Publication", and the address is `autocomplete:publication`.

It accepts any publication that exists. A publication is found by part of its title, by part of an author's name or by its DOI typed exactly, and a DOI typed with a `doi:` prefix or as an address finds the same publication.

```python
from django import forms

from fairdm.contrib.autocomplete.fields import PublicationChoiceField


class CoreSourceForm(forms.Form):
    publication = PublicationChoiceField(required=False)
```

## `TagsField`

{py:class}`~fairdm.contrib.autocomplete.fields.TagsField` chooses tags, which are words and not records, drawn as chips with a button to remove each one. It cleans to a list of strings with the spaces around each removed, empty entries dropped and repeats kept once, in the order given. {py:class}`~fairdm.contrib.autocomplete.fields.TagsWidget` draws it.

| Argument | Type | Default | What it does | What it accepts |
|---|---|---|---|---|
| `scope` | string | `"view"` | Which tags are offered. | `"view"` offers the tags in use on records the person may view. `"public"` offers only the tags in use on public records. Anything else raises `ValueError`. |
| `allow_new` | boolean | `False` | Lets the person type a tag nobody has used. | With `True`, any tag that is not empty. With `False`, only a tag in use on the records its scope offers, and any other is refused with `invalid_choice`. |

A tag is offered when it is in use on a project, dataset, sample or measurement that the record fields of the same scope would offer. `label` defaults to "Tags".

```python
from django import forms

from fairdm.contrib.autocomplete.fields import TagsField


class CoreTagsForm(forms.Form):
    tags = TagsField(scope="public", allow_new=True)
```

## `RorChoiceField`

{py:class}`~fairdm.contrib.autocomplete.fields.RorChoiceField` looks an organization up in the Research Organization Registry by name and chooses one entry. Its value is the ROR ID or the ROR address, as the person chose it. It takes Django's `ChoiceField` arguments, and `label` defaults to "ROR ID".

- It accepts any value in the form of a ROR ID or its address and never asks ROR to check it, so a form saves while ROR does not answer.
- A value not in that form is refused with `invalid_choice` and the message "Enter a ROR ID, such as https://ror.org/04z8jg394.".
- A field that is not required accepts an empty value.
- The search starts at three characters, shows nothing for an empty search and lists at most ten active organizations, so there is one page.
- When ROR does not answer, the address replies with status 503 and an empty list.

```python
from django import forms

from fairdm.contrib.autocomplete.fields import RorChoiceField


class LabForm(forms.Form):
    ror = RorChoiceField(required=False)
```

## Filters

Both filters are in {py:mod}`fairdm.contrib.autocomplete.filters`. Choosing several records or tags keeps the rows that point at any of them, and a filter set must be built with the request or the filter offers and accepts nothing.

| Filter | Arguments | Draws | Default scope |
|---|---|---|---|
| {py:class}`~fairdm.contrib.autocomplete.filters.RecordMultipleFilter` | The multiple field class, `scope`, and the arguments of django-filter's `ModelMultipleChoiceFilter` except `queryset`. | The multiple field of one kind. Its control starts as soon as it is drawn, so a list that redraws its filters in place keeps the records chosen in them. | `"public"` |
| {py:class}`~fairdm.contrib.autocomplete.filters.TagFilter` | `scope`, and the arguments of django-filter's `Filter`. `field_name` names the tag's name, such as `"tags__name"`. | `TagsField` with no way to add a tag. | `"public"` |

{py:meth}`~fairdm.contrib.autocomplete.filters.RecordMultipleFilter.for_api` returns the plain `ModelMultipleChoiceFilter` the REST API uses in its place, over the records the filter offers at its scope.

```python
import django_filters

from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter, TagFilter
from sediments.models import SedimentSample


class CoreFilter(django_filters.FilterSet):
    dataset = RecordMultipleFilter(DatasetMultipleChoiceField, field_name="dataset")
    tags = TagFilter(field_name="tags__name")

    class Meta:
        model = SedimentSample
        fields = ["dataset", "tags"]
```

FairDM's list filters use these: the dataset list's project filter, the sample list's dataset filter, the measurement list's dataset and sample filters, and the project list's owner, contributor and tag filters. A filter generated for a registered type's relation to a project, dataset, sample or measurement is a `RecordMultipleFilter`.

{py:mod}`fairdm.contrib.contributors.filters` adds two pieces for the People and Organizations lists.

| Name | What it is | Use |
|---|---|---|
| {py:class}`~fairdm.contrib.contributors.filters.OrganizationByUuidField` | An `OrganizationMultipleChoiceField` whose values are each organization's `uuid`, with `search_in_list = False`. | Give it to a `RecordMultipleFilter` whose `field_name` ends in `__uuid`, so a list's address names organizations the way their pages do. |
| {py:func}`~fairdm.contrib.contributors.filters.country_filter` `(**kwargs)` | A `ChoiceFilter` over django-countries' list, drawn with django-mvp-forms' `CountrySelect`, a searchable list with each country's flag. | Pass `field_name` and any other `ChoiceFilter` argument. |

## Results

Each address replies with a page of results, and a result carries these keys.

| Key | Holds | Present on |
|---|---|---|
| `id` | The record's primary key, which the form submits. | Records, people, organizations, publications |
| `name` | The record's name. | Records, people, organizations, tags |
| `private` | `true` when the record is not public. | Records |
| `project` | A dataset's project name, or `null`. | Datasets |
| `type` | The record's type, such as "rock sample". | Samples, measurements |
| `local_id` | The creator's own identifier for the record. | Samples, measurements |
| `dataset` | The name of the record's dataset. | Samples, measurements |
| `optgroup` | The heading of the group the result is listed under. Absent when the page holds only public records. | Records, people, organizations |
| `detail` | A person's primary affiliation, an organization's place, or a ROR entry's kind and place. | People, organizations, ROR |
| `unclaimed` | `true` when nobody has claimed the profile. | People |
| `title`, `authors`, `year`, `doi` | The publication's title, its authors' family names joined with commas, its year or `null`, and its DOI or an empty string. | Publications |
| `value`, `label` | A ROR entry's address and the organization's name. | ROR |
| `html` | The row, drawn on the server. | All |

Record results are grouped in this order. A record appears once, in its first group, a record that matches the search text exactly is listed first, and the rest follow group by group in order of name.

| Group | Heading | Holds |
|---|---|---|
| Preferred | "Samples in this dataset" | Records that match the field named by `prefer` |
| Own | "Your samples" | Records the person holds the view level on |
| Public | "Public samples" | Public records |
| Other | "Other samples" | Any further records a portal-wide right lets the person see |

## Searching

A field searches a kind of record by the same fields as the list of that kind and the site search, defined once in {py:class}`~fairdm.core.searching.SearchFields`. A field narrowed to a registered sample or measurement type with `type` searches that type's own [`search_fields`](../../portal-developers/reference/model-configuration.md#search_fields) as well. A sample's identifier values are searched by its field only.

| Kind | Found by (contains, ignoring case) | Listed first when typed exactly |
|---|---|---|
| Project | Name, UUID, identifier value | UUID |
| Dataset | Name, UUID, identifier value, description text, keywords | UUID |
| Sample | Name, local ID, UUID, identifier value | Local ID, UUID, identifier value |
| Measurement | Name, local ID, UUID | Local ID, UUID |
| Person | Name, alternative names | ORCID iD |
| Organization | Name, alternative names | ROR identifier |
| Publication | Title, author's name | DOI |
| Tag | Name | None |

## Addresses

The addresses are under the `autocomplete` namespace and the `autocomplete/` path. The scope belongs to the address, so a request cannot widen it. The `profile` address takes the owner's primary key in an `owner` query parameter.

| Name | Path | Serves |
|---|---|---|
| `autocomplete:<kind>-<scope>` | `records/<kind>/<scope>/` | A project, dataset, sample or measurement at `public`, `view`, `edit` or `profile` scope. |
| `autocomplete:person-public` | `records/person/` | People. |
| `autocomplete:organization-public` | `records/organization/` | Organizations. |
| `autocomplete:publication` | `publication/` | Publications. |
| `autocomplete:tag-public`, `autocomplete:tag-view` | `tags/<scope>/` | Tags. |
| `autocomplete:ror` | `ror/` | ROR entries. |

```pycon
>>> from django.urls import reverse
>>> reverse("autocomplete:sample-edit")
'/autocomplete/records/sample/edit/'
```

## Limits

{py:class}`~fairdm.contrib.autocomplete.views.LimitedAutocompleteMixin` applies these to every view.

| Limit | Attribute | Value |
|---|---|---|
| Results in a page | `page_size` | 20, whatever page size a request names. |
| Last page served | `max_pages` | 25. |
| Longest search text | `max_query_length` | 100 characters, cut when longer. |
| Filters a request may name | `allowed_filter_fields` | None for projects, datasets, people, organizations, publications, tags and ROR. `dataset` and `polymorphic_ctype` for samples and measurements. A request naming any other filter is offered nothing. |
| Ordering a request may name | | None. An ordering is ignored. |
| A search that fails | | Status 500 and an empty list. |
| A caller over a rate limit | | Status 429, a `Retry-After` header and an empty list, before anything is searched. |

### Request rates

Each address limits a caller with four throttles in {py:mod}`fairdm.contrib.autocomplete.throttling`, built on the classes in {py:mod}`fairdm.throttling`. A signed-in caller is counted by account and anyone else by network address. The rate of each scope is read from `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`, and a scope left out uses the class's `default_rate`.

| Throttle class | Scope | Default rate |
|---|---|---|
| `AutocompleteAnonBurstThrottle` | `autocomplete_anon_burst` | `60/minute` |
| `AutocompleteAnonDailyThrottle` | `autocomplete_anon_day` | `5000/day` |
| `AutocompleteUserBurstThrottle` | `autocomplete_user_burst` | `240/minute` |
| `AutocompleteUserDailyThrottle` | `autocomplete_user_day` | `50000/day` |

## Classes behind the fields

A field needs none of these to work. They matter to a portal that builds a field of its own on the same address and limits. The views are in {py:mod}`fairdm.contrib.autocomplete.views`.

| View | Serves |
|---|---|
| `LimitedAutocompleteMixin` | The page size, page depth, search length, filter and ordering limits, and the throttles, for every view below. Its `refusal(status)` is the empty answer every failure returns. |
| `ScopedAutocompleteMixin` | The scope as a class attribute, for the record and tag views. |
| `RecordAutocompleteView` | The base of the record views: scope, grouping and exact-match ordering. |
| `ProjectAutocompleteView` | Projects. |
| `DatasetAutocompleteView` | Datasets, taken from `Dataset.all_objects`. |
| `DatasetRecordsAutocompleteView` | The base of the two views below, for records that sit inside a dataset. |
| `SampleAutocompleteView` | Samples. |
| `MeasurementAutocompleteView` | Measurements. |
| `ContributorAutocompleteView` | The base of the two views below, with the "near first" grouping. |
| `PersonAutocompleteView` | People. |
| `OrganizationAutocompleteView` | Organizations. |
| `PublicationAutocompleteView` | The portal's literature. |
| `TagAutocompleteView` | Tags in use on records the requester may see. |
| `RorAutocompleteView` | The ROR registry. |

{py:func}`~fairdm.contrib.autocomplete.views.scoped_view` `(view_class, scope)` returns the subclass of a record view that serves one scope, and `for_scope(scope)` on a view built on `ScopedAutocompleteMixin` does the same. On every other view `for_scope` returns the view itself, which serves every scope alike. Each scope is its own class because django-tomselect rebuilds a view without the arguments given to `as_view()` when it validates a value, as [ADR 0038](../../adr/0038-each-autocomplete-scope-is-its-own-view.md) records.

```python
from django.urls import path

from fairdm.contrib.autocomplete.views import SampleAutocompleteView, scoped_view

urlpatterns = [
    path("samples/edit/", scoped_view(SampleAutocompleteView, "edit").as_view()),
]
```

| Name in `fairdm.contrib.autocomplete.fields` | Is |
|---|---|
| `record_fields` | Makes the single and the multiple field for one record view. |
| `RecordFieldMixin`, `RecordChoiceFieldMixin`, `RecordMultipleChoiceFieldMixin` | Carry the arguments, the validation through the view and the kept stored value. |
| `RecordSelectWidget`, `RecordSelectMultipleWidget` | Write the address, the dependency and the count words on the control, built on `RecordSelectMixin`. |
| `TagsWidget` | Draws the chips of `TagsField`. |
