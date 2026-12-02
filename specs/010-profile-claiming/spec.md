# Feature Specification: Profile Claiming & Account Linking

**Feature Branch**: `010-profile-claiming`
**Created**: 2026-02-18
**Status**: Draft
**Prerequisites**: Feature 009 (Contributors data model with unclaimed Person support)
**Input**: User description: "Implement comprehensive profile claiming and account linking flows to allow users to claim existing unclaimed Person profiles through ORCID, email verification, admin-generated tokens, and post-signup merge. Not all researchers have ORCIDs; some are added to datasets by name/affiliation only. The system must support multiple claiming pathways with appropriate security for each."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - ORCID-Based Claiming (Priority: P1)

As a researcher with an ORCID, when I sign up via ORCID social login and an unclaimed Person profile with my ORCID already exists, the system automatically connects me to that existing profile instead of creating a duplicate, preserving all existing attribution records.

**Why this priority**: ORCID is the gold standard for researcher identification. This is the most secure claiming method (externally verified identity) and is already partially implemented in Feature 009 with a bug fix needed. Delivers immediate value to the most common case.

**Independent Test**: Create an unclaimed Person with ORCID identifier, register via ORCID social login, verify the existing profile is activated and connected (no duplicate created). Test passes when a single Person row exists with `is_active=True` and all original contributions preserved.

**Acceptance Scenarios**:

1. **Given** an unclaimed Person profile exists with ORCID "0000-0001-2345-6789", **When** a user signs up via ORCID social login with that same ORCID, **Then** the existing profile is activated (`is_active=True`, email populated from ORCID), the social account is connected, and no duplicate Person is created
2. **Given** an unclaimed Person exists with ORCID and existing Contribution records, **When** the real person claims it via ORCID login, **Then** all original Contribution records remain linked to the now-claimed profile
3. **Given** no unclaimed profile matches the ORCID, **When** a user signs up via ORCID, **Then** a new claimed Person profile is created normally
4. **Given** an unclaimed profile with ORCID exists, **When** the claiming happens, **Then** the user is redirected to their profile page with a welcome message indicating the profile was linked
5. **Given** the ORCID claiming flow completes, **When** the user logs out and back in, **Then** they can authenticate normally with full access to their claimed profile

---

### User Story 2 - Email-Based Claiming (Priority: P2)

As a portal administrator, I can pre-assign an email address to an unclaimed Person profile, and when someone registers with that email and verifies it, they are automatically connected to the existing unclaimed profile.

**Why this priority**: Handles the common case where contributors are added by name/affiliation without ORCID, but the admin knows their email. More flexible than ORCID-only but requires email verification for security.

**Independent Test**: Admin sets email on unclaimed Person, user registers with that email, verifies email via link, verify the existing profile is claimed. Test passes when the single Person row becomes claimed and the user can access their profile. Critically, test also verifies that without email verification enabled, this flow is disabled entirely (security check).

**Acceptance Scenarios**:

1. **Given** an unclaimed Person exists with `email="jane@example.org"` and portal has `ACCOUNT_EMAIL_VERIFICATION="mandatory"`, **When** a user signs up with "<jane@example.org>" and confirms the verification email, **Then** the existing unclaimed profile is activated and connected to the new account
2. **Given** email verification is NOT mandatory (`ACCOUNT_EMAIL_VERIFICATION="optional"` or not set), **When** someone registers with an email that matches an unclaimed Person, **Then** the email claiming signal handler silently no-ops — no claim is attempted, no error is shown, and the user receives a normal registration experience (silent guard, no admin UI warning)
3. **Given** an unclaimed Person with email exists, **When** someone registers with that email but does NOT verify it, **Then** the profile remains unclaimed and the user cannot access it
4. **Given** multiple unclaimed profiles exist but only one has the matching email, **When** registration completes, **Then** only the email-matching profile is claimed (no name matching is attempted)
5. **Given** email claiming succeeds, **When** the user views their profile, **Then** they see all pre-existing affiliations and contributions that were on the unclaimed profile

---

### User Story 3 - Answering An Invitation To A Credited Profile (Priority: P3)

As a person credited on a record by someone else, I receive an email that lists what I was credited on, and the page it opens lets me set up an account on my profile, say it is not me, or ask not to be listed, so I decide what happens to my name.

**Why this priority**: The route that reaches a person who has never heard of the portal. It replaces the one-time claim link an administrator used to copy and send by hand: the portal now sends the email itself, and the answer is recorded.

