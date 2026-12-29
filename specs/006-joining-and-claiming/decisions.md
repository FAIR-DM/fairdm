# FS-006 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/010-profile-claiming/spec.md (its clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/010-profile-claiming/data-model.md (the design the specification did not hold)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/010-profile-claiming/contracts/services.md (the design the specification did not hold)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/spec.md (its clarifications, except the two about the home page's panel, which FS-021 takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/044-onboarding-steps/decisions.md (the setting-up steps; D6, D7, D13, D20, D21 and D23, about the home page's panel, go to FS-021)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/spec.md (its clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/decisions.md (all of it: the "Where you work" step is where a person adds their affiliations, which FS-005 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/spec.md (its clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/decisions.md (all of it: the step shares the ORCID panel and the identifier rows with the Your identity page, which FS-004 also takes)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/spec.md (the clarifications about taking control and requests to manage)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/decisions.md (the decisions about taking control: D1, D3, D5, D7, D10, D11, D13 to D18; the rest are FS-005's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/048-community-review/spec.md (its clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/048-community-review/decisions.md
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/decisions.md (D15, on where duplicate detection belongs; the rest is FS-004's and FS-005's)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. The D-numbers of "Joining and claiming a profile" are in research.md, where the 2026-02 research wrote its decision records.

## Joining and claiming a profile

The 2026-02 specification's clarifications, the design its data model and service contracts held, and what was settled when the specifications were combined. The decision records D1 to D9 are in research.md under the same topic.

### Clarifications

#### Session 2026-03-30

- Q: US2 Scenario 2 — when `ACCOUNT_EMAIL_VERIFICATION != "mandatory"`, should the system show an admin UI warning or silently not attempt claiming? → A: Silent runtime guard only (Option B); no UI warning; email claiming simply never fires when verification is not mandatory; the guard is in the adapter, with no frontend component
- Q: Banned Person guard — when `Person.is_active=False`, should claiming be blocked entirely or should ORCID be allowed to re-activate? → A: Block claim entirely across all methods (Option A); admin must explicitly lift the ban first; FR-017 added
- Q: Merge permission level — should the merge admin action require a dedicated `merge_person` permission or just standard `change_person` access? → A: Standard `contributors.change_person` permission (Option A); no additional permission needed; keeps configuration simple and consistent with the project's opinionated-defaults principle; the merge action's planned work was updated accordingly

### Settled when the specifications were combined

- **One email path.** The 2026-02 specification described email claiming twice. Its User Story 2 had a portal administrator pre-assign an address to an unclaimed profile, and a person who registered and verified that address was "connected to" the profile, which reads as two accounts joined afterwards. Its User Story 6 and FR-018, added with #812 (Join through allauth: confirm the email with a code, take over a credited profile), say the sign-up *is* the profile: no second person is created, the password is set on the profile, and the code emailed to the address claims it. The later path is the one the code follows (`AccountAdapter.new_user`, `profile_to_take_over`, `handle_email_confirmed`) and the one FS-006 US-3 declares. What User Story 2 said that still holds (email claiming needs mandatory verification, an unverified address claims nothing, only the matching profile is claimed and never one matched by name, the claimed profile keeps its affiliations and credits) is kept in US-1, US-3 and the Behaviour section.
- **"Deactivated", not "banned".** The 2026-02 specification and its clarification called a profile with `is_active=False` "banned". 009 D8 renamed the state "inactive", and FS-006 says "deactivated", as the sign-up and invitation code do. The rule is unchanged: every way of claiming refuses such a profile, and an administrator must reactivate it first.
- **Claiming does not activate.** The 2026-02 User Story 1 said the claimed profile was "activated (`is_active=True`)". An unclaimed profile is already active (`PersonManager.ghost()` and `invited()` both require `is_active=True`), and a deactivated one cannot be claimed at all, so claiming sets `is_claimed` and nothing else a reader sees.

### Design carried from the data model and the service contracts

The 2026-03-30 data model and service contracts held design the specification did not. It is recorded here as it was decided. Where the code now does something else, the closing section says what and why.

- **One new record, and no change to `Person`.** The feature added only the claiming log. `Person` already carried `is_claimed` (a stored field), a unique and nullable `email` so a profile with no account can exist, `is_active`, the manager methods `claimed()`, `unclaimed()`, `ghost()` and `invited()`, and `create_unclaimed(first_name, last_name)`.
- **The claiming log is immutable.** `ClaimingAuditLog` holds `timestamp` (set on creation), `method`, `source_person`, `target_person` and `initiated_by` (each kept as empty when that person is deleted), `ip_address`, `success`, `failure_reason` (empty by default) and `details`, a JSON object for what each method adds (the ORCID iD for an ORCID claim, for example). `save()` refuses to update a row that exists. The manager offers `for_person(pk)` (the person as source or target), `failures()`, `by_method(method)` and `recent(days=30)`. The methods are `orcid`, `email`, `token`, `admin_merge` and `admin_manual`.
- **Expected failures raise `ClaimingError`** (`fairdm/contrib/contributors/exceptions.py`): a deactivated profile, a profile already claimed, and a token that is tampered with or expired. A programmer's mistake was to stay a `ValueError`, so merging a person into themself raised `ValueError`.
- **Claim tokens are stateless.** A token is `TimestampSigner(salt=CLAIM_TOKEN_SALT).sign(str(person.pk))`. Nothing is stored. Its age is checked against `CLAIM_TOKEN_MAX_AGE` (seven days by default), it stops working once the profile is claimed, and changing `CLAIM_TOKEN_SALT` invalidates every token outstanding. These are the only two claiming settings: every way of claiming is on, with no switch for each. `generate_claim_token(person)` and `validate_claim_token(token)` live in `fairdm/contrib/contributors/utils/tokens.py`. The design had `validate_claim_token` return `None` for a bad token, and `claim_via_token` turn that into `ClaimingError`.
- **The services' contracts.** `claim_via_orcid(person, sociallogin)` marks the profile claimed, connects the social account to it and logs `orcid`. `claim_via_email(person)` claims after the address is verified, logs `email`, and returns without doing anything when verification is not mandatory. `claim_via_token(token, user)` claims for a signed-in person: a fresh account became the profile, and an account with a profile of its own had the profile merged into it. `merge_persons(keep, discard)`, in one transaction, moves contributions (folding a duplicate on the same record into one), identifiers, affiliations (folding a duplicate), allauth email addresses and social accounts and stored object permissions, fills blank fields on the kept person from the discarded one (first and last name, website, biography and image; `is_active` and `is_claimed` are left to the calling service), deletes the discarded person, ends their sessions and logs `admin_merge`. Its helpers are `_reassign_contributions`, `_reassign_identifiers`, `_reassign_affiliations`, `_reassign_allauth_records`, `_transfer_permissions`, `_invalidate_sessions` and `_merge_profile_fields`. `log_claiming_event(method, source, target, ...)` in `utils/audit.py` writes the log.
- **Ending sessions assumes database sessions.** `_invalidate_sessions` decodes every row of Django's session table and deletes those of the discarded person. A portal that keeps sessions in a cache needs its own way and overrides the helper.
- **Duplicate suggestions are computed when the page opens.** `find_duplicate_candidates(person, threshold)` in `services/matching.py` returns `{"person", "score"}` dicts and stores nothing. It brought in `rapidfuzz`.
- **Claiming is not offered through the REST API**, for security, even where the API is installed.
- **The claim link's addresses.** `GET /claim/<token>/` claimed for a signed-in person, and stored the token in the session and sent anyone else to sign up or sign in. `POST /claim/<token>/confirm/` confirmed it, checking the token again on the post. Both took CSRF protection and carried no personal data in the address.
- **The administration.** "Send an invitation to the selected people" records an `Invitation` and emails its link for each selected profile, refusing a claimed or deactivated one or one with no address. The merge page is at `/admin/contributors/person/<pk>/merge/`: the administrator chooses the person to keep, sees what will move, confirms, and sees the result. Duplicate suggestions show on an unclaimed person's change page with their scores, and offered a token or a merge from each suggestion. Both actions need `contributors.change_person`.
- **The states of a profile.** A profile created by `create_unclaimed` with no email is a *ghost*; given an email it is *invited*; both are unclaimed and active. ORCID, a verified email or a token make it *claimed*. A merge is separate: a registered person B and an unclaimed person A found to be the same, with A merged into B. The design said privacy settings returned to their defaults on claiming, and drew a revoked state for tokens.

## Setting up a profile in steps

