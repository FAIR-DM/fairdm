# Review requests

This page lists the parts of the "Requests to review" page that a developer extends or reads: its address, who may open it and the lists it shows. It does not cover how a claim, an organization request or an invitation is made, which is in [Profile claiming](profile-claiming.md) and [Managing](managing.md).

## The page

`ReviewRequestsView` is in `fairdm.contrib.onboarding.review_views`, at `review/requests/` under the URL name `onboarding:review-requests`. It is open to a signed-in person who holds the Community Manager portal role, as `PortalRoles.is_held_by` decides it, and refused to everyone else. A visitor is sent to sign in. The Community menu offers the entry to the same people, through the check `reviews_requests` in `fairdm.menus`.

## What waits for review

Each list is a method on the model's manager, oldest first: `ProfileClaimManager`, `OrganizationRequestManager` and `InvitationManager`.

| Manager method | Lists |
|---|---|
| `ProfileClaim.objects.waiting()` | Claims matched by name and not yet decided |
| `OrganizationRequest.objects.waiting_for(decider)` | Requests to manage an organization that go to `decider`, one of `OrganizationRequest.GoesTo` |
| `Invitation.objects.waiting()` | Invitations answered "it isn't me" or "don't list me" and not yet reviewed |

## Deciding a claim

`Reviewing(by)` in `fairdm.contrib.onboarding.reviewing` carries a community manager's decisions. `claim_sides(claim)` returns both sides of a claim for comparison, `approve_claim(claim)` joins the claimed profile into the claimant's through the join service and `decline_claim(claim, reason="")` refuses it, with an optional reason. Both raise `ReviewRefused` for a claim whose claimant is `by`, with the message `OWN_CLAIM_REFUSAL`.

Each decision locks the claim, re-reads its status inside the lock and saves only the decision fields, so a second decision changes nothing. The claimant is emailed once the decision is committed, and a mail failure is logged and never undoes the decision. `ReviewRefused` is raised, after the transaction is left, when the claim was already decided or the profile cannot be joined any more. Both decision methods act on a re-read of the row, so a caller that needs the new status fetches the claim again.

## Deciding a request to manage an organization

`Reviewing(by).decide_request(request, approve)` decides a request to manage an organization that goes to the community. It calls `Managing(request.organization, by).approve_request` or `decline_request` with `decider=OrganizationRequest.GoesTo.COMMUNITY`, so the same standing rules apply: the person becomes the owner of an organization with no owner and an administrator of one with an owner, an existing affiliation is raised and not duplicated, and a decline grants nothing and gives no reason. The request records who decided it and when, and the request is returned.

`ReviewRefused` is raised, with `ManagingRefused`'s sentence, when the request goes to the organization's managers or was decided already, and nothing changes. See [Managing](managing.md) for the `decider` parameter.

## Deciding an answer to an invitation

`Reviewing(by)` decides the answers people gave to an invitation, each on a re-read of the invitation row that is locked for the decision and saved with `update_fields=["reviewed", "reviewed_by"]`.

| Method | Applies to | What it does |
|---|---|---|
| `withhold(invitation)` | `Invitation.Answer.OBJECTED` | Withholds the profile's name through `Withholding(profile).withhold(by)` and records the answer as reviewed and by whom, in one transaction |
| `keep(invitation)` | `Invitation.Answer.OBJECTED` | Records the answer as reviewed and by whom, and changes nothing else |
| `deal_with(invitation)` | `Invitation.Answer.NOT_ME` | Records the answer as reviewed and by whom, and changes nothing else. A wrong credit is removed or moved on the record by the people who manage it |

`ReviewRefused` is raised, and nothing changes, when the answer was reviewed already, when it is not the kind the method applies to, and, for `withhold`, when somebody can sign in to the profile or its name is already withheld. The sentence is `WithholdingRefused`'s in those two cases.

## Answers on the page

`withhold-name`, `keep-profile` and `deal-with` in `ReviewRequestsView.handlers` call the three methods. The invitation is fetched by `pk` alone, so an answer reviewed in the meantime reaches the service, which refuses it with "That answer is already decided.", shown as an error. A decision redirects to the page and the answer leaves the list.

