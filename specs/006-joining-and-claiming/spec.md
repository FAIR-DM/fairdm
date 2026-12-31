# FS-006: Joining a portal and claiming a profile

**Serves**: G4 (Contributions can be recorded and revised against any object in the core model), G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided), G15 (External identifiers for people, organisations and samples are carried through the record), G21 (A portal supports the research community around it, not only its data)

People are credited on a portal's records before most of them have an account, so the profile a person needs often exists before they arrive (FS-004). Joining a portal is therefore two jobs: making an account, and making sure the account and the profiles already credited to that person end up as one. A person joins with an email address or with ORCID, confirms their address with a code, agrees to the portal's required legal documents, and is taken through six steps that set up their profile: their name, where they work, their identifiers, "Is this you?", about them, and confirm. A profile already credited to them becomes theirs by the strongest evidence available: the ORCID iD it holds, the email address it was credited under, an invitation that reached that address, or, by name alone, a community manager's decision. A person who works at an organisation nobody manages can take control of its page the same way. A community manager has one page for the decisions only a person can make, and merges two people who turn out to be one in the administration.

## User stories

### US-1 — A developer decides who may join their portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer turns self-service sign-up on or off with the `allow_signup` switch, closes it to everyone but invited people with `FAIRDM_INVITATION_ONLY_SIGNUP`. Every way of claiming a profile by email relies on `ACCOUNT_EMAIL_VERIFICATION = "mandatory"`, so a production portal refuses to start with any other value or with no mail server to send the codes through (FS-001 US-3). Only a development portal runs with verification off.

**Acceptance scenarios**

1. **Given** the `allow_signup` switch is off, **When** anyone opens the sign-up page or signs in with ORCID for the first time, **Then** sign-up is closed.
2. **Given** the switch is on and `FAIRDM_INVITATION_ONLY_SIGNUP = True`, **When** a visitor opens the sign-up page, **Then** sign-up is closed, **and** a visitor who comes from an invitation's "This is me" can still sign up.
3. **Given** a development portal whose `ACCOUNT_EMAIL_VERIFICATION` is not `"mandatory"`, **When** an address an unclaimed profile holds is confirmed, **Then** nothing is claimed, no error is shown and sign-up goes on as normal.
4. **Given** a portal's own code holding a signed claim token, **When** it calls `claim_via_token` for a signed-in person, **Then** the profile the token names is joined to that person, and a token that is tampered with, older than `CLAIM_TOKEN_MAX_AGE` or for a claimed profile is refused with `ClaimingError`.

### US-2 — A user joins a portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person signs up with their email address, a password and their name, or with ORCID, enters the code the portal emails them, agrees to any legal document the portal requires, and lands on the first step of setting up their profile.

**Acceptance scenarios**

1. **Given** an address no profile holds, **When** a person signs up with it, **Then** a new person is created and is claimed from the start, under every `ACCOUNT_EMAIL_VERIFICATION` value, and confirming the address claims nothing else.
2. **Given** a new account, **When** the person enters the code emailed to their address, **Then** the address is confirmed and they arrive on the name step. **Given** the code has not been entered, **Then** the account cannot be used.
3. **Given** a person who signs up, **When** the sign-up completes, **Then** how they joined (email or ORCID) is recorded on their setting-up record.
4. **Given** an ORCID sign-up whose iD an unclaimed, active profile holds, **When** it completes, **Then** that profile is the person's account, claimed, with every credit it had, and no second person is created. **Given** the iD is held by a deactivated profile, **Then** the sign-in stops on the authentication error page and the profile is left as it was. **Given** the ORCID account is already connected to a person, **When** they sign in with it, **Then** they are signed in as that person, and a profile that also holds the iD is left unclaimed.
5. **Given** an ORCID sign-up that gives an address an existing account holds, or that a credited profile holds, **When** the form is sent, **Then** the address is treated as taken and nothing is claimed.
6. **Given** the portal has published a legal document that must be agreed to, **When** a newly signed-in person opens any page, **Then** they are sent to agree to it first, and the documents themselves and signing out stay open.