D6, D7, D13, D20, D21 and D23, about the home page's setting-up panel, and the two clarifications about where the panel goes and what it lists, are in FS-021's decisions. research.md and planning-notes.md refer to D6 and D13 there.

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`, and is open to veto at the specification review.

### Clarifications

#### Session 2026-12-01

- Q: Which accounts are held at the name step? → A: A signed-in account whose public name is
  empty, and an account that has started setting up and not yet saved the name step. A superuser
  is never held. An account that had a name before this feature and never opens the steps is
  never held and never shown the home page panel.
- Q: What does confirming require? → A: Only the name. The issue says every other step can be
  skipped, so a step the person never opened does not stop them confirming.
- Q: Does confirming change who can see the profile? → A: No. It ends setting up and nothing
  else. The profile's visibility is what it was.
- Q: What happens to links stored before this feature that do not start with `https://`, or to
  more than three stored links? → A: The about you step shows every stored link. A link that is
  not an `https://` address is refused on saving until the person changes or removes it. A
  profile already holding more than three links keeps them all, but no link can be added past the
  third.
  The profile edit forms, for a person and for an organization, take the same rule: `https://`
  only and at most three links, with more already stored kept. The organization's website counts
  among its links, and the same refusal message is shown wherever a link is typed.

### D0. The reading of the issue this specification is written from
**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** A person who has joined is taken through the steps of setting up a profile in a
full-screen frame. This feature builds the frame, the name, about you and confirm steps, the hold
at the name step, finishing later, and the home page panel of what is left. The other three steps
(where you work, personal identifiers, "Is this you?") are filled in by their own issues (785, 786,
790). New: a person who has joined can give their name in parts, describe themselves and confirm
their profile in one guided run, and pick it up from the home page; a portal developer can replace
the new home page panel like any other.

**Why.** It is the issue's own list, the prototype's feature 2, and the build order agreed on
2026-12-01 in the prototype's hand-over.

**ADR:** none — a reading of the issue for this feature, nothing downstream inherits it

### D1. Steps whose work is not yet delivered are not listed
**Ambiguity.** The issue says six steps, but three belong to later work and the build order puts
this feature first.

**Chosen.** The order of all six is fixed now. A step is listed and counted only once its own work
is installed, so this feature alone shows three steps.

**Why.** A placeholder step would be a screen neither the prototype nor `main` has. Listing only
delivered steps needs none, and each later piece goes in at its fixed place.

**ADR:** none — follows from the tuple of steps recorded in the ADR on that tuple

### D2. Who is held at the name step
**Ambiguity.** The prototype holds only accounts that have a setting-up record. The issue says "an
account with no name yet".

**Chosen.** A signed-in account with an empty public name, or one that has started setting up and
not saved the name step. Superusers are never held. Accounts with a name that never open the steps
are untouched.

**Why.** On `main` an email sign-up gets no name at all (allauth's form asks for none and
`Person.save` builds the name from empty parts), so the issue's reading catches exactly the
accounts that cannot be credited. `createsuperuser` makes nameless accounts too, and holding an
operator would get in the way of running the portal. The prototype exempts them as well.

**ADR:** docs/adr/0049-a-person-with-no-name-is-held-at-the-name-step.md

### D3. Starting setting up before joining sends people there
**Ambiguity.** Sending a new account to the steps on sign-up belongs to issue 789, which depends on
this feature.

**Chosen.** Until 789 is delivered, setting up starts the first time a person opens a step or is
held at the name step.

**Why.** Keeps this feature usable on its own without taking 789's adapter work.

**ADR:** none — local to this feature's start of setting up

### D4. Confirming needs only the name
**Ambiguity.** The prototype's confirm step refuses while where you work or "Is this you?" is
neither done nor skipped.

**Chosen.** Confirming needs only the name.

**Why.** The issue says only the name is required and every other step can be skipped. A step the
person never opened is no different from one they skipped.

**ADR:** none — local to this feature's confirm step

### D5. Confirming does not change visibility
**Chosen.** Confirming records setting up as finished and nothing else.

**Why.** The prototype's success message says the profile "is live" but its code changes nothing
about visibility. Changing visibility would be a new rule nobody agreed.

**ADR:** none — a statement that nothing changes, so there is nothing to inherit

### D8. Links stored before this feature
**Chosen.** About you shows every stored link. A link that is not `https://` is refused on saving
until changed or removed. More than three stored links are all kept, and none can be added past
the third.

**Why.** The profile edit page on `main` accepts `http://` and any number of links. Dropping a
stored link silently would lose data the person did not remove, and the issue's rule is that a
link is an `https://` address.

**ADR:** none — local to how stored links are shown on one step

### D9. No menu entries for the steps
**Chosen.** The steps get no menu entry. The way back is the home page panel.

**Why.** The prototype adds none for them: its menu entries are for managing an organisation,
reviewing requests and "Your identity", which belong to issues 787, 788 and 786.

**ADR:** none — a choice not to add something

### D10. The profile edit page is not changed
**Chosen.** Its rules for links and other names stay as they are.

**Why.** Not asked for, and outside the issue. The difference between the two (one accepts
`http://`) is noted as an open risk.

**ADR:** none — a choice not to change a page

### D11. The steps this feature delivers are a tuple, in the agreed order
**Ambiguity.** The run of steps lists all six in a fixed order, but three steps belong to other
work and must not be listed until they are delivered.

**Chosen.** `STEPS` is a tuple of the three steps this feature delivers (your name, about you,
confirm). The developer reference states the agreed order of all six. The feature that delivers
each of the others adds its step to the tuple at its place in that order.

**Why.** Nothing then names a step by position, and a missing step needs no placeholder. A
registration mechanism for three entries, with no second user of it in main yet, would be more
machinery than a tuple the next feature edits.

**ADR:** docs/adr/0050-the-steps-of-setting-up-are-a-tuple.md

### D12. The record keeps only what this feature needs
**Chosen.** `Onboarding` holds the person, when setting up started and was confirmed, the steps
done, the steps skipped and whether the person has only one name. The prototype's route, "no
organisation" and "finish later" fields are left out.

**Why.** The route is recorded by the sign-up work (issue 789), "no organisation" belongs to the
organisations step (issue 785), and finishing later is a redirect that changes nothing about the
person's progress.

**ADR:** none — the record's fields are a model detail of this feature

### D14. Confirming sets one timestamp
**Chosen.** Confirming sets `completed` and nothing else. The confirm step is not recorded as
"done" separately, and what is left on the home page reads `completed`.

**Why.** There is one fact, when the person confirmed. A second flag for the same fact can drift.

**ADR:** none — a field of one model

### D15. A step returns to confirm by a fixed value
**Chosen.** "Change" opens the step with `?next=confirm`. Any other value is ignored. The step
saves and goes to the confirm step instead of the next step.

**Why.** An open redirect is not wanted and the only place a person can come back to is the
confirm step.

**ADR:** none — local to the steps' own return address

### D16. The message on confirming says setting up is finished
**Chosen.** The success message says that setting up is finished. It does not say the profile is
"live".

**Why.** Confirming changes nothing about who can see the profile (D5), and a message that said
otherwise would be wrong.

**ADR:** none — wording of one message

### D17. "Has a name" means the name step is saved
**Ambiguity.** The hold keeps an account at the name step when its public name is empty, and also
when it has started setting up and not saved the name step, even if a public name is stored. Finish
later, Sign out, which steps open and confirming all say "once the person has a name".

**Chosen.** "Has a name" means the public name is not empty and the name step is saved: the
opposite of being held. A named account that opens the steps by their address is held and offered
Sign out until it saves the name step, which opens filled and needs one Continue. Finish later and
every later step are offered once it has.

**Why.** One rule for who is held and who may leave, so Finish later never sends a person to a
page the hold sends straight back. The consequence, that a state-changing record is made on a GET
of a step address, follows from the approved clarification that opening the steps starts setting
up. It is recorded here for veto.

**ADR:** docs/adr/0049-a-person-with-no-name-is-held-at-the-name-step.md

### D18. The name step's tests are updated where the about step changes what they assert
**Decision.** Two tests written for the name step alone now describe two steps. After saving the
name the person goes to the about step, not the home page, and the run has two steps, so the
name step's number is 1 of 2 and one step after it cannot open without a name. The home page is
still where the last step goes.

**Why.** The name step was the last step when those tests were written. Adding the about step to
`STEPS` changes the answer, not the rule.

**Revisit if.** A step is added between the name and the about step.

**ADR:** none — a test update that follows from adding a step