The context's `answers` is `Invitation.objects.waiting()`. Each row is drawn by `c-onboarding.person-row` with the profile, what the person answered, who credited them, the day they answered (`j M`, for example 2 Dec), why they objected and what they wrote, and an em dash for each empty value. The reason is worded by the template from the objection's value: "Didn't take part", "Took part, wants no name shown" or "Something else". A "this isn't me" answer offers only the button for `deal-with`, labelled "Dealt with", and an objection offers `withhold-name`, labelled "Withhold their name", and `keep-profile`, labelled "Keep as it is".

## Requests on the page

`approve-request` and `decline-request` in `ReviewRequestsView.handlers` call `Reviewing(request.user).decide_request(request, True)` and `(…, False)`. Decline is a plain button with no reason. The request is fetched by `pk` alone, so a request decided in the meantime, or one that goes to the managers, reaches the service, which refuses it with a sentence the page shows as an error. A decision redirects to the page and the request leaves the list.

The context's `requests` is the queryset `OrganizationRequest.objects.waiting_for(OrganizationRequest.GoesTo.COMMUNITY)`. Each row is drawn by `c-onboarding.person-row` with the person, the organization, the position and the note, and a `data-evidence="none"` marker, because a request that goes to the community never carries an address at the organization's domains.

## Withholding a name

`Withholding(person)` in `fairdm.contrib.contributors.services.withholding` moves a profile's name and personal details into a `WithheldProfile` and leaves the profile with the placeholder name `WITHHELD_NAME`, "Name withheld". `Reviewing.withhold` calls `Withholding(profile).withhold(by)` and the rest of the flow does not touch it. The models are described in [WithheldProfile](withheld-profile.md).

The profile keeps its row, its credits, its email and its affiliations, so records still list a contributor. Every reader of the name, whether a page, a list, a search, a citation, the API or a metadata export, gives the placeholder, because the name is gone from the row they read. `join_profile` and `merge_persons` refuse a withheld profile, so the kept details are never merged away, and duplicate detection leaves it out. `Withholding(person).restore()` gives the details back, and is refused when an identifier's value is now held by another profile. The review page offers no restore.

## The whole flow

1. A person sets up a profile and chooses a profile that matches only by name. `ProfilesStepView` stores a `ProfileClaim` (see [Onboarding steps](onboarding-steps.md)).
2. A person asks to manage an organization with no manager. `Managing.take_control` stores an `OrganizationRequest` that goes to the community. See [Managing](managing.md).
3. A person answers an invitation with "it isn't me" or "don't list me". The answer is stored on the `Invitation`.
4. A community manager opens `ReviewRequestsView`, which lists the three kinds from the manager methods above.
5. Each button posts an `action` and the row's `pk`. `ReviewRequestsView.handlers` maps it to a `Reviewing` method. The method locks the row, checks it still waits, changes what it changes and records `decided_by` or `reviewed_by`.
6. The page redirects and the item leaves its list. A refusal is shown as an error and nothing changes.

The only email sent is the claimant's outcome of a claim. A request, an objection and a "not me" answer send none. A community manager cannot decide their own request: `Managing.changing` refuses the row of the acting person with "You cannot change your own standing."

## Development data

`python manage.py seed_review_requests` fills the page with one claim that shows evidence, one that does not, a request to manage an organization nobody manages and two answers to an invitation, one of each kind. It refuses outside development and signs in as `community-manager.user@example.com` with the shared development password. Running it again replaces only what it made. See [Development accounts](../../../portal-developers/reference/development-accounts.md).

## Claims on the page

`ReviewRequestsView.handlers` maps each posted `action` to the view method that carries it out, and the post takes the row's `pk` from the form. `approve-claim` calls `Reviewing(request.user).approve_claim` and `decline-claim` calls `decline_claim` with the `reason` field of `DeclineForm` (`fairdm.contrib.onboarding.review_forms`), which is optional and emailed to the claimant. The claim is fetched with no filter on its status, so a claim decided in the meantime reaches the service, which refuses it with a sentence the page shows as an error.

The context's `claims` is a list with one dict for each waiting claim: `claim`, `sides`, from `Reviewing.claim_sides`, and `form`, a `DeclineForm`. Each side is drawn by `c-onboarding.claim-side`, the credits by `c-onboarding.credit-list` and each pair in `sides["evidence"]` by `c-onboarding.evidence-alert`.

The admin lists claims and invitations only: `ProfileClaimAdmin` and `InvitationAdmin` offer no action and refuse add, change and delete, so a decision is made on this page and nowhere else.
