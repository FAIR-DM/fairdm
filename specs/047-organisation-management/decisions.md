# Decisions: Take control of an organisation's page and manage its people

Each entry is a place where the issue and the prototype left a choice open, the reading taken, and
why it holds.

## D1. "Manager" is the owner or an administrator

The issue and the prototype say "manager". The glossary (CONTEXT.md) names the affiliation types
owner and administrator, and `Organization.is_managed_by()` already answers "owner or administrator
with a current affiliation". The spec uses "manager" for that pair and adds no membership type.
"Make a manager" sets the affiliation type to administrator. The glossary should gain the word
"manager" with this meaning when the feature is built.

**ADR:** none — local to this feature, nothing downstream inherits it

## D2. Any manager makes managers, only the owner hands ownership on

The issue says managers make managers and the owner hands ownership on. The prototype lets any
manager promote a member or demote a manager other than the owner. `main`'s Django admin lets only
the owner write an administrator affiliation (`manage_organization` is owner-only). The portal page
follows the issue and the prototype. The admin's stricter rule is left as it is: this feature does
not change the admin.

**ADR:** none — local to this feature, nothing downstream inherits it

## D3. Owner or administrator on approval

The prototype's `approve_request` makes the person owner when the organization has none and
administrator otherwise. Taking control by email is open only when nobody manages the organization,
so it always makes an owner. Kept as the prototype has it.

**ADR:** none — local to this feature, nothing downstream inherits it

## D4. Declining or removing someone removes their affiliation

The prototype deletes the affiliation in both cases, while one of its messages says the person's
profile still names the organization. The code is what it does, so the spec takes the code's
behaviour: the affiliation goes, and the person can add the organization again, which waits for the
managers once more. The alternative, ending the affiliation, would put a false end date on the
person's record.

**ADR:** none — local to this feature, nothing downstream inherits it

## D5. No email when a request is decided

The prototype promises an email but sends none, and no prototype screen or existing page covers it.
The outcome shows in the person's list of requests. Emailing it is left out and named under the
spec's boundary.

**ADR:** none — local to this feature, nothing downstream inherits it

## D6. Community managers can act on the people page, except handing ownership on

The prototype opens the people page to community managers, and `main` already lets them edit any
organization's profile (`Organization.is_editable_by()`). Handing ownership on stays with the owner,
as the prototype's own check has it.

**ADR:** none — local to this feature, nothing downstream inherits it

## D7. Requests waiting for a community manager are recorded, not decided, here

The issue sends them to a community manager. The page where a community manager decides them is
https://github.com/FAIR-DM/fairdm/issues/788's. This feature records the request and shows it as
waiting.

**ADR:** none — local to this feature, nothing downstream inherits it

## D8. Hand ownership only to another manager

`main`'s `Organization.transfer_ownership()` accepts any current, verified, joined, active member.
The prototype offers the action only on manager rows and says the owner hands ownership to another
manager. The spec follows the prototype. The model's own checks stay as they are.

**ADR:** none — local to this feature, nothing downstream inherits it

## D9. Members who have not joined cannot be made managers

The prototype hides the action for them, and `transfer_ownership()` already refuses a profile
nobody has joined. Nobody can sign in to such a profile, so it cannot manage anything.

**ADR:** none — local to this feature, nothing downstream inherits it

## D10. No developer story

Everything here is something a person does on the site. There is no setting or extension point a
developer configures, so the spec has three site-user stories and none for a developer.

**ADR:** none — local to this feature, nothing downstream inherits it

## D11. Where each part lives

**Ambiguity.** The planning notes ask where the prototype's organization pages land.

**Chosen.** The model and the service that changes who manages an organization are in
`fairdm.contrib.contributors`, beside `Affiliating`, because they are about organizations and their
affiliations. The pages, their addresses and the picker's other use are in `fairdm.contrib.onboarding`,
because the picker and the page frame are there and the community review (FS-048) sits beside them.
The Manage menu on an organization's page links to the people page by name, as the contributors
app already links to the setting-up steps.

**Why.** Contributors cannot import onboarding, and onboarding already imports contributors.

**ADR:** none — local to this feature, nothing downstream inherits it

## D12. The unrouted creation view and form are removed

**Ambiguity.** `OrganizationCreateView` and `OrganizationCreateForm` exist on `main` and nothing
routes to them.

**Chosen.** The new form replaces them, and they are deleted with their tests when nothing else
reads them.

**Why.** Two forms that add an organization would drift apart, and the service FR-017 asks for is
the one place that adds one.