### D19. The name and about steps' tests are updated where the confirm step changes what they assert
**Decision.** The about step goes on to the confirm step, not the home page, and the run holds
three steps, so the name step is 1 of 3, the about step is 2 of 3, and without a name two steps
after the name step cannot open. Four tests written for a two-step run and updated: the two that
asserted the home page after saving or skipping the about step, the step numbers, and the
openable steps of the run.

**Why.** The confirm step is now in `STEPS`, so it is the step after the last one. The rule did
not change, the answer to it did.

**Revisit if.** A step is added after the confirm step.

**ADR:** none — a test update that follows from adding a step

### D22. The links list opens with one empty row only when none is stored, and the name step draws the public name last
**Decision.** The links formset is built with `extra=1` when no link is stored and `extra=0`
otherwise, so the about step opens with one empty row only for a person with no links, as the
prototype's does. `max_num` stays the larger of three and the
number stored and `validate_max` stays on, so a row can be added only while the total stays
within the most rows. On the name step the public name is drawn by a second crispy helper
(`public_name_helper`, with no form tag and no second form token) after the explanation and the
live preview, so the order is the prototype's.

**Why.** A person sees an address field ready to fill instead of having to find "Add a link"
first, and the screens read as the prototype's. A saved empty row stores nothing, because a row
with no address is dropped when the links are collected.

**Revisit if.** An empty row is found to count towards the maximum when a person has three
stored links.

**ADR:** none — local to the about and name steps

The `https://` before each address is drawn by `PrependedText` in the link form's helper layout.
django-mvp draws a row whose helper sets a layout through that layout, stacked, with the row's
remove control above it.

## The "Where you work" step

Each decision below was made while specifying, from the issue, the prototype on the
`prototype-onboarding` branch and the code on `main`, and is open to veto at the specification
review.

### Clarifications

#### Session 2026-12-01

- Q: Who counts as an organization's managers? → A: Its owner and administrators whose
  affiliation has not ended, other than the person adding the affiliation. Recorded in
  `decisions.md` D2.
- Q: Which domains does a confirmed email have to match? → A: The domains ROR lists for the
  organization, matched exactly or as a subdomain. An organization with no ROR ID has none of its
  own and takes those of the organization it is part of, if any. Recorded in `decisions.md` D3.
- Q: Does a pending affiliation appear in the person's own list? → A: Yes. The person sees every
  affiliation they have added, so they can end or remove it. Everywhere else it is absent until a
  manager confirms it, as on `main`. Recorded in `decisions.md` D4.
- Q: May the owner of an organization end or remove their own affiliation to it? → A: No. On
  `main` an ended owner affiliation confers no ownership, so either would leave the page with
  nobody to hand it on. The person is told to hand the organization on first. Recorded in
  `decisions.md` D5.
- Q: What happens to the primary affiliation when the person ends it? → A: It stops being primary,
  and no other is made primary in its place. The person chooses a new one from the menu. Recorded
  in `decisions.md` D6.
- Q: Marking an affiliation ended asks for no date. What is recorded? → A: The current year as
  Until. Recorded in `decisions.md` D7.
- Q: Where is the department kept? → A: With the affiliation, for that person and organization
  only. It is not an organization in the portal. Recorded in `decisions.md` D8.
- Q: How does a person reach the step after setting up? → A: Their editing page says where their
  organizations are managed and links to the step, as it already does for email and sign-ins. This
  changes the last sentence of specification 020's FR-010. Recorded in `decisions.md` D9.

### D0. The reading of the issue this specification is written from
**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** A signed-in person gains a way to record the organizations they work at, and to keep
that list current: add one from their ORCID record, the portal, ROR or by name, with a department,
partial dates and whether it is primary, and make one primary, mark one ended or remove one. It is
the "Where you work" step of setting up a profile (FS-006), which stays open afterwards.
There is no developer story: the shared picker and the service that adds an organization and makes
its owner are tasks of this feature, reused by FS-005.

**Why.** It is the issue's own list and prototype feature 4. On `main` nobody can say where they
work themselves: the editing page leaves affiliations out and Request to join is disabled.

**ADR:** none — local to this feature, nothing downstream inherits it

### D1. Two stories, adding and keeping up to date
**Ambiguity.** The title names three actions, and the issue also covers confirming an affiliation
and the ORCID suggestions.

**Chosen.** Two stories: adding an organization, and keeping the list up to date (primary, end,
remove). ORCID suggestions, ROR results, adding by name, the confirmation rule and saying "no
organization" are scenarios of adding.

**Why.** A person sets out either to add where they work or to correct what is there. Everything
else is a variant or safeguard of one of those.

**ADR:** none — local to this feature, nothing downstream inherits it

### D2. An organization's managers are its current owner and administrators
**Ambiguity.** The issue says an affiliation "waits for its managers" without defining them.

**Chosen.** People with an owner or administrator affiliation to it that has not ended, other than
the person adding.

**Why.** CONTEXT.md's profile maintainer for an organization is its owner and administrators with
a current affiliation. `AffiliationForm` on `main` counts owners and administrators without
looking at the end date. The current-only reading is chosen because an ended owner confers no
rights on `main` and could never decide the request.

**ADR:** none — local to this feature, nothing downstream inherits it

### D3. The email domains come from ROR, and a part takes its parent's
**Ambiguity.** "A confirmed email at the organization's domain" does not say where the domains
come from, nor what an organization without a ROR ID uses.

**Chosen.** ROR's domain list for the organization, matching the email's host exactly or as a
subdomain. An organization without a ROR ID uses its parent's, when it has one. The email must be
confirmed in allauth.

**Why.** The issue names ROR's domain list. The prototype's `domains_of` takes the parent's for a
research group, which is how a group inside a university would be confirmed.

**ADR:** none — local to this feature, nothing downstream inherits it

### D4. The person sees their pending affiliations in their own list
**Ambiguity.** The issue says an affiliation "is listed at once" or waits, without saying where.

**Chosen.** The person's own list on the step shows every affiliation they have, pending or not.
Everywhere else (the organization's people, the person's primary affiliation, credits) a pending
one is absent until confirmed, as `main` already does.

**Why.** The prototype's list shows every affiliation, and a person must be able to end or remove a
request they made. `main` already leaves pending affiliations out of every page a reader sees.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5. An owner cannot end or remove their own affiliation
**Ambiguity.** The prototype refuses removing an owner affiliation but lets an owner mark it ended.

**Chosen.** Both are refused with a message to hand the organization on first.

**Why.** On `main` an ended owner affiliation confers no ownership
(`AffiliationQuerySet.owners`), so ending it would leave the organization with no owner, exactly
what refusing removal prevents. Handing on is FS-005's.

**ADR:** none — local to this feature, nothing downstream inherits it

### D6. Ending the primary affiliation leaves the person with none
**Ambiguity.** The prototype clears primary on the ended affiliation and picks no replacement.

**Chosen.** The same. The person makes another one primary from its menu.

**Why.** Guessing which of several current organizations is primary would put a wrong one into new
credits silently. Only when a person with no current affiliation adds one is it made primary
without asking, as the prototype does.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7. Marking an affiliation ended records the current year
**Ambiguity.** The menu action asks for no date.

**Chosen.** Until becomes the current year, as the prototype does.

**Why.** A year is a valid partial date and is what most people would give. Asking for a date
would add a form to a one-click action the prototype does not have.

**ADR:** none — local to this feature, nothing downstream inherits it

### D8. The department is kept with the affiliation
**Ambiguity.** The prototype stores the department in the person's settings, keyed by
organization, which no other part of the portal reads.

**Chosen.** The specification requires only that it is kept with that person's affiliation to that
organization. How it is stored is for the plan.

**Why.** It belongs to the affiliation, and an organization made for each department would fill the
portal with near-duplicates.

**ADR:** none — local to this feature, nothing downstream inherits it

### D9. After setting up, the editing page leads to the step
**Ambiguity.** The issue says "during setting up and afterwards". The prototype keeps the step open
after setting up, but after the confirm page is done nothing links to it.

**Chosen.** The person's editing page, which already tells them where email and sign-ins are
managed, also says where their organizations are managed and links to the step. The step reached
from there returns to the editing page. Specification 020 FR-010's last sentence is updated in the
build to name organizations alongside email and sign-ins.

**Why.** It uses a page that exists on `main` and a notice it already carries, so no new page or
menu entry is drawn. A menu entry is left outside the feature.

**ADR:** none — local to this feature, nothing downstream inherits it

### D10. "No organization" answers the step while setting up
**Ambiguity.** The issue does not mention it. The prototype offers "I'm not affiliated with an
organisation" when the person has none, and refuses Continue with neither.

