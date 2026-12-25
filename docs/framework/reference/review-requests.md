# Review requests

The Requests to review page is where a community manager decides the three things people ask a portal for: joining a profile that matches only by name, managing an organization nobody manages, and not being listed. `Reviewing` carries the decisions, and the page is a thin layer over it.

```python
from fairdm.contrib.onboarding.models import ProfileClaim
from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused

[claim] = ProfileClaim.objects.waiting()
try:
    Reviewing(manager).approve_claim(claim)
except ReviewRefused as refused:
    message = str(refused)
```

The [accounts guide](../guides/accounts-and-profiles.md#the-review-page) teaches how a decision is made. How a claim, a request and an invitation are made is in [Profile claiming](profile-claiming.md) and [Managing](managing.md).

## ReviewRequestsView

`ReviewRequestsView` is at `review/requests/`, named `onboarding:review-requests`. It requires sign-in, and then `PortalRoles.is_held_by(user, PortalRoles.COMMUNITY_MANAGER)`: a visitor is sent to sign in and everyone else, a superuser in no group included, gets 403 on GET and POST. The Community menu offers the entry through `fairdm.menus.reviews_requests`, to the same people. See {py:class}`~fairdm.contrib.onboarding.review_views.ReviewRequestsView`.

A POST carries `action` and `pk`. A `pk` that is not a number or an `action` that is not a key of `handlers` is a 404. Otherwise the view runs the method `handlers` names, then redirects to the page.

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

```python
from django.urls import reverse

reverse("onboarding:review-requests")  # "/review/requests/"
```

## DeclineForm

`DeclineForm` in `fairdm.contrib.onboarding.review_forms` has a hidden `pk` and an optional `reason` (a textarea of two rows, "Why you decline"). The reason is emailed to the claimant, and an empty one sends none. It draws no `form` tag.

## Reviewing

`Reviewing(by)` takes the community manager who decides and holds them as `by`. Each decision runs in one transaction on a locked row, re-reads its status inside the lock and saves only the decision fields, so two managers deciding at once get one answer. A refusal is raised after the transaction is left, so what a join wrote to the claiming log is kept. See {py:class}`~fairdm.contrib.onboarding.reviewing.Reviewing`.

| Method | Returns | What it does |
|---|---|---|
| `approve_claim(claim)` | `None` | Joins the claimed profile to the claimant's account with `join_profile` and `ClaimMethod.ADMIN_MERGE`, marks the claim approved with who decided and when, and emails the claimant after the commit |
| `decline_claim(claim, reason="")` | `None` | Marks the claim declined with who decided, when and the note `reason`, and emails the claimant after the commit with the reason when there is one |
| `decide_request(request, approve)` | The request | Calls `Managing(request.organization, by).approve_request` or `decline_request` with `decider=OrganizationRequest.GoesTo.COMMUNITY`, so the standing rules of [Managing](managing.md#changing-people) apply |
| `withhold(invitation)` | `None` | For an `OBJECTED` answer. Withholds the profile's name with `Withholding(profile).withhold(by)` and records the review, in one transaction |
| `keep(invitation)` | `None` | For an `OBJECTED` answer. Records the review and changes nothing else |
| `deal_with(invitation)` | `None` | For a `NOT_ME` answer. Records the review and changes nothing else. A wrong credit is removed or moved by the people who manage the record |
| `claim_sides(claim)` | `dict` | `claimant` and `profile`, each from `side`, `credits` from `credits_of(profile)` and `evidence` from `evidence`. A claim whose profile is gone has an empty profile side |
| `side(person)` | `dict` | `orcid` (the iD proved by signing in, or `None`), `organizations` (affiliation names, alphabetical) and `emails` (verified addresses, sorted by character) |
| `evidence(claimant, profile)` | `list` | `(email, organization)` for each organization the profile is affiliated with or credited at where the claimant has a verified address at its domains, ordered by name |
| `lock(claim)` | `ProfileClaim` | Re-reads the claim under `select_for_update`. Call it inside a transaction |
| `lock_answer(invitation, answers)` | `Invitation` | Re-reads the invitation under a lock and refuses it when reviewed or not one of the `answers` |
| `record_review(invitation)` | `None` | Sets `reviewed` and `reviewed_by`, saving only those |
| `notify(claim, reason)` | `None` | Emails the claimant the outcome. A mail failure in `approve_claim` and `decline_claim` is logged and never undoes the decision |

```python
Reviewing(manager).decide_request(organization_request, approve=True)
```

### Refusals

`ReviewRefused` is a `ValueError` whose message is the sentence the person reads. See {py:class}`~fairdm.contrib.onboarding.reviewing.ReviewRefused`.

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

## Withholding

`Withholding(person)` moves a profile's name and personal details into a `WithheldProfile` and leaves the profile with the placeholder name `WITHHELD_NAME`, "Name withheld". The profile keeps its row, credits, email and affiliations. Every reader of the name gives the placeholder, because the name is gone from the row. `join_profile` and `merge_persons` refuse a withheld profile, and `find_duplicate_candidates` leaves it out. The model is in [WithheldProfile](withheld-profile.md).

| Method | Returns | What it does |
|---|---|---|
| `withhold(by)` | `WithheldProfile` | In one transaction on the locked person, stores `name`, `first_name`, `last_name`, `alternative_names`, `profile`, `links`, `image` (the file name, the file stays on disk), `synced_data` and the identifiers as `details`, deletes the identifiers and clears the fields on the person. `by` is the person who decides |
| `restore()` | `Person` | Gives the details back and deletes the `WithheldProfile`. No review page offers it |

`WithholdingRefused` is an `Exception` whose message is the sentence the person reads:

| Method | Message | When |
|---|---|---|
| `withhold` | This profile's name is already withheld. | A `WithheldProfile` exists |
| `withhold` | Somebody can sign in to this profile, so its name cannot be withheld. | `can_sign_in()` is true |
| `restore` | This profile's name is not withheld. | No `WithheldProfile` exists |
| `restore` | An identifier of this profile is now held by another profile, so its name cannot be restored. | An identifier value is held by another profile or the person holds one of its type |

```python
from fairdm.contrib.contributors.services.withholding import Withholding

Withholding(ghost).withhold(manager)
Withholding(ghost).restore()
```

## Administration

`ProfileClaimAdmin` and `InvitationAdmin` list claims and invitations only. They set `actions = None` and refuse add, change and delete, so the page above is the one place they are decided.

## Development data

`python manage.py seed_review_requests` fills the page with one claim that shows evidence, one that does not, a request to manage an organization nobody manages and two answers to an invitation, one of each kind. It refuses outside development with a `CommandError`. See [Development accounts](../../portal-developers/reference/development-accounts.md).
