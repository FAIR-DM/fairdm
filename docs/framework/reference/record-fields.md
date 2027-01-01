# Record fields

A record field lets a person choose a record by searching, and offers only the records they may reach.

The record fields are in {py:mod}`fairdm.autocomplete.fields`, with three more fields that choose a publication, tags or a ROR entry. Each sends its searches to an address FairDM provides, and the [record fields guide](../guides/record-fields.md) gives the reasons a field offers only what a person may reach.

## The fields

Each kind of record has a single field and a multiple field, both made by {py:func}`~fairdm.autocomplete.fields.record_fields`.

| Single field | Multiple field | Chooses | Scopes | Default scope |
|---|---|---|---|---|
| `ProjectChoiceField` | `ProjectMultipleChoiceField` | A project | `public`, `view`, `edit` | `view` |
| `DatasetChoiceField` | `DatasetMultipleChoiceField` | A dataset | `public`, `view`, `edit` | `view` |
| `SampleChoiceField` | `SampleMultipleChoiceField` | A sample | `public`, `view`, `edit` | `view` |
| `MeasurementChoiceField` | `MeasurementMultipleChoiceField` | A measurement | `public`, `view`, `edit` | `view` |
| `PersonChoiceField` | `PersonMultipleChoiceField` | A person | `public` | `public` |
| `OrganizationChoiceField` | `OrganizationMultipleChoiceField` | An organization | `public`, `edit` | `public` |

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def core_form(
:end-before: def refused_scope(
```

## Arguments

A record field takes the arguments of Django's `ModelChoiceField` or `ModelMultipleChoiceField`, except `queryset`, and the five below. They come from {py:class}`~fairdm.autocomplete.fields.RecordFieldMixin`.

### `scope`

- **Type**: string
- **Default**: The field's `default_scope`.
- **What it does**: Sets what the person must be able to do with a record for the field to offer it.
- **Accepts**: `"public"`, `"view"` or `"edit"`. A person field accepts `"public"` only, and an organization field `"public"` or `"edit"`.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def scope_argument(
:end-before: def owner_argument(
```

### `owner`

- **Type**: `Person` or primary key
- **Default**: None.
- **What it does**: Offers the records that person is credited on, and their private ones only when they are the person using the field.
- **Accepts**: A person or a person's primary key. Never with `scope`, and never for people or organizations.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def owner_argument(
:end-before: def type_argument(
```

### `type`

- **Type**: model class
- **Default**: None.
- **What it does**: Offers and accepts that type only.
- **Accepts**: A subclass of the kind's model, for samples and measurements.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def type_argument(
:end-before: def depends_on_argument(
```

### `depends_on`

- **Type**: string
- **Default**: None.
- **What it does**: Offers only the records that belong to the value chosen in the named field of the same form.
- **Accepts**: `"dataset"` or `"polymorphic_ctype"`, for samples and measurements.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def depends_on_argument(
:end-before: def prefer_argument(
```

### `prefer`

- **Type**: string
- **Default**: None.
- **What it does**: Lists the records that belong to the named field's value first, in a group of their own. It narrows nothing.
- **Accepts**: The names `depends_on` accepts.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def prefer_argument(
:end-before: def core_field_class(
```

A field raises `ValueError` when it is created if `scope` is not one the kind offers, if `owner` is given with `scope` or to a person or organization field, if `depends_on` or `prefer` names a field the kind's address does not allow, or if `type` is not a subclass of the kind's model or the kind is a project, dataset, person or organization.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def refused_scope(
:end-before: def scope_argument(
```

```pytb
ValueError: scope must be one of public, view, edit, not 'owner'
```

## Dependent and preferred fields

With `depends_on`, the browser searches only the records of the value chosen in the other field and clears its own choice when that value changes. On submit the field reads the other field's value from the form's own data and refuses any record outside it with `invalid_choice`. The page's address plays no part. With no value in the other field, the field is not narrowed.

With `prefer`, the records of the other field's value are listed first under a heading of their own, such as "Samples in this dataset". The field accepts the same records whatever the other field holds.

## Class attributes

A subclass of a field, or a field made by `record_fields`, sets these.

### `view_class`

- **Type**: view class
- **Default**: None.
- **What it does**: Names the record view that decides what is offered.

### `kind`

- **Type**: string
- **Default**: `""`
- **What it does**: Names the kind of record, as it appears in the view's address.

### `scopes`

- **Type**: tuple
- **Default**: `("public", "view", "edit")`
- **What it does**: Lists the scopes the kind offers.

### `default_scope`

- **Type**: string
- **Default**: `"view"`, or the first scope when the kind has none.
- **What it does**: Sets the scope used when none is given.

### `multiple`

- **Type**: boolean
- **Default**: `False`
- **What it does**: Sets whether the field chooses several records.

### `label`

- **Type**: string
- **Default**: `""`
- **What it does**: Sets the label when none is given.

### `placeholder`

- **Type**: string
- **Default**: `""`
- **What it does**: Sets the text shown before anything is chosen.

### `count_text`

- **Type**: string
- **Default**: `""`
- **What it does**: Sets the plural word shown beside the number of records chosen.

### `search_in_list`

- **Type**: boolean
- **Default**: `True`
- **What it does**: Sets whether the open list carries a search box. A field drawn where the control itself is the search sets `False`, and the box then names the chosen records instead of counting them.

### `given_request`

- **Type**: request
- **Default**: None.
- **What it does**: Gives a request to a field whose form carries none, such as a filter's.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def core_field_class(
:end-before: def publication_form(
```

## Scopes

| Scope | Offers |
|---|---|
| `public` | Public records, to everyone, signed in or not. |
| `view` | Public records, and the records the person may view. |
| `edit` | Only the records the person may edit. A person who is not signed in is offered nothing. |
| `profile` | The records one person, named by `owner`, is credited on. Set by giving `owner`, never by `scope`. |

A record is public when a project's or dataset's own visibility is public, or a sample's or measurement's own dataset is public and published. A dataset's project has no bearing. A person may view or edit a record when they hold that level on it, on the project above a dataset, or on the dataset or project above a sample or measurement, and a right the portal gives on every record, as the superuser and Data Curator roles have, offers all of them. The levels are defined in [Contribution levels and record access](contribution-levels-and-record-access.md).

## Validation

A field accepts a value only when it would have offered that record to the same person, and refuses any other with the error code `invalid_choice`.

- A record that already holds a link to a record the field does not offer the person keeps it. The field accepts it when the form is saved unchanged and never offers it in a search. It shows the stored link by name when the record is public, and otherwise as "Private record", without a name.
- The person is the user on the form's `request` attribute, then the field's `given_request`, then the request django-tomselect's middleware holds for the current thread.
- A form built outside any request accepts what is in the field's `queryset` and nothing by default.

## People and organizations

A person and an organization are public information, so these fields offer them at the `public` scope and take neither `owner`, `depends_on` nor `prefer`. An organization field also takes the `edit` scope, for a form that places one organization under another: it offers the organizations the person keeps the record of, as an owner or an administrator with a current affiliation, and every organization to a community manager. A person who is not signed in is offered none.

| Kind | Found by | Listed first when typed exactly | First group | Second group |
|---|---|---|---|---|
| Person | Name, alternative names | ORCID iD | "People you have worked with", the people credited on a record the searcher can open | "Everyone else" |
| Organization | Name, alternative names | ROR identifier | "Your organizations", where the searcher has a verified affiliation that has not ended | "Other organizations" |

A part of an identifier finds nothing. Superusers and the anonymous placeholder account are never offered, and an email address is never searched or part of a result. A person's row shows their picture or initials, their primary affiliation and their ORCID iD, and marks a person nobody has claimed. An organization's row shows its city and country and no identifier.

## Other fields

Three fields choose something other than a record. They share the module of the record fields.

### {py:class}`~fairdm.autocomplete.fields.PublicationChoiceField`

- **Signature**: `PublicationChoiceField(**kwargs)`
- **Default**: `label` is "Publication", and the address is `autocomplete:publication`.
- **What it does**: Chooses one publication from the portal's literature. A publication is found by part of its title, by part of an author's name or by its DOI typed exactly, and a DOI typed with a `doi:` prefix or as an address finds the same publication.
- **Accepts**: Any publication that exists, and the arguments of Django's `ModelChoiceField` except `queryset`. It has no `scope` because a publication carries no visibility.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def publication_form(
:end-before: def tags_form(
```

### {py:class}`~fairdm.autocomplete.fields.TagsField`

- **Signature**: `TagsField(*, scope="view", allow_new=False, **kwargs)`
- **Default**: `label` is "Tags".
- **What it does**: Chooses tags, which are words and not records, drawn as chips with a button to remove each one by {py:class}`~fairdm.autocomplete.fields.TagsWidget`. A tag is offered when it is in use on a project, dataset, sample or measurement that the record fields of the same scope would offer.
- **Accepts**: The two arguments below, and the arguments of Django's `Field`.
- **Returns**: A list of strings with the spaces around each removed, empty entries dropped and repeats kept once, in the order given.

The `scope` argument sets which tags are offered. It accepts `"view"`, which offers the tags in use on records the person may view, and `"public"`, which offers only the tags in use on public records. Anything else raises `ValueError`.

The `allow_new` argument lets the person type a tag nobody has used. With `True` it accepts any tag that is not empty. With `False` it accepts only a tag in use on the records its scope offers, and refuses any other with `invalid_choice`.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def tags_form(
:end-before: def lab_form(
```

### {py:class}`~fairdm.autocomplete.fields.RorChoiceField`

- **Signature**: `RorChoiceField(**kwargs)`
- **Default**: `label` is "ROR ID".
- **What it does**: Looks an organization up in the Research Organization Registry by name and chooses one entry. Its value is the ROR ID or the ROR address, as the person chose it. The search starts at three characters, shows nothing for an empty search and lists at most ten active organizations, so there is one page. When ROR does not answer, the address replies with status 503 and an empty list.
- **Accepts**: Any value in the form of a ROR ID or its address, without asking ROR to check it, so a form saves while ROR does not answer. A field that is not required accepts an empty value. It takes the arguments of Django's `ChoiceField`.
- **Raises**: `invalid_choice` for a value not in that form, with the message "Enter a ROR ID, such as https://ror.org/04z8jg394.".

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def lab_form(
:end-before: def core_filter(
```

## Filters

Both filters are in {py:mod}`fairdm.autocomplete.filters`. Choosing several records or tags keeps the rows that point at any of them, and a filter set must be built with the request or the filter offers and accepts nothing.

### {py:class}`~fairdm.autocomplete.filters.RecordMultipleFilter`

- **Signature**: `RecordMultipleFilter(field_class, *, scope="public", **kwargs)`
- **Default**: `scope` is `"public"`.
- **What it does**: Draws the multiple field of one kind. Its control starts as soon as it is drawn, so a list that redraws its filters in place keeps the records chosen in them.
- **Accepts**: The multiple field class, `scope`, and the arguments of django-filter's `ModelMultipleChoiceFilter` except `queryset`.

### {py:meth}`~fairdm.autocomplete.filters.RecordMultipleFilter.for_api`

- **Signature**: `for_api()`
- **What it does**: Returns the plain `ModelMultipleChoiceFilter` the REST API uses in its place, over the records the filter offers at its scope.
- **Returns**: A `ModelMultipleChoiceFilter`.

### {py:class}`~fairdm.autocomplete.filters.TagFilter`

- **Signature**: `TagFilter(*, scope="public", **kwargs)`
- **Default**: `scope` is `"public"`.
- **What it does**: Draws `TagsField` with no way to add a tag.
- **Accepts**: `scope`, and the arguments of django-filter's `Filter`. `field_name` names the tag's name, such as `"tags__name"`.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def core_filter(
:end-before: def sample_edit_address(
```

FairDM's list filters use these: the dataset list's project filter, the sample list's dataset filter, the measurement list's dataset and sample filters, and the project list's owner, contributor and tag filters. A filter generated for a registered type's relation to a project, dataset, sample or measurement is a `RecordMultipleFilter`.

The People and Organizations lists get two more pieces from {py:mod}`fairdm.contributors.filters`.

### {py:class}`~fairdm.contributors.filters.OrganizationByUuidField`

- **Signature**: `OrganizationByUuidField`
- **What it does**: An `OrganizationMultipleChoiceField` whose values are each organization's `uuid`, with `search_in_list = False`.
- **Accepts**: Give it to a `RecordMultipleFilter` whose `field_name` ends in `__uuid`, so a list's address names organizations the way their pages do.

### {py:func}`~fairdm.contributors.filters.country_filter`

- **Signature**: `country_filter(**kwargs)`
- **What it does**: Returns a `ChoiceFilter` over django-countries' list, drawn with django-mvp-forms' `CountrySelect`, a searchable list with each country's flag.
- **Accepts**: `field_name` and any other `ChoiceFilter` argument.
- **Returns**: A `ChoiceFilter`.

## Results

Each address replies with a page of results, and a result carries these keys.

| Key | Holds | Present on |
|---|---|---|
| `id` | The record's primary key, which the form submits. | Records, organizations, publications |
| `uuid` | The person's public identifier, which the form submits. A person's result carries no primary key. | People |
| `name` | The record's name. | Records, people, organizations, tags |
| `private` | `true` when the record is not public. | Records |
| `project` | A dataset's project name, or `null`. | Datasets |
| `type` | The record's type, such as "rock sample". | Samples, measurements |
| `local_id` | The creator's own identifier for the record. | Samples, measurements |
| `dataset` | The name of the record's dataset. | Samples, measurements |
| `optgroup` | The heading of the group the result is listed under. Absent when the page holds only public records. | Records, people, organizations |
| `detail` | A person's primary affiliation, an organization's place, or a ROR entry's kind and place. | People, organizations, ROR |
| `unclaimed` | `true` when nobody has claimed or signed in to the profile, `false` otherwise. Present only for a person who looks after accounts, so no other searcher learns who has signed in. | People |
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
| `autocomplete:organization-edit` | `records/organization/edit/` | The organizations the person may edit. |
| `autocomplete:publication` | `publication/` | Publications. |
| `autocomplete:tag-public`, `autocomplete:tag-view` | `tags/<scope>/` | Tags. |
| `autocomplete:ror` | `ror/` | ROR entries. |

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def sample_edit_address(
:end-before: def scoped_urlpatterns(
```

The address of the samples a person may edit resolves to this path.

```text
/autocomplete/records/sample/edit/
```

## Limits

{py:class}`~fairdm.autocomplete.views.LimitedAutocompleteMixin` applies these to every view.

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

Each address limits a caller with four throttles in {py:mod}`fairdm.autocomplete.throttling`, built on the classes in {py:mod}`fairdm.throttling`. A signed-in caller is counted by account and anyone else by network address. The rate of each scope is read from `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`, and a scope left out uses the class's `default_rate`.

| Throttle class | Scope | Default rate |
|---|---|---|
| `AutocompleteAnonBurstThrottle` | `autocomplete_anon_burst` | `60/minute` |
| `AutocompleteAnonDailyThrottle` | `autocomplete_anon_day` | `5000/day` |
| `AutocompleteUserBurstThrottle` | `autocomplete_user_burst` | `240/minute` |
| `AutocompleteUserDailyThrottle` | `autocomplete_user_day` | `50000/day` |

## Classes behind the fields

A field needs none of these to work. They matter to a portal that builds a field of its own on the same address and limits. The views are in {py:mod}`fairdm.autocomplete.views`.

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

### {py:func}`~fairdm.autocomplete.views.scoped_view`

- **Signature**: `scoped_view(view_class, scope)`
- **What it does**: Returns the subclass of a record view that serves one scope. `for_scope(scope)` on a view built on `ScopedAutocompleteMixin` does the same, and on every other view it returns the view itself, which serves every scope alike. Each scope is its own class because django-tomselect rebuilds a view without the arguments given to `as_view()` when it validates a value, as [ADR 0038](../../adr/0038-each-autocomplete-scope-is-its-own-view.md) records.
- **Accepts**: A record view class and one of its scopes.
- **Returns**: A subclass of the view.

```{literalinclude} ../example/reference/record_fields.py
:language: python
:caption: reference/record_fields.py
:start-at: def scoped_urlpatterns(
```

These names in `fairdm.autocomplete.fields` stand behind the fields.

| Name in `fairdm.autocomplete.fields` | Is |
|---|---|
| `record_fields` | Makes the single and the multiple field for one record view. Its `value_field` argument names the record field a choice is submitted by, `id` unless given. |
| `RecordFieldMixin`, `RecordChoiceFieldMixin`, `RecordMultipleChoiceFieldMixin` | Carry the arguments, the validation through the view and the kept stored value. Their `value_field` names the record field a choice is submitted by: `uuid` for a person, `id` otherwise. |
| `RecordSelectWidget`, `RecordSelectMultipleWidget` | Write the address, the dependency and the count words on the control, built on `RecordSelectMixin`. |
| `TagsWidget` | Draws the chips of `TagsField`. |