**Chosen.** As the prototype. Adding an organization later clears the answer. How the confirm page
and the home page's list read the answer is FS-006's and FS-021's.

**Why.** Independent researchers exist, and without the choice they could not finish the step.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11. ORCID suggestions start the details with what the record holds
**Ambiguity.** The prototype's faked ORCID records give start and end dates and a department. The
ORCID reader on `main` gives the name, ROR ID, whether it is current and the end year.

**Chosen.** The details start with whatever dates and department the ORCID record holds. Reading
the start date and department as well is part of the build.

**Why.** ORCID records employments with partial dates and a department, which is why the dates are
partial here. Retyping them would defeat the point of offering the record.

**ADR:** none — local to this feature, nothing downstream inherits it

### D12. Adding an organization the person already has is refused
**Ambiguity.** D7 said a person could make an ended date more precise by adding the organization
again, but the picker never offers an organization the person already has (FR-001), so no route on
the step did it, and a repeat add would also have been a second way to end an owner affiliation.

**Chosen.** D7 no longer says it. A request to add an organization the person already has is
refused and changes nothing. A person who wants a more precise date removes the affiliation and
adds the organization again, which the picker offers once it is gone.

**Why.** The review found that an update on a repeat add needed its own owner guard and
served a route nobody could reach. Refusing the repeat removes the code and the hole, and the
person can do everything they could do before.

**ADR:** none — local to this feature, nothing downstream inherits it

### D13. The review's other findings, answered
- The affiliation changes are one `Affiliating` class shaped like `Crediting`, with `managers()` on
  `AffiliationQuerySet` and `domains()` on `Organization`, because the constitution puts functions
  that share a subject on a class.
- A ROR pick is added with `Ror().profile(Ror().fetch(...))`, never a second function, and the
  posted ID is always fetched, so only ROR's own details reach a new organization.
- `Ror.profile` makes the organization through `RORTransform().import_data`, which also keeps its
  aliases and acronyms, so a search by another name finds it.
- Only an organization with no ROR ID takes its parent's domains. When ROR cannot be asked, no
  domains are stored and the affiliation is decided on the managers alone.
- The picker counts the search against the person's limit before asking ROR, reads the ORCID iD
  through `Orcid().identifier_in`, and carries an ORCID row's dates and department into the form.
- The step's tests are a class in `test_views.py`, and `theirs_label` and the ROR city and country
  are not built because nothing uses them.

**ADR:** none — local to this feature, nothing downstream inherits it

### D14. Choices made building the service
- **Decision.** `end`, `remove` and `make_primary` refuse an affiliation that is not the person's.
  `create_organization` makes the owner affiliation without marking it primary. `Organization.domains()`
  treats a stored record as held when `synced_data` has a `domains` key, so a record listing none is not
  asked for again.
- **Why.** A view passes an affiliation it found by number, so the service checks whose it is once rather
  than every caller. The plan gives primary rules for `affiliate` only, so the owner row follows the plan
  literally and a person makes it primary with `make_primary`. A ROR record always carries `domains`, so
  the key tells a fetched record from an empty one.
- **Revisit if.** The step wants a new organization to become the first primary one without a second call.

**ADR:** none — local to this feature, nothing downstream inherits it

### D15. An organization added by name cannot start with an Until
**Ambiguity.** The details of a new organization ask for Since and Until, and the person becomes
its owner. An owner affiliation that has ended confers no ownership on `main`, so an Until would
leave the new organization with no owner, which D5 refuses for an existing one.

**Chosen.** Adding a new organization by name with an Until is refused, and the form shows the
refusal on Until, telling the person to leave it empty because they look after the organization
they add.

**Why.** It is D5's rule applied at the one other place an owner affiliation is made.

**ADR:** none — local to this feature, nothing downstream inherits it