### US-3 — A user signs up with the email a profile was credited under — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A researcher credited under their email address signs up with that address, and the new account is the credited profile, so their credits are already on it and they never end up with two.

**Acceptance scenarios**

1. **Given** an unclaimed, active profile that has never signed in holds an email address, **When** someone signs up with that address, **Then** no second person is created, the profile stays unclaimed and gets no password.
2. **Given** that sign-up, **When** the code emailed to the address is entered, **Then** the profile gets the sign-up's password, is claimed, and the claim is written to the claiming log with the method `email`. **Given** the code has not been entered, **Then** nobody can sign in to the profile.
3. **Given** that sign-up gave names that differ from the profile's, **When** the code has not been entered, **Then** the profile's stored names and everything else a visitor sees are unchanged, and only a name the profile lacks is filled from the form.
4. **Given** the address is held by a profile that is deactivated, claimed, has signed in before or has its name withheld, **When** someone signs up with it, **Then** the address is treated as taken and the profile is left as it was.
5. **Given** a development portal whose `ACCOUNT_EMAIL_VERIFICATION` is not `"mandatory"`, **When** someone signs up with an address an unclaimed profile holds, **Then** the profile is not taken over and is left as it was.

### US-4 — A community manager invites a person who was credited before joining — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A community manager selects credited people in the administration and sends each an invitation, so a person who has never heard of the portal learns what they are credited on.

**Acceptance scenarios**

1. **Given** unclaimed, active people with email addresses selected in the administration's people list, **When** a community manager runs "Send an invitation to the selected people", **Then** each address is emailed a link to its invitation page listing the records the person is credited on, and an invitation is recorded with who sent it.
2. **Given** a selected profile that is claimed, deactivated or has no email address, **When** the action runs, **Then** no invitation is made for it and the manager is told why.
3. **Given** the same profile invited twice, **When** either link is opened, **Then** each works until the profile is claimed or the invitation closes.

### US-5 — A user answers an invitation to a credited profile — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person opens the invitation's link and decides what happens to their name: they set up an account on the profile, say it is not them, or ask not to be listed.

**Acceptance scenarios**

1. **Given** an invitation link, **When** anyone opens it without signing in, **Then** the page lists the records the person is credited on that anyone can see, counts the others, shows the address with all but its first letter hidden, and offers three answers.
2. **Given** "This is me: set up my account", **When** the person chooses it, **Then** allauth's own sign-up opens with the invited address filled in and treated as confirmed, and the sign-up becomes the profile, which is claimed with its credits and written to the claiming log, and the invitation records that the person joined.
3. **Given** that sign-up, **When** the visitor changes the email on the form, **Then** no profile is taken over and the sign-up creates a new person.
4. **Given** "This isn't me", or "Don't list me" with a reason (they didn't take part, they took part but don't want their name shown, or something else) and an optional note, **When** the person sends it, **Then** the answer is recorded for a community manager and the person is thanked. **Given** "Don't list me" without a reason, **Then** the form is shown again.
5. **Given** an invitation that was set up as an account or reviewed by a community manager, whose profile is claimed, deactivated or has signed in, or that is older than `CLAIM_TOKEN_MAX_AGE`, **When** anyone opens it, **Then** a closed page shows no profile, credits or address and records nothing. An answer of "This isn't me" or "Don't list me" can be changed until a community manager has dealt with it.

### US-6 — A user sets up their profile in steps — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person who has just joined goes through the steps in a frame of their own: their name in parts, where they work, their identifiers, "Is this you?", a profile image, biography and links, and confirm. Only the name is required to finish, and they can leave to finish later once they have one.

**Acceptance scenarios**

