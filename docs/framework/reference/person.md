# Person

{py:class}`~fairdm.contrib.contributors.models.Person` is an individual contributor who can also sign in. It is the portal's user model, so one row serves as a credit, a profile and an account.

```python
from fairdm.contrib.contributors.models import Person

borrower = Person.objects.get(name="Ada Lovelace")
borrower.account_state  # AccountState.CLAIMED
borrower.loans.count()  # her requests in the loans addon
```

A person is credited on records through {py:class}`~fairdm.contrib.contributors.models.Contribution` and can borrow a sample as the `borrower` of a `Loan`. `Person` extends [Contributor](contributor.md) and Django's `AbstractUser`, so every member of both applies. The guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches how the states and rights fit together.

## Fields

`Person` adds `email` and `is_claimed` to the fields of `Contributor` and removes `username`. People sign in by email, so `USERNAME_FIELD` is `"email"` and `REQUIRED_FIELDS` is empty.

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `email` | `EmailField`, unique | `None` | Yes, yes | The person's email address. Null for an unclaimed profile created for attribution alone. |
| `is_claimed` | `BooleanField`, indexed | `False` | No, no | Whether this person has taken over their profile by signing in. It is off for a profile that was created for them, or that they were invited to claim. |
| `preferences` | `PreferencesField` from django-mvp's `PreferencesMixin`, not editable | | | Not declared by FairDM. It holds the preferences the person has changed from their defaults |

From `AbstractUser` a person keeps `password`, `last_login`, `is_superuser`, `first_name`, `last_name`, `is_staff`, `is_active`, `date_joined`, `groups` and `user_permissions`, unchanged. A database constraint, `unique_person_email_ci`, makes the email unique without regard to case among the people who have one. Its message is "A person with this email address already exists."

```python
from fairdm.contrib.contributors.models import Person

Person.USERNAME_FIELD  # "email"
Person.username  # None
```

## Account state

A person is in one of four states. `account_state` derives it and never stores it.

| State | `AccountState` | When |
|---|---|---|
| Ghost | `GHOST`, `"ghost"` | Active, not claimed and no email. A profile made for credit alone |
| Invited | `INVITED`, `"invited"` | Active, not claimed and an email. Somebody may claim it |
| Claimed | `CLAIMED`, `"claimed"` | Active and claimed |
| Inactive | `INACTIVE`, `"inactive"` | Not active, whatever else is true. It takes precedence |

The members that answer questions about the account are these.

| Member | Returns | What it does |
|---|---|---|
| `account_state` | Property, `AccountState` | The state in the table above |
| `can_sign_in()` | `bool` | True when the account is active and the person has claimed it or has signed in. An account made by `createsuperuser` is in use without being marked claimed, and this method counts it |
| `holds_an_account()` | `bool` | True for a superuser, a staff member, a claimed person, one who has signed in, one with a usable password and one with a connected sign-in such as ORCID. Deactivating does not change the answer |
| `can_reset_password()` | `bool` | True when `can_sign_in()` is true or the person has a usable password set. A profile nobody has claimed gets no reset, because a reset would give it a password without a claim |

```python
from fairdm.contrib.contributors.models import Person

ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
ghost.account_state  # AccountState.GHOST
ghost.can_sign_in()  # False
ghost.can_reset_password()  # False
```

The generated entries are {py:attr}`~fairdm.contrib.contributors.models.Person.account_state` and {py:meth}`~fairdm.contrib.contributors.models.Person.holds_an_account`.

## Who may edit a profile

{py:meth}`~fairdm.contrib.contributors.models.Person.is_editable_by` takes a user or an `AnonymousUser` and answers whether that user may open and save the profile editing page. The answer is true for the person's own active account. It is also true for an active community manager, but only while nobody can sign in to the profile, as `can_sign_in()` says. A superuser, an administrator or the holder of any other portal role gets no right from that alone.

```python
from django.contrib.auth.models import AnonymousUser

from fairdm.contrib.contributors.models import Person

ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
ghost.is_editable_by(AnonymousUser())  # False
ghost.is_editable_by(community_manager)  # True
ada = Person.objects.get(name="Ada Lovelace")
ada.is_editable_by(community_manager)  # False, because she can sign in
```

## Saving and validation

| Member | What it does |
|---|---|
| `save()` | Fills a blank `name` from `first_name` and `last_name`, then saves |
| `clean()` | Turns `""` in `email` into `None`. Lowercases the email. Refuses a claimed person with no email, an invalid email, a link `URLValidator` refuses and an ORCID identifier that does not match `0000-0000-0000-0000` |

The errors are keyed by field. `clean()` raises these messages.

| Field | Message |
|---|---|
| `email` | Claimed users cannot remove their email address. |
| `email` | Enter a valid email address. |
| `links` | Invalid URL: *the link* |
| `identifiers` | Invalid ORCID format: *the value*. Expected format: 0000-0000-0000-0000 |

```python
from django.core.exceptions import ValidationError

from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
ada.email = None
try:
    ada.clean()
except ValidationError as error:
    error.message_dict  # {"email": ["Claimed users cannot remove their email address."]}
```

## Names

