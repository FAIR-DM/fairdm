# Decisions: FS-045 Add, end and remove the organisations you work at, with ROR

Each decision below was made while specifying, from the issue, the prototype on the
`prototype-onboarding` branch and the code on `main`, and is open to veto at the specification
review.

## D0. The reading of the issue this specification is written from

**Ambiguity.** The issue was specified without a round of questions, so its reading was settled
here.

**Chosen.** A signed-in person gains a way to record the organizations they work at, and to keep
that list current: add one from their ORCID record, the portal, ROR or by name, with a department,
partial dates and whether it is primary, and make one primary, mark one ended or remove one. It is
the "Where you work" step of setting up a profile (specification 044), which stays open afterwards.
There is no developer story: the shared picker and the service that adds an organization and makes
its owner are tasks of this feature, reused by FS-047.

**Why.** It is the issue's own list and prototype feature 4. On `main` nobody can say where they
work themselves: the editing page leaves affiliations out and Request to join is disabled.

**ADR:** none — local to this feature, nothing downstream inherits it

## D1. Two stories, adding and keeping up to date

**Ambiguity.** The title names three actions, and the issue also covers confirming an affiliation
and the ORCID suggestions.

**Chosen.** Two stories: adding an organization, and keeping the list up to date (primary, end,
remove). ORCID suggestions, ROR results, adding by name, the confirmation rule and saying "no
organization" are scenarios of adding.

**Why.** A person sets out either to add where they work or to correct what is there. Everything
else is a variant or safeguard of one of those.

**ADR:** none — local to this feature, nothing downstream inherits it

## D2. An organization's managers are its current owner and administrators

**Ambiguity.** The issue says an affiliation "waits for its managers" without defining them.

**Chosen.** People with an owner or administrator affiliation to it that has not ended, other than
the person adding.

**Why.** CONTEXT.md's profile maintainer for an organization is its owner and administrators with
a current affiliation. `AffiliationForm` on `main` counts owners and administrators without
looking at the end date. The current-only reading is chosen because an ended owner confers no
rights on `main` and could never decide the request.

**ADR:** none — local to this feature, nothing downstream inherits it

## D3. The email domains come from ROR, and a part takes its parent's

**Ambiguity.** "A confirmed email at the organization's domain" does not say where the domains
come from, nor what an organization without a ROR ID uses.

**Chosen.** ROR's domain list for the organization, matching the email's host exactly or as a
subdomain. An organization without a ROR ID uses its parent's, when it has one. The email must be
confirmed in allauth.

**Why.** The issue names ROR's domain list. The prototype's `domains_of` takes the parent's for a
research group, which is how a group inside a university would be confirmed.

**ADR:** none — local to this feature, nothing downstream inherits it

## D4. The person sees their pending affiliations in their own list

**Ambiguity.** The issue says an affiliation "is listed at once" or waits, without saying where.

**Chosen.** The person's own list on the step shows every affiliation they have, pending or not.
Everywhere else (the organization's people, the person's primary affiliation, credits) a pending
one is absent until confirmed, as `main` already does.

**Why.** The prototype's list shows every affiliation, and a person must be able to end or remove a
request they made. `main` already leaves pending affiliations out of every page a reader sees.

**ADR:** none — local to this feature, nothing downstream inherits it

## D5. An owner cannot end or remove their own affiliation

**Ambiguity.** The prototype refuses removing an owner affiliation but lets an owner mark it ended.

**Chosen.** Both are refused with a message to hand the organization on first.

**Why.** On `main` an ended owner affiliation confers no ownership
(`AffiliationQuerySet.owners`), so ending it would leave the organization with no owner, exactly
what refusing removal prevents. Handing on is FS-047's.

**ADR:** none — local to this feature, nothing downstream inherits it

## D6. Ending the primary affiliation leaves the person with none

**Ambiguity.** The prototype clears primary on the ended affiliation and picks no replacement.

**Chosen.** The same. The person makes another one primary from its menu.