1. **Given** a signed-in account that is not a superuser, with no public name or that has started setting up and not saved the name step, **When** it loads any page, **Then** it is sent to the name step, except for the steps themselves, allauth's account pages, the legal pages, the administration, the API, the language switch and static and media files. A form post or an htmx request is never redirected.
2. **Given** the name step, **When** the person gives a given name and a family name, or says they have only one name and gives it, **Then** they are stored, the public name is the two together unless the person filled in how others on the portal see them, and the next step opens. **When** a part is missing, **Then** the step is shown again with the error on that part and nothing is stored.
3. **Given** the name step, **When** the person adds and removes other names they have published under, each as a given and a family name, **Then** the remaining ones are stored as their other names, and other names stored as whole strings open split at the last space.
4. **Given** the about you step, **When** the person adds a profile image, a biography and up to three links, **Then** they are stored, each link with `https://` in front. **When** a link starts with `http://` or is not a web address, **Then** the step is shown again with the error on that link. Links stored before, beyond three, are all kept and none can be added.
5. **Given** a step that can be skipped (personal identifiers, about you), **When** the person skips it, **Then** nothing on it is stored and the run of steps shows it as skipped.
6. **Given** any step after the first, **When** the person goes back, opens a step they have reached from the run of steps, or, once they have a name, any step, **Then** it opens with what was stored. **Given** no name, **Then** "Is this you?" and confirm open to look at, and saving either sends the person to the name step.
7. **Given** a person with a name, **When** they choose "Finish later", **Then** they go to the home page with a message that they can pick up where they left off. **Given** no name, **Then** "Sign out" is offered instead.
8. **Given** the confirm step, **When** it opens, **Then** it shows what a visitor to the profile sees: the public name, other names, current organisations, ORCID iD, other identifiers, biography and links, an em dash for each that is empty, each with a "Change" that opens its step and comes straight back.
9. **Given** the confirm step, **When** the person confirms, **Then** setting up is recorded as finished, who can see the profile is unchanged, and they go to the dashboard. A step opened by its address afterwards offers a way back to the portal instead of "Finish later".
10. **Given** any step, **When** it is used with the keyboard alone and a screen reader, **Then** every field, the run of steps and every action is reached and announced with its label, and an error is announced with its field.

### US-7 — A user says where they work while setting up — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person adds the organisations they work at from the step, or says they work at none, and can come back to the step after setting up.

**Acceptance scenarios**

1. **Given** the "Where you work" step, **When** it opens, **Then** the person's organisations are listed above the organisation picker shown open on the page, with the organisations on their ORCID record first, then the portal's own and what ROR finds, and a typed name nobody knows offered to add (FS-005).
2. **Given** the person picks an organisation, **When** they add it with a department, Since, Until and whether it is primary, **Then** it is their affiliation, confirmed at once or waiting for the organisation's managers by FS-005's rules, and the step shows it in their list.
3. **Given** a person with no organisation, **When** they say they work at no organisation, **Then** the step is answered. **When** they continue with no organisation and without saying so, **Then** they are refused with a message. Adding an organisation later clears the answer.
4. **Given** a person who has finished setting up, **When** they open their profile's editing page, **Then** it says where their organisations are managed and leads to the step, and saving the step returns them to the editing page.

### US-8 — A user gives their identifiers while setting up — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person links their ORCID iD and adds a ResearcherID or ISNI from the step, or skips it.

**Acceptance scenarios**

1. **Given** the "Personal identifiers" step, **When** it opens, **Then** it shows the person's ORCID iD as linked or offers to link it by signing in to ORCID, never by typing it, and below it their ResearcherID and ISNI as rows of a type and a value (FS-004).
2. **Given** a portal with no ORCID application configured, **When** the step opens, **Then** it says ORCID cannot be linked on this portal and offers no sign-in, and the rows work as usual.
3. **Given** the step, **When** the person continues, **Then** the rows are saved and the step is answered whether or not anything was linked or added. **When** they skip, **Then** nothing from the rows is saved.
4. **Given** a person who has started setting up and has no linked ORCID iD, **When** they open the home page, **Then** linking an ORCID iD is listed as left until one is linked.
5. **Given** a signed-in person who links an ORCID iD that an unclaimed profile holds, **When** ORCID sends them back, **Then** the account is linked to them, the unclaimed profile is not claimed and keeps the iD, and "Is this you?" offers it.