**Independent Test**: A community manager invites an unclaimed Person who holds an email. The person opens the link without signing in, chooses "This is me", signs up, and their profile is claimed with its credits. Test passes when the profile is claimed without a second code, the invitation records that the person joined, and the claiming log holds the claim.

**Acceptance Scenarios**:

1. **Given** an unclaimed, active Person with an email address, **When** a community manager selects "Send an invitation to the selected people", **Then** the address is emailed a link to the invitation page, the email lists the records the person is credited on, and an invitation is recorded with who sent it
2. **Given** an invitation link, **When** anyone opens it without signing in, **Then** the page lists the records the person is credited on that anyone can see and counts the others, with what the portal holds about them and who can see it
3. **Given** the invitation page, **When** the person chooses "This is me: set up my account", **Then** allauth's own sign-up opens with the invited address filled in and treated as confirmed, because the invitation reached it, and no custom sign-up or sign-in view is used
4. **Given** the person signs up from the invitation, **When** the sign-up completes, **Then** the sign-up is the profile, which is claimed with its credits and written to the claiming log, the invitation records that the person joined, and the person arrives on the first step of setting up their profile
5. **Given** the invitation page, **When** the person chooses "This isn't me", **Then** the answer is recorded for a community manager and the person is thanked and told they will not be emailed again
6. **Given** the invitation page, **When** the person chooses "Don't list me" and gives a reason (they didn't take part, they took part but don't want their name shown, or something else) and optionally a note, **Then** the answer, reason and note are recorded for a community manager, and a choice without a reason is refused with the form shown again
7. **Given** the invitation was answered, the profile has been claimed, deactivated or signed in to, or the invitation is older than `CLAIM_TOKEN_MAX_AGE`, **When** anyone opens the link or answers, **Then** a closed page shows no profile, credits or address and no answer is recorded
8. **Given** an invitation was answered through allauth's sign-up with the invited address verified, **When** the visitor changes the email on the sign-up form, **Then** no profile is taken over and the sign-up creates a new person
9. **Given** a profile that is claimed, deactivated or has no email address, **When** a community manager tries to invite it, **Then** no invitation is made and the manager is told why

The claim views and templates of the earlier claim link, and the administration page that generated it, are removed. The claiming service function that validates a signed token (`claim_via_token`) stays for a portal's own code.

---

### User Story 4 - Post-Signup Merge (Recovery Mechanism) (Priority: P4)

As a portal administrator, when I discover that a newly registered Person (B) is actually the same as an existing unclaimed Person (A), I can manually merge them, transferring all contributions, affiliations, and identifiers from A to B and deleting A.

**Why this priority**: Recovery mechanism for when automated claiming fails or a match is discovered after the fact. Lower priority because it's manual intervention, not a primary flow.

**Independent Test**: Create two Person records (one unclaimed, one newly registered), admin initiates merge, verify all relations transfer to the kept Person and the discarded Person is deleted. Test passes when the kept Person has all combined contributions and the other is gone.

**Acceptance Scenarios**:

1. **Given** Person A (unclaimed) has 3 Contribution records and Person B (newly registered) has 1 Contribution, **When** admin merges A into B, **Then** B ends up with all 4 unique Contributions and A is deleted
2. **Given** both Persons have a Contribution to the same Project with the same roles, **When** merge happens, **Then** duplicate Contributions are deduplicated (merged roles, single Contribution remains)
3. **Given** Person A has a ContributorIdentifier and Person B does not, **When** merge happens, **Then** B gains the identifier from A
4. **Given** Person A has allauth EmailAddress and SocialAccount records, **When** merge happens, **Then** those records are reassigned to B before A is deleted
5. **Given** Person A has active user sessions, **When** merge completes, **Then** those sessions are invalidated to prevent stale session access
6. **Given** Person A has object-level permissions (e.g., `manage_organization`), **When** merge happens, **Then** those permissions are transferred to B
7. **Given** the merge operation fails partway through, **When** the error occurs, **Then** the transaction rolls back completely (no partial merge state)

---

### User Story 5 - Finding The Profiles Credited To You (Priority: P5)

As a person setting up my profile, the "Is this you?" step lists the profiles that may be mine, so I can bring the work I was credited on under my account without asking an administrator.

**Why this priority**: The claimant's own path, for a person who joined before anyone credited them or who is credited under more than one profile. It runs after the person has a name and has had the chance to link an ORCID iD.

