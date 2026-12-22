# Profile claiming

This page lists the functions, exceptions, adapters and models that take an unclaimed profile over for a person: the claiming services, the merge service, the duplicate finder, `ClaimingError`, `ClaimMethod` and `ClaimingAuditLog`. It does not explain why claiming works as it does, which is in [Profile claims](../../../users/explanation/profile-claims.md), and it does not list settings, which are in [Settings](../../../portal-developers/reference/settings.md). To change the flow, see [How to extend the profile-claiming flow](../../how-to/people-and-accounts/extend-the-profile-claiming-flow.md).

| Module | Holds |
|---|---|
| `fairdm.contrib.contributors.services.claiming` | `claim_via_orcid`, `claim_via_email`, `claim_via_token`, `join_profile` |
| `fairdm.contrib.contributors.services.merge` | `merge_persons`, `may_merge_away`, `ACCOUNT_MERGE_REFUSAL` |
| `fairdm.contrib.contributors.services.matching` | `find_duplicate_candidates`, `candidates_for`, `Candidate`, `name_match`, `fold`, `name_parts`, `names_of`, `main_organization`, `organizations_of` |
| `fairdm.contrib.onboarding.invitations` | `invite`, `answer`, `masked`, `InvitationRefused` |
| `fairdm.contrib.onboarding.joining` | `credits_of`, `join`, `ask` |
| `fairdm.contrib.onboarding.forms` | `InvitationForm` |
| `fairdm.contrib.contributors.utils.audit` | `log_claiming_event` |
| `fairdm.contrib.contributors.exceptions` | `ClaimingError` |
| `fairdm.contrib.contributors.adapters` | `AccountAdapter`, `SocialAccountAdapter`, `is_provider` |
| `fairdm.contrib.contributors.signals` | `handle_email_confirmed`, `claim_verified_sign_up` |
| `fairdm.contrib.contributors.views.orcid` | `orcid_login`, `orcid_callback`, `not_found_without_application` |
| `fairdm.contrib.contributors.models` | `ClaimMethod`, `ClaimingAuditLog` |

## Claiming services

Both services mark the person claimed and active, save only `is_claimed` and `is_active`, and write the outcome to the audit log, failures included.