### US-9 — A user finds the profiles credited to them ("Is this you?") — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A person setting up sees the profiles that may be theirs and brings the work credited to them under their account without asking an administrator.

**Acceptance scenarios**

1. **Given** a person setting up, **When** the step opens, **Then** it lists each unclaimed, active profile that has never signed in and holds the iD of the person's linked ORCID account, holds an email the person confirmed, or has a name that matches one of theirs, each once under its strongest evidence, leaving out profiles the person has already decided.
2. **Given** two names, **When** they are compared, **Then** they match when they are the same after folding accents and case, and when the family names are one letter apart and the given names agree, the same or one side only an initial. Two different given names written out never match.
3. **Given** the list, **When** it is drawn, **Then** ORCID iD matches come first, then email, then name, and within each the profiles credited at one of the person's organisations first, each a card with a badge for how it matched.
4. **Given** a chosen profile matched by ORCID iD or a confirmed email, **When** the person continues, **Then** it is joined to their account at once: their account keeps its login and gains the profile's credits, identifiers, affiliations and email addresses, the profile's names join their other names, the profile is removed, the join is written to the claiming log, and a message says how many joined.
5. **Given** a chosen profile matched only by name, **When** the person continues, **Then** a claim with the person's comment waits for a community manager, nothing is joined, and a message says a community manager will check it and tell them by email. Profiles not chosen record nothing.
6. **Given** a chosen profile that is claimed, deactivated, signed in to or withheld by the time the person continues, **When** it is joined, **Then** it is refused with a message and recorded as a failed entry in the claiming log.
7. **Given** no profile matches, **When** the step opens, **Then** it says so and the person continues. The step cannot be skipped.

### US-10 — A user takes control of an organisation nobody manages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A researcher at an institute finds it from "Manage an organisation" and is told how control will be decided for them: at once by their email, or by the organisation's managers, or by a community manager.

**Acceptance scenarios**

1. **Given** a signed-in person, **When** they open "Manage an organisation" from the Community menu and search, **Then** the organisation picker offers the portal's organisations and the ROR organisations it does not hold, and choosing a ROR organisation adds it to the portal first.
2. **Given** an organisation nobody manages and a person with a confirmed email at one of its domains, **When** they take control, **Then** they become its owner at once, the request is recorded as decided by their email, and they are taken to its people page (FS-005).
3. **Given** an organisation with managers, **When** a person asks to manage it with their position and a note, **Then** the request waits for those managers, who see any email of theirs at its domains. **Given** no managers and no matching email, **Then** it waits for a community manager.
4. **Given** a person with a request waiting, or who already manages the organisation, **When** they open it again, **Then** they are told so and cannot send a second request.
5. **Given** a person who manages organisations or has made requests, **When** they open "Manage an organisation", **Then** it lists the organisations they manage with how much is waiting in each, and their requests with where each stands.

### US-11 — A community manager merges two people who are one — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A community manager who finds that two people in the portal are the same person merges them in the administration, keeping every credit.

**Acceptance scenarios**

