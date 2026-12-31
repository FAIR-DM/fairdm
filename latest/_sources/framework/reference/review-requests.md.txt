# Review requests

A community manager decides the three things people ask a portal for in one place: joining a profile that matches only by name, managing an organization nobody manages, and not being listed.

`Reviewing` carries the decisions, and the page is a thin layer over it. The page draws [the decisions](../guides/accounts-and-profiles.md#the-review-page), and the claims, requests and invitations they answer are made through [profile claiming](profile-claiming.md) and [managing](managing.md).

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def decide_waiting_claim
:end-before: def review_address
```

## {py:class}`~fairdm.contrib.onboarding.review_views.ReviewRequestsView`

- **What it does**: Draws the Requests to review page at `review/requests/`, named `onboarding:review-requests`, and runs each decision. It requires sign-in, and then `PortalRoles.is_held_by(user, PortalRoles.COMMUNITY_MANAGER)`. The Community menu offers the entry through `fairdm.menus.reviews_requests`, to the same people.
- **Accepts**: A POST of `action` and `pk`. The view runs the method that `handlers` names for the `action`, then redirects to the page.
- **Raises**: A visitor is sent to sign in, and everyone else gets 403 on GET and POST, a superuser in no group included. A `pk` that is not a number or an `action` that is not a key of `handlers` is a 404.

| `action` | Method | Calls | Message on success |
|---|---|---|---|
| `approve-claim` | `approve_claim` | `Reviewing.approve_claim` | %(profile)s is joined to %(claimant)s's profile. |
| `decline-claim` | `decline_claim` | `Reviewing.decline_claim` with the `reason` of `DeclineForm` | Declined. %(claimant)s is emailed the decision. |
| `approve-request` | `approve_request` | `Reviewing.decide_request(request, True)` | %(person)s now manages %(organization)s. |
| `decline-request` | `decline_request` | `Reviewing.decide_request(request, False)` | Declined. %(person)s does not manage %(organization)s. |
| `withhold-name` | `withhold_name` | `Reviewing.withhold` | %(person)s's name is withheld. |
| `keep-profile` | `keep_profile` | `Reviewing.keep` | %(person)s's profile is kept as it is. |
| `deal-with` | `deal_with` | `Reviewing.deal_with` | The answer from %(person)s is dealt with. |

The row is fetched by `pk` alone, so a row decided in the meantime reaches the service, which refuses it. A `ReviewRefused` is shown as an error message.

| Context key | What it holds |
|---|---|
| `claims` | One dictionary per waiting claim: `claim`, `sides` from `Reviewing.claim_sides`, and `form`, a `DeclineForm` |
| `requests` | `OrganizationRequest.objects.waiting_for(OrganizationRequest.GoesTo.COMMUNITY)` |
| `answers` | `Invitation.objects.waiting()` |

Claim sides are drawn by `c-onboarding.claim-side`, credits by `c-onboarding.credit-list` and each pair in `sides["evidence"]` by `c-onboarding.evidence-alert`. Requests and answers are drawn by `c-onboarding.person-row`. A request row carries `data-evidence="none"`, because a request that goes to the community never has an address at the organization's domains. An answer row shows the objection as "Didn't take part" (`wrong-credit`), "Took part, wants no name shown" (`no-name`) or "Something else" (`other`). A "this isn't me" answer offers only **Dealt with**, and an objection offers **Withhold their name** and **Keep as it is**.

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def review_address
:end-before: def decline_reason
```

## `DeclineForm`

- **Signature**: `DeclineForm` in `fairdm.contrib.onboarding.review_forms`.
- **What it does**: Carries a claim's decline. It draws no `form` tag.
- **Accepts**: A hidden `pk`, and an optional `reason`, a textarea of two rows labelled "Why you decline". The reason is emailed to the claimant, and an empty one sends none.

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def decline_reason
:end-before: def decide_request
```

## {py:class}`~fairdm.contrib.onboarding.reviewing.Reviewing`

`Reviewing(by)` takes the community manager who decides and holds them as `by`. Each decision runs in one transaction on a locked row, re-reads its status inside the lock and saves only the decision fields, so two managers deciding at once get one answer. A refusal is raised after the transaction is left, so what a join wrote to the claiming log is kept.

### `Reviewing.approve_claim`

- **Signature**: `approve_claim(claim)`
- **What it does**: Joins the claimed profile to the claimant's account with `join_profile` and `ClaimMethod.ADMIN_MERGE`, marks the claim approved with who decided and when, and emails the claimant after the commit.
- **Accepts**: A pending `ProfileClaim`.
- **Returns**: `None`.
- **Raises**: `ReviewRefused`, as the table below says.

### `Reviewing.decline_claim`

- **Signature**: `decline_claim(claim, reason="")`
- **Default**: `reason` is `""`.
- **What it does**: Marks the claim declined with who decided, when and the note `reason`, and emails the claimant after the commit with the reason when there is one.
- **Accepts**: A pending `ProfileClaim` and the reason to give.
- **Returns**: `None`.
- **Raises**: `ReviewRefused`.

### `Reviewing.decide_request`

- **Signature**: `decide_request(request, approve)`
- **What it does**: Calls `Managing(request.organization, by).approve_request` or `decline_request` with `decider=OrganizationRequest.GoesTo.COMMUNITY`, so the standing rules of [Managing](managing.md#changing-people) apply.
- **Accepts**: An `OrganizationRequest` and `True` to approve or `False` to decline.
- **Returns**: The request.
- **Raises**: `ReviewRefused`.

### `Reviewing.withhold`

- **Signature**: `withhold(invitation)`
- **What it does**: For an `OBJECTED` answer, withholds the profile's name with `Withholding(profile).withhold(by)` and records the review, in one transaction.
- **Accepts**: An `Invitation` answered `OBJECTED`.
- **Returns**: `None`.
- **Raises**: `ReviewRefused`.

### `Reviewing.keep`

- **Signature**: `keep(invitation)`
- **What it does**: For an `OBJECTED` answer, records the review and changes nothing else.
- **Accepts**: An `Invitation` answered `OBJECTED`.
- **Returns**: `None`.
- **Raises**: `ReviewRefused`.

### `Reviewing.deal_with`

- **Signature**: `deal_with(invitation)`
- **What it does**: For a `NOT_ME` answer, records the review and changes nothing else. A wrong credit is removed or moved by the people who manage the record.
- **Accepts**: An `Invitation` answered `NOT_ME`.
- **Returns**: `None`.
- **Raises**: `ReviewRefused`.

### `Reviewing.claim_sides`

- **Signature**: `claim_sides(claim)`
- **What it does**: Gathers what the page draws for a claim. A claim whose profile is gone has an empty profile side.
- **Accepts**: A `ProfileClaim`.
- **Returns**: A `dict` of `claimant` and `profile`, each from `side`, `credits` from `credits_of(profile)` and `evidence` from `evidence`.

### `Reviewing.side`

- **Signature**: `side(person)`
- **What it does**: Gathers what is known of one side of a claim.
- **Accepts**: A `Person`.
- **Returns**: A `dict` of `orcid` (the iD proved by signing in, or `None`), `organizations` (affiliation names, alphabetical) and `emails` (verified addresses, sorted by character).

### `Reviewing.evidence`

- **Signature**: `evidence(claimant, profile)`
- **What it does**: Finds each organization the profile is affiliated with or credited at where the claimant has a verified address at its domains.
- **Accepts**: The claimant and the claimed profile.
- **Returns**: A `list` of `(email, organization)`, ordered by name.

### `Reviewing.lock`

- **Signature**: `lock(claim)`
- **What it does**: Re-reads the claim under `select_for_update`. Call it inside a transaction.
- **Accepts**: A `ProfileClaim`.
- **Returns**: The locked `ProfileClaim`.

### `Reviewing.lock_answer`

- **Signature**: `lock_answer(invitation, answers)`
- **What it does**: Re-reads the invitation under a lock and refuses it when it is reviewed or is not one of the `answers`.
- **Accepts**: An `Invitation` and the answers the decision applies to.
- **Returns**: The locked `Invitation`.
- **Raises**: `ReviewRefused`.

### `Reviewing.record_review`

- **Signature**: `record_review(invitation)`
- **What it does**: Sets `reviewed` and `reviewed_by`, saving only those.
- **Accepts**: An `Invitation`.
- **Returns**: `None`.

### `Reviewing.notify`

- **Signature**: `notify(claim, reason)`
- **What it does**: Emails the claimant the outcome. A mail failure in `approve_claim` and `decline_claim` is logged and never undoes the decision.
- **Accepts**: A decided `ProfileClaim` and the reason, which may be empty.
- **Returns**: `None`.

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def decide_request
:end-before: def withhold_and_restore
```

## {py:class}`~fairdm.contrib.onboarding.reviewing.ReviewRefused`

`ReviewRefused` is a `ValueError` whose message is the sentence the person reads.

| Method | Message | When |
|---|---|---|
| `approve_claim`, `decline_claim` | That claim is already decided. | The status is not pending |
| `approve_claim`, `decline_claim` | `OWN_CLAIM_REFUSAL`: This is your own claim, so another Community Manager decides it. | The claimant is `by` |
| `approve_claim` | That profile no longer exists. You can still decline. | The claim's profile is gone |
| `approve_claim` | %(profile)s can no longer be joined. You can still decline. | `join_profile` raised `ClaimingError`, for instance because the profile was claimed or signed in since. The claim stays as it was |
| `decide_request` | The sentence of `ManagingRefused` | The request goes to the managers, is decided already, or is `by`'s own |
| `withhold`, `keep`, `deal_with` | That answer is already decided. | The invitation is reviewed |
| `withhold`, `keep`, `deal_with` | That decision does not apply to this answer. | The answer is not the kind the method applies to |
| `withhold` | The sentence of `WithholdingRefused` | Somebody can sign in to the profile, or its name is already withheld |

The example returns the refusal's sentence, so a manager who decides their own claim reads the second message.

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def decide_waiting_claim
:end-before: def review_address
```

## `Withholding`

`Withholding(person)` moves a profile's name and personal details into a `WithheldProfile` and leaves the profile with the placeholder name `WITHHELD_NAME`, "Name withheld". The profile keeps its row, credits, email and affiliations. Every reader of the name gives the placeholder, because the name is gone from the row. `join_profile` and `merge_persons` refuse a withheld profile, and `find_duplicate_candidates`, which matches names by the rule that offers profiles to claim, leaves it out. The model is in [WithheldProfile](withheld-profile.md).

### `Withholding.withhold`

- **Signature**: `withhold(by)`
- **What it does**: In one transaction on the locked person, stores `name`, `first_name`, `last_name`, `alternative_names`, `profile`, `links`, `image` (the file name, the file stays on disk), `synced_data` and the identifiers as `details`, deletes the identifiers and clears the fields on the person.
- **Accepts**: `by`, the person who decides.
- **Returns**: The `WithheldProfile`.
- **Raises**: `WithholdingRefused`.

### `Withholding.restore`

- **Signature**: `restore()`
- **What it does**: Gives the details back and deletes the `WithheldProfile`. No review page offers it.
- **Returns**: The `Person`.
- **Raises**: `WithholdingRefused`.

```{literalinclude} ../example/reference/review_requests.py
:language: python
:caption: reference/review_requests.py
:start-at: def withhold_and_restore
```

## `WithholdingRefused`

`WithholdingRefused` is an `Exception` whose message is the sentence the person reads.

| Method | Message | When |
|---|---|---|
| `withhold` | This profile's name is already withheld. | A `WithheldProfile` exists |
| `withhold` | Somebody can sign in to this profile, so its name cannot be withheld. | `can_sign_in()` is true |
| `restore` | This profile's name is not withheld. | No `WithheldProfile` exists |
| `restore` | An identifier of this profile is now held by another profile, so its name cannot be restored. | An identifier value is held by another profile or the person holds one of its type |

## Administration

`ProfileClaimAdmin` and `InvitationAdmin` list claims and invitations only. They set `actions = None` and refuse add, change and delete, so the page above is the one place they are decided.

## Development data

`seed_review_requests` fills the page with one claim that shows evidence, one that does not, a request to manage an organization nobody manages and two answers to an invitation, one of each kind. It refuses outside development with a `CommandError`.

```console
docker compose exec django python manage.py seed_review_requests
```
