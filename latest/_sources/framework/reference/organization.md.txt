# Organization

{py:class}`~fairdm.contributors.models.Organization` is a contributor that stands for a group of people, such as a university, an institute or a funder. It can be credited like a person and can hold members, a parent and a place on a map.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def university(
:end-before: def by_type_and_parent(
```

`Organization` extends [Contributor](contributor.md), so every member of that page applies and the sections below add to it. People belong to an organization through [Affiliation](affiliation.md), and a person asks to manage one through [OrganizationRequest](organization-request.md). The guide to [contributors and credit](../guides/contributors-and-credit.md) teaches how organizations fit in.

## Fields

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `type` | `CharField(max_length=32)`, indexed, choices from `OrganizationType` | `None` | Yes, yes | The kind of institution this organization is, drawn from ROR's set of organization types. |
| `members` | `ManyToManyField` to `Person` through `Affiliation`, no reverse accessor | | | A list of personal contributors that are members of the organization. |
| `parent` | `ForeignKey` to `self`, `SET_NULL`, reverse accessor `sub_organizations` | `None` | Yes, yes | The organization that this organization is a part of. |
| `city` | `CharField(max_length=255)`, indexed | `None` | Yes, yes | The city where the organization is based. |
| `country` | `CountryField`, indexed, blank label "(Select a country)" | `None` | Yes, yes | The country where the organization is based. |
| `location` | `PointField`, SRID 4326 | `None` | Yes, yes | Where the organization is, as a point in WGS 84. |
| `ror_sync` | `BooleanField` | `True` | No, no | Whether the weekly refresh keeps the city, country and map point in step with ROR. Saving a changed place on the editing page turns it off. |

`type` takes one value of `OrganizationType`, which follows the `types` list of ROR schema 2.1 narrowed to a single choice.

| Value | Label |
|---|---|
| `education` | Education |
| `funder` | Funder |
| `healthcare` | Healthcare |
| `company` | Company |
| `archive` | Archive |
| `nonprofit` | Nonprofit |
| `government` | Government |
| `facility` | Facility |
| `other` | Other |

`Meta` names the model "organization", sets `default_related_name` to `organizations` and adds a geography index on `location`. `is_organization` is `True` and `DEFAULT_IDENTIFIER` is the ROR type.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def by_type_and_parent(
:end-before: def place(
```

## Place

The members below read where an organisation is.

### `lat`

- **Signature**: `lat`, a property.
- **What it does**: Gives the latitude of `location`.
- **Returns**: A `float` or `None`.

### `lon`

- **Signature**: `lon`, a property.
- **What it does**: Gives the longitude of `location`.
- **Returns**: A `float` or `None`.

### `get_location_display()`

- **Signature**: `get_location_display()`
- **What it does**: Joins the city and the country name with a comma.
- **Returns**: A `str`, or `None` when both are empty.

### `follows_ror`

- **Signature**: `follows_ror`, a property.
- **What it does**: Says whether the place follows ROR. It does when the organization has a ROR ID and `ror_sync` is on. An organization without a ROR ID has nothing to follow, and the page shows it no symbol and no **Sync with ROR** action.
- **Returns**: A `bool`.

The weekly refresh queues an organization only while `ror_sync` is on, and a sync that reaches one with it off changes nothing. The organization's editing page turns it off when a manager saves a changed city, country or map point, and **Sync with ROR** on the organization's page fetches ROR's record again, sets the city, country and map point from it and turns `ror_sync` on. **Sync with ROR** is `SyncWithRor`, an additional view of the overview plugin that takes a form post from an owner or an administrator of an organization that has a ROR ID, and answers 405 to a plain visit. Changing the place from code does not change `ror_sync`.

### `summary`

- **Signature**: `summary`, a property.
- **What it does**: Joins the type label and the place with ` · `.
- **Returns**: A `str`, empty when neither is known.

### `icon()`

- **Signature**: `icon()`
- **Returns**: `"organization"`.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def place(
:end-before: def hierarchy(
```

## Hierarchy

Two methods walk the tree of parents and sub-organisations.

### `get_descendant_ids()`

- **Signature**: `get_descendant_ids()`
- **What it does**: Collects the keys of every organization beneath this one at any depth. It is empty for an organization that is not saved. A loop already stored ends when it comes back to one it has seen.
- **Returns**: A `set` of `int`.

### `get_hierarchy()`

- **Signature**: `get_hierarchy()`
- **What it does**: Gathers `parent` or `None`, `siblings` (the parent's sub-organizations by name, this one included, empty without a parent) and `children` (the direct sub-organizations by name).
- **Returns**: A `dict`.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def hierarchy(
:end-before: def hand_over(
```

## Members and owner

Every method reads affiliations. A member holds an affiliation of type member or above with no end date. The types are in [Affiliation](affiliation.md#membership-types).

### `get_memberships()`

- **Signature**: `get_memberships()`
- **What it does**: Lists every affiliation, with `person` loaded.
- **Returns**: A queryset.

### `get_current_memberships()`

- **Signature**: `get_current_memberships()`
- **What it does**: Lists the verified, current affiliations, the owner first, then administrators, then members, each group by name.
- **Returns**: A `list`.

### `has_member()`

- **Signature**: `has_member(user)`
- **What it does**: Answers whether the user holds a verified, current affiliation. It is always `False` for a visitor.
- **Returns**: A `bool`.

### `is_managed_by()`

- **Signature**: `is_managed_by(user)`
- **What it does**: Answers whether the user holds a current affiliation of type admin or owner.
- **Returns**: A `bool`.

### `owner()`

- **Signature**: `owner()`
- **What it does**: Finds the person with the current owner affiliation.
- **Returns**: A `Person` or `None`.

### `transfer_ownership()`

- **Signature**: `transfer_ownership(new_owner)`
- **What it does**: Makes an existing member the owner and demotes every current owner to admin, in one transaction. Only affiliation rows change.
- **Accepts**: `new_owner`, a `Person`.
- **Returns**: `None`.
- **Raises**: A `ValidationError`, changing nothing, in the cases below.

| Case | Message |
|---|---|
| The person holds no affiliation | *person* is not a member of *organization*. |
| The affiliation has an end date | *person*'s affiliation with *organization* has ended. |
| The affiliation is pending | *person*'s affiliation with *organization* is still pending verification. |
| The person has not claimed their account | *person* has not claimed their account. |
| The account is deactivated | *person*'s account is deactivated. |

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def hand_over(
:end-before: def manage_permission(
```

## Management of an organization

`manage_organization` is derived and never stored. {py:class}`~fairdm.backends.PolymorphicObjectPermissionBackend` answers `user.has_perm("contributors.manage_organization", organization)` like this.

- For an inactive user or a visitor it answers `False`.
- For a superuser it answers `True`.
- For anyone else it answers `True` only with a current `OWNER` affiliation to the organization.

A stored django-guardian grant of the permission is never read. Setting `end_date` on an affiliation, changing its type away from `OWNER` or deactivating the account removes the right at the next check. FairDM's default `AUTHENTICATION_BACKENDS` lists the backend.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def manage_permission(
:end-before: def email_domains(
```

The profile editing page asks a different question.

### `is_editable_by()`

- **Signature**: `is_editable_by(user)`
- **What it does**: Answers whether the user may open the profile editing page. It is true for an active user who keeps the record, an owner or an administrator with a current affiliation, and for an active community manager. A superuser, the holder of any other [portal role](portal-roles.md) and an ordinary member get no right from that alone.
- **Returns**: A `bool`.

## Domains

Two members tell which email addresses belong to an organisation.

### `domains()`

- **Signature**: `domains()`
- **What it does**: Lists the internet domains whose email addresses belong to the organization, in lower case, from ROR's stored record. With a ROR identifier and no stored record it asks ROR once and keeps the record. When ROR cannot be asked it returns an empty list and stores nothing. An organization with no ROR identifier takes its parent's domains, and one whose ROR record lists none has none.
- **Returns**: A `list` of `str`.

### `has_email_at()`

- **Signature**: `has_email_at(address, domains=None, exact=False)`
- **Default**: `domains` is `None`, and the method reads them. `exact` is `False`.
- **What it does**: Answers whether the whole host of the address is one of the domains or ends with a dot and one of them. Pass `domains` to read them once for a loop of addresses. With `exact=True` only a host that is one of the domains counts, never one beneath it.
- **Accepts**: `address`, `domains` when the caller has read them, and `exact`.
- **Returns**: A `bool`.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def email_domains(
:end-before: def public_projects(
```

## Credited records

`Organization` widens three lists of `Contributor` with what it owns.

### `get_public_projects()`

- **Signature**: `get_public_projects()`
- **What it does**: Lists the public projects the organization is credited on, and the public projects it owns, none twice.
- **Returns**: A queryset.

### `get_public_datasets()`

- **Signature**: `get_public_datasets()`
- **What it does**: Lists the public datasets the organization is credited on, and those in projects it owns, whatever the project's visibility, none twice.
- **Returns**: A queryset.

### `get_associated_records()`

- **Signature**: `get_associated_records(base_model)`
- **What it does**: Lists what `Contributor` lists, and the records of every dataset in a project the organization owns. Its members' records are not included.
- **Accepts**: `base_model`, `Sample` or `Measurement`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def public_projects(
:end-before: def initials_and_ror(
```

## Validation and creation

The members below check an organisation and build one from ROR.

### `clean()`

- **Signature**: `clean()`
- **What it does**: Refuses a parent that makes the organization part of itself or of one of its sub-organizations, a link `URLValidator` refuses and a ROR identifier that does not match `0xxxxxx00` after its `https://ror.org/` prefix.
- **Raises**: A `ValidationError` with the messages below.

| Field | Code | Message |
|---|---|---|
| `parent` | `parent_loop` | An organization cannot be part of itself or of one of its own sub-organizations. |
| `links` | | Invalid URL: *the link* |
| `identifiers` | | Invalid ROR format: *the value*. Expected format: 0xxxxxx00 |

### `from_ror()`

- **Signature**: `from_ror(ror)`, a class method.
- **What it does**: Creates or updates an organization from a ROR record. A new identifier queues its own sync. An organization held with `ror_sync` off is returned as it is, without asking ROR.
- **Accepts**: `ror`, a ROR address such as `https://ror.org/04aj4c181`.
- **Returns**: An `Organization`.

### `get_initials()`

- **Signature**: `get_initials()`
- **What it does**: Takes the first word of the name when it is upper case and at most five letters, else the first two capital letters. "GFZ Helmholtz Centre" gives "GFZ" and "University of Potsdam" gives "UP".
- **Returns**: A `str`.

### `get_record_completeness()`

- **Signature**: `get_record_completeness()`
- **What it does**: Flags which parts of the record are filled in: `ror`, `image`, `type`, `location` (city and country), `profile` and `links`.
- **Returns**: A `dict` with a flag for each.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def initials_and_ror(
:end-before: def near_potsdam(
```

## Manager and queryset

`Organization.objects` is a polymorphic manager built from `OrganizationQuerySet`. The queryset adds the location lookups of {py:class}`~fairdm.location.managers.LocatedQuerySet`, each returning a queryset that combines with any other filter. The lookups are taught in the guide to [locations](../guides/locations.md) and listed in [Location fields](location.md).

### `inside()`

- **Signature**: `inside(area)`
- **What it does**: Keeps organizations whose location lies in the area. One with no location is never inside.
- **Accepts**: A GEOS polygon, or a `(west, south, east, north)` tuple in degrees.

### `within_distance()`

- **Signature**: `within_distance(point, distance)`
- **What it does**: Keeps organizations within the distance of the point, measured on the ground.
- **Accepts**: A GEOS point and a `D` measure or a number of metres.

### `nearest()`

- **Signature**: `nearest(point)`
- **What it does**: Orders organizations nearest first, each with `distance` as a `D` measure. One with no location comes last.
- **Accepts**: A GEOS point.

```{literalinclude} ../example/reference/organization.py
:language: python
:caption: reference/organization.py
:start-at: def near_potsdam(
```