## The "Personal identifiers" step

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`. They are the places most likely to need a different answer.

### Clarifications

#### Session 2026-12-01

- Q: Where does the list of identifier types offered to a person come from, since the published
  person collection has no ISNI? → A: From the portal's own code, which names ResearcherID and ISNI
  as the types a person may give beside their ORCID iD. Recorded in `decisions.md` D1.
- Q: What happens when a signed-in person links an ORCID iD that an unclaimed profile already
  holds? → A: The ORCID account is linked to the person's own account and nothing is claimed. The
  iD stays on the unclaimed profile, which "Is this you?" offers once it is delivered. Recorded in
  `decisions.md` D2.
- Q: What happens when the ORCID iD is held by a claimed profile, or the ORCID account is already
  linked to another account? → A: Linking is refused with a message, and nothing changes. Recorded
  in `decisions.md` D3.
- Q: What happens to an ORCID iD already on the person's profile that they never proved, such as
  one an administrator or an import wrote? → A: Linking the same iD proves it. Linking a different
  one replaces it. Until they link, the step shows the iD as not linked. Recorded in
  `decisions.md` D4.
- Q: Does unlinking ORCID take the iD off the profile? → A: Yes. The profile carries an ORCID iD the
  person has proved, and no other. Recorded in `decisions.md` D5.
- Q: How is an ISNI stored, given it is often written in groups of four? → A: Without spaces, as
  the portal's identifier filter already expects. A value typed with spaces is accepted, and an
  ISNI another profile holds is found whichever way either was written. Recorded in
  `decisions.md` D6.
- Q: Does saving the identifier rows touch identifiers of other types the profile holds? → A: No.
  Only ResearcherID and ISNI are changed by the rows. Recorded in `decisions.md` D7.
- Q: What does the step show on a portal with no ORCID application configured? → A: It says ORCID
  cannot be linked on this portal and offers no sign-in, and the other identifiers work as usual.
  Recorded in `decisions.md` D8.
- Q: When does the step count as answered? → A: When the person continues, whether or not they
  linked or added anything. Skipping records it as skipped, as FS-006 sets out. The home
  page's list keeps linking an ORCID iD as left until one is linked. Recorded in `decisions.md` D9.

- Q: What happens when a person who has an ORCID account linked connects a second one with another
  iD? → A: Connecting it is refused with a message, and nothing changes. Recorded in
  `decisions.md` D16.

### The reading of the issue
A signed-in person can link their ORCID iD by signing in to ORCID, and add, change or remove a
ResearcherID or an ISNI on their own profile, both during setting up and afterwards on a new Your
identity page in the Account Center, which also shows how they sign in and their email addresses.
On `main` a person cannot give their own identifiers at all, and connecting ORCID after joining
leaves the iD off their profile, so this is a new way for a person to work with the site.

Taken as confirmed, with these assumptions:

- The confirm step's ORCID iD and other identifiers rows, and linking an ORCID iD in the home
  page's list of what is left, come with this feature, as specification 044 leaves them to it.
- The prototype's notice on Your identity about profiles credited to the person's ORCID iD or
  emails comes with "Is this you?", which it leads to.
- Your identity's note on which organization an email shows a person works at uses specification
  045's domain rule, which is built before this feature.

### D1: ISNI is offered from the portal's own code
The issue says ISNI joins the person identifier types. The person collection is published in the
vocabularies repository, and this build changes no other repository, so the published collection
still lists only ORCID iD and ResearcherID. The portal names the types it offers a person beside
the ORCID iD (ResearcherID and ISNI) in its own code, next to the vocabulary constants. ISNI is
already a concept of the identifier types vocabulary and a member of its contributor collection,
which is the collection a contributor identifier's type is limited to, so storing it needs no
vocabulary change. Adding ISNI to the published person collection is left as a later decision for
the maintainer.

**ADR:** none — local to this feature, nothing downstream inherits it

### D2: Linking from a signed-in account never claims another profile
On `main`, `SocialAccountAdapter.pre_social_login` claims an unclaimed profile holding the ORCID iD
on every ORCID sign-in, including a signed-in person connecting ORCID. That would claim a profile
the person never chose and connect ORCID to it. For a connect, the adapter leaves the unclaimed
profile alone and links the account to the person. The iD stays on the unclaimed profile, because
an identifier value is unique and the profile is evidence for "Is this you?", which offers it and
moves the identifier across when the person joins it. The prototype never reached this path,
because its ORCID sign-in used allauth's test provider, which the adapter does not treat as ORCID.

**ADR:** none — local to this feature, nothing downstream inherits it

### D3: An iD held by a claimed profile refuses the link
A claimed profile holding the iD belongs to someone with an account, and the identifier cannot be
on two profiles. Linking the account anyway would show the iD as linked on a profile that does
not carry it. The link is refused with a message, and the person is left to contact the portal's
staff. Allauth already refuses an ORCID account linked to another account.

**ADR:** none — local to this feature, nothing downstream inherits it

### D4: An unproved ORCID iD is replaced by a proved one
An administrator or an import can write an ORCID iD on a profile. The step shows the iD as linked
only when it was proved by signing in, as the prototype does. Linking the same iD keeps the
identifier, and linking a different one replaces it, since a profile holds one identifier of each
type and the proved one is the person's.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5: Unlinking takes the iD off the profile
The pages say the ORCID iD is linked by signing in, never typed. Keeping it on the profile after the
account is unlinked would leave an iD no one can show was proved, and the pages would say it is
not linked while credits still carried it. Unlinking removes it. Allauth's own refusal to unlink
the only way to sign in still applies.

**ADR:** none — local to this feature, nothing downstream inherits it

### D6: ISNI is stored without spaces
The portal's identifier filter on `main` says an ISNI is stored without the spaces between its
groups. A value typed either way is accepted and stored without spaces, and the check for a value
another profile holds compares without spaces, so the same ISNI can never be stored twice in two
spellings. ResearcherID and ISNI letters are stored in upper case.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7: Saving the rows changes only ResearcherID and ISNI
A profile can hold identifiers of other types, written by an administrator or an import. The rows
offer only ResearcherID and ISNI, and saving them changes only those two, as the prototype does.

**ADR:** none — local to this feature, nothing downstream inherits it

### D8: No ORCID application, no sign-in
On `main` the ORCID sign-in addresses answer 404 when no application is configured. A button that
leads to a 404 is worse than none, so the step and Your identity say ORCID cannot be linked on this
portal. The other identifiers work as usual.

**ADR:** none — local to this feature, nothing downstream inherits it

### D9: The step counts as answered when the person continues
Only the name is required in setting up. Continuing from this step answers it, whether or not
anything was linked or added. The home page's list keeps linking an ORCID iD as left until one is
linked, as the prototype's list does, because the iD is what makes a person citable without doubt.

**ADR:** none — local to this feature, nothing downstream inherits it

### D10: Three stories
Linking an ORCID iD and giving other identifiers are two things a person sets out to do, proved in
different ways (signing in to ORCID against typing a value). Looking over how one signs in and the
emails one holds is a third. Developers gain nothing new to configure: other sign-in providers are
allauth settings that already exist, so there is no developer story.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11: The identifier rows are a form of their own, not the existing UserIdentifierForm
`UserIdentifierForm` on `main` is a model form over the person collection and no view uses it. It
would offer the ORCID iD as a typed type, which this feature forbids. Whether the build adapts it or
replaces it is the plan's call. The behaviour required is FR-010 to FR-014.

**ADR:** none — local to this feature, nothing downstream inherits it

### D12: The ways to sign in and the emails are `c-list` rows, not `c-contributor.row`
`c-contributor.row` draws a contributor's avatar and name. A sign-in method and an email address are
not contributors, so Your identity draws them with `c-list` and a small Cotton component for the
row's name, meta line and action. The prototype's `ob-row` is not ported.

**ADR:** none — local to this feature, nothing downstream inherits it

### D13: One rule says which organizations an email address is at
`Affiliating.has_confirmed_email_at` compares an address's host with an organization's domains.
Your identity needs the same comparison for each address it lists. The comparison moves into one method,
`Organization.has_email_at(address)`, and `has_confirmed_email_at` calls it, so the two cannot
drift apart. FS-005's behaviour does not change.

**ADR:** none — local to this feature, nothing downstream inherits it

### D14: Reaching the step again
The step honours `?next=confirm` and `?next=profile` as every step does. A person who has finished
setting up and saves the step returns to their editing page, as the where-you-work step does.

**ADR:** none — local to this feature, nothing downstream inherits it

### D15: Linking an iD an unclaimed profile holds leaves the person's own iD alone
D2 leaves the iD on the unclaimed profile, so it cannot also go on the person's. The account is
linked, and an unproved ORCID iD of a different value the person's profile already holds is left as
it is until "Is this you?" resolves the unclaimed profile. The step shows the iD as not linked,
since the profile does not hold the linked account's iD (FR-008).

**ADR:** none — local to this feature, nothing downstream inherits it

### D16: A second ORCID account of another iD is refused
A person can reach the connect again from the connections page while an ORCID account is linked.
A second account with a different iD would leave two proofs and no rule for which the profile
holds. Connecting it is refused with a message, and the person unlinks the first on the
connections page. The same iD again is allowed and links nothing new. Spec.md carries this as a
clarification.

**ADR:** none — local to this feature, nothing downstream inherits it

### D17: The ORCID panel is two components, and its tests sit in their own file
Cotton components are never included with `{% include %}`, and the panel's card and plain forms
differ only in their wrapper. The wrapper is `c-onboarding.orcid-panel` and the inside is
`c-onboarding.orcid-body`, which both draw. The prototype's `ob-why--plain` has no rule in its
stylesheet, so the card's explanation uses `ob-why` alone. The new step's tests are in
`tests/test_contrib/test_onboarding/test_identifiers.py` rather than `test_views.py`, so the
shared test files change only where step numbers moved.

**Revisit if:** a design for the identity page needs the card's explanation to look different.

**ADR:** none — local to this feature, nothing downstream inherits it

## Taking control of an organisation

D2, D4, D6, D8, D9, D12, D19 and D20, about an organisation's members and managers and adding an organisation, and the two clarifications about who makes managers and what declining a member does, are in FS-005's decisions. research.md refers to D2 and D12 there.

Each entry is a place where the issue and the prototype left a choice open, the reading taken, and
why it holds.

### Clarifications

#### Session 2026-12-01

- Q: What does "manager" mean against the existing vocabulary? → A: A manager of an organization
  is its owner or one of its administrators with a current affiliation, the people
  `Organization.is_managed_by()` already answers for. "Make a manager" makes a member an
  administrator. No new membership type is added.
- Q: Who becomes the owner when a request is approved or a page is taken over by email? → A: The
  person becomes the owner when the organization has no owner, and an administrator otherwise. A
  person who takes control by email always becomes the owner, because that route is open only when
  nobody manages the organization.
- Q: How does the person who asked learn the answer? → A: Their requests and the outcome of each
  are listed on the page where they manage organizations. Emailing the outcome is outside this
  feature.
- Q: Who decides a request to manage an organization nobody manages? → A: A community manager. The
  request is recorded and waits here. The page where a community manager reviews it belongs to
  "Review profile claims, organisation requests and invitation answers"
  (https://github.com/FAIR-DM/fairdm/issues/788).

### D1. "Manager" is the owner or an administrator
The issue and the prototype say "manager". The glossary (CONTEXT.md) names the affiliation types
owner and administrator, and `Organization.is_managed_by()` already answers "owner or administrator
with a current affiliation". The spec uses "manager" for that pair and adds no membership type.
"Make a manager" sets the affiliation type to administrator. The glossary should gain the word
"manager" with this meaning when the feature is built.

**ADR:** none — local to this feature, nothing downstream inherits it

### D3. Owner or administrator on approval
The prototype's `approve_request` makes the person owner when the organization has none and
administrator otherwise. Taking control by email is open only when nobody manages the organization,
so it always makes an owner. Kept as the prototype has it.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5. No email when a request is decided
The prototype promises an email but sends none, and no prototype screen or existing page covers it.
The outcome shows in the person's list of requests. Emailing it is left out and named under the
spec's boundary.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7. Requests waiting for a community manager are recorded, not decided, here
The issue sends them to a community manager. The page where a community manager decides them is
https://github.com/FAIR-DM/fairdm/issues/788's. This feature records the request and shows it as
waiting.

**ADR:** none — local to this feature, nothing downstream inherits it

### D10. No developer story
Everything here is something a person does on the site. There is no setting or extension point a
developer configures, so the spec has three site-user stories and none for a developer.

**ADR:** none — local to this feature, nothing downstream inherits it

### D11. Where each part lives
**Ambiguity.** The planning notes ask where the prototype's organization pages land.

**Chosen.** The model and the service that changes who manages an organization are in
`fairdm.contrib.contributors`, beside `Affiliating`, because they are about organizations and their
affiliations. The pages, their addresses and the picker's other use are in `fairdm.contrib.onboarding`,
because the picker and the page frame are there and the community review (FS-006) sits beside them.
The Manage menu on an organization's page links to the people page by name, as the contributors
app already links to the setting-up steps.

**Why.** Contributors cannot import onboarding, and onboarding already imports contributors.

**ADR:** none — local to this feature, nothing downstream inherits it

### D13. A picked row leads on by an htmx redirect
**Ambiguity.** The picker's rows are buttons that fetch a fragment and swap it in. The manage page
needs a row to open another page, and a row for a registry organization to add it first.

**Chosen.** A row asks the server for its address. For a portal organization the server answers
with an `HX-Redirect` to its page for taking control. For a registry organization it adds the
organization from the registry's record, which is idempotent, then answers the same way. On the form
that adds an organization, a row asks for a fragment that holds the chosen parent in a hidden field
and a link to choose again.

**Why.** It reuses the picker's markup and wiring as they are, which is what FR-002 asks.

**ADR:** none — local to this feature, nothing downstream inherits it

### D14. One request to manage waits at a time
**Chosen.** A partial unique constraint allows one waiting request for a person and an organization.
The service refuses a second one with a message before the database does.

**Why.** FR-007, and a constraint holds when two requests arrive together.

**ADR:** none — local to this feature, nothing downstream inherits it

### D15. A confirmed email is a verified one
**Ambiguity.** The prototype also counts the account's own email address, confirmed or not.

**Chosen.** Only addresses allauth has verified count, as `Affiliating.has_confirmed_email_at`
already reads them for people adding where they work.

**Why.** An address nobody confirmed proves nothing about who holds it, and two readings of
"confirmed email" in one portal would give two answers to the same question.

**ADR:** none — local to this feature, nothing downstream inherits it

### D16. A part takes its parent's domains only when it holds no registry identifier
**Ambiguity.** FR-005 and US1.4 say an organization takes its parent's domains "when it has none".
`Organization.domains()` on `main` (FS-005, 045's D3) does that only for an organization with no
registry identifier, and an identifier whose record lists no domains has none.

**Chosen.** This feature reads domains through `Organization.domains()` as it is, and FR-005 and
US1.4 are corrected to say "holds no registry identifier".

**Why.** One rule for which domains count, here and where people say where they work.

**ADR:** none — local to this feature, nothing downstream inherits it

### D17. Review answers
The people page fetches every posted row within its own organization. `Managing` is built for the
acting person, locks the organization row, and each method has one stated condition. Raising an
affiliation clears its end date. The pick refuses a request without the htmx header. The parent value
is validated. The request model has a factory and one index and no admin listing. The people page is
built before the pages that lead to it. Django's `URLField` already adds `https://`, so no rule of
ours does.