1. **Given** an unclaimed person's administration page, **When** a community manager opens it, **Then** it lists people with a similar name, each with a similarity score, which can be dismissed for the session or merged. A suggestion never claims anything.
2. **Given** one person selected and "Merge selected Person into another", **When** the community manager chooses the person to keep and confirms, **Then** the kept person gains the other's credits, identifiers, affiliations, email addresses, social accounts and stored permissions on anything but projects, datasets, samples and measurements, keeps its own account state (claimed or not, active or not), and the other is deleted with its sessions ended. The address the other was credited under becomes an unconfirmed address of the kept person, whose primary address and primary affiliation stay primary.
3. **Given** both people are credited on the same record, **When** they are merged, **Then** one credit remains, at the higher of the two access levels, with the roles of both, and named in the citation when either was. **Given** both belong to the same organisation, **Then** one affiliation remains, with the higher membership, so an owner stays the owner.
4. **Given** any failure part-way, **When** the merge stops, **Then** nothing is merged. A person whose name is withheld cannot be merged.
5. **Given** a Portal Administrator or a staff member who does not hold the Community Manager role, **When** they open the people list or the merge page, **Then** neither the merge nor the invitation action is offered and the merge page refuses them. **Given** a superuser, **Then** both are offered.
6. **Given** a superuser, another holder of a shipped role or the community manager's own account, **When** a Community Manager opens their merge page or confirms a merge that would discard them, **Then** nothing is merged and they are returned to the person's page with the reason. **Given** an ordinary member who signs in, **Then** a Community Manager may merge them away. **Given** a Community Manager and a profile, **When** they confirm a merge into their own account, **Then** nothing is merged. A superuser may. The person can still be the one kept. A merge by a Community Manager is written to the activity history, naming who merged and into whom.
7. **Given** the person to discard holds a portal role or has a request to manage an organisation waiting, **When** anyone confirms the merge, **Then** nothing is merged and the reason is given.
8. **Given** the person to discard has claims of any status as claimant, claims on them as the profile or invitations, **When** the merge page opens, **Then** it counts them, and **When** the merge is confirmed, **Then** they belong to the kept person, decided claims included. A claim between the two people stays behind.

### US-12 — A community manager decides a profile claimed by name only — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

A community manager opens "Requests to review" and decides each claim that nothing but a name supports, from what the page shows of both sides.

**Acceptance scenarios**

1. **Given** a name-only claim waiting, **When** a community manager opens "Requests to review" from the Community menu, **Then** it shows the claimant and the profile side by side, each with its ORCID iD, organisations and confirmed emails, the profile's credits by kind on records the community manager may open, and the claimant's comment.
2. **Given** the claimant has a confirmed email at the domain of an organisation the profile is credited at, **When** the claim is shown, **Then** it is shown as evidence in a titled alert, and the claim still waits for a decision.
3. **Given** a waiting claim, **When** the community manager joins it, **Then** the profile is joined to the claimant's account as in US-9, and the claim is recorded as approved with who decided and when. **When** they decline it, with or without a reason, **Then** it is recorded as declined with the reason and the profile is unchanged.
4. **Given** a claim just decided, **When** the decision commits, **Then** the claimant is emailed the outcome, with the reason for a decline when one was given. A mail failure does not undo the decision.
5. **Given** a claim whose profile has since been claimed, deactivated, withheld or removed, **When** the community manager tries to join it, **Then** nothing is joined, they are told why, and the claim can only be declined. A removed profile shows the name it had when claimed.
6. **Given** the page's three parts (claims, organisation requests, invitation answers), **When** it opens, **Then** each shows how many it holds, and one with nothing waiting says so.
7. **Given** a claim filed by the community manager who opens the page, **When** they try to join or decline it, **Then** it is refused, the claim stays waiting, and another community manager decides it.

### US-13 — A community manager decides who manages an organisation nobody manages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

On the same page, the community manager approves or declines requests to manage an organisation that has no managers and that no email of the person's supports.

**Acceptance scenarios**

1. **Given** a request waiting for a community manager, **When** the page opens, **Then** it shows the person, the organisation, their position and note, and that no email of theirs is at its domains. Requests waiting for an organisation's own managers are not listed.
2. **Given** a waiting request, **When** it is approved, **Then** the person becomes the owner when the organisation has no owner, an administrator otherwise, and never a second owner. **When** it is declined, **Then** the person gains nothing. Either way who decided and when is recorded, and nobody is emailed.

### US-14 — A community manager acts on an answer to an invitation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

