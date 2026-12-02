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
