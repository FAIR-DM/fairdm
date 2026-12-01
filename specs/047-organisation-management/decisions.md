# Decisions: Take control of an organisation's page and manage its people

Each entry is a place where the issue and the prototype left a choice open, the reading taken, and
why it holds.

## D1. "Manager" is the owner or an administrator

The issue and the prototype say "manager". The glossary (CONTEXT.md) names the affiliation types
owner and administrator, and `Organization.is_managed_by()` already answers "owner or administrator
with a current affiliation". The spec uses "manager" for that pair and adds no membership type.
"Make a manager" sets the affiliation type to administrator. The glossary should gain the word
"manager" with this meaning when the feature is built.

## D2. Any manager makes managers, only the owner hands ownership on

The issue says managers make managers and the owner hands ownership on. The prototype lets any
manager promote a member or demote a manager other than the owner. `main`'s Django admin lets only
the owner write an administrator affiliation (`manage_organization` is owner-only). The portal page
follows the issue and the prototype. The admin's stricter rule is left as it is: this feature does
not change the admin.

## D3. Owner or administrator on approval

The prototype's `approve_request` makes the person owner when the organization has none and
administrator otherwise. Taking control by email is open only when nobody manages the organization,
so it always makes an owner. Kept as the prototype has it.

## D4. Declining or removing someone removes their affiliation

The prototype deletes the affiliation in both cases, while one of its messages says the person's
profile still names the organization. The code is what it does, so the spec takes the code's
behaviour: the affiliation goes, and the person can add the organization again, which waits for the
managers once more. The alternative, ending the affiliation, would put a false end date on the
person's record.

## D5. No email when a request is decided

The prototype promises an email but sends none, and no prototype screen or existing page covers it.
The outcome shows in the person's list of requests. Emailing it is left out and named under the
spec's boundary.

## D6. Community managers can act on the people page, except handing ownership on

The prototype opens the people page to community managers, and `main` already lets them edit any
organization's profile (`Organization.is_editable_by()`). Handing ownership on stays with the owner,
as the prototype's own check has it.

## D7. Requests waiting for a community manager are recorded, not decided, here

The issue sends them to a community manager. The page where a community manager decides them is
https://github.com/FAIR-DM/fairdm/issues/788's. This feature records the request and shows it as
waiting.

## D8. Hand ownership only to another manager

`main`'s `Organization.transfer_ownership()` accepts any current, verified, joined, active member.
The prototype offers the action only on manager rows and says the owner hands ownership to another
manager. The spec follows the prototype. The model's own checks stay as they are.

## D9. Members who have not joined cannot be made managers

The prototype hides the action for them, and `transfer_ownership()` already refuses a profile
nobody has joined. Nobody can sign in to such a profile, so it cannot manage anything.

## D10. No developer story

Everything here is something a person does on the site. There is no setting or extension point a
developer configures, so the spec has three site-user stories and none for a developer.