On the same page, the community manager acts on each "This isn't me" and "Don't list me": they withhold the person's name, keep the profile as it is, or mark the answer dealt with.

**Acceptance scenarios**

1. **Given** an answer of "This isn't me" or "Don't list me" not yet reviewed, **When** the page opens, **Then** it shows the profile, the answer, who sent the invitation, when it was answered, the reason and the note. An invitation answered by setting up an account is not listed.
2. **Given** "Don't list me", **When** the community manager withholds the name, **Then** no page, list, search, citation, citation download, API response or metadata export of the portal names the person or shows their other names, biography, links, image, affiliations or personal identifiers, every credit stays, the photo file is deleted, the details are kept so the decision can be undone, and the answer is recorded as reviewed with who reviewed it.
3. **Given** "Don't list me", **When** the community manager keeps the profile as it is, or **Given** "This isn't me", **When** they mark it dealt with, **Then** the answer is recorded as reviewed with who reviewed it and nothing else changes.
4. **Given** a profile somebody can now sign in to, **When** the community manager tries to withhold its name, **Then** it is refused, and the answer can only be kept or dealt with.

### US-15 — A community manager erases what was kept of a withheld name — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1079

Issue: https://github.com/FAIR-DM/fairdm/issues/937

On the withheld profiles in the administration, a community manager erases what was kept of a profile whose owner asks to be forgotten.

**Acceptance scenarios**

1. **Given** a withheld profile, **When** the community manager erases its kept details, **Then** the kept name, other names, biography, links, personal identifiers and affiliations, any photo file the details still name, and every email address held for the profile are deleted after a confirmation, the profile keeps the placeholder name and its credits, and the name can never be restored. The erase is recorded in the activity history, naming who erased whom, and when it cannot be recorded nothing is erased.
2. **Given** a superuser, another holder of a shipped role or the community manager's own profile, **When** a community manager tries to erase its kept details, **Then** nothing is erased, and the message names the profile. A superuser may erase any.
3. **Given** a person who holds neither the Community Manager nor the Portal Administrator role and is not a superuser, **When** they open the withheld profiles, **Then** they are offered no action to erase.

## Behaviour

### Who may do what

- Sign-up is open when the `allow_signup` switch (django-waffle) is on and either `FAIRDM_INVITATION_ONLY_SIGNUP` is `False` or the session holds the `account_verified_email` an invitation set. ORCID sign-up also needs the switch.
- "Requests to review" (`onboarding:review-requests`, `/review/requests/`) is open only to an active holder of the Community Manager role (`PortalRoles.is_held_by`, FS-003). A superuser in no group and the other roles are refused, and the menu entry is drawn only for the role. A visitor is sent to sign in.
- "Manage an organisation" (`onboarding:organization-manage`) is open to any signed-in person.
- The administration's invitation and merge actions, and the merge page, are open only to an active holder of the Community Manager role and to a superuser (FS-003). Holding `contributors.change_person` is not enough: a Portal Administrator or a staff member without the role is refused. A Portal Administrator who needs them is given the Community Manager role as well. A superuser keeps them.
- A Community Manager merges away an ordinary member's account, and never a superuser's, another role holder's or their own (`may_merge_away`, `Person.account_may_be_changed_by`). Nobody but a superuser merges a profile into their own account by an administrator's merge. `merge_persons` raises `ClaimingError` for any other `initiated_by`, and the merge page passes the signed-in user. The merge moves the discarded person's claims of every status and invitations to the survivor, and is written to the activity history in the transaction of the merge, so a merge that cannot be recorded is not made.
- Every claim decision, approved or declined, is written to the activity history with who decided and the claimant, in the transaction of the decision, so a decision that cannot be recorded is not made. A manager cannot decide a claim they made.
- A second decision on an item already decided changes nothing and says so.

### Claiming

