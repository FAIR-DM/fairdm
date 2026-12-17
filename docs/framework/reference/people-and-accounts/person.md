# Person

`Person` is the portal's user model, and people sign in with their email address.

## Import

Import `Person` from `fairdm.contrib.contributors.models`.

## Base classes

`Person` extends Django's `AbstractUser`, `Contributor` and django-mvp's `PreferencesMixin`. `fairdm.setup()` sets `AUTH_USER_MODEL` to `contributors.Person`. The `username` field is removed.

## Fields

| Field | Type | Default | What it holds | What it accepts |
|---|---|---|---|---|
| `email` | `EmailField`, unique, nullable | `None` | The sign-in address. Empty for a profile made for attribution alone | A valid address. `clean()` stores an empty string as `None` and lowercases the address |
| `is_claimed` | `BooleanField`, indexed | `False` | Whether the person has claimed the profile | `True` or `False` |
| `preferences` | `PreferencesField` | `{}` | The preferences the person has changed from their defaults, such as their timezone and language, which django-mvp's preferences page edits | What django-mvp's preferences forms save |

The `AbstractUser` fields (`first_name`, `last_name`, `is_active`, `is_staff`, `is_superuser`, `password`, `last_login`, `date_joined`, `groups`, `user_permissions`) are inherited. `USERNAME_FIELD` is `email` and `REQUIRED_FIELDS` is empty. A constraint, `unique_person_email_ci`, makes addresses unique regardless of case.

`save()` fills a blank `name` from `first_name` and `last_name`. `clean()` also refuses a claimed person with no email, a link that is not a web address, and an ORCID identifier that does not match the form `0000-0000-0000-0000`.

## Members

| Member | Returns | What it does |
|---|---|---|
| `account_state` | `AccountState` | One of `GHOST`, `INVITED`, `CLAIMED` or `INACTIVE`, worked out from `is_active`, `is_claimed` and `email`. Inactive wins, then claimed, then invited when there is an email, else ghost |
| `can_sign_in()` | `bool` | Whether the account is active and the person has claimed it or has signed in (`last_login` is set) |
| `holds_an_account()` | `bool` | Whether somebody holds the person as an account, active or not: a superuser or staff member, claimed, signed in once, with a usable password or with a connected sign-in such as ORCID. Only a superuser may change such a person's email addresses in the administration or merge them away (`may_merge_away`) |
| `can_reset_password()` | `bool` | Whether a password reset may reach the person: `can_sign_in()` is true or they already have a usable password. False for an invited profile, which gets no reset mail and whose reset links are refused |
| `is_editable_by(user)` | `bool` | See [Who may edit a profile](#who-may-edit-a-profile) |
| `orcid()` | `ContributorIdentifier` or `None` | The person's ORCID identifier |
| `orcid_is_authenticated` | `bool` property | Whether the person has signed in with ORCID. Reads `socialaccount_set.all()` |
| `get_provider(provider)` | Social account or `None` | The person's allauth social account for a provider id such as `"orcid"` |
| `primary_affiliation()` | `Affiliation` or `None` | The primary affiliation, when it is verified (member or above) and has no end date. Reads `affiliations.all()` |
| `primary_organization` | `Organization` or `None` | The organization of `primary_affiliation()` |
| `current_affiliations()` | Queryset | Affiliations with no end date and a type of member or above, with the organization loaded |
| `get_affiliation_history()` | `dict` | `current` (the primary affiliation first, the rest by organization name) and `past` (most recently ended first). Pending affiliations are left out |
| `portal_roles` | `list` of labels | The labels of the portal roles the person holds, in declaration order. Empty for an inactive person. Reads `groups.all()` |
| `get_initials()` | `str` | The initials of `first_name` and `last_name`, else of `name` |
| `given`, `family` | Properties | `first_name` and `last_name` |
| `get_full_name_display(name_format="given_family")` | `str` | The name as `given_family` ("John Doe"), `family_given` ("Doe, John"), `family_initial` ("Doe, J.") or `initials_family` ("J. Doe"). Any other value gives `given_family`. Returns `name` when both names are empty |
| `member_since` | Property | `date_joined`, or `None` for a profile nobody has claimed |
| `get_profile_completeness()` | `dict` | A flag for each of `image`, `orcid`, `profile`, `primary_affiliation` and `links` |
| `get_location_display()` | `str` or `None` | The city and country of the primary affiliation's organization |
| `as_geojson()` | `str` or `None` | A GeoJSON feature placed at the primary affiliation's organization. `None` when that organization has no location |
| `icon()` | `str` | `"orcid"` or `"orcid_unauthenticated"` |

## Managers

`Person.objects` is a `UserManager`. `Person.objects.all().<method>()` and `Person.objects.<method>()` give the same result.

| Method | Returns | What it does |
|---|---|---|
| `create_user(email, password=None, **extra_fields)` | `Person` | Makes a person who is neither staff nor superuser. Does not set `is_claimed`. A `password` of `None` sets an unusable password. Raises `ValueError` without an email |
| `create_superuser(email, password=None, **extra_fields)` | `Person` | Makes a staff superuser. Raises `ValueError` when `is_staff` or `is_superuser` is passed as false |
| `create_unclaimed(first_name, last_name, **extra_fields)` | `Person` | Makes a ghost profile: active, unclaimed, no email, an unusable password. `name` defaults to the two names joined |

## Querysets

The queryset methods of `PersonQuerySet`:

| Method | Keeps |
|---|---|
| `real()` | Everyone except superusers and the anonymous placeholder (email `AnonymousUser`). Ghost and invited profiles stay in |
| `active()` | `is_active=True` |
| `inactive()` | `is_active=False`, whatever the claim status |
| `claimed()` | `is_active=True` and `is_claimed=True` |
| `unclaimed()` | `is_claimed=False`, which covers ghost, invited and inactive unclaimed profiles |
| `ghost()` | Active, unclaimed, no email |
| `invited()` | Active, unclaimed, with an email |
| `for_cards()` | Everyone, with `identifiers`, `socialaccount_set`, `affiliations__organization` and `groups` prefetched, so a card or list row costs no query per person |

`AccountState` is in `fairdm.contrib.contributors.choices` with the values `ghost`, `invited`, `claimed` and `inactive`.

```python
from fairdm.contrib.contributors.models import Person

people = Person.objects.real().claimed().for_cards()
```

## Who may edit a profile

`Contributor.is_editable_by(user)` is the one rule that decides who may open and save the profile editing page. It is not a Django permission, because the answer depends on the record.

| Profile | `is_editable_by(user)` is true for |
|---|---|
| A person | The person, while their account is active. An active holder of the Community Manager role, when `can_sign_in()` is false for the person |
| An organization | An active user who passes `is_managed_by(user)` (a current administrator or owner), and an active holder of the Community Manager role, whether or not the organization has an owner |

An anonymous visitor, a superuser and the holder of any other portal role get no right from that alone. The rule asks `PortalRoles.is_held_by`, never a Django permission. See [Portal roles in code](../roles-and-permissions/portal-roles.md).