| Member | Takes | Returns | What it does |
|---|---|---|---|
| `__str__()` | | `str` | The `name` |
| `given` | | Property | `first_name` |
| `family` | | Property | `last_name` |
| `get_full_name_display(name_format="given_family")` | `name_format`, one of `given_family`, `family_given`, `family_initial` or `initials_family` | `str` | The name written in that form. Any other value is treated as `given_family`. With no first and last name it returns `name` |
| `get_initials()` | | `str` | The first letters of `first_name` and `last_name`, and of `name` when both are empty |

```python
from fairdm.contrib.contributors.models import Person

ada = Person(name="Ada L.", first_name="Ada", last_name="Lovelace")
ada.get_full_name_display("family_given")  # "Lovelace, Ada"
ada.get_full_name_display("family_initial")  # "Lovelace, A."
ada.get_full_name_display("initials_family")  # "A. Lovelace"
```

## Affiliations

The members read the person's `affiliations`, so a queryset that prefetches `affiliations__organization` costs no query per person. Only an affiliation of type member or above counts as verified, and only one without an end date counts as current.

| Member | Returns | What it does |
|---|---|---|
| `primary_affiliation()` | {py:class}`~fairdm.contrib.contributors.models.Affiliation` or `None` | The primary affiliation when it is verified and current |
| `primary_organization` | Property, `Organization` or `None` | The organisation of that affiliation |
| `current_affiliations()` | Queryset | The verified affiliations with no end date, with the organisation loaded |
| `get_affiliation_history()` | `dict` | `current`, the primary affiliation first and the rest by organisation name, and `past`, the most recently ended first |
| `get_location_display()` | `str` or `None` | The city and country of the primary organisation, an empty string when it has neither, and `None` when there is no primary affiliation |
| `as_geojson()` | `str` or `None` | A GeoJSON feature at the primary organisation's location, or `None` when it has none |

```python
from fairdm.contrib.contributors.models import Person

ada = Person.objects.prefetch_related("affiliations__organization").get(
    name="Ada Lovelace"
)
ada.primary_organization  # <Organization: GFZ Helmholtz Centre>
ada.get_location_display()  # "Potsdam, Germany"
```

## Profile

| Member | Returns | What it does |
|---|---|---|
| `orcid()` | `ContributorIdentifier` or `None` | The ORCID identifier |
| `orcid_is_authenticated` | Property, `bool` | Whether the person has signed in with ORCID. It reads `socialaccount_set.all()` |
| `icon()` | `str` | `"orcid"` when it is authenticated, else `"orcid_unauthenticated"` |
| `get_provider(provider)` | Social account or `None` | The person's social account for an allauth provider id such as `"orcid"` |
| `portal_roles` | Property, `list` of `str` | The labels of the portal roles the person holds, in declaration order. An inactive person holds none |
| `member_since` | Property | `date_joined` for a claimed person, else `None` |
| `get_profile_completeness()` | `dict` | A flag for each of `image`, `orcid`, `profile`, `primary_affiliation` and `links` |
| `from_orcid(orcid_id)` | `Person` | A class method. Creates or updates a person from ORCID data. A new identifier queues its own sync |

```python
from fairdm.contrib.contributors.models import Person

ada = Person.objects.get(name="Ada Lovelace")
ada.get_profile_completeness()
# {"image": False, "orcid": False, "profile": True,
#  "primary_affiliation": True, "links": False}
```

The ORCID lookup is in [ORCID and ROR lookups](orcid-and-ror-lookups.md).

## Manager and queryset

`Person.objects` is a `UserManager`, which builds on {py:class}`~fairdm.contrib.contributors.managers.PersonQuerySet`. Every method of the queryset is also on the manager.

| Method | Returns | What it does |
|---|---|---|
| `real()` | Queryset | Excludes superusers and the guardian anonymous user, whose email is `AnonymousUser` |
| `active()` | Queryset | People with `is_active` true |
| `inactive()` | Queryset | People with `is_active` false |
| `claimed()` | Queryset | Active people who have claimed their account |
| `unclaimed()` | Queryset | People who have not claimed, ghosts and invited alike |
| `ghost()` | Queryset | Active, unclaimed people with no email |
| `invited()` | Queryset | Active, unclaimed people with an email |
| `for_cards()` | Queryset | Prefetches `identifiers`, `socialaccount_set`, `affiliations__organization` and `groups`, which is everything a person card reads |
| `create_user(email, password=None, **extra_fields)` | `Person` | Creates a person who is not staff. It normalises the email and raises `ValueError("The given email must be set")` for an empty one |
| `create_superuser(email, password=None, **extra_fields)` | `Person` | Creates a staff superuser. It raises `ValueError("Superuser must have is_staff=True.")` or `ValueError("Superuser must have is_superuser=True.")` when passed false |
| `create_unclaimed(first_name, last_name, **extra_fields)` | `Person` | Creates a ghost: active, not claimed, no email and an unusable password. `name` defaults to the two names joined |

```python
from fairdm.contrib.contributors.models import Person

Person.objects.real().ghost()  # profiles made for credit alone
Person.objects.for_cards()  # a listing that costs no query per person
Person.objects.create_unclaimed("Grace", "Hopper").name  # "Grace Hopper"
```