**Independent Test**: A person with a linked ORCID iD is set up. An unclaimed profile holds the same iD, another holds a confirmed email of theirs, and a third has the same name. The step lists all three, strongest evidence first, and choosing the first two joins them while choosing the third waits for a community manager.

**Acceptance Scenarios**:

1. **Given** a person setting up, **When** the step opens, **Then** it lists each unclaimed, active profile that holds the ORCID iD of the person's linked account, holds an email the person confirmed, or has a name that matches
2. **Given** two names, **When** they are compared, **Then** they match when they are the same after folding accents and case, and also when the family names are one letter apart and the given names agree, either the same or one only an initial. Two different given names written out never match
3. **Given** the list, **When** it is drawn, **Then** profiles that hold the ORCID iD or a confirmed email come first, then profiles credited at one of the person's organizations, then the rest, each as the contributor row with a badge for how it matched
4. **Given** a chosen profile that matched by ORCID iD or a confirmed email, **When** the person continues, **Then** it is joined to their account at once through the merge service, the account ends up holding the profile's contributions, identifiers and affiliations, the claiming log records it, and a message says so
5. **Given** a chosen profile that matched only by name, **When** the person continues, **Then** a claim with the person's comment is stored for a community manager to decide, nothing is merged, and a message says so
6. **Given** profiles the person does not choose, **When** they continue, **Then** nothing is recorded about them
7. **Given** no profile matches, **When** the step opens, **Then** it says so and the person continues

**Also kept**: a community manager viewing an unclaimed Person's administration page still sees other people with a similar name (FR-013), each with a similarity score, and can dismiss one for the session or merge. The suggestions never claim anything.

---

### User Story 6 - Signing Up With The Email A Profile Was Credited Under (Priority: P2)

As a researcher who is credited on a dataset under my email address but has no account, when I sign up with that address, my new account is that profile, so my credits are already on it and I do not end up with two.

**Why this priority**: Email is how most credited people arrive, and without this a person who signs up beside a credited profile has to ask an administrator for a merge.

**Independent Test**: Create an unclaimed, active profile with an email address and a credit, sign up with that address, enter the emailed code, verify one Person holds the credit and is claimed.

**Acceptance Scenarios**:

1. **Given** an unclaimed, active profile that has never signed in holds an email address, **When** someone signs up with that address, **Then** no second Person is created, the sign-up's password is set on that profile and the profile stays unclaimed
2. **Given** that sign-up, **When** the person enters the code the portal emailed to the address, **Then** the profile is claimed and the claim is written to the claiming log with the method `email`
3. **Given** that sign-up, **When** the code has not been entered, **Then** nobody can sign in to the profile
4. **Given** a deactivated profile holds the address, **When** someone signs up with it, **Then** the profile is left as it is and the address is treated as taken
5. **Given** a profile that is claimed, or has signed in before, holds the address, **When** someone signs up with it, **Then** the address is treated as taken
6. **Given** a profile holds names and someone signs up with its address using different names, **When** the code has not been entered, **Then** the profile's stored names, and everything else a visitor to the profile sees, are unchanged, and a name the profile lacks is filled from the form
7. **Given** an ORCID sign-up asks for an address a credited profile holds, **When** the form is sent, **Then** the address is treated as taken and nothing is taken over
8. **Given** a new account confirms its email with the code, **When** the code is accepted, **Then** the person arrives on the name step of setting up their profile

---

### Edge Cases