**ADR:** none — local to this feature, nothing downstream inherits it

### D18. The people the managers wait for is `people_waiting()`
**Chosen.** `Managing.people_waiting()` returns the current pending affiliations and the waiting
requests that go to managers, oldest first, as a named result with a `count`, in place of the
`waiting_for(managers)` the plan sketches. The route's `managers` come from
`AffiliationQuerySet.managers()`, and the waiting request check is the public
`has_waiting_request(person)`, so a test can show that the database constraint is a refusal too.

**Why.** The managers are the organization's own, so the method takes no argument, and the people
page needs the one result for its list and its count.

**Revisit if.** The people page needs the waiting people for a different set of managers.

**ADR:** none — local to this feature, nothing downstream inherits it

## The community manager's review page

The issue and the accepted prototype left these open. Each was settled from the prototype, the
sibling specifications and the code on `main`, and is recorded here with why.

### Clarifications

#### Session 2026-12-01

- Q: Who may open the page and decide what is on it? → A: A person holding the Community Manager
  portal role, as the portal already decides who holds a role: an active member of the role's
  group. A superuser or a holder of another portal role gets no right from that alone, the same
  rule that already decides who may edit a profile nobody can sign in to.
- Q: What does a claimant learn, and how? → A: They are emailed once the claim is decided. An
  approval tells them the profile is now part of theirs. A decline tells them so, with the
  community manager's reason when one was given. The reason is not required.
