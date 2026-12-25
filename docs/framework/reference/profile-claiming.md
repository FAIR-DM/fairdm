# Profile claiming

Claiming takes an unclaimed profile over for the person it names. This page lists the services, adapters, receivers, finders, invitation functions and models that do it, with every refusal they raise.

```python
from fairdm.contrib.contributors.models import ClaimMethod
from fairdm.contrib.contributors.services.claiming import join_profile

join_profile(account, ghost, ClaimMethod.EMAIL)
```

The [accounts guide](../guides/accounts-and-profiles.md#claiming-and-merging) teaches how the routes fit together and where to hook in, and [Profile claims](../../users/explanation/profile-claims.md) tells the story from the person's side.

## Claiming services

Defined in `fairdm.contrib.contributors.services.claiming`. Every outcome, failures included, is written to the [audit log](#claimingauditlog).

| Function | Returns | Saves |
|---|---|---|
| `claim_via_orcid(person, sociallogin)` | `Person` | Only `is_claimed` and `is_active` |
| `claim_via_email(person)` | `Person` or `None` | Only `is_claimed` and `is_active` |
| `claim_via_token(token_string, user)` | `Person` | What `join_profile` moves |
| `join_profile(account, profile, method, initiated_by=None)` | `Person` | What `merge_persons` moves |

### claim_via_orcid

`claim_via_orcid(person, sociallogin)` marks an unclaimed person claimed and active through an ORCID sign-in and connects the social login to them. Raises `ClaimingError` "This profile has already been claimed." when the person is claimed, and "This profile is deactivated and cannot be claimed." when `is_active` is false. See {py:func}`~fairdm.contrib.contributors.services.claiming.claim_via_orcid`.

```python
claim_via_orcid(ghost, sociallogin)
```

### claim_via_email

`claim_via_email(person)` marks an unclaimed person claimed and active after their address is confirmed. It does nothing and returns `None` unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`, so a receiver can call it without checking. Raises the same two `ClaimingError` messages as `claim_via_orcid`. See {py:func}`~fairdm.contrib.contributors.services.claiming.claim_via_email`.

```python
claim_via_email(ghost)
```

### claim_via_token

`claim_via_token(token_string, user)` validates a signed token from `generate_claim_token` and joins the profile it names to `user` with `join_profile` and `ClaimMethod.TOKEN`. A token failure is logged and raised as the `ClaimingError` of `validate_claim_token`. Nothing in the portal issues a token. See {py:func}`~fairdm.contrib.contributors.services.claiming.claim_via_token`.

```python
claim_via_token(token, account)
```

### join_profile

`join_profile(account, profile, method, initiated_by=None)` merges an unclaimed `profile` into the signed-in `account` with `merge_persons`, and returns the account. The account survives because it holds the login. The profile's names, and its other names, are kept among the account's `alternative_names`. `method` is a `ClaimMethod`, and `initiated_by` defaults to the account. A refusal is logged as a failed entry, then raised. See {py:func}`~fairdm.contrib.contributors.services.claiming.join_profile`.

| Message | When |
|---|---|
| A profile cannot be joined to itself. | `profile` is `account` |
| This profile has already been claimed. | The profile is claimed, has signed in, no longer exists or has its name withheld |
| This profile is deactivated and cannot be claimed. | The profile is deactivated and unclaimed |

```python
join_profile(account, ghost, ClaimMethod.ORCID)
```

### Token functions

Defined in `fairdm.contrib.contributors.utils.tokens`.

| Function | Returns | Notes |
|---|---|---|
| `generate_claim_token(person)` | `str` | A signed, time-stamped token holding the person's key. Nothing is stored |
| `validate_claim_token(token_string)` | `Person` | The unclaimed person the token names |

`validate_claim_token` raises `ClaimingError` with "Claim token has expired." past `CLAIM_TOKEN_MAX_AGE` seconds (default 604800), "Claim token is invalid or has been tampered with.", "No Person found for this claim token." or "This profile has already been claimed.". The salt is `CLAIM_TOKEN_SALT`, default `fairdm.contributor.claim`.

## ClaimingError

`ClaimingError` is an `Exception` for an expected, user-facing claiming failure, so its message is safe to show. Programmer errors are other exceptions. See {py:class}`~fairdm.contrib.contributors.exceptions.ClaimingError`.

```python
from fairdm.contrib.contributors.exceptions import ClaimingError

try:
    claim_via_email(ghost)
except ClaimingError as refused:
    message = str(refused)
```

## Merge service

Defined in `fairdm.contrib.contributors.services.merge`.

### merge_persons

`merge_persons(person_keep, person_discard, method=None, initiated_by=None)` merges the second person into the first in one transaction, returns `person_keep` and rolls back on any error. `method` defaults to `ClaimMethod.ADMIN_MERGE`. See {py:func}`~fairdm.contrib.contributors.services.merge.merge_persons`.

| `ClaimingError` message | When |
|---|---|
| Cannot merge a Person with itself. | Both are the same person |
| A profile with its name withheld cannot be merged, so its details stay. | Either has its name withheld |
| `ACCOUNT_MERGE_REFUSAL` | `may_merge_away(person_discard, initiated_by)` is false |
| `ROLE_MERGE_REFUSAL` | The discarded person is in any group |
| `REQUEST_MERGE_REFUSAL` | The discarded person has an `OrganizationRequest` waiting |

What moves from the discarded person to the kept person:

| Data | Rule |
|---|---|
| Contributions | A record both are credited on keeps the kept person's credit, with its organization, at the higher level, with the roles of both and `in_citation` true when either was. A credit only the discarded person held moves with its level |
| `ContributorIdentifier` | Moved unless the value exists elsewhere or the kept person holds an identifier of that type. Those are deleted |
| `Affiliation` | Moved. Where the kept person already has one for that organization it takes the higher `type` and the discarded row is deleted. A moved row stays primary only when the kept person has no primary one |
| allauth `EmailAddress` | Moved unless the kept person has the address, ignoring case. A moved row stays primary only when the kept person has no primary address. The discarded `email`, when held as no `EmailAddress`, is added unverified and not primary |
| allauth `SocialAccount` | All moved |
| guardian `UserObjectPermission` | Copied for objects that are not projects, datasets, samples or measurements |
| `profile`, `image` and other empty fields | Copied when the kept person's field is empty |

The kept person's `is_claimed`, `is_active`, primary affiliation and primary address are left as they were. The discarded person's sessions end, an audit entry is written with `details` `kept_pk` and `discarded_pk`, and the discarded person is deleted.

```python
merge_persons(account, ghost, initiated_by=superuser)
```

### may_merge_away

`may_merge_away(person, by)` returns whether `by` may discard `person`. Only a superuser may discard a person somebody holds as an account (`Person.holds_an_account()`). With `by` as `None`, as from a shell, it answers yes. See {py:func}`~fairdm.contrib.contributors.services.merge.may_merge_away`.

```python
may_merge_away(ghost, request.user)
```

### Refusal messages

| Name | Message |
|---|---|
| `ACCOUNT_MERGE_REFUSAL` | Someone can sign in to %(person)s, so only a superuser may merge it into another person. |
| `ROLE_MERGE_REFUSAL` | %(person)s holds a portal role. Take the role away before merging, so it is not lost or given to someone else by the merge. |
| `REQUEST_MERGE_REFUSAL` | %(person)s has an organisation request waiting. Decide it before merging. |

## Matching

Defined in `fairdm.contrib.contributors.services.matching`.

### candidates_for

`candidates_for(person, exclude=())` returns the `Candidate` of each unclaimed, active profile that has never signed in and may be the person's. A profile is offered once, under its strongest evidence: the ORCID iD of the person's linked account, then a verified address of theirs, then a name. `exclude` holds primary keys not to offer. Strongest evidence comes first, and within it profiles credited at one of the person's organizations. See {py:func}`~fairdm.contrib.contributors.services.matching.candidates_for`.

```python
[candidate.profile for candidate in candidates_for(account)]
```

### Candidate

`Candidate` is a frozen dataclass. See {py:class}`~fairdm.contrib.contributors.services.matching.Candidate`.

| Member | Type | What it holds |
|---|---|---|
| `profile` | `Person` | The unclaimed profile |
| `evidence` | `str` | `Candidate.ORCID` (`"orcid"`), `Candidate.EMAIL` (`"email"`) or `Candidate.NAME` (`"name"`) |
| `match` | `str` or `None` | For a name, `EXACT` (`"exact"`) or `LOOSE` (`"loose"`). Otherwise `None` |
| `same_organization` | `bool` | Whether the profile is credited at one of the person's organizations |
| `organization` | `str` | The name of the profile's main organization, or `""` |
| `strong` | property | `True` unless the evidence is a name. A strong match joins at once |
| `rank` | property | `0` for ORCID, `1` for email, `2` for a name |
| `badges` | property | A `(text, variant)` pair for each kind of match |

### name_match

`name_match(mine, theirs)` returns `EXACT` when the names have the same folded words in any order, or when the family names are at most one letter apart and the written-out first given names are the same. It returns `LOOSE` when the family names are at most one letter apart and the first given names share an initial, one being only an initial. Otherwise `None`. Two different written-out given names never match. See {py:func}`~fairdm.contrib.contributors.services.matching.name_match`.

```python
name_match("Ada Byron", "Byron, Ada")  # "exact"
name_match("A. Byron", "Ada Byron")  # "loose"
```

### Helpers

| Function | Returns |
|---|---|
| `fold(text)` | The text lower-cased, without accents and punctuation |
| `name_parts(name)` | `(first_given_name, family_name)`, folded |
| `names_of(person)` | The person's name, other names and `Family, Given` |
| `main_organization(profile)` | The name of the primary current organization, else the one the profile is credited at most often, else `""` |
| `organizations_of(profile)` | The keys of the organizations the profile works at or is credited at |

### find_duplicate_candidates

`find_duplicate_candidates(person, threshold=0.85)` returns `{"person", "score"}` dictionaries, highest score first. The score is the `rapidfuzz` `token_sort_ratio` of the two names divided by 100, so reordered names such as "Smith, John" and "John Smith" still score high. The person and every profile with its name withheld are left out, and an empty or withheld name gives `[]`. Nothing is stored. See {py:func}`~fairdm.contrib.contributors.services.matching.find_duplicate_candidates`.

```python
find_duplicate_candidates(ghost, threshold=0.9)
```

## Joining

Defined in `fairdm.contrib.onboarding.joining`.

| Function | Returns | What it does |
|---|---|---|
| `credits_of(profile)` | `{"rows", "hidden"}` | What a profile is credited on, for the cards and the invitation page, with a count of the records hidden from the viewer |
| `summary_of(profile)` | `str` | The records the profile is credited on, one per line, whoever may see them |
| `join(person, candidate)` | `ProfileClaim` | Joins a strong match with `join_profile` and records an approved claim. Raises `ClaimingError` |
| `ask(person, candidate, note)` | `ProfileClaim` | Records a pending claim with the evidence `name` for a community manager |

```python
from fairdm.contrib.onboarding.joining import ask, join

claim = ask(account, candidate, "I was credited as A. Byron")
```

## Invitations

Defined in `fairdm.contrib.onboarding.invitations`. The page, `InvitationView`, is at `invitation/<uuid:token>/`.

| Function | Returns | What it does |
|---|---|---|
| `invite(profile, invited_by, request)` | `Invitation` | Creates an invitation for an unclaimed, active profile with an email address, and emails a link to `/invitation/<token>/` with what the profile is credited on |
| `send(invitation, request)` | `None` | Emails the invitation's address |
| `answer(invitation, answer, objection="", note="")` | `None` | Stores an `Invitation.Answer` with the reason and a note |
| `can_change_answer(invitation)` | `bool` | `True` for an unanswered invitation and for one answered "this isn't me" or "don't list me" that no community manager has reviewed |
| `is_open(invitation)` | `bool` | `can_change_answer`, and the profile is unclaimed, active and has never signed in, and fewer than `CLAIM_TOKEN_MAX_AGE` seconds have passed since it was sent |
| `masked(email)` | `str` | The address with all but the first letter of its name replaced by `…` |

`InvitationRefused` is a `ValueError`. `invite` raises it with "This profile already belongs to an account." for a claimed or deactivated profile and "This profile has no email address." without one, and `answer` with "This invitation was answered already." when the answer can no longer change.

```python
from fairdm.contrib.onboarding.invitations import invite, masked

invite(ghost, invited_by=manager, request=request)
masked("ada@survey.example")  # "a…@survey.example"
```

The page lists only records anyone can see, counts the others, shows `masked` of the address and sends `Referrer-Policy: same-origin`. It closes, showing nothing, when `is_open` is false. The thank-you page, `invitation-answered`, shows the full address. The administration page of people offers `invite` as the action **Send an invitation to the selected people**. It has three answers:

| Answer | What it does |
|---|---|
| This is me: set up my account | Puts the invited address in the session as `account_verified_email` and opens allauth's sign-up with it filled in |
| This isn't me | Stored with `answer`, for a community manager |
| Don't list me | Stored with `answer` and a required reason, for a community manager |

`InvitationForm` validates the answer, and requires a reason when the person asks not to be listed.

## Adapters

`AccountAdapter` is the value of `ACCOUNT_ADAPTER` and `SocialAccountAdapter` of `SOCIALACCOUNT_ADAPTER`, both in `fairdm.contrib.contributors.adapters`.

| Member | What it does |
|---|---|
| `AccountAdapter.is_open_for_signup(request)` | `False` when the `allow_signup` switch is off. `True` when the session holds a verified address in `account_verified_email`. Otherwise `True` unless `FAIRDM_INVITATION_ONLY_SIGNUP` is set |
| `AccountAdapter.new_user(request)` | Returns the profile `profile_to_take_over` finds for the posted email, which stays unclaimed until its address is confirmed. Otherwise a new person marked claimed |
| `AccountAdapter.save_user(request, user, form, commit=True)` | Keeps a taken-over profile's stored names. Without a verified address in the session it keeps the chosen password's hash under `PENDING_SIGN_UP` and leaves the profile with an unusable password |
| `AccountAdapter.get_signup_redirect_url(request)` | The address of `onboarding:name` |
| `AccountAdapter.get_user_signed_up_signal()` | allauth's `user_signed_up` |
| `AccountAdapter.send_password_reset_mail(user, email, context)` | Sends the mail unless `user.can_reset_password()` is false |
| `SocialAccountAdapter.is_open_for_signup(request, sociallogin)` | `True` when the `allow_signup` switch is active and allauth agrees |
| `SocialAccountAdapter.get_signup_form_initial_data(sociallogin)` | The name from the social login |
| `SocialAccountAdapter.get_db_user_by_orcid(orcid_id)` | The contributor that holds the iD in a `ContributorIdentifier`, or `None` |
| `SocialAccountAdapter.pre_social_login(request, sociallogin)` | For an ORCID sign-in finds the holder of the iD. An unclaimed holder is claimed with `claim_via_orcid` and the response redirects to sign-up. When `claim_via_orcid` refuses, the response is allauth's authentication error page. A claimed holder is left to allauth, and an account already connected to a person signs that person in. A connect by a signed-in person goes to `guard_connect`, described under [Identifying](identifying.md#socialaccountadapter) |
| `SocialAccountAdapter.save_user(request, sociallogin, form=None)` | Adopts the unclaimed, active profile that holds the iD. A deactivated or claimed one is never adopted. When none holds it, creates the user and attaches the iD |
| `SocialAccountAdapter.populate_user(request, sociallogin, data)` | Fills the user from the ORCID record with `ORCIDTransform` |

Module functions of `fairdm.contrib.contributors.adapters`:

| Function | Returns |
|---|---|
| `is_provider(name, sociallogin)` | `True` when the login's provider is `name` |
| `credited_profile(email)` | The profile credited under the email, matched ignoring case, or `None`. A deactivated, claimed, signed-in or name-withheld profile is never returned |
| `profile_to_take_over(request, email)` | With `account_verified_email` in the session, `credited_profile(email)` only when `email` is that address. Without it, `credited_profile(email)` only while `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`. Otherwise `None` |
| `apply_pending_password(request, person, email)` | Gives the person the password kept under `PENDING_SIGN_UP` when this session signed up as them with `email` |

`SignupForm.validate_unique_email(value)` in `fairdm.contrib.contributors.forms.account` accepts an email that `credited_profile` finds, which allauth would refuse as taken.

```python
from fairdm.contrib.contributors.adapters import credited_profile

credited_profile("Ada@Survey.example")
```

## Receivers

Defined in `fairdm.contrib.contributors.signals`.

| Receiver | Signal | What it does |
|---|---|---|
| `handle_email_confirmed(sender, request=None, email_address=None, **kwargs)` | allauth `email_confirmed` | Does nothing unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`. Applies the pending password, then calls `claim_via_email` for the unclaimed person with the address. A failure is logged and not raised |
| `claim_verified_sign_up(sender, request=None, user=None, **kwargs)` | allauth `user_signed_up` | Claims an unclaimed person who holds a verified address equal to their `email`. A sign-up that took over a profile through an invitation reaches it, because allauth sends no `email_confirmed` for an address the session holds verified |
| `link_orcid_on_connect`, `unlink_orcid_on_disconnect` | `social_account_added`, `social_account_removed` | See [Identifying](identifying.md#receivers) |

## ORCID sign-in addresses

`fairdm.conf.urls` routes `account-center/orcid/login/` to `orcid_login` and `account-center/orcid/login/callback/` to `orcid_callback`, ahead of allauth's own routes. Both are allauth's views wrapped by `not_found_without_application(view)`, which turns `SocialApp.DoesNotExist` into a 404, so the addresses answer 404 until a portal configures an ORCID application.

## What waits for a manager

| Call | Returns |
|---|---|
| `ProfileClaim.objects.waiting()` | The pending claims, with claimant and profile fetched, oldest first |
| `Invitation.objects.waiting()` | The invitations answered "this isn't me" or "don't list me" that no community manager has reviewed, oldest first |
| `OrganizationRequest.objects.waiting_for(decider)` | The pending requests that go to `decider`, a value of `OrganizationRequest.GoesTo`, oldest first |

The page that decides them is in [Review requests](review-requests.md).

```python
ProfileClaim.objects.waiting()
```

## ClaimMethod

`ClaimMethod` is a `TextChoices` in `fairdm.contrib.contributors.models`.

| Name | Value | Label | Written by |
|---|---|---|---|
| `ORCID` | `orcid` | ORCID Social Login | `claim_via_orcid` |
| `EMAIL` | `email` | Email Verification | `claim_via_email` |
| `TOKEN` | `token` | Claim Token Link | `claim_via_token` |
| `ADMIN_MERGE` | `admin_merge` | Admin-Initiated Merge | `merge_persons` |
| `ADMIN_MANUAL` | `admin_manual` | Admin Manual Activation | Nothing in FairDM |

## ClaimingAuditLog

`ClaimingAuditLog` is the trail of claiming events. `save()` on an existing row raises `ValueError`, so entries are written once. Rows are ordered by `timestamp`, newest first.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `timestamp` | `DateTimeField` | Set on creation | When it happened |
| `method` | `CharField(max_length=20)` | Required | A `ClaimMethod` value |
| `source_person` | `ForeignKey` to `Person` | `None` | The unclaimed person. `claim_log_as_source` |
| `target_person` | `ForeignKey` to `Person` | `None` | The resulting claimed person. `claim_log_as_target` |
| `initiated_by` | `ForeignKey` to `Person` | `None` | Who started it. `claim_log_initiated` |
| `ip_address` | `GenericIPAddressField` | `None` | The requester's address. The services do not record it |
| `success` | `BooleanField` | Required | Whether it succeeded |
| `failure_reason` | `CharField(max_length=255)` | `""` | Why it failed |
| `details` | `JSONField` | `{}` | Further structured details |

| Manager method | Returns |
|---|---|
| `for_person(pk)` | Events where the person was the source or the target |
| `failures()` | Events where `success` is false |
| `by_method(method)` | Events of one `ClaimMethod` |
| `recent(days=30)` | Events within the last `days` days |

### log_claiming_event

`log_claiming_event(method, source, target, initiated_by=None, ip_address=None, success=True, failure_reason="", details=None)` creates and returns a `ClaimingAuditLog` row. `source` and `target` are people or `None`, and `details` is a JSON-serialisable `dict`. See {py:func}`~fairdm.contrib.contributors.utils.audit.log_claiming_event`.

```python
from fairdm.contrib.contributors.utils.audit import log_claiming_event

log_claiming_event(
    method=ClaimMethod.ADMIN_MANUAL, source=ghost, target=account, success=True
)
```