- A profile is *unclaimed* while `Person.is_claimed` is `False`. Every route refuses a profile that is claimed, deactivated (`is_active=False`), has signed in, or has its name withheld, and claiming never reactivates a deactivated profile.
- An unclaimed profile is joined to an account by `join_profile(account, profile, method, initiated_by=None)`, which locks the profile, checks it again, and calls `merge_persons`. The account survives because it holds the login.
- Strength of evidence: an ORCID iD proved by signing in to ORCID, then an email address confirmed with a code or reached by an invitation, then a name. Only a name match waits for a person to decide.
- An identifier row written by an administrator or an import proves nothing: an ORCID sign-in adopts only an unclaimed profile, and leaves a claimed holder of the iD to allauth's normal flow.
- Every claiming event, failed ones included, is written to `ClaimingAuditLog`: when, the method (`ClaimMethod`: `orcid`, `email`, `token`, `admin_merge`, `admin_manual`), the source and resulting person, who started it, the request's address, success and the reason for a failure. A log entry is never changed.
- Claim tokens are stateless: `TimestampSigner` with `CLAIM_TOKEN_SALT` over the profile's key, valid for `CLAIM_TOKEN_MAX_AGE` seconds (default seven days) and spent once the profile is claimed. Nothing in the portal issues one. The same age closes an invitation.

### Records

| Record | Holds |
|---|---|
| `Onboarding` (one per person) | when setting up started and was confirmed (`completed`), steps done and skipped, `route` (`email`, `orcid`), `single_name`, `independent` |
| `Invitation` | a secret token, the profile, the address, who sent it, when, the answer (`joined`, `not-me`, `objected`), the reason (`wrong-credit`, `no-name`, `other`), a note, and whether and by whom it was reviewed |
| `ProfileClaim` | the claimant, the profile and its name and credits as they were, the evidence (`orcid`, `email`, `name`), the comment, the status (`pending`, `approved`, `declined`), who decided, when and their note |
| `OrganizationRequest` | the person, the organisation, the evidence (`email-domain`, `word`), who it goes to (`managers`, `community`, `domain`), position, note, status, who decided and when. One may wait per person and organisation |
| `WithheldProfile` | the withheld person's name, given and family names, other names, biography, links, image, registry data, identifiers and affiliations, and who withheld them |

### The steps

`STEPS` in `fairdm/contrib/onboarding/steps.py` holds the six steps in order. Name and confirm are required. "Where you work" and "Is this you?" cannot be skipped; personal identifiers and about you can. Name, where you work and personal identifiers are the citable parts the home page's setting-up panel lists while they are left (FS-021). A step returns to the step it was opened from only for `?next=confirm` or `?next=profile`. The steps sit in a full-screen frame of their own: the portal's logo, the run of steps above one card that holds the step, and on a narrow screen the step's number and a progress bar. Messages are the portal's own dismissible messages.

### Withholding a name