- Q: What does a person who asked to manage an organization learn? → A: The outcome shows where
  they manage organizations, as "Take control of an organisation's page and manage its people"
  (https://github.com/FAIR-DM/fairdm/issues/787) already lists it. They are not emailed: that
  feature leaves emailing the outcome out, and this one follows it.
- Q: What does withholding a name do? → A: The profile keeps every credit, but no page of the
  portal and no metadata it produces names the person: not their name, other names, biography,
  links or personal identifiers. That covers record pages, the profile's own page, lists and
  search, the record's citation and citation downloads, the API, and the metadata a publication
  addon submits to register a DOI. The name is kept in the portal's own data, so the decision can
  be undone later.
- Q: What about a DOI registered before the name was withheld? → A: The portal does not register
  DOIs itself. Metadata it produces from then on leaves the name out, so the next update a
  publication addon sends carries that. Changing metadata already held by the DOI registry is
  outside the portal and outside this feature.
- Q: What does "Dealt with" do for a person who said the profile isn't them? → A: It records that a
  community manager has seen the answer and takes it off the page. The profile and its credits are
  not changed: correcting who is credited is done on the record, by the people who manage it.
- Q: Which of the profile's credits does the community manager see? → A: The ones the portal's
  visibility rules already let them see, as a profile page lists them. A credit on a record they
  may not open is not named.
- Q: What happens when two community managers decide the same request? → A: The first decision
  stands. The second is told it was already decided, and nothing changes.

### D1. Only holders of the Community Manager role use the page
The prototype let a superuser and a Portal Administrator in as well. `main` decides role holding in
`PortalRoles.is_held_by()` (`fairdm/portal_roles.py`), which reads group membership only and says a
superuser in no group holds no role, and `Person.is_editable_by()` already gives the Community
Manager alone the right to edit a profile nobody can sign in to. The page follows `main`, so the
portal has one answer to "who is a community manager".

**ADR:** none — local to this feature, nothing downstream inherits it.

### D2. A claimant is emailed the outcome; the decline reason is optional
The prototype lists "telling a claimant the outcome" as faked and as this feature's to do properly.
Its decline field asks for a reason "for their email" but does not require it, and the prototype's
other forms mark nothing required there. The email is sent on approval and on decline, and carries
the reason when one was given.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D3. Organization requests are not emailed
"Take control of an organisation's page and manage its people" lists the outcome of a request on
the page where the person manages organizations and leaves emailing out, because no screen covers
it. Deciding a request here changes its status, which that page already shows. Emailing only the
community manager's decisions would treat the two deciders differently.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D4. Approving an organization request gives the standing that feature defines
Owner when the organization has no owner, administrator otherwise, as the sibling specification
says. A request approved after the organization gained a manager therefore makes an administrator,
never a second owner.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D5. Withholding a name hides it everywhere the portal names people, and keeps the credit
The prototype only rewrote the profile's name on the portal's pages and wiped its biography and
links, and its message said published DOIs keep the credit. The hand-over lists "withholding a name
in published DOIs" as this feature's to do properly. The portal does not register DOIs itself
(nothing on `main` calls a DOI registry): a publication addon builds its submission from the
portal's metadata (G14). So withholding covers every page, the citation and citation downloads, the
API and every metadata export, and the next submission a publication addon makes carries it.
Metadata already held by the registry is outside the portal and is named under the boundary.

The credit stays because removing it would change the record's history, and the person asked not to
be named, not to be erased. `Contribution.in_citation` already exists, but it leaves the person
listed on the record, so it is not enough on its own. How the withheld state is stored is for the
plan.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

### D6. A withheld name is kept, not overwritten
The prototype overwrote the name, other names, biography and links. Overwriting cannot be undone,
and a person may change their mind or the decision may be wrong. The details stay in the portal's
own data. A screen to show the name again exists in neither the prototype nor `main`, so it is named
under the boundary rather than added.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

### D7. Personal identifiers are withheld with the name
An ORCID iD names a person as surely as their name does. Withholding the name while publishing the
iD would not do what the person asked.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

### D8. "Dealt with" changes nothing but the review state
The prototype's "Dealt with" only marks the answer reviewed. Removing or moving a wrong credit is
done on the record by the people who manage it, which the portal already offers, and a profile may
be credited correctly on other records.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D9. Credits follow the portal's visibility rules
The prototype's credit list named every record, private ones included. `main` names only records
the viewer may see on a profile (`Contributor.get_visible_contributions()`), and a Community Manager
holds no right to open a private record. The review page follows the same rule.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D10. Joining refuses a profile somebody can sign in to
`join_profile` (`fairdm/contrib/contributors/services/claiming.py`) is the service that joins a
credited profile to an account. It locks the profile and refuses one that is claimed, deactivated or
gone, and writes the outcome to the claiming log, failures included. Between a claim and its review
the profile may be claimed by ORCID iD or email, so the page joins through it and the join refuses
then, leaving only a decline. The page adds no check of its own.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D11. A second decision on the same item changes nothing
The prototype answered a second decision with a "not found" page. The page says the item was
already decided instead, and the first decision stands.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D12. Empty values show an em dash
The prototype showed "No affiliation" for an empty organization list. The rule for this build is an
em dash for an empty value.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D13. Three stories
Deciding a claim, deciding an organization request and acting on an invitation answer are three
things a community manager sets out to do, each with its own outcome for a different person. The
email to the claimant, the evidence alert and the refusals are scenarios under them.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D14. Withholding moves the details out of the profile, and the profile keeps a placeholder
Every reader of a person (pages, lists, search, citations, citation downloads, the API, the DataCite
and CSL transforms, a publication addon reading the metadata) takes the name from the profile row.
A check in each would leave the next reader unprotected. Withholding therefore copies the name,
first and last names, other names, biography, links, image, synced registry data and personal
identifiers into a `WithheldProfile` record, deletes the identifiers and clears the rest on the
profile, and gives the profile the placeholder name "Name withheld". Credits stay because the
contribution rows are untouched. Restoring copies the details back, so the decision can be undone.
The email, the account state and the affiliations are not part of the name and stay.

A withheld profile cannot be joined or merged, because deleting the profile would delete the kept
details and joining would copy the placeholder into another person's other names. Duplicate detection
leaves withheld profiles out. The sync task does not write a withheld name back. Restoring refuses
when another profile now holds one of the identifiers.

A claim keeps the name and summary it was made against, because the claimant saw that name when
they chose the profile. Withholding does not rewrite claim snapshots.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

### D15. The page replaces the admin as the place a decision is made
The claim admin's approve and decline actions, and the invitation admin's "mark as dealt with"
action, decided without an email, without the reason and without a second decision changing nothing.
They are removed. The admin only lists claims, invitations and withheld profiles: adding, changing and deleting there are refused, so a decision cannot be made or undone outside the page.

Three existing sign-up tests in `test_adapters.py` were reflowed by the formatter and are otherwise unchanged. The contributors admin smoke test, which pins the set of registered admins, gains a case for the new `WithheldProfile` admin.

The tests of the removed claim and invitation admin actions in `tests/test_contrib/test_onboarding/test_admin.py` are removed with the actions. The test that the lists open stays, and the new tests assert the list-only behaviour.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D16. The page lists organization requests that go to the community
`Managing.approve_request` and `decline_request` decide the requests that go to an organization's
managers and refuse the rest. They take which decider the request must be waiting for, so the page
decides the requests that go to the community through the same method and the same standing rules.
The organization's own people page still lists only the ones that go to its managers.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D17. Withholding refuses a profile somebody can sign in to
A person who objected may have been claimed another way before the community manager acts. Clearing
the name of an account in use would damage it, so withholding refuses such a profile and the answer
can only be kept or dealt with.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D18. The page's credits are what a profile page lists
`credits_of` lists the records a visitor may open and counts the rest. A Community Manager holds no
right to open a record that is not public, so the same list is the answer to "which credits does the
community manager see" (spec clarification, D9).

**ADR:** none — local to this feature, nothing downstream inherits it.

### D19. A mail failure does not undo a decision
The claimant's email is sent when the decision commits, with `robust=True`. A failure is logged and
the decision stands. A decision is the community manager's act; the email is its notice.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D20. An organization request is declined without a reason
The prototype's organization row has Approve and Decline only, and no email goes to the person, so a
reason has nowhere to go. `Managing.decline_request` still takes a note, which the page leaves empty.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D21. The community runs account care, with three safeguards
The maintainer ruled (2026-12-30) that a portal's community, not its superuser, handles account problems. A Community Manager changes the email address, deactivates and merges ordinary members' accounts, including accounts people sign in to, and decides claims. `Person.may_be_cared_for_by` is the one rule: no acting on a superuser or another holder of a shipped role, and none on oneself. A merge into the manager's own account, a decision on their own claim and a claim through an address they typed are refused or carry credits only. Each email change, deactivation, merge and claim decision is written to the activity history with who did it and on whom. This replaces the rule that only a superuser merges away an account somebody signs in to.

**ADR:** docs/adr/0021-claims-and-merges-belong-to-a-named-role.md

### D22. A claim through an address a community member typed carries credits only
An address typed onto a profile in the administration interface is recorded as a change of address. When the profile is claimed by confirming that address, `claim_via_email` clears the level on each of its contributions, because whoever typed the address may be the one signing up with it. An address the person confirmed themselves, or one the profile already held, has no such record and carries its levels. A name-only claim approved by a Community Manager still moves the profile's levels, since a person decided it.

**ADR:** none — local to this feature.

## Duplicate detection

From 009, the 2026-08-20 specification of contributors and contributions; its other decisions are in FS-004's and FS-005's decisions. FR numbers in this section refer to that file.

### D15 — Duplicate detection belongs to the claiming specification

**Self-resolved.**

FR-014 required duplicate detection "based on names and identifiers". The code that does it —
`find_duplicate_candidates` (`services/matching.py:18`), fuzzy name matching at a 0.85 threshold — is
already required verbatim by 010's FR-013, and its only consumer is the duplicate
panel on the administrative person screen, which feeds that specification's merge flow.

The requirement is dropped here rather than duplicated. Its identifier half is genuinely absent —
neither the service nor the periodic task looks at an identifier — and that gap is recorded against
010, whose requirement it is.

## Where the code differs

Checked against the code on this branch.

### Joining and claiming a profile

- **Merging people and sending invitations are open to anyone holding `contributors.change_person`** (ADR 0021; FS-003's decisions, D13 and D21). The maintainer ruled on 2026-12-16 that only the Community Manager may merge people and send invitations, and that a Portal Administrator who needs to do so is given the Community Manager role as well, since a person can hold several roles. `UserAdmin._may_manage_persons` in `fairdm/contrib/contributors/admin.py` still asks only for `contributors.change_person`, which the Portal Administrator holds so that it can edit a person's roles, so the merge and invitation actions and the merge page are also open to that role, and to superusers and staff with the permission. The fix is https://github.com/FAIR-DM/fairdm/issues/878.
- **An ORCID sign-in that adopts a profile goes on to allauth's sign-up form** (research D1, "Allauth Adapter Hook Ordering"). The research wanted the adopted profile signed in at once, skipping the sign-up form. `SocialAccountAdapter.pre_social_login` claims the profile through `claim_via_orcid` and then raises `ImmediateHttpResponse(redirect_to_signup(...))`. Since #812 (Join through allauth: confirm the email with a code, take over a credited profile) the form asks for the email address ORCID never shares, and that address is confirmed with a code like any other. The same PR stopped an ORCID sign-in from connecting to a deactivated profile that holds the iD: the sign-in ends on allauth's authentication error page.
- **Email claiming lives in `new_user` and two receivers, not in `save_user`** (research D2). `AccountAdapter.new_user` returns the credited profile for a sign-up with its address (`profile_to_take_over`), `save_user` only keeps the profile's stored names, and the claim is made by `handle_email_confirmed` on allauth's `email_confirmed`, or by `claim_verified_sign_up` on `user_signed_up` when an invitation already verified the address. The mandatory-verification guard is in `handle_email_confirmed` and `claim_via_email`. This is #812's single email path (see "Settled when the specifications were combined").
- **There is no claim link** (research D3, D7, D8; the contracts' web addresses and suggestion-to-token action). #813 (Find the profiles credited to a person while setting up, and answer an invitation) replaced the link an administrator copied and sent with the invitation the portal sends itself, and removed the claim views, their templates and the administration button. `generate_claim_token`, `validate_claim_token` and `claim_via_token` stay for a portal's own code. `AccountAdapter.is_open_for_signup` opens an invitation-only portal to a session holding `account_verified_email`, which an invitation's "This is me" sets, not to a pending claim token. Sign-up is also closed unless the `allow_signup` switch is on.
- **`validate_claim_token` raises rather than returning `None`** (contracts). It raises `ClaimingError` for a bad signature, an expired token, a missing person or a claimed one, and `claim_via_token` logs the failure and raises it again. There is no revoked state for a token: one stops working only by age or by the profile being claimed.
- **`claim_via_token` always joins** (contracts). It calls `join_profile`, so the signed-in account keeps its login and receives the profile's records, whether or not the account had a profile of its own (#813, closing https://github.com/FAIR-DM/fairdm/issues/747).
- **Merging keeps the higher level and drops the other credit, roles included** (the 2026-02 FR-009; research D5, "Unique Constraint Conflicts During Merge"; D9's point about losing role data). `_reassign_contributions` keeps the kept person's credit on a record both are credited on, as it is, raises its access level to the higher of the two, and deletes the other credit, so the discarded person's contribution roles on that record are not added. Changed in #414 ("Contributors and access are managed on every core record"), whose summary says "merging two people keeps the higher level", because a level on the contribution now decides rights over a record (docs/adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md). There is no `OrganizationMember` model: affiliations are `Affiliation` rows, and a duplicate is deleted rather than merged.
- **Stored permissions on core records are not copied** (the 2026-02 FR-012 and User Story 4 scenario 6). `_transfer_permissions` skips projects, datasets, samples and measurements, because levels move with the contributions (#414). The scenario's example, `manage_organization`, is never stored: it is worked out from the person's affiliation, so there is nothing to transfer. A failure while copying permissions is logged as a warning and does not roll the merge back, and neither does an unreadable session row.
- **Only the biography and the image are filled from the discarded person** (contracts, data model). `_merge_profile_fields` checks `profile` and `image`, not the names or the website, as it has since the feature was first built. `join_profile` keeps the discarded profile's public and other names among the account's other names instead.
- **Merging a person into themself raises `ClaimingError`**, not `ValueError` (data model, contracts). `merge_persons` also refuses either person when their name is withheld (FS-006's withholding, from #803).
- **A merged primary affiliation becomes the primary one** (the 2026-02 edge case "keep both and let the user choose a new primary"). Both affiliations are kept when they are to different organisations, but `Affiliation.save` clears every other primary affiliation of the person when one marked primary is saved, so the discarded person's primary affiliation, moved last, is the kept person's primary afterwards.
- **The merge page shows what moves in words, not as a preview of the records** (contracts). `contributors/admin/merge_person.html` warns that the merge cannot be undone and says that contributions, identifiers, affiliations and allauth records are transferred.
- **Merging and inviting are open to the Portal Administrator as well as the Community Manager** (the 2026-02 FR-008 said any staff user with `contributors.change_person`; ADR 0021 says the Community Manager role). Both actions check `contributors.change_person`, which `PortalRoles` gives the Community Manager and the Portal Administrator. Who holds what is FS-003's.
- **The claiming log's `ip_address` is never filled** (research D6, D8). `log_claiming_event` accepts it, and no caller passes it. Nothing is sent to django-activity-stream, the research's optional second record, and nobody is emailed when their profile is claimed. `ClaimMethod.ADMIN_MANUAL` is defined and never written, and a claim made from an invitation is logged as `email`.
- **Rate limiting on the claim link** (research D8) went with the link.
- **The code still writes `is_active = True` when it claims, and says "banned"** (the 2026-02 User Story 1). `claim_via_orcid`, `claim_via_email` and `merge_persons` set `is_active` on a profile that is already active, and the refusal messages and log reasons in `services/claiming.py` read "banned".
- **Claiming resets no privacy settings** (the 2026-02 edge case on privacy, data model). Those settings were replaced by 009 D9, and claiming changes only `is_claimed`.
- **Development turns verification off** (the 2026-02 FR-019). `fairdm/conf/development.py` sets `ACCOUNT_EMAIL_VERIFICATION = "none"` and turns codes off, so in development an account is used without a code and email claiming does not run.

### Setting up a profile in steps

- **All six steps are in `STEPS`** (D1, D11, FR-002's "not installed" clause). Where you work (#794), personal identifiers (#804) and "Is this you?" (#813) each added their step, so nothing is left out of the run and the "not listed until installed" rule has nothing to act on.
- **Two more steps cannot be skipped** (FR-009, the Input's "every other step can be skipped", SC-002). `steps.py` gives "Where you work" and "Is this you?" `skippable=False`. Where you work asks for an organisation or the answer that the person works at none (045 FR-011, #794, FS-005's affiliation work, settled as the later rule). "Is this you?" cannot be skipped "as in the accepted design" (#813); continuing with nothing chosen answers it.
- **No asterisks and no help texts on the name fields** (FR-010, US1 scenario 9). #824 (Close the onboarding gaps against the prototype) took them out to match the prototype, and the name step explains itself in its "Why we ask" alert. A test asserts that no required marker is drawn.
- **The confirm message says "Your profile is live."** (D16). #852 (Match the onboarding screens to the approved design and fix record tabs, DataCite XML and the docs) changed it from "Thank you. Your profile is set up." to match the approved design. Confirming still changes nothing about who can see the profile (D5).
- **The profile edit forms take the same link rule** (D10, the Assumption that the edit page keeps its own rules). The specification's clarification already extended it, and #852 built it: the person and organisation edit forms accept `https://` links only, at most three, keep more that are stored, and refuse an `http://` link on save.
- **Setting up starts at sign-up** (D3, D12). Since #812 the `user_signed_up` receiver `record_how_the_person_joined` starts the record and stores `Onboarding.route`, and the account adapter sends a new account to the name step. `Onboarding` also gained `independent` with "Where you work" (#794).
- **An email sign-up asks for a name** (research, "An email sign-up on `main` gets an account with no name"; D2's reasoning). `ACCOUNT_SIGNUP_FORM_CLASS` is `SignupExtraForm`, whose `first_name` and `last_name` fields are required and which fills them on a sign-up that lacks them, and it has been set since the project's first commit. The hold still catches every account with an empty public name, an ORCID sign-up whose record gives none, and an account that started setting up and has not saved the name step.
- **More addresses stay open to a held account** (FR-005). `OnboardingMiddleware` also lets through the API, the impersonation addresses, the language switch and the JavaScript translation catalogue, and the invitation pages and Your identity, besides the steps, allauth's pages, the legal pages and the administration. Since #824, "Is this you?" and confirm open for a person with no name to look at, and saving either sends them to the name step.
- **A link row has a widget template** (research, "A web address with https://": "`HttpsInput`, `HttpsField` and the widget template are not ported"). `fairdm/contrib/onboarding/forms.py` gives the link row a widget drawn by `onboarding/widgets/https_input.html`, because a formset row ignores its helper's layout. The organisation form uses crispy's `PrependedText` (047 research).

### The "Where you work" step

- **A ROR organisation is added by `Ror().profile`, not by `create_organization`** (FR-007's "both MUST go through one service"). An organisation named by hand is made by `Affiliating.create_organization`; one only ROR knows is made from ROR's record by `Ror().profile`, as D13 already says. The rule holds for adding an organisation and making its owner, which only the first does.
- **ROR is asked from the third character typed** (`picker.py`). The specification does not say when ROR is asked.

### The "Personal identifiers" step

- **An identifier is accepted with spaces anywhere** (FR-013: "with or without a space between groups of four"). `Identifying.normalise` removes every space, so an ISNI or ResearcherID typed with spaces in other places is accepted and stored without them.
- **`UserIdentifierForm` and `UserIdentifierFormSet` are still in `fairdm/contrib/contributors/forms/forms.py`** (D11), unused: the step and Your identity use their own rows.

### Taking control of an organisation

- **The page is in the Community menu again** (FR-001). #825 (Update django-mvp to 0.45.2 and use its default layout) removed the entry and put a link on the dashboard's organisations panel. #852 put "Manage an organisation" back after Team in the Community menu, shown to signed-in people, and removed the panel's link. The code matches FR-001 as written.

### The community manager's review page

- **Evidence counts only verified addresses** (the specification's Assumption: "or the account's own email"). `Reviewing.side` and `Affiliating.confirmed_email_at` read allauth `EmailAddress` rows with `verified=True` only. The specification's own research settled it before the build ("Replaced by what is on `main`": `Affiliating.confirmed_email_at()`), in line with 047 D15.
- **Evidence also counts the organisations the profile works at** (FR-004: "an organization the profile is credited at"). `Reviewing.evidence` looks at the profile's affiliations as well as the organisations it is credited from.
- **The claimant's email goes to `claimant.email`** (Assumption: "the claimant's primary email"). `Reviewing.notify` sends to the person's `email` field, which is their primary address only while it is kept in step with allauth's.
- **The queues list the newest first** (#852), as the approved design does.

### Duplicate detection

- **Duplicate detection still reads names only, and the code has moved** (009 D15). `find_duplicate_candidates` is at `services/matching.py:27`, not line 18, still scoring names with a 0.85 default, and the duplicate panel on the administration's person screen is still its only caller. The periodic task, `detect_duplicate_contributors` in `tasks.py`, groups people by their lowercased name. Neither looks at an identifier. `candidates_for` in the same module, added by #813 for a person setting up their profile, is the one matcher that uses an identifier: it offers unclaimed profiles by the ORCID iD the person signed in with, then by a confirmed email, then by name.
