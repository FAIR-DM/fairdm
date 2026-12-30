# Person

{py:class}`~fairdm.contributors.models.Person` is an individual contributor who can also sign in. It is the portal's user model, so one row serves as a credit, a profile and an account.

A person is credited on records through {py:class}`~fairdm.contributors.models.Contribution` and can borrow a sample as the `borrower` of a `Loan`. `Person` extends [Contributor](contributor.md) and Django's `AbstractUser`, so every member of both applies. The guide to [accounts and profiles](../guides/accounts-and-profiles.md) teaches how the states and rights fit together.

## Fields

`Person` adds `email` and `is_claimed` to the fields of `Contributor` and removes `username`. People sign in by email, so `USERNAME_FIELD` is `"email"` and `REQUIRED_FIELDS` is empty.

| Field | Type | Default | Null, blank | Help text |
|---|---|---|---|---|
| `email` | `EmailField`, unique | `None` | Yes, yes | The person's email address. Null for an unclaimed profile created for attribution alone. |
| `is_claimed` | `BooleanField`, indexed | `False` | No, no | Whether this person has taken over their profile by signing in. It is off for a profile that was created for them, or that they were invited to claim. |
| `preferences` | `PreferencesField` from django-mvp's `PreferencesMixin`, not editable | | | Not declared by FairDM. It holds the preferences the person has changed from their defaults |