**Why.** Guessing which of several current organizations is primary would put a wrong one into new
credits silently. Only when a person with no current affiliation adds one is it made primary
without asking, as the prototype does.

**ADR:** none — local to this feature, nothing downstream inherits it

## D7. Marking an affiliation ended records the current year

**Ambiguity.** The menu action asks for no date.

**Chosen.** Until becomes the current year, as the prototype does.

**Why.** A year is a valid partial date and is what most people would give. Asking for a date
would add a form to a one-click action the prototype does not have.

**ADR:** none — local to this feature, nothing downstream inherits it

## D8. The department is kept with the affiliation

**Ambiguity.** The prototype stores the department in the person's settings, keyed by
organization, which no other part of the portal reads.

**Chosen.** The specification requires only that it is kept with that person's affiliation to that
organization. How it is stored is for the plan.

**Why.** It belongs to the affiliation, and an organization made for each department would fill the
portal with near-duplicates.

**ADR:** none — local to this feature, nothing downstream inherits it

## D9. After setting up, the editing page leads to the step

**Ambiguity.** The issue says "during setting up and afterwards". The prototype keeps the step open
after setting up, but after the confirm page is done nothing links to it.

**Chosen.** The person's editing page, which already tells them where email and sign-ins are
managed, also says where their organizations are managed and links to the step. The step reached
from there returns to the editing page. Specification 020 FR-010's last sentence is updated in the
build to name organizations alongside email and sign-ins.

**Why.** It uses a page that exists on `main` and a notice it already carries, so no new page or
menu entry is drawn. A menu entry is left outside the feature.

**ADR:** none — local to this feature, nothing downstream inherits it

## D10. "No organization" answers the step while setting up

**Ambiguity.** The issue does not mention it. The prototype offers "I'm not affiliated with an
organisation" when the person has none, and refuses Continue with neither.

**Chosen.** As the prototype. Adding an organization later clears the answer. How the confirm page
and the home page's list read the answer is specification 044's.

**Why.** Independent researchers exist, and without the choice they could not finish the step.

**ADR:** none — local to this feature, nothing downstream inherits it

## D11. ORCID suggestions start the details with what the record holds

**Ambiguity.** The prototype's faked ORCID records give start and end dates and a department. The
ORCID reader on `main` gives the name, ROR ID, whether it is current and the end year.

**Chosen.** The details start with whatever dates and department the ORCID record holds. Reading
the start date and department as well is part of the build.

**Why.** ORCID records employments with partial dates and a department, which is why the dates are
partial here. Retyping them would defeat the point of offering the record.

**ADR:** none — local to this feature, nothing downstream inherits it

## D12. Adding an organization the person already has is refused

**Ambiguity.** D7 said a person could make an ended date more precise by adding the organization
again, but the picker never offers an organization the person already has (FR-001), so no route on
the step did it, and a repeat add would also have been a second way to end an owner affiliation.

**Chosen.** D7 no longer says it. A request to add an organization the person already has is
refused and changes nothing. A person who wants a more precise date removes the affiliation and
adds the organization again, which the picker offers once it is gone.

**Why.** The design review found that an update on a repeat add needed its own owner guard and
served a route nobody could reach. Refusing the repeat removes the code and the hole, and the
person can do everything they could do before.

**ADR:** none — local to this feature, nothing downstream inherits it

## D13. The design review's other findings, answered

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

## D14. Choices made building the service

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

## D15. An organization added by name cannot start with an Until

**Ambiguity.** The details of a new organization ask for Since and Until, and the person becomes
its owner. An owner affiliation that has ended confers no ownership on `main`, so an Until would
leave the new organization with no owner, which D5 refuses for an existing one.

**Chosen.** Adding a new organization by name with an Until is refused, and the form shows the
refusal on Until, telling the person to leave it empty because they look after the organization
they add.

**Why.** It is D5's rule applied at the one other place an owner affiliation is made.

**ADR:** none — local to this feature, nothing downstream inherits it

