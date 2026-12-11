# Organization

`Organization` extends `Contributor` and stands for an institution.

## Import

Import `Organization` from `fairdm.contrib.contributors.models`.

## Fields

| Field | Type | Default | What it holds | What it accepts |
|---|---|---|---|---|
| `type` | `CharField`, indexed | `None` | The kind of institution | A value of `OrganizationType` |
| `members` | `ManyToManyField` to `Person` through `Affiliation` | | The affiliated people. Has no reverse accessor | Add members through `Affiliation` |
| `parent` | `ForeignKey` to `self` | `None` | The organization this one is part of. Reached from the parent as `sub_organizations`. Deleting the parent sets this to `None` | An organization other than itself or one beneath it |
| `city` | `CharField(max_length=255)`, indexed | `None` | The city | Text |
| `country` | `CountryField`, indexed | `None` | The country | A two-letter country code |
| `location` | `PointField`, SRID 4326 | `None` | A point in WGS 84 with no elevation or uncertainty | A point |

`OrganizationType` is in `fairdm.contrib.contributors.choices`. Its values are `education`, `funder`, `healthcare`, `company`, `archive`, `nonprofit`, `government`, `facility` and `other`. ROR allows several types for one organization and FairDM keeps one.

`clean()` refuses a `parent` that is the organization itself or any organization beneath it, with an error on `parent` and the code `parent_loop`. It also checks each link and that a ROR identifier has the form `0xxxxxx00`, with or without the `https://ror.org/` prefix. An index, `organization_location_geog_idx`, supports location lookups.

## Members

| Member | Returns | What it does |
|---|---|---|
| `lat`, `lon` | Properties | The latitude and longitude of `location`, or `None` |
| `from_ror(ror)` | `Organization` | Creates or updates an organization from a ROR record through `RORTransform.update_or_create`. A new ROR identifier queues its own sync after the transaction commits |
| `get_memberships()` | Queryset | The organization's affiliations with `person` loaded |
| `get_current_memberships()` | `list` of `Affiliation` | Verified affiliations with no end date, the owner first, then administrators, then members, each group by name |
| `domains()` | `list` of `str` | The internet domains ROR lists for the organization, in lower case, read from `synced_data["domains"]`. An organization with a ROR identifier and no stored record asks ROR once and keeps the record; when ROR cannot be asked it returns `[]` and stores nothing. Only an organization with no ROR identifier takes its parent's domains |
| `has_email_at(address, domains=None)` | `bool` | Whether the address is at one of the organization's domains: its whole host, in lower case, equals a domain or ends with a dot and a domain. Takes the domains when the caller has read them, else reads `domains()` |
| `owner()` | `Person` or `None` | The person with a current owner affiliation |
| `has_member(user)` | `bool` | Whether the user has a current affiliation of member or above. A visitor is never a member |
| `is_managed_by(user)` | `bool` | Whether the user has a current affiliation of administrator or owner. A portal role does not count |
| `is_editable_by(user)` | `bool` | See [Who may edit a profile](person.md#who-may-edit-a-profile) |
| `transfer_ownership(new_owner)` | `None` | Demotes every current owner to administrator and makes `new_owner` the owner, in one transaction. See below |
| `get_descendant_ids()` | `set` of ids | The primary keys of every organization beneath this one, at any depth. Empty before the first save |
| `get_hierarchy()` | `dict` | `parent` (or `None`), `siblings` (the parent's sub-organizations by name, this one included, empty without a parent) and `children` (the direct sub-organizations by name) |
| `get_public_projects()` | Queryset | The public projects the organization owns or is credited on, none twice |
| `get_public_datasets()` | Queryset | The public datasets the organization is credited on or that sit in its projects, none twice. A dataset in a private project is left out |
| `get_associated_records(base_model)` | Queryset | The records of `Contributor.get_associated_records` and those of every dataset in a project the organization owns |
| `get_record_completeness()` | `dict` | A flag for each of `ror`, `image`, `type`, `location` (needs a city and a country), `profile` and `links` |
| `get_location_display()` | `str` or `None` | The city and country |
| `summary` | `str` property | The type and place joined by a middle dot, or `""` |
| `get_initials()` | `str` | The leading acronym when the name starts with one (`"GFZ Helmholtz Centre"` gives `"GFZ"`), else up to two capital letters |
| `as_geojson()` | `str` or `None` | A GeoJSON feature for `location` |
| `icon()` | `str` | `"organization"` |

`transfer_ownership` raises `ValidationError` and changes nothing when the new owner:

- holds no affiliation with the organization
- has an affiliation that has ended
- has an affiliation that is still pending
- has not claimed their account
- has a deactivated account

`OrganizationQuerySet` adds the location lookups described in [Location fields](../data-model/location.md).

## Management of an organization

`manage_organization` is derived, not stored. `OrganizationPermissionBackend` answers `user.has_perm("contributors.manage_organization", organization)` as follows:

- For an inactive user or a visitor, it answers false.
- For a superuser, it answers true.
- For anyone else, it answers true only when they hold a current `OWNER` affiliation with the organization.

A stored django-guardian grant of this permission is never consulted. Setting `end_date` on an affiliation, changing its type away from `OWNER`, or deactivating the account removes the right on the next check.
