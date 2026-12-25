# Organization

{py:class}`~fairdm.contrib.contributors.models.Organization` is a contributor that stands for a group of people, such as a university, an institute or a funder. It can be credited like a person and can hold members, a parent and a place on a map.

```python
from fairdm.contrib.contributors.models import Organization

uni = Organization.objects.get(name="University of Potsdam")
uni.summary  # "Education · Potsdam, Germany"
uni.owner()  # the person who manages it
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

`Meta` names the model "organization", sets `default_related_name` to `organizations` and adds a geography index on `location`. `is_organization` is `True`, `DEFAULT_IDENTIFIER` is the ROR type and `DEFAULT_IDENTIFIER_ICON` is `"ROR"`.

```python
from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.models import Organization

Organization.objects.filter(type=OrganizationType.EDUCATION)
Organization.objects.get(name="Faculty of Science").parent  # <Organization: University of Potsdam>
```

## Place

| Member | Returns | What it does |
|---|---|---|
| `lat` | Property, `float` or `None` | The latitude of `location` |
| `lon` | Property, `float` or `None` | The longitude of `location` |
| `get_location_display()` | `str` or `None` | The city and the country name joined by a comma, or `None` when both are empty |
| `summary` | Property, `str` | The type label and the place joined by ` · `, an empty string when neither is known |
| `as_geojson()` | `str` or `None` | A GeoJSON feature at `location` with `name`, `description`, `icon` and `url` as properties, or `None` without a location |
| `icon()` | `str` | `"organization"` |

```python
from fairdm.contrib.contributors.models import Organization

uni = Organization.objects.get(name="University of Potsdam")
uni.get_location_display()  # "Potsdam, Germany"
uni.summary  # "Education · Potsdam, Germany"
```

## Hierarchy

| Member | Returns | What it does |
|---|---|---|
| `get_descendant_ids()` | `set` of `int` | The keys of every organization beneath this one at any depth. Empty for an organization that is not saved. A loop already stored ends when it comes back to one it has seen |
| `get_hierarchy()` | `dict` | `parent` or `None`, `siblings` (the parent's sub-organizations by name, this one included, empty without a parent) and `children` (the direct sub-organizations by name) |

```python
from fairdm.contrib.contributors.models import Organization

faculty = Organization.objects.get(name="Faculty of Science")
faculty.get_hierarchy()["parent"]  # <Organization: University of Potsdam>
faculty.parent.get_descendant_ids()  # {faculty.pk, ...}
```

## Members and owner

Every method reads affiliations. A member holds an affiliation of type member or above with no end date. The types are in [Affiliation](affiliation.md#membership-types).

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `get_memberships()` | | Queryset | Every affiliation, with `person` loaded |
| `get_current_memberships()` | | `list` | The verified, current affiliations, the owner first, then administrators, then members, each group by name |
| `has_member(user)` | `user` | `bool` | Whether the user holds a verified, current affiliation. Always `False` for a visitor |
| `is_managed_by(user)` | `user` | `bool` | Whether the user holds a current affiliation of type admin or owner |
| `owner()` | | `Person` or `None` | The person with the current owner affiliation |
| `transfer_ownership(new_owner)` | `new_owner`, a `Person` | `None` | Makes an existing member the owner and demotes every current owner to admin, in one transaction. Only affiliation rows change |

`transfer_ownership()` raises a `ValidationError` and changes nothing in these cases.

| Case | Message |
|---|---|
| The person holds no affiliation | *person* is not a member of *organization*. |
| The affiliation has an end date | *person*'s affiliation with *organization* has ended. |
| The affiliation is pending | *person*'s affiliation with *organization* is still pending verification. |
| The person has not claimed their account | *person* has not claimed their account. |
| The account is deactivated | *person*'s account is deactivated. |

```python
from fairdm.contrib.contributors.models import Organization, Person

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
ada = Person.objects.get(name="Ada Lovelace")
gfz.is_managed_by(ada)  # False
gfz.transfer_ownership(ada)
gfz.owner()  # <Person: Ada Lovelace>
```

## Management of an organization

`manage_organization` is derived and never stored. {py:class}`~fairdm.contrib.contributors.permissions.OrganizationPermissionBackend` answers `user.has_perm("contributors.manage_organization", organization)` like this.

- For an inactive user or a visitor it answers `False`.
- For a superuser it answers `True`.
- For anyone else it answers `True` only with a current `OWNER` affiliation to the organization.

A stored django-guardian grant of the permission is never read. Setting `end_date` on an affiliation, changing its type away from `OWNER` or deactivating the account removes the right at the next check. FairDM's default `AUTHENTICATION_BACKENDS` lists the backend.

```python
from fairdm.contrib.contributors.models import Organization, Person

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
owner = gfz.owner()
owner.has_perm("contributors.manage_organization", gfz)  # True
```

`is_editable_by(user)` is a different question: may the user open the profile editing page. It is true for an active user who keeps the record, an owner or an administrator with a current affiliation, and for an active community manager. A superuser, the holder of any other portal role and an ordinary member get no right from that alone. See [Portal roles](portal-roles.md).

## Domains

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `domains()` | | `list` of `str` | The internet domains whose email addresses belong to the organization, in lower case, from ROR's stored record. With a ROR identifier and no stored record it asks ROR once and keeps the record. When ROR cannot be asked it returns an empty list and stores nothing. An organization with no ROR identifier takes its parent's domains, and one whose ROR record lists none has none |
| `has_email_at(address, domains=None)` | `address`, and `domains` when the caller has read them | `bool` | Whether the whole host of the address is one of the domains or ends with a dot and one of them. Pass `domains` to read them once for a loop of addresses |

```python
from fairdm.contrib.contributors.models import Organization

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
gfz.has_email_at("ada@gfz.de", ["gfz.de"])  # True
gfz.has_email_at("ada@mail.gfz.de", ["gfz.de"])  # True
gfz.has_email_at("ada@evil-gfz.de", ["gfz.de"])  # False
gfz.has_email_at("ada@gfz.de.evil.net", ["gfz.de"])  # False
```

## Credited records

`Organization` widens three lists of `Contributor` with what it owns.

| Member | What it returns beyond the contributor's own |
|---|---|
| `get_public_projects()` | The public projects the organization owns, none twice |
| `get_public_datasets()` | The public datasets in projects it owns, outside private projects, none twice |
| `get_associated_records(base_model)` | The records of every dataset in a project it owns. Its members' records are not included |

```python
from fairdm.contrib.contributors.models import Organization

gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
gfz.get_public_projects()  # credited and owned, public only
```

## Validation and creation

| Member | What it does |
|---|---|
| `clean()` | Refuses a parent that makes the organization part of itself or of one of its sub-organizations, a link `URLValidator` refuses and a ROR identifier that does not match `0xxxxxx00` after its `https://ror.org/` prefix |
| `update_identifier()` | A hook that runs after creation. It creates the ROR identifier from `synced_data["id"]` when there is one |
| `from_ror(ror)` | A class method that creates or updates an organization from a ROR record, such as `https://ror.org/04aj4c181`. A new identifier queues its own sync |
| `get_initials()` | The first word of the name when it is upper case and at most five letters, else the first two capital letters. "GFZ Helmholtz Centre" gives "GFZ" and "University of Potsdam" gives "UP" |
| `get_record_completeness()` | A flag for each of `ror`, `image`, `type`, `location` (city and country), `profile` and `links` |

`clean()` raises these messages.

| Field | Code | Message |
|---|---|---|
| `parent` | `parent_loop` | An organization cannot be part of itself or of one of its own sub-organizations. |
| `links` | | Invalid URL: *the link* |
| `identifiers` | | Invalid ROR format: *the value*. Expected format: 0xxxxxx00 |

```python
from fairdm.contrib.contributors.models import Organization

gfz = Organization(name="GFZ Helmholtz Centre")
gfz.get_initials()  # "GFZ"
Organization.from_ror("https://ror.org/04aj4c181")  # fetches the record from ROR
```

## Manager and queryset

`Organization.objects` is a polymorphic manager built from `OrganizationQuerySet`. The queryset adds the location lookups of {py:class}`~fairdm.utils.location.managers.LocatedQuerySet`. Each returns a queryset, so it combines with any other filter.

| Method | Takes | What it does |
|---|---|---|
| `inside(area)` | A GEOS polygon, or a `(west, south, east, north)` tuple in degrees | Organizations whose location lies in the area. One with no location is never inside |
| `within_distance(point, distance)` | A GEOS point and a `D` measure or a number of metres | Organizations within the distance of the point, measured on the ground |
| `nearest(point)` | A GEOS point | Organizations nearest first, each with `distance` as a `D` measure. One with no location comes last |

```python
from django.contrib.gis.geos import Point

from fairdm.contrib.contributors.models import Organization

Organization.objects.inside((13.0, 52.0, 14.0, 53.0))
Organization.objects.within_distance(Point(13.0, 52.4, srid=4326), 10_000)
Organization.objects.nearest(Point(13.0, 52.4, srid=4326))[0].distance.m
```

The lookups are taught in the guide to [locations](../guides/locations.md) and listed in [Location fields](location.md).
