# Profile claiming

Claiming takes an unclaimed profile over for the person it names.

The services, adapters, receivers, finders, invitation functions and models that do it follow, with every refusal they raise. A claim comes by one of several [routes](../guides/accounts-and-profiles.md#claiming-and-merging), and [Your profile](../../users/guides/your-profile.md) tells the story from the person's side.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def start(
:end-before: def claim_via_orcid(
```

## Claiming services

Every outcome, failures included, is written to the [audit log](#claimingauditlog). The functions live in `fairdm.contributors.services.claiming`.

| Function | Returns | Saves |
|---|---|---|
| `claim_via_orcid(person, sociallogin)` | `Person` | Only `is_claimed` and `is_active` |
| `claim_via_email(person)` | `Person` or `None` | Only `is_claimed` and `is_active` |
| `claim_via_token(token_string, user)` | `Person` | What `join_profile` moves |
| `join_profile(account, profile, method, initiated_by=None)` | `Person` | What `merge_persons` moves |

### {py:func}`~fairdm.contributors.services.claiming.claim_via_orcid`

- **Signature**: `claim_via_orcid(person, sociallogin)`
- **What it does**: Marks an unclaimed person claimed and active through an ORCID sign-in and connects the social login to them.
- **Returns**: The `Person`.
- **Raises**: `ClaimingError` "This profile has already been claimed." when the person is claimed, and "This profile is deactivated and cannot be claimed." when `is_active` is false.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claim_via_orcid(
:end-before: def claim_via_email(
```

### {py:func}`~fairdm.contributors.services.claiming.claim_via_email`

- **Signature**: `claim_via_email(person)`
- **What it does**: Marks an unclaimed person claimed and active after their address is confirmed. It does nothing unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`, so a receiver can call it without checking.
- **Returns**: The `Person`, or `None` when it did nothing.
- **Raises**: The same two `ClaimingError` messages as `claim_via_orcid`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claim_via_email(
:end-before: def claim_via_token(
```

### {py:func}`~fairdm.contributors.services.claiming.claim_via_token`

- **Signature**: `claim_via_token(token_string, user)`
- **What it does**: Validates a signed token from `generate_claim_token` and joins the profile it names to `user` with `join_profile` and `ClaimMethod.TOKEN`. A token failure is logged and raised as the `ClaimingError` of `validate_claim_token`. Nothing in the portal issues a token.
- **Returns**: The `Person`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claim_via_token(
:end-before: def join_profile(
```

### {py:func}`~fairdm.contributors.services.claiming.join_profile`

- **Signature**: `join_profile(account, profile, method, initiated_by=None)`
- **Default**: `initiated_by` is the account.
- **What it does**: Merges an unclaimed `profile` into the signed-in `account` with `merge_persons`. The account survives because it holds the login. The profile's names, and its other names, are kept among the account's `alternative_names`. A refusal is logged as a failed entry, then raised.
- **Accepts**: `method` is a `ClaimMethod`.
- **Returns**: The account.
- **Raises**: `ClaimingError`, with the message below.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def join_profile(
:end-before: def generate_claim_token(
```

| Message | When |
|---|---|
| A profile cannot be joined to itself. | `profile` is `account` |
| This profile has already been claimed. | The profile is claimed, has signed in, no longer exists or has its name withheld |
| This profile is deactivated and cannot be claimed. | The profile is deactivated and unclaimed |

### Token functions

The token functions live in `fairdm.contributors.utils.tokens`.

#### {py:func}`~fairdm.contributors.utils.tokens.generate_claim_token`

- **Signature**: `generate_claim_token(person)`
- **What it does**: Signs and time-stamps the person's key. Nothing is stored.
- **Returns**: The token, a `str`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def generate_claim_token(
:end-before: def validate_claim_token(
```

#### {py:func}`~fairdm.contributors.utils.tokens.validate_claim_token`

- **Signature**: `validate_claim_token(token_string)`
- **What it does**: Reads the unclaimed person the token names. The salt is `CLAIM_TOKEN_SALT`, default `fairdm.contributor.claim`.
- **Returns**: The `Person`.
- **Raises**: `ClaimingError` with "Claim token has expired." past `CLAIM_TOKEN_MAX_AGE` seconds (default 604800), "Claim token is invalid or has been tampered with.", "No Person found for this claim token." or "This profile has already been claimed.".

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def validate_claim_token(
:end-before: def claiming_error(
```

## {py:class}`~fairdm.contributors.exceptions.ClaimingError`

- **Type**: An `Exception`.
- **What it does**: Marks an expected, user-facing claiming failure, so its message is safe to show. Programmer errors are other exceptions.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claiming_error(
:end-before: def merge_persons(
```

## Merge service

The merge service lives in `fairdm.contributors.services.merge`.

### {py:func}`~fairdm.contributors.services.merge.merge_persons`

- **Signature**: `merge_persons(person_keep, person_discard, method=None, initiated_by=None)`
- **Default**: `method` is `ClaimMethod.ADMIN_MERGE`.
- **What it does**: Merges the second person into the first in one transaction and rolls back on any error. The kept person's `is_claimed`, `is_active`, primary affiliation and primary address are left as they were. The discarded person's sessions end, an audit entry is written with `details` `kept_pk` and `discarded_pk`, and the discarded person is deleted.
- **Returns**: `person_keep`.
- **Raises**: `ClaimingError`, with the message below.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def merge_persons(
:end-before: def may_merge_away(
```

| `ClaimingError` message | When |
|---|---|
| Cannot merge a Person with itself. | Both are the same person |
| A profile with its name withheld cannot be merged, so its details stay. | Either has its name withheld |
| `ACCOUNT_MERGE_REFUSAL` | `may_merge_away(person_discard, initiated_by)` is false |
| `OWN_MERGE_REFUSAL` | `initiated_by` is the kept person, is not a superuser, and the merge is an administrator's rather than one the person proved by ORCID, email or token |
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
| `ProfileClaim` and `Invitation` | The discarded person's claims as claimant, the claims on them as the profile, of every status, and their invitations move to the kept person, so decided claims stay on record. A claim between the two people is not moved. `requests_moving(discard, keep)` returns them, and the merge page counts the same query |

When `initiated_by` is not the kept person, the merge is announced with `AccountCare.record`, and a portal with the activity addon writes it to the activity history, naming who merged and into whom. A failure to write it raises `AccountCareNotRecorded` and the whole merge is rolled back.

### {py:func}`~fairdm.contributors.services.merge.may_merge_away`

- **Signature**: `may_merge_away(person, by)`
- **What it does**: Asks whether `by` may discard `person`, through `Person.account_may_be_changed_by`. A Community Manager may discard an ordinary member's account, and never a superuser's, another role holder's or their own. A superuser may discard anyone. Other staff may discard only a person nobody holds as an account (`Person.holds_an_account()`). With `by` as `None`, as from a shell, it answers yes.
- **Returns**: `True` or `False`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def may_merge_away(
:end-before: def merge_refusals(
```

### {py:func}`~fairdm.contributors.services.merge.requests_moving`

- **Signature**: `requests_moving(discard, keep=None)`
- **What it does**: Returns the claims and the invitations that move when `discard` is merged away. The merge uses it to move them and the merge page uses it to count them. Claims of every status move. With `keep`, a claim between the two people is left out.
- **Returns**: A tuple of two querysets, the `ProfileClaim` rows and the `Invitation` rows.

### {py:func}`~fairdm.contributors.services.merge.reassign_requests`

- **Signature**: `reassign_requests(keep, discard)`
- **What it does**: Moves the claims and invitations that `requests_moving(discard, keep)` returns from `discard` to `keep`: a claim `discard` made is made by `keep`, a claim on `discard` as the profile is on `keep`, and each invitation is for `keep`. `merge_persons` calls it inside its transaction, before `discard` is deleted.
- **Returns**: `None`.

### Refusal messages

- **What it does**: Names the four sentences a refusal carries. They live in `fairdm.contributors.services.merge`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def merge_refusals(
:end-before: def candidates_for(
```

| Name | Message |
|---|---|
| `ACCOUNT_MERGE_REFUSAL` | You may not merge %(person)s into another person. A superuser's account, another role holder's and your own can be merged away only by a superuser. |
| `OWN_MERGE_REFUSAL` | You cannot merge a profile into your own account. Another Community Manager or a superuser does that. |
| `ROLE_MERGE_REFUSAL` | %(person)s holds a portal role. Take the role away before merging, so it is not lost or given to someone else by the merge. |
| `REQUEST_MERGE_REFUSAL` | %(person)s has an organisation request waiting. Decide it before merging. |

## Matching

The finders live in `fairdm.contributors.services.matching`.

### {py:func}`~fairdm.contributors.services.matching.candidates_for`

- **Signature**: `candidates_for(person, exclude=())`
- **Default**: `exclude` is empty.
- **What it does**: Finds each unclaimed, active profile that has never signed in and may be the person's. A profile is offered once, under its strongest evidence: the ORCID iD of the person's linked account, then a verified address of theirs, then a name. Strongest evidence comes first, and within it profiles credited at one of the person's organizations.
- **Accepts**: `exclude` holds primary keys not to offer.
- **Returns**: A `Candidate` for each profile.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def candidates_for(
:end-before: def candidate(
```

### {py:class}`~fairdm.contributors.services.matching.Candidate`

- **Type**: A frozen dataclass.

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

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def candidate(
:end-before: def name_match(
```

### {py:func}`~fairdm.contributors.services.matching.name_match`

- **Signature**: `name_match(mine, theirs)`
- **What it does**: Compares two names. `EXACT` when the names have the same folded words in any order, or when the family names are at most one letter apart and the written-out first given names are the same. `LOOSE` when the family names are at most one letter apart and the first given names share an initial, one being only an initial. Two different written-out given names never match.
- **Returns**: `EXACT`, `LOOSE` or `None`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def name_match(
:end-before: def fold(
```

### Helpers

The finders are built from these functions.

#### {py:func}`~fairdm.contributors.services.matching.fold`

- **Signature**: `fold(text)`
- **Returns**: The text lower-cased, without accents, with punctuation other than hyphens replaced by spaces.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def fold(
:end-before: def name_parts(
```

#### {py:func}`~fairdm.contributors.services.matching.name_parts`

- **Signature**: `name_parts(name)`
- **Returns**: `(first_given_name, family_name)`, folded.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def name_parts(
:end-before: def names_of(
```

#### {py:func}`~fairdm.contributors.services.matching.names_of`

- **Signature**: `names_of(person)`
- **Returns**: The person's name, other names and `Family, Given`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def names_of(
:end-before: def main_organization(
```

#### {py:func}`~fairdm.contributors.services.matching.main_organization`

- **Signature**: `main_organization(profile)`
- **Returns**: The name of the primary current organization, else the one the profile is credited at most often, else `""`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def main_organization(
:end-before: def organizations_of(
```

#### {py:func}`~fairdm.contributors.services.matching.organizations_of`

- **Signature**: `organizations_of(profile)`
- **Returns**: The keys of the organizations the profile works at or is credited at.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def organizations_of(
:end-before: def find_duplicate_candidates(
```

### {py:func}`~fairdm.contributors.services.matching.find_duplicate_candidates`

- **Signature**: `find_duplicate_candidates(person)`
- **What it does**: Matches every other profile's names against the person's with `name_match`, the rule that offers profiles to claim, so reordered names such as "Smith, John" and "John Smith" still match. The person and every profile with its name withheld are left out. Nothing is stored.
- **Returns**: `{"person", "match"}` dictionaries, `match` being `"exact"` or `"loose"`, exact matches first. An empty or withheld name gives `[]`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def find_duplicate_candidates(
:end-before: def credits_of(
```

## Joining

The joining functions live in `fairdm.contrib.onboarding.joining`.

### {py:func}`~fairdm.contrib.onboarding.joining.credits_of`

- **Signature**: `credits_of(profile)`
- **What it does**: Lists what a profile is credited on, for the cards and the invitation page, with a count of the records hidden from the viewer.
- **Returns**: `{"rows", "hidden"}`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def credits_of(
:end-before: def summary_of(
```

### {py:func}`~fairdm.contrib.onboarding.joining.summary_of`

- **Signature**: `summary_of(profile)`
- **What it does**: Lists the records the profile is credited on, one per line, whoever may see them.
- **Returns**: A `str`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def summary_of(
:end-before: def join(
```

### {py:func}`~fairdm.contrib.onboarding.joining.join`

- **Signature**: `join(person, candidate)`
- **What it does**: Joins a strong match with `join_profile` and records an approved claim.
- **Returns**: The `ProfileClaim`.
- **Raises**: `ClaimingError`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def join(
:end-before: def ask(
```

### {py:func}`~fairdm.contrib.onboarding.joining.ask`

- **Signature**: `ask(person, candidate, note)`
- **What it does**: Records a pending claim with the evidence `name` for a community manager.
- **Returns**: The `ProfileClaim`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def ask(
:end-before: def invite(
```

## Invitations

The invitation functions live in `fairdm.contrib.onboarding.invitations`. The page, `InvitationView`, is at `invitation/<uuid:token>/`.

### {py:func}`~fairdm.contrib.onboarding.invitations.invite`

- **Signature**: `invite(profile, invited_by, request)`
- **What it does**: Creates an invitation for an unclaimed, active profile with an email address, and emails a link to `/invitation/<token>/` with what the profile is credited on.
- **Returns**: The `Invitation`.
- **Raises**: `InvitationRefused`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def invite(
:end-before: def send(
```

### {py:func}`~fairdm.contrib.onboarding.invitations.send`

- **Signature**: `send(invitation, request)`
- **What it does**: Emails the invitation's address.
- **Returns**: `None`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def send(
:end-before: def answer(
```

### {py:func}`~fairdm.contrib.onboarding.invitations.answer`

- **Signature**: `answer(invitation, answer, objection="", note="")`
- **Default**: `objection` and `note` are empty.
- **What it does**: Stores an `Invitation.Answer` with the reason and a note.
- **Returns**: `None`.
- **Raises**: `InvitationRefused` when the answer can no longer change.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def answer(
:end-before: def can_change_answer(
```

### {py:func}`~fairdm.contrib.onboarding.invitations.can_change_answer`

- **Signature**: `can_change_answer(invitation)`
- **What it does**: Asks whether the answer may still change: yes for an unanswered invitation and for one answered "this isn't me" or "don't list me" that no community manager has reviewed.
- **Returns**: `bool`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def can_change_answer(
:end-before: def is_open(
```

### {py:func}`~fairdm.contrib.onboarding.invitations.is_open`

- **Signature**: `is_open(invitation)`
- **What it does**: Asks `can_change_answer`, and whether the profile is unclaimed, active and has never signed in, and fewer than `CLAIM_TOKEN_MAX_AGE` seconds have passed since it was sent.
- **Returns**: `bool`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def is_open(
:end-before: def masked(
```

### {py:func}`~fairdm.contrib.onboarding.invitations.masked`

- **Signature**: `masked(email)`
- **What it does**: Replaces all but the first letter of the address's name with `…`.
- **Returns**: The masked address.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def masked(
:end-before: def invitation_refused(
```

### {py:class}`~fairdm.contrib.onboarding.invitations.InvitationRefused`

- **Type**: A `ValueError`.
- **What it does**: Is raised by `invite` with "This profile already belongs to an account." for a claimed or deactivated profile and "This profile has no email address." without one, and by `answer` with "This invitation was answered already." when the answer can no longer change.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def invitation_refused(
:end-before: def is_open_for_signup(
```

The page lists only records anyone can see, counts the others, shows `masked` of the address and sends `Referrer-Policy: same-origin`. It closes, showing nothing, when `is_open` is false. The thank-you page, `invitation-answered`, shows `masked` of the address too, and closes in the same way when `is_open` is false. The administration page of people offers `invite` as the action **Send an invitation to the selected people**. It has three answers:

| Answer | What it does |
|---|---|
| This is me: set up my account | Puts the invited address in the session as `account_verified_email` and opens allauth's sign-up with it filled in |
| This isn't me | Stored with `answer`, for a community manager |
| Don't list me | Stored with `answer` and a required reason, for a community manager |

`InvitationForm` validates the answer, and requires a reason when the person asks not to be listed.

## Adapters

`AccountAdapter` is the value of `ACCOUNT_ADAPTER` and `SocialAccountAdapter` of `SOCIALACCOUNT_ADAPTER`, both in `fairdm.contributors.adapters`.

### Account adapter

The account adapter opens sign-up and takes over credited profiles.

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.is_open_for_signup`

- **Signature**: `is_open_for_signup(request)`
- **What it does**: Answers `False` when the `allow_signup` switch is off and `True` when the session holds a verified address in `account_verified_email`. Otherwise `True` unless `FAIRDM_INVITATION_ONLY_SIGNUP` is set.
- **Returns**: `bool`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def is_open_for_signup(
:end-before: def new_user(
```

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.new_user`

- **Signature**: `new_user(request)`
- **What it does**: Takes over the profile `profile_to_take_over` finds for the posted email, which stays unclaimed until its address is confirmed. Otherwise it builds a new person marked claimed.
- **Returns**: The profile, or an unsaved new person.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def new_user(
:end-before: def save_user(
```

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.save_user`

- **Signature**: `save_user(request, user, form, commit=True)`
- **What it does**: Keeps a taken-over profile's stored names. Without a verified address in the session it keeps the chosen password's hash under `PENDING_SIGN_UP` and leaves the profile with an unusable password.
- **Returns**: The saved person.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def save_user(
:end-before: def signup_redirect_url(
```

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.get_signup_redirect_url`

- **Signature**: `get_signup_redirect_url(request)`
- **Returns**: The address of `onboarding:name`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def signup_redirect_url(
:end-before: def signed_up_signal(
```

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.get_user_signed_up_signal`

- **Signature**: `get_user_signed_up_signal()`
- **Returns**: allauth's `user_signed_up`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def signed_up_signal(
:end-before: def send_password_reset_mail(
```

#### {py:meth}`~fairdm.contributors.adapters.AccountAdapter.send_password_reset_mail`

- **Signature**: `send_password_reset_mail(user, email, context)`
- **What it does**: Sends the mail unless `user.can_reset_password()` is false.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def send_password_reset_mail(
:end-before: def social_is_open_for_signup(
```

### Social account adapter

The social account adapter claims or links a profile when someone signs in with ORCID.

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.is_open_for_signup`

- **Signature**: `is_open_for_signup(request, sociallogin)`
- **What it does**: Answers `True` when the `allow_signup` switch is active and allauth agrees.
- **Returns**: `bool`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def social_is_open_for_signup(
:end-before: def signup_initial_data(
```

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.get_signup_form_initial_data`

- **Signature**: `get_signup_form_initial_data(sociallogin)`
- **Returns**: The name from the social login, with allauth's initial data.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def signup_initial_data(
:end-before: def get_db_user_by_orcid(
```

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.get_db_user_by_orcid`

- **Signature**: `get_db_user_by_orcid(orcid_id)`
- **Returns**: The contributor that holds the iD in a `ContributorIdentifier`, or `None`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def get_db_user_by_orcid(
:end-before: def pre_social_login(
```

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.pre_social_login`

- **Signature**: `pre_social_login(request, sociallogin)`
- **What it does**: For an ORCID sign-in finds the holder of the iD. An unclaimed holder is claimed with `claim_via_orcid` and the response redirects to sign-up. When `claim_via_orcid` refuses, the response is allauth's authentication error page. A claimed holder is left to allauth, and an account already connected to a person signs that person in. A connect by a signed-in person goes to `guard_connect`, described under [Identifying](identifying.md#socialaccountadapter).

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def pre_social_login(
:end-before: def social_save_user(
```

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.save_user`

- **Signature**: `save_user(request, sociallogin, form=None)`
- **What it does**: Adopts the unclaimed, active profile that holds the iD. A deactivated or claimed one is never adopted. When none holds it, creates the user and attaches the iD.
- **Returns**: The user.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def social_save_user(
:end-before: def populate_user(
```

#### {py:meth}`~fairdm.contributors.adapters.SocialAccountAdapter.populate_user`

- **Signature**: `populate_user(request, sociallogin, data)`
- **What it does**: Fills the user from the ORCID record with `ORCIDTransform`.
- **Returns**: The user.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def populate_user(
:end-before: def is_provider(
```

### Adapter functions

The module also holds four functions.

#### {py:func}`~fairdm.contributors.adapters.is_provider`

- **Signature**: `is_provider(name, sociallogin)`
- **Returns**: `True` when the login's provider is `name`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def is_provider(
:end-before: def credited_profile(
```

#### {py:func}`~fairdm.contributors.adapters.credited_profile`

- **Signature**: `credited_profile(email)`
- **What it does**: Finds the profile credited under the email, matched ignoring case. A deactivated, claimed, signed-in or name-withheld profile is never returned.
- **Returns**: The profile, or `None`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def credited_profile(
:end-before: def profile_to_take_over(
```

#### {py:func}`~fairdm.contributors.adapters.profile_to_take_over`

- **Signature**: `profile_to_take_over(request, email)`
- **What it does**: With `account_verified_email` in the session, finds `credited_profile(email)` only when `email` is that address. Without it, finds `credited_profile(email)` only while `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`.
- **Returns**: The profile, or `None`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def profile_to_take_over(
:end-before: def apply_pending_password(
```

#### {py:func}`~fairdm.contributors.adapters.apply_pending_password`

- **Signature**: `apply_pending_password(request, person, email)`
- **What it does**: Gives the person the password kept under `PENDING_SIGN_UP` when this session signed up as them with `email`.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def apply_pending_password(
:end-before: def validate_unique_email(
```

### {py:meth}`~fairdm.contributors.forms.account.SignupForm.validate_unique_email`

- **Signature**: `validate_unique_email(value)`, on `SignupForm` in `fairdm.contributors.forms.account`
- **What it does**: Accepts an email that `credited_profile` finds, which allauth would refuse as taken.
- **Returns**: The address.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def validate_unique_email(
:end-before: def handle_email_confirmed(
```

## Receivers

The receivers live in `fairdm.contributors.signals`.

### {py:func}`~fairdm.contributors.signals.handle_email_confirmed`

- **Signature**: `handle_email_confirmed(sender, request=None, email_address=None, **kwargs)`
- **What it does**: Receives allauth's `email_confirmed`. Does nothing unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`. Applies the pending password, then calls `claim_via_email` for the unclaimed person with the address. A failure is logged and not raised.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def handle_email_confirmed(
:end-before: def claim_verified_sign_up(
```

### {py:func}`~fairdm.contributors.signals.claim_verified_sign_up`

- **Signature**: `claim_verified_sign_up(sender, request=None, user=None, **kwargs)`
- **What it does**: Receives allauth's `user_signed_up` and claims an unclaimed person who holds a verified address equal to their `email`. A sign-up that took over a profile through an invitation reaches it, because allauth sends no `email_confirmed` for an address the session holds verified.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claim_verified_sign_up(
:end-before: def wrapped_orcid_view(
```

`link_orcid_on_connect` and `unlink_orcid_on_disconnect` are described under [Identifying](identifying.md#receivers).

### {py:func}`~fairdm.contributors.signals.record_impersonation_started` and {py:func}`~fairdm.contributors.signals.record_impersonation_ended`

- **Signature**: `record_impersonation_started(sender, hijacker=None, hijacked=None, **kwargs)`, and the same for `record_impersonation_ended`
- **What they do**: Receive django-hijack's `hijack_started` and `hijack_ended` signals and write one audit row with `ClaimMethod.IMPERSONATION`. The person impersonated is the `source_person`, the person impersonating is `initiated_by`, `target_person` is empty and `details` is `{"event": "started"}` or `{"event": "ended"}`.
- **Returns**: Nothing.

## ORCID sign-in addresses

`fairdm.conf.urls` routes `account-center/orcid/login/` to `orcid_login` and `account-center/orcid/login/callback/` to `orcid_callback`, ahead of allauth's own routes.

### {py:func}`~fairdm.contributors.views.orcid.not_found_without_application`

- **Signature**: `not_found_without_application(view)`
- **What it does**: Wraps allauth's view and turns `SocialApp.DoesNotExist` into a 404, so the addresses answer 404 until a portal configures an ORCID application.
- **Returns**: The wrapped view.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def wrapped_orcid_view(
:end-before: def waiting_claims(
```

## What waits for a manager

The page that decides what waits is in [Review requests](review-requests.md).

### `ProfileClaim.objects.waiting()`

- **What it does**: Collects the pending claims, with claimant and profile fetched, oldest first.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def waiting_claims(
:end-before: def waiting_invitations(
```

### `Invitation.objects.waiting()`

- **What it does**: Collects the invitations answered "this isn't me" or "don't list me" that no community manager has reviewed, oldest first.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def waiting_invitations(
:end-before: def waiting_requests(
```

### `OrganizationRequest.objects.waiting_for(decider)`

- **What it does**: Collects the pending requests that go to `decider`, a value of `OrganizationRequest.GoesTo`, oldest first.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def waiting_requests(
:end-before: def claim_methods(
```

## ClaimMethod

`ClaimMethod` is a `TextChoices` in `fairdm.contributors.models`.

| Name | Value | Label | Written by |
|---|---|---|---|
| `ORCID` | `orcid` | ORCID Social Login | `claim_via_orcid` |
| `EMAIL` | `email` | Email Verification | `claim_via_email` |
| `TOKEN` | `token` | Claim Token Link | `claim_via_token` |
| `ADMIN_MERGE` | `admin_merge` | Admin-Initiated Merge | `merge_persons` |
| `ADMIN_MANUAL` | `admin_manual` | Admin Manual Activation | Nothing in FairDM |
| `IMPERSONATION` | `impersonation` | Impersonation | `record_impersonation_started` and `record_impersonation_ended` |

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def claim_methods(
:end-before: def for_person(
```

## ClaimingAuditLog

`ClaimingAuditLog` is the trail of claiming events. `save()` on an existing row raises `ValueError`, so entries are written once. Rows are ordered by `timestamp`, newest first.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `timestamp` | `DateTimeField` | Set on creation | When it happened |
| `method` | `CharField(max_length=20)` | Required | A `ClaimMethod` value |
| `source_person` | `ForeignKey` to `Person` | `None` | The unclaimed person. `claim_log_as_source` |
| `target_person` | `ForeignKey` to `Person` | `None` | The resulting claimed person. `claim_log_as_target` |
| `initiated_by` | `ForeignKey` to `Person` | `None` | Who started it. `claim_log_initiated` |
| `success` | `BooleanField` | Required | Whether it succeeded |
| `failure_reason` | `CharField(max_length=255)` | `""` | Why it failed |
| `details` | `JSONField` | `{}` | Further structured details |

The manager has four methods.

### `for_person(pk)`

- **What it does**: Finds the events where the person was the source or the target.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def for_person(
:end-before: def failures(
```

### `failures()`

- **What it does**: Finds the events where `success` is false.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def failures(
:end-before: def by_method(
```

### `by_method(method)`

- **What it does**: Finds the events of one `ClaimMethod`.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def by_method(
:end-before: def recent(
```

### `recent(days=30)`

- **Default**: `days` is `30`.
- **What it does**: Finds the events within the last `days` days.
- **Returns**: A queryset.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def recent(
:end-before: def log_claiming_event(
```

### {py:func}`~fairdm.contributors.utils.audit.log_claiming_event`

- **Signature**: `log_claiming_event(method, source, target, initiated_by=None, success=True, failure_reason="", details=None)`
- **What it does**: Creates a `ClaimingAuditLog` row.
- **Accepts**: `source` and `target` are people or `None`, and `details` is a JSON-serialisable `dict`.
- **Returns**: The row.

```{literalinclude} ../example/reference/profile_claiming.py
:language: python
:caption: reference/profile_claiming.py
:start-at: def log_claiming_event(
```