- What happens when a user has an ORCID match but also a partial email match to different unclaimed profiles? (Priority: ORCID match)
- What happens when an ORCID sign-up submits an email address that an existing account holds, active or not, and no profile holds the ORCID identifier? (Normal email conflict check: no account is created, nothing is claimed, and the address's owner is told an account already exists)
- What happens when an ORCID sign-in finds a deactivated, unclaimed profile holding the iD? (The sign-in stops on allauth's authentication error page. The profile is left as it is, no social account is attached and its email is not replaced)
- What happens when someone signs up with an address no profile holds? (A new Person is created and is claimed from the start; confirming the address claims nothing, because email claiming is only for a profile someone else created)
- How does the system handle email claiming when the user's email provider has a typo in allauth (e.g., "gmial.com")? (Fail verification, no claim)
- What happens when a person answers an invitation after the profile was claimed by another route? (The page is shown again and no sign-up opens)
- What happens when a person chooses a profile in the "Is this you?" step that is claimed, deactivated or the person's own account by the time they continue? (The join is refused with a claiming error and recorded as a failed entry in the claiming log)
- What happens when merging two Persons that both have `is_primary=True` affiliations to different organizations? (Keep both and let user choose new primary)
- How does the system handle a merge where Person A has email "<old@example.org>" and Person B has "<new@example.org>"? (Keep B's email as primary, optionally add A's as secondary EmailAddress)
- What happens if someone edits an unclaimed profile's data (name, affiliation) after an invitation is sent but before it is answered? (The invitation stays valid; the person claims the profile in its current state)
- How does claiming interact with privacy settings on unclaimed profiles? (Unclaimed profiles default to all-public; upon claiming, user can adjust privacy settings)
- What happens when someone attempts to claim a profile where `Person.is_active=False` (Banned state)? (Claim is blocked entirely across all methods — ORCID, email, invitation and the "Is this you?" step — with a clear error; admin must explicitly lift the ban before claiming is possible)
- What if a community manager invites the same unclaimed Person twice? (Each invitation is valid until the profile is claimed; there is no rate limit)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide ORCID-based claiming via allauth `pre_social_login` hook that detects existing unclaimed Person with matching ORCID identifier and activates it instead of creating duplicate
- **FR-002**: System MUST fix the existing bug where ORCID match redirects to signup instead of activating the unclaimed account and connecting the social login
- **FR-003**: System MUST provide email-based claiming that matches registered email to unclaimed Person with same email
- **FR-004**: Email-based claiming MUST be disabled entirely (silent no-op) if `ACCOUNT_EMAIL_VERIFICATION` is not set to `"mandatory"` — no UI warning is shown; the guard is a silent runtime check in the signal handler (security requirement)
- **FR-005**: System MUST provide an administration action that sends an invitation, an email with a link to the invitation page, to each selected unclaimed, active person who holds an email address, and MUST refuse a claimed or deactivated person or one with no address
- **FR-006**: The invitation page MUST open without signing in, list only the records anyone can see and count the others, and offer three answers: set up an account, say it is not the person, and ask not to be listed with a reason. The last two MUST be recorded for a community manager
- **FR-007**: Setting up an account from an invitation MUST open allauth's own sign-up with the invited address filled in and confirmed through allauth's `account_verified_email` session value, and MUST NOT use a custom sign-up, sign-in or authentication view. A sign-up that took over the profile with a verified address MUST claim it and write the claiming log
- **FR-021**: The "Is this you?" step MUST match unclaimed, active profiles to the person by ORCID iD, then a confirmed email, then name, with the name rule of US5, and MUST list the strongest evidence first and then profiles credited at one of the person's organizations
- **FR-022**: Choosing a profile matched by ORCID iD or a confirmed email MUST join it to the person's account at once through `merge_persons`, and the account MUST end up holding the profile's contributions. A profile matched only by name MUST become a claim for a community manager and MUST NOT be merged. A profile not chosen MUST record nothing
- **FR-023**: `claim_via_token` MUST join the profile a valid token names to the signed-in user through the same function as FR-022, so the signed-in account ends up holding the profile's contributions
- **FR-008**: System MUST provide `merge_persons(person_keep, person_discard)` service function that transfers all FK relations in `transaction.atomic()`; the merge admin action is available to any staff user with `contributors.change_person` permission (no additional permission required)
- **FR-009**: Merge operation MUST handle `Contribution.unique_together` conflicts by merging roles and preserving single Contribution record per (content_type, object_id, contributor)
- **FR-010**: Merge operation MUST reassign allauth `EmailAddress` and `SocialAccount` FKs before deleting discarded Person
- **FR-011**: Merge operation MUST invalidate active sessions for the discarded Person
- **FR-012**: Merge operation MUST transfer django-guardian `UserObjectPermission` records to kept Person
- **FR-013**: System MUST provide on-demand fuzzy name matching using token_sort_ratio algorithm with 0.85 (85%) threshold for suggestions (never auto-claim)
- **FR-014**: Claiming via any method MUST preserve all existing Contribution, Affiliation, and ContributorIdentifier records
- **FR-015**: System MUST log all claiming events (method, timestamp, source profile, resulting profile) for audit trail
- **FR-016**: Each claiming method MUST have comprehensive test coverage including security edge cases
- **FR-017**: All claiming service functions (ORCID, email, token) MUST reject attempts to claim a `Person` where `is_active=False` (Banned state) by raising an error; the ban is not lifted by claiming — an admin must explicitly re-activate the Person first
- **FR-018**: A Person created by signing up, with email or with ORCID, MUST be claimed from the start under every `ACCOUNT_EMAIL_VERIFICATION` value; a sign-up MUST NOT claim a profile it did not create, except that a sign-up with the email an active, unclaimed profile that has never signed in holds becomes that profile and claims it only when the code emailed to that address is entered
- **FR-019**: A sign-up, with email or with ORCID, MUST confirm its email with a code before the account can be used, and MUST record how the person joined (`Onboarding.route`)
- **FR-020**: An ORCID sign-up MUST NOT adopt, connect to or change a deactivated profile that holds the iD

### Key Entities

- **ClaimToken**: Stateless HMAC-signed token (via `TimestampSigner`) encoding the unclaimed Person PK. No DB model — cryptographic expiry enforced by `CLAIM_TOKEN_MAX_AGE`. Implicit revocation once `Person.is_claimed=True`. Nothing in the portal issues one; `claim_via_token` still validates one.

- **Invitation**: One email sent to an unclaimed Person's address. Holds a secret token, the profile, the address, who sent it, when, what the person answered (joined, not me, asked not to be listed), why, a note, and whether a community manager dealt with it.

- **ProfileClaim**: A person's claim on a profile from the "Is this you?" step. Holds the claimant, the profile's name and a summary of its credits, the evidence (ORCID iD, email or name), the person's comment, and a status a community manager sets.

- **ClaimingAuditLog**: Immutable record of all claiming events. Fields: timestamp, method (orcid/email/token/merge), source_person (FK, nullable on delete), target_person (FK), initiated_by (FK→admin, nullable), success (BooleanField), ip_address (GenericIPAddressField, nullable), failure_reason (CharField, max_length=255, nullable), details (JSONField).

## Dependencies & Assumptions

- **Prerequisites**: Feature 009 must be complete — Person model with `is_claimed` property, `claimed()`/`unclaimed()` manager methods, ContributorIdentifier support
- **django-allauth**: `ACCOUNT_EMAIL_VERIFICATION = "mandatory"` MUST be configured for email-based claiming to be enabled
- **Polymorphic merge**: Relies on research finding that django-polymorphic FK reassignment is safe in `transaction.atomic()` and `polymorphic_ctype` does not need updating when merging same-subtype instances
- **Security assumption**: An invitation trusts that the address on the profile reaches its person; the page therefore lists only what anyone can already see, and the sign-up's own code is skipped only because the invitation reached the address
- **Name matching**: Fuzzy matching is for suggestions only; never auto-claims regardless of score

## Success Criteria *(mandatory)*

- **SC-001** *(post-launch monitoring target)*: ORCID claiming successfully connects 99%+ of unclaimed profiles with valid ORCID matches without creating duplicates
- **SC-002** *(post-launch monitoring target)*: Email claiming (when enabled) successfully connects 95%+ of unclaimed profiles with verified email matches
- **SC-003**: Zero account takeover incidents via email claiming when `ACCOUNT_EMAIL_VERIFICATION="mandatory"` is enforced
- **SC-004**: A claim token is never replayed or used after it expires (100% security compliance), and an invitation page never lists a record anyone could not already see
- **SC-005**: Post-signup merge completes without data loss in 100% of test cases (all contributions, affiliations, identifiers transferred)
- **SC-006**: Fuzzy name matching surfaces true duplicate suggestions 90%+ of the time while keeping false positive rate below 5%
- **SC-007**: All claiming events are logged to audit trail with 100% coverage

## Clarifications

### Session 2026-03-30

- Q: US2 Scenario 2 — when `ACCOUNT_EMAIL_VERIFICATION != "mandatory"`, should the system show an admin UI warning or silently not attempt claiming? → A: Silent runtime guard only (Option B); no UI warning; email claiming simply never fires when verification is not mandatory; T017 is an adapter-level guard with no frontend component
- Q: Banned Person guard — when `Person.is_active=False`, should claiming be blocked entirely or should ORCID be allowed to re-activate? → A: Block claim entirely across all methods (Option A); admin must explicitly lift the ban first; FR-017 added
- Q: Merge permission level — should the merge admin action require a dedicated `merge_person` permission or just standard `change_person` access? → A: Standard `contributors.change_person` permission (Option A); no additional permission needed; keeps configuration simple and consistent with the project's opinionated-defaults principle; T036 updated accordingly