**ADR:** none — local to this feature, nothing downstream inherits it

## D13. A picked row leads on by an htmx redirect

**Ambiguity.** The picker's rows are buttons that fetch a fragment and swap it in. The manage page
needs a row to open another page, and a row for a registry organization to add it first.

**Chosen.** A row asks the server for its address. For a portal organization the server answers
with an `HX-Redirect` to its page for taking control. For a registry organization it adds the
organization from the registry's record, which is idempotent, then answers the same way. On the form
that adds an organization, a row asks for a fragment that holds the chosen parent in a hidden field
and a link to choose again.

**Why.** It reuses the picker's markup and wiring as they are, which is what FR-002 asks.

**ADR:** none — local to this feature, nothing downstream inherits it

## D14. One request to manage waits at a time

**Chosen.** A partial unique constraint allows one waiting request for a person and an organization.
The service refuses a second one with a message before the database does.

**Why.** FR-007, and a constraint holds when two requests arrive together.

**ADR:** none — local to this feature, nothing downstream inherits it

## D15. A confirmed email is a verified one

**Ambiguity.** The prototype also counts the account's own email address, confirmed or not.

**Chosen.** Only addresses allauth has verified count, as `Affiliating.has_confirmed_email_at`
already reads them for people adding where they work.

**Why.** An address nobody confirmed proves nothing about who holds it, and two readings of
"confirmed email" in one portal would give two answers to the same question.

**ADR:** none — local to this feature, nothing downstream inherits it

## D16. A part takes its parent's domains only when it holds no registry identifier

**Ambiguity.** FR-005 and US1.4 say an organization takes its parent's domains "when it has none".
`Organization.domains()` on `main` (FS-045, its D3) does that only for an organization with no
registry identifier, and an identifier whose record lists no domains has none.

**Chosen.** This feature reads domains through `Organization.domains()` as it is, and FR-005 and
US1.4 are corrected to say "holds no registry identifier".

**Why.** One rule for which domains count, here and where people say where they work.

**ADR:** none — local to this feature, nothing downstream inherits it

## D17. Design review answers

The people page fetches every posted row within its own organization. `Managing` is built for the
acting person, locks the organization row, and each method has one stated condition. Raising an
affiliation clears its end date. The pick refuses a request without the htmx header. The parent value
is validated. The request model has a factory and one index and no admin listing. The people page is
built before the pages that lead to it. Django's `URLField` already adds `https://`, so no rule of
ours does.

**ADR:** none — local to this feature, nothing downstream inherits it

## D18. The people the managers wait for is `people_waiting()`

**Chosen.** `Managing.people_waiting()` returns the current pending affiliations and the waiting
requests that go to managers, oldest first, as a named result with a `count`, in place of the
`waiting_for(managers)` the plan sketches. The route's `managers` come from
`AffiliationQuerySet.managers()`, and the waiting request check is the public
`has_waiting_request(person)`, so a test can show that the database constraint is a refusal too.

**Why.** The managers are the organization's own, so the method takes no argument, and the people
page needs the one result for its list and its count.

**Revisit if.** The people page needs the waiting people for a different set of managers.

**ADR:** none — local to this feature, nothing downstream inherits it

## D19. The people page's rows are a component of their own

**Chosen.** The rows of the people page are drawn by `c-onboarding.person-row`, a `c-list.row`
with `c-contributor.avatar`, the name, a line of facts and the buttons at the end, as the identity
page draws its rows. `c-contributor.row` is not used. The page posts `make-member` and
`make-manager` as actions of their own in place of the prototype's `role` action with a value, and
the success message of each action is written by the view, because `Managing` returns only
refusals.

**Why.** `c-contributor.row` draws the avatar, name and affiliation of the contributor and takes no
line of facts, and the page needs "Says they work here", the email's standing, dates and notes
under each name. A posted type value is never read.

**Revisit if.** `c-contributor.row` gains a slot for a line of facts.

**ADR:** none — local to this feature, nothing downstream inherits it

## D20. The new-organization form asks a kind and a city, and refuses a name the portal holds

**Ambiguity.** The service takes a kind and a city and does not refuse a name the portal already
holds, so a second post of the same name would add a second organization. The spec asks for a name
and a kind, and the picker offers no new row for a name the portal holds.

**Chosen.** The form asks a required kind and an optional city beside the name, website and
description. It refuses a name the portal holds, in any case, with an error on the name.

**Why.** The page then agrees with the picker, and a double click or a second visit cannot add a
silent duplicate.

**ADR:** none — local to this feature, nothing downstream inherits it