`Withholding(person).withhold(by)` moves the details into `WithheldProfile`, deletes the identifiers and affiliations and the photo file, clears the rest, and names the profile "Name withheld", so every reader of a person finds the placeholder. Contributions and the email address are untouched. `restore()` copies the details back, but not the photo, and refuses when another profile now holds one of the identifiers. `erase()` empties the kept details and clears the email address for good, and the name can then never be restored. There is no retention period: the details stay until somebody erases them. A withheld profile cannot be joined, merged or taken over by sign-up, duplicate suggestions leave it out, and the registry sync does not write its name back. A claim keeps the name it was made against.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A sign-up with a credited address becomes that profile**, rather than a second account later merged. The profile stays unclaimed, and unchanged to visitors, until the code proves the address.
- **Email claiming needs mandatory verification**, or anyone who knows a credited address could take over a researcher's record. Production refuses to start without it and without a mail server, because an operator whose mail does not work is otherwise pushed to turn verification off. In development, where it can be off, the guard is silent.
- **Names suggest, never claim.** A name match is a suggestion for a person to decide, because names are not unique identifiers.
- **The invitation replaced the one-time claim link.** The portal emails the person itself, the page shows only what anyone can see, and the answer is recorded.
- **A signed-in person linking ORCID never claims another profile.** The unclaimed holder of the iD is left for "Is this you?".
- **Merging keeps the higher access level** where both people are credited on a record, because levels decide rights on a record (FS-008).
- **Only the name is required to finish setting up**, and confirming does not change who can see the profile. "Where you work" and "Is this you?" need an answer rather than a skip.
- **Taking control follows the evidence**: an email at an unmanaged organisation's domain makes the person its owner; otherwise its managers or, when it has none, a community manager decide.
- **A confirmed email is one allauth has verified**, the same reading everywhere evidence is weighed.
- **Withholding moves the details out of the profile** so that every reader is covered at once, keeps every credit, and keeps the details so the decision can be undone (docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md).
- **Claims and merges belong to a named role, not to superusers** (docs/adr/0021-claims-and-merges-belong-to-a-named-role.md). **Only the Community Manager, or a superuser, merges people and sends invitations** (FS-003); `contributors.change_person` alone opens neither. **A person with no name is held at the name step** (docs/adr/0049-a-person-with-no-name-is-held-at-the-name-step.md), and **the steps are a tuple** (docs/adr/0050-the-steps-of-setting-up-are-a-tuple.md).

## Out of scope

- The profile itself, sign-in methods and emails, linking and unlinking ORCID, other identifiers and the Your identity page: FS-004.
- Affiliation rules, ROR lookup, an organisation's people page, managers, ownership and adding an organisation: FS-005.
- The roles and who holds them: FS-003. The legal pages and the organisation picker's markup: FS-002.
- The home page's setting-up panel and its place on the dashboard: FS-021.
- Correcting who is credited on a record after "This isn't me": FS-008.
- A screen to show a withheld name again. Changing metadata a DOI registry already holds. Emailing the outcome of an organisation request.

## Code

- `fairdm/contrib/contributors/adapters.py` (`AccountAdapter`, `SocialAccountAdapter`, `credited_profile`, `profile_to_take_over`)
- `fairdm/contrib/contributors/forms/account.py` (`SignupForm`, `SocialSignupForm`), `forms/person.py` (`SignupExtraForm`, `MergePersonForm`)
- `fairdm/contrib/contributors/signals.py` (`handle_email_confirmed`, `claim_verified_sign_up`)
- `fairdm/contrib/contributors/services/claiming.py` (`claim_via_orcid`, `claim_via_email`, `join_profile`, `claim_via_token`), `merge.py` (`merge_persons`), `matching.py` (`candidates_for`, `name_match`, `find_duplicate_candidates`), `managing.py` (`Managing.route_for`, `take_control`, `approve_request`, `decline_request`), `withholding.py` (`Withholding`)
- `fairdm/contrib/contributors/utils/tokens.py`, `utils/audit.py`, `exceptions.py` (`ClaimingError`)
- `fairdm/contrib/contributors/models.py` (`ClaimMethod`, `ClaimingAuditLog`, `OrganizationRequest`, `WithheldProfile`), `admin.py` (`PersonAdmin` actions, merge page, duplicate suggestions)
- `fairdm/contrib/onboarding/`: `steps.py`, `models.py`, `middleware.py`, `views.py`, `forms.py`, `joining.py`, `invitations.py`, `signals.py`, `organization_views.py`, `organization_forms.py`, `picker.py`, `reviewing.py`, `review_views.py`, `review_forms.py`, `admin.py`, `templates/onboarding/`
- `fairdm/conf/settings/auth.py`, `fairdm/menus.py`
- Docs: `docs/users/set-up-your-profile.md`, `docs/users/explanation/profile-claims.md`, `docs/users/community/review-requests.md`, `docs/framework/reference/onboarding-steps.md`, `profile-claiming.md`, `review-requests.md`, `docs/administrators/reference/claiming-audit-logs.md`, `docs/administrators/guides/legal-documents.md`