| Function | Returns | What it does |
|---|---|---|
| `claim_via_orcid(person, sociallogin)` | `Person` | Activates an unclaimed person through an ORCID sign-in and connects the social login to them. Raises `ClaimingError` when the person is already claimed or is deactivated (`is_active` false) |
| `claim_via_email(person)` | `Person` or `None` | Activates an unclaimed person after their email address is confirmed. Does nothing and returns `None` unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`, so a signal handler can call it without checking. Raises `ClaimingError` when the person is already claimed or is deactivated |

| `claim_via_token(token_string, user)` | `Person` | Validates a signed token from `generate_claim_token` and joins the profile it names to `user` with `join_profile`. Raises `ClaimingError` for an invalid or expired token, a claimed or deactivated profile, or a profile that is the user. Nothing in the portal issues a token now |
| `join_profile(account, profile, method, initiated_by=None)` | `Person` | Merges an unclaimed `profile` into the signed-in `account`, so the account ends up holding the profile's contributions, identifiers, affiliations and addresses. The account survives because it holds the login. The profile's names go to the account's other names. The audit entry has `method`, and `initiated_by` defaults to the account. Raises `ClaimingError`, writing a failed entry, when the profile is the account, claimed, signed in to, deactivated or has its name withheld (see [WithheldProfile](withheld-profile.md#withholding)) |

The adapter and the signal handlers call `claim_via_orcid` and `claim_via_email`. The "Is this you?" step calls `join_profile`. A portal that keeps the shipped adapter, handlers and step does not call them itself.

## Adapters and handlers

`SocialAccountAdapter` is the value of `SOCIALACCOUNT_ADAPTER`, and `AccountAdapter` is the value of `ACCOUNT_ADAPTER`.

| Member | What it does |
|---|---|
| `SocialAccountAdapter.get_db_user_by_orcid(orcid_id)` | Returns the contributor that holds the ORCID iD in a `ContributorIdentifier`, or `None` |
| `SocialAccountAdapter.pre_social_login(request, sociallogin)` | For an ORCID sign-in, finds the profile that holds the iD. When that profile is unclaimed, it calls `claim_via_orcid` and raises allauth's `ImmediateHttpResponse` with a redirect to the sign-up step. When that profile is deactivated, `claim_via_orcid` refuses it and the response is allauth's authentication error page instead, so no sign-up follows. A claimed profile is left to allauth's normal flow, because an identifier row can be written by an administrator or an import and does not prove identity. An ORCID account already connected to a person (`sociallogin.is_existing`) signs that person in and is never moved to the profile |
| `SocialAccountAdapter.save_user(request, sociallogin, form=None)` | For an ORCID sign-up, adopts the unclaimed, active profile that holds the iD. A deactivated profile is never adopted, and its email is never replaced. When no profile holds it, creates the user and attaches the iD |
| `SocialAccountAdapter.populate_user(request, sociallogin, data)` | Fills the user from the ORCID record with `ORCIDTransform` |
| `SocialAccountAdapter.is_open_for_signup(request, sociallogin)` | True when the `allow_signup` waffle switch is active and allauth agrees |
| `AccountAdapter.new_user(request)` | Returns the profile `profile_to_take_over` finds for the email posted, which the sign-up then becomes and which stays unclaimed until its email is confirmed. Otherwise builds the person a sign-up creates, marked claimed. A profile adopted during an ORCID sign-up already exists, so it does not pass through here and stays as it was |
| `AccountAdapter.get_signup_redirect_url(request)` | The address of the name step, `onboarding:name`, which is where a new account goes first |
| `profile_to_take_over(request, email)` | In `fairdm.contrib.contributors.adapters`. When the session holds a verified address (`account_verified_email`), `credited_profile(email)` if `email` is that address and None otherwise, which stops a visitor changing the sign-up form's email after an invitation to take over another profile. Without one, `credited_profile(email)` only while `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`, and None otherwise. `new_user` and the sign-up form use it |
| `AccountAdapter.save_user(request, user, form, commit=True)` | For a profile being taken over without a verified address in the session, keeps the chosen password's hash in the session under `PENDING_SIGN_UP` and leaves the profile with an unusable password |
| `apply_pending_password(request, person, email)` | In `fairdm.contrib.contributors.adapters`. Gives the person the password kept under `PENDING_SIGN_UP` when this session signed up as them with `email`. The `email_confirmed` receiver calls it before it claims the profile |
| `credited_profile(email)` | In `fairdm.contrib.contributors.adapters`. The profile that was credited under the email before anyone joined with it, matched without regard to case, or None. A deactivated profile, a claimed one and one that has signed in are never returned |
| `SignupForm.validate_unique_email(value)` | In `fairdm.contrib.contributors.forms.account`. Accepts an email `credited_profile` finds, which allauth would refuse as taken |
| `AccountAdapter.is_open_for_signup(request)` | False when the `allow_signup` switch is off. True when the session holds a verified email address (`account_verified_email`). Otherwise true unless `FAIRDM_INVITATION_ONLY_SIGNUP` is set |
| `claim_verified_sign_up(sender, request=None, user=None, **kwargs)` | Connected to allauth's `user_signed_up` signal. Claims the person with `claim_via_email` when they are unclaimed and hold a verified address. Only an address equal to the profile's own counts. A sign-up that took over a credited profile through an invitation reaches here, because allauth sends no `email_confirmed` for an address the session already holds as verified |
| `handle_email_confirmed(sender, request=None, email_address=None, **kwargs)` | Connected to allauth's `email_confirmed` signal. Does nothing unless `ACCOUNT_EMAIL_VERIFICATION` is `"mandatory"`. Finds the unclaimed person with the confirmed address and calls `claim_via_email`. A failure is logged and not raised |

## Finding the profiles that may be a person's

`candidates_for(person, exclude=())` returns the `Candidate` of each unclaimed, active profile that may be the person's, strongest evidence first. A profile matches when it holds an ORCID identifier equal to the `uid` of the person's linked ORCID account, when it holds an email the person has confirmed, or when `name_match` accepts a name of the profile against a name of the person (the name and each other name of both). Profiles credited at one of the person's organizations come before the rest of the same strength. `exclude` names profiles to leave out.

| Member of `Candidate` | What it holds |
|---|---|
| `profile` | The `Person` that may be the person's |
| `evidence` | The kinds of match: `Candidate.ORCID`, `Candidate.EMAIL` or `Candidate.NAME` |
| `strong` | True when the ORCID iD or a confirmed email matched, which is proof enough to join at once |
| `badges` | The text and variant of one badge for each kind of match |
| `organization` | The profile's main organization, for the card |

`name_match(a, b)` returns `EXACT` when the two names are the same after folding accents and case, `LOOSE` when the family names differ by one letter (Levenshtein distance 1) and the given names agree, either the same or one of them only an initial, and `None` otherwise. Two different given names written out never match.

The helpers behind it: `fold(text)` lowers a name and strips accents and punctuation, `name_parts(name)` returns its first given name and family name folded, and `names_of(person)` lists a person's name and other names. `main_organization(profile)` gives the organization a card shows, and `organizations_of(profile)` is the set of organizations the profile is credited at.

`credits_of(profile)` in `fairdm.contrib.onboarding.joining` lists what a profile is credited on, as the rows the cards and the invitation page show with a count of the records hidden from the viewer. `summary_of(profile)` writes the records a profile is credited on, one per line, whoever may see them, for the record of a claim. `join(person, candidate)` joins a strong match through `join_profile` at once and `ask(person, candidate, note)` records a `ProfileClaim` for a community manager when the match is by name only.

## Invitations

`invite(profile, invited_by, request)` creates an `Invitation` for an unclaimed, active profile that holds an email, and emails that address a link to `/invitation/<token>/` with what the profile is credited on. It raises `InvitationRefused` for a claimed or deactivated profile or one with no email. The administration page of people offers it as the action **Send an invitation to the selected people**. The page lists only records anyone can see and counts the others, so the link never names private work, and it shows the address with all but its first letter hidden. The thank-you page after an answer shows the full address, which is where the reply goes. An invitation answered "this isn't me" or "don't list me" is shown again with what the person answered and when, and the answer can be changed until a community manager has reviewed it (`can_change_answer`). The thank-you page links back to it. The page closes, showing nothing, once the person set up an account, once an answer is reviewed, once the profile is claimed, deactivated or has signed in, and `CLAIM_TOKEN_MAX_AGE` seconds after it was sent (`is_open`). Its responses carry `Referrer-Policy: same-origin`.

The page offers three answers. **This is me: set up my account** puts the invited address in the session as `account_verified_email` and opens allauth's own sign-up with the address filled in, so the sign-up takes over the profile as described under the adapters and `claim_verified_sign_up` claims it. **This isn't me** and **Don't list me** are stored with `answer`, which records them on the `Invitation` with the reason and a note, for a community manager. `InvitationForm` validates the answer: a reason is required when the person asks not to be listed. `masked(email)` returns the address with all but its first letter hidden, as the invitation page shows it. `answer(invitation, answer, objection="", note="")` stores one.

## What waits for a community manager

`ProfileClaim.objects.waiting()` returns the claims that are pending, with the claimant and the profile fetched, oldest first. `Invitation.objects.waiting()` returns the invitations answered "this isn't me" or "don't list me" that no community manager has reviewed, with the profile and the sender fetched, oldest first. `OrganizationRequest.objects.waiting_for(decider)` returns the pending requests that go to `decider`, a value of `OrganizationRequest.GoesTo`, with the person and the organization fetched, oldest first.

`ReviewRequestsView` in `fairdm.contrib.onboarding.review_views` shows the three at `review/requests/` (`onboarding:review-requests`) under **Requests to review** in the Community menu. It is open to active members of the Community Manager group. A visitor is sent to sign in, and anyone else, a superuser in no group included, gets a 403 on `GET` and on `POST`. A `POST` carries an `action` and a `pk`: the view answers 404 for a `pk` that is not a number or an action that is not a key of its `handlers`, and otherwise runs the method `handlers` names for the action and shows the page again.

## ORCID sign-in addresses

`fairdm.conf.urls` routes `account-center/orcid/login/` to `orcid_login` and `account-center/orcid/login/callback/` to `orcid_callback`, ahead of allauth's own routes for those addresses. Both are allauth's views wrapped in `not_found_without_application(view)`, which turns `SocialApp.DoesNotExist` into a 404, so the addresses answer 404 until a portal configures an ORCID application.

## Merge service

`merge_persons(person_keep, person_discard, method=None, initiated_by=None)` merges `person_discard` into `person_keep` in one transaction and returns `person_keep`. Any error rolls the whole merge back. It raises `ClaimingError` when both arguments are the same person, when either has its name withheld, so the kept details are not deleted, and when `initiated_by` may not discard `person_discard`.

`merge_persons` raises `ClaimingError` when the discarded person holds a portal role (any group) or has an `OrganizationRequest` waiting, because the merge would lose them. `ROLE_MERGE_REFUSAL` and `REQUEST_MERGE_REFUSAL` are the messages.

`may_merge_away(person, by)` says whether `by` may discard `person`. Only a superuser may discard a person somebody holds as an account (`Person.holds_an_account()`), because the survivor takes its credits, levels, organization ownership, email addresses and sign-ins. With `by` as `None`, as from a shell, it answers yes. The administration's merge page asks it before it shows the form and passes the signed-in user as `initiated_by`. `ACCOUNT_MERGE_REFUSAL` is the message a refusal gives, with `%(person)s` for the person.

What moves from the discarded person to the kept person:

| Data | Rule |
|---|---|
| Contributions | A record both people are credited on keeps the kept person's credit, with its organization as it is, at the higher of the two levels, with the roles of both, and with `in_citation` true when either was. The discarded person's credit there is deleted. A credit only the discarded person held moves, with its level |
| `ContributorIdentifier` rows | Moved unless the value exists elsewhere or the kept person already holds an identifier of that type. Those are deleted |
| `Affiliation` rows | Moved. Where the kept person already has an affiliation with that organization, it takes the higher `type` and the discarded row is deleted. A moved row stays primary only when the kept person has no primary affiliation |
| allauth `EmailAddress` rows | Moved unless the kept person already has the address (ignoring case). Those are deleted. A moved row stays primary only when the kept person has no primary address. The discarded person's `email`, when nobody holds it as an `EmailAddress`, is added as an unverified, non-primary address of the kept person |
| allauth `SocialAccount` rows | All moved |
| django-guardian `UserObjectPermission` rows | Copied for objects that are not projects, datasets, samples or measurements. A stored row grants nothing on those four, so none is copied for them |
| `profile` and `image` | Copied when the kept person's field is empty |

The kept person's `is_claimed` and `is_active` are left as they were, the sessions of the discarded person are ended, an audit entry with the method `admin_merge` is written, and the discarded person is deleted.

## Duplicate finder

`find_duplicate_candidates(person, threshold=0.85)` returns a `list` of `{"person": Person, "score": float}`, highest score first. The score runs from 0 to 1 and is the `rapidfuzz` `token_sort_ratio` of the two names divided by 100, so reordered names such as "Smith, John" and "John Smith" score alike. Only candidates with a score of at least `threshold` are returned. The person itself is excluded, and so is every profile with its name withheld, because they all share one name. A person with an empty name or a withheld name gives an empty list. Nothing is stored. The administration page of an unclaimed person calls it.

## ClaimingError

`ClaimingError` is an `Exception`. The claiming functions raise it for an expected, user-facing failure: a person who is already claimed, a person who is deactivated, or an attempt to merge a person with itself. Its message is safe to show to the user. Unexpected programmer errors are other exceptions.

## ClaimMethod

`ClaimMethod` is a `TextChoices` in `fairdm.contrib.contributors.models`.

| Name | Value | Label | Written by |
|---|---|---|---|
| `ORCID` | `orcid` | ORCID Social Login | `claim_via_orcid` |
| `EMAIL` | `email` | Email Verification | `claim_via_email` |
| `TOKEN` | `token` | Claim Token Link | `claim_via_token` |
| `ADMIN_MERGE` | `admin_merge` | Admin-Initiated Merge | `merge_persons` |
| `ADMIN_MANUAL` | `admin_manual` | Admin Manual Activation | Nothing in FairDM. Available to your own code |

## ClaimingAuditLog

`ClaimingAuditLog` is an audit trail of claiming events. `save()` on a row that already exists raises `ValueError`, so entries are created once. Rows are ordered by `timestamp`, newest first.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `timestamp` | `DateTimeField` | Set on creation | When the event happened |
| `method` | `CharField(max_length=20)` | None, required | A `ClaimMethod` value |
| `source_person` | `ForeignKey` to `Person` | `None` | The unclaimed person being claimed. Set to `None` if that person is deleted. Reached as `claim_log_as_source` |
| `target_person` | `ForeignKey` to `Person` | `None` | The resulting claimed person. Reached as `claim_log_as_target` |
| `initiated_by` | `ForeignKey` to `Person` | `None` | The user who started an admin-driven claim. Reached as `claim_log_initiated` |
| `ip_address` | `GenericIPAddressField` | `None` | The requester's address |
| `success` | `BooleanField` | None, required | Whether the claim succeeded |
| `failure_reason` | `CharField(max_length=255)` | `""` | Why the claim failed |
| `details` | `JSONField` | `{}` | Further structured details |

`ClaimingAuditLog.objects` is a `ClaimingAuditLogManager`:

| Method | Returns | What it does |
|---|---|---|
| `for_person(pk)` | Queryset | Events where the person was the source or the target |
| `failures()` | Queryset | Events where `success` is false |
| `by_method(method)` | Queryset | Events with one `ClaimMethod` value |
| `recent(days=30)` | Queryset | Events within the last `days` days |

### log_claiming_event

`log_claiming_event(method, source, target, initiated_by=None, ip_address=None, success=True, failure_reason="", details=None)` creates a `ClaimingAuditLog` row and returns it. `source` and `target` are people or `None`. `details` is a JSON-serialisable `dict`.

```python
from fairdm.contrib.contributors.models import ClaimMethod
from fairdm.contrib.contributors.utils.audit import log_claiming_event

log_claiming_event(
    method=ClaimMethod.ADMIN_MANUAL,
    source=unclaimed_person,
    target=activated_person,
    initiated_by=request.user,
    ip_address=request.META.get("REMOTE_ADDR"),
    success=True,
    details={"note": "Activated by hand."},
)
```

The services do not record an `ip_address`.