From `AbstractUser` a person keeps `password`, `last_login`, `is_superuser`, `first_name`, `last_name`, `is_staff`, `is_active`, `date_joined`, `groups` and `user_permissions`, unchanged. A database constraint, `unique_person_email_ci`, makes the email unique without regard to case among the people who have one. Its message is "A person with this email address already exists."

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def sign_in_field(
:end-before: def ghost_account(
```

## Account state

A person is in one of four states. `account_state` derives it and never stores it.

| State | `AccountState` | When |
|---|---|---|
| Ghost | `GHOST`, `"ghost"` | Active, not claimed and no email. A profile made for credit alone |
| Invited | `INVITED`, `"invited"` | Active, not claimed and an email. Somebody may claim it |
| Claimed | `CLAIMED`, `"claimed"` | Active and claimed |
| Inactive | `INACTIVE`, `"inactive"` | Not active, whatever else is true. It takes precedence |

The members below answer questions about the account.

### {py:attr}`~fairdm.contributors.models.Person.account_state`

- **Signature**: `account_state`, a property.
- **What it does**: Derives the state in the table above.
- **Returns**: An `AccountState`.

### `can_sign_in()`

- **Signature**: `can_sign_in()`
- **What it does**: Answers whether the person can sign in. An account made by `createsuperuser` is in use without being marked claimed, and this method counts it.
- **Returns**: `True` when the account is active and the person has claimed it or has signed in.

### {py:meth}`~fairdm.contributors.models.Person.holds_an_account`

- **Signature**: `holds_an_account()`
- **What it does**: Answers whether the person has an account of any kind. Deactivating does not change the answer.
- **Returns**: `True` for a superuser, a staff member, a claimed person, one who has signed in, one with a usable password and one with a connected sign-in such as ORCID.

### {py:meth}`~fairdm.contributors.models.Person.may_be_cared_for_by`

- **Signature**: `may_be_cared_for_by(user)`
- **What it does**: Answers whether `user` may look after the person's account: change the email address, deactivate, merge, decide a claim, and edit the name, biography and picture. An active superuser may. An active Community Manager or Portal Administrator may for an ordinary member, and never for a superuser, another holder of a shipped role or themselves. The administration interface and `is_editable_by` both ask this method.
- **Accepts**: A user or an `AnonymousUser`.
- **Returns**: A `bool`.

### {py:meth}`~fairdm.contributors.models.Person.replace_sign_in_address`

- **Signature**: `replace_sign_in_address(previous)`
- **What it does**: Moves the allauth sign-in addresses to the person's new `email`. The address `previous` is removed, so a password reset no longer reaches it, and the new address becomes the primary one, unverified unless the person had already verified it. Other addresses stay. A person with no sign-in addresses gets none. The person's page in the administration interface calls it when the email changes.
- **Accepts**: The email address the person had before.
- **Returns**: `None`.

### {py:meth}`~fairdm.contributors.models.Person.account_may_be_changed_by`

- **Signature**: `account_may_be_changed_by(user)`
- **What it does**: Answers whether `user` may change the person's email address or merge the person away. It is true where `may_be_cared_for_by` is, and also for other staff when nobody holds the person as an account (`holds_an_account()`) and the person holds no shipped role, so a profile can be given the address an invitation goes to. A Community Manager or Portal Administrator is never let in by that second route.
- **Accepts**: A user or an `AnonymousUser`.
- **Returns**: A `bool`.

### `can_reset_password()`

- **Signature**: `can_reset_password()`
- **What it does**: Answers whether a password reset may be sent. A profile nobody has claimed gets no reset, because a reset would give it a password without a claim.
- **Returns**: `True` when `can_sign_in()` is true or the person has a usable password set.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def ghost_account(
:end-before: def who_may_edit(
```

## Who may edit a profile

One method decides who may open and save the profile editing page.

### {py:meth}`~fairdm.contributors.models.Person.is_editable_by`

- **Signature**: `is_editable_by(user)`
- **What it does**: Answers whether `user` may open and save the profile editing page. The answer is true for the person's own active account. It is also true for an active community manager, whether or not the person signs in, as long as `may_be_cared_for_by` allows it: never for a superuser, another holder of a shipped role or the manager themselves. A superuser, an administrator or the holder of any other portal role gets no right from that alone.
- **Accepts**: A user or an `AnonymousUser`.
- **Returns**: A `bool`.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def who_may_edit(
:end-before: def claimed_without_email(
```

## Saving and validation

The two methods below keep a person's data consistent.

### `save()`

- **Signature**: `save(*args, **kwargs)`
- **What it does**: Fills a blank `name` from `first_name` and `last_name`, then saves.

### `clean()`

- **Signature**: `clean()`
- **What it does**: Turns `""` in `email` into `None` and lowercases the email. It refuses a claimed person with no email, an invalid email, a link `URLValidator` refuses and an ORCID identifier that does not match `0000-0000-0000-0000`.
- **Raises**: A `ValidationError` keyed by field, with the messages below.

| Field | Message |
|---|---|
| `email` | Claimed users cannot remove their email address. |
| `email` | Enter a valid email address. |
| `links` | Invalid URL: *the link* |
| `identifiers` | Invalid ORCID format: *the value*. Expected format: 0000-0000-0000-0000 |

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def claimed_without_email(
:end-before: def name_forms(
```

## Names

Four members give a person's name in the forms a page needs.

### `__str__()`

- **Signature**: `__str__()`
- **Returns**: The `name`.

### `given`

- **Signature**: `given`, a property.
- **Returns**: `first_name`.

### `family`

- **Signature**: `family`, a property.
- **Returns**: `last_name`.

### `get_full_name_display()`

- **Signature**: `get_full_name_display(name_format="given_family")`
- **Default**: `name_format` is `"given_family"`.
- **What it does**: Writes the name in that form. Any other value is treated as `given_family`. With no first and last name it returns `name`.
- **Accepts**: `name_format`, one of `given_family`, `family_given`, `family_initial` or `initials_family`.
- **Returns**: A `str`.

### `get_initials()`

- **Signature**: `get_initials()`
- **What it does**: Takes the first letters of `first_name` and `last_name`, and of `name` when both are empty.
- **Returns**: A `str`.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def name_forms(
:end-before: def affiliations(
```

## Affiliations

The members read the person's `affiliations`, so a queryset that prefetches `affiliations__organization` costs no query per person. Only an affiliation of type member or above counts as verified, and only one without an end date counts as current.

### `primary_affiliation()`

- **Signature**: `primary_affiliation()`
- **What it does**: Finds the primary affiliation when it is verified and current.
- **Returns**: An {py:class}`~fairdm.contributors.models.Affiliation` or `None`.

### `primary_organization`

- **Signature**: `primary_organization`, a property.
- **What it does**: Gives the organisation of the primary affiliation.
- **Returns**: An `Organization` or `None`.

### `current_affiliations()`

- **Signature**: `current_affiliations()`
- **What it does**: Lists the verified affiliations with no end date, with the organisation loaded.
- **Returns**: A queryset.

### `get_affiliation_history()`

- **Signature**: `get_affiliation_history()`
- **What it does**: Splits the affiliations into `current`, the primary affiliation first and the rest by organisation name, and `past`, the most recently ended first.
- **Returns**: A `dict`.

### `get_location_display()`

- **Signature**: `get_location_display()`
- **What it does**: Writes the city and country of the primary organisation. It gives an empty string when the organisation has neither, and `None` when there is no primary affiliation.
- **Returns**: A `str` or `None`.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def affiliations(
:end-before: def profile_completeness(
```

## Profile

The members below read what a profile page shows. The ORCID lookup is in [ORCID and ROR lookups](orcid-and-ror-lookups.md).

### `orcid()`

- **Signature**: `orcid()`
- **What it does**: Finds the ORCID identifier.
- **Returns**: A `ContributorIdentifier` or `None`.

### `orcid_is_authenticated`

- **Signature**: `orcid_is_authenticated`, a property.
- **What it does**: Tells whether the person has signed in with ORCID. It reads `socialaccount_set.all()`.
- **Returns**: A `bool`.

### `icon()`

- **Signature**: `icon()`
- **What it does**: Names the icon of the ORCID state.
- **Returns**: `"orcid"` when the person is authenticated, else `"orcid_unauthenticated"`.

### `get_provider()`

- **Signature**: `get_provider(provider)`
- **What it does**: Finds the person's social account for one provider.
- **Accepts**: An allauth provider id such as `"orcid"`.
- **Returns**: A social account or `None`.

### `portal_roles`

- **Signature**: `portal_roles`, a property.
- **What it does**: Lists the labels of the portal roles the person holds, in declaration order. An inactive person holds none.
- **Returns**: A `list` of `str`.

### `member_since`

- **Signature**: `member_since`, a property.
- **What it does**: Gives `date_joined` for a claimed person, else `None`.

### `get_profile_completeness()`

- **Signature**: `get_profile_completeness()`
- **What it does**: Flags which parts of the profile are filled in: `image`, `orcid`, `profile`, `primary_affiliation` and `links`.
- **Returns**: A `dict` with a flag for each.

### `from_orcid()`

- **Signature**: `from_orcid(orcid_id)`
- **What it does**: Creates or updates a person from ORCID data. A new identifier queues its own sync.
- **Returns**: A `Person`. It is a class method.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def profile_completeness(
:end-before: def queries(
```

## Manager and queryset

`Person.objects` is a `UserManager`, which builds on {py:class}`~fairdm.contributors.managers.PersonQuerySet`. Every method of the queryset is also on the manager.

### `real()`

- **Signature**: `real()`
- **What it does**: Excludes superusers and the guardian anonymous user, whose email is `AnonymousUser`.
- **Returns**: A queryset.

### `active()`

- **Signature**: `active()`
- **What it does**: Keeps people with `is_active` true.
- **Returns**: A queryset.

### `inactive()`

- **Signature**: `inactive()`
- **What it does**: Keeps people with `is_active` false.
- **Returns**: A queryset.

### `claimed()`

- **Signature**: `claimed()`
- **What it does**: Keeps active people who have claimed their account.
- **Returns**: A queryset.

### `unclaimed()`

- **Signature**: `unclaimed()`
- **What it does**: Keeps people who have not claimed, ghosts and invited alike.
- **Returns**: A queryset.

### `ghost()`

- **Signature**: `ghost()`
- **What it does**: Keeps active, unclaimed people with no email.
- **Returns**: A queryset.

### `invited()`

- **Signature**: `invited()`
- **What it does**: Keeps active, unclaimed people with an email.
- **Returns**: A queryset.

### `for_cards()`

- **Signature**: `for_cards()`
- **What it does**: Prefetches `identifiers`, `socialaccount_set`, `affiliations__organization` and `groups`, which is everything a person card reads.
- **Returns**: A queryset.

### `create_user()`

- **Signature**: `create_user(email, password=None, **extra_fields)`
- **Default**: `password` is `None`.
- **What it does**: Creates a person who is not staff. It normalises the email.
- **Returns**: A `Person`.
- **Raises**: `ValueError("The given email must be set")` for an empty email.

### `create_superuser()`

- **Signature**: `create_superuser(email, password=None, **extra_fields)`
- **Default**: `password` is `None`.
- **What it does**: Creates a staff superuser.
- **Returns**: A `Person`.
- **Raises**: `ValueError("Superuser must have is_staff=True.")` or `ValueError("Superuser must have is_superuser=True.")` when passed false.

### `create_unclaimed()`

- **Signature**: `create_unclaimed(first_name, last_name, **extra_fields)`
- **What it does**: Creates a ghost: active, not claimed, no email and an unusable password. `name` defaults to the two names joined.
- **Returns**: A `Person`.

```{literalinclude} ../example/reference/person.py
:language: python
:caption: reference/person.py
:start-at: def queries(
```
