# Decisions: FS-046 Link ORCID and add other personal identifiers

Each decision below was made while specifying, from the issue, the prototype and the code on
`main`. They are the places most likely to need a different answer.

## The reading of the issue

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

## D1: ISNI is offered from the portal's own code

The issue says ISNI joins the person identifier types. The person collection is published in the
vocabularies repository, and this build changes no other repository, so the published collection
still lists only ORCID iD and ResearcherID. The portal names the types it offers a person beside
the ORCID iD (ResearcherID and ISNI) in its own code, next to the vocabulary constants. ISNI is
already a concept of the identifier types vocabulary and a member of its contributor collection,
which is the collection a contributor identifier's type is limited to, so storing it needs no
vocabulary change. Adding ISNI to the published person collection is left as a later decision for
the maintainer.

**ADR:** none — local to this feature, nothing downstream inherits it

## D2: Linking from a signed-in account never claims another profile

On `main`, `SocialAccountAdapter.pre_social_login` claims an unclaimed profile holding the ORCID iD
on every ORCID sign-in, including a signed-in person connecting ORCID. That would claim a profile
the person never chose and connect ORCID to it. For a connect, the adapter leaves the unclaimed
profile alone and links the account to the person. The iD stays on the unclaimed profile, because
an identifier value is unique and the profile is evidence for "Is this you?", which offers it and
moves the identifier across when the person joins it. The prototype never reached this path,
because its ORCID sign-in used allauth's test provider, which the adapter does not treat as ORCID.

**ADR:** none — local to this feature, nothing downstream inherits it

## D3: An iD held by a claimed profile refuses the link

A claimed profile holding the iD belongs to someone with an account, and the identifier cannot be
on two profiles. Linking the account anyway would show the iD as linked on a profile that does
not carry it. The link is refused with a message, and the person is left to contact the portal's
staff. Allauth already refuses an ORCID account linked to another account.

**ADR:** none — local to this feature, nothing downstream inherits it

## D4: An unproved ORCID iD is replaced by a proved one

An administrator or an import can write an ORCID iD on a profile. The step shows the iD as linked
only when it was proved by signing in, as the prototype does. Linking the same iD keeps the
identifier, and linking a different one replaces it, since a profile holds one identifier of each
type and the proved one is the person's.

**ADR:** none — local to this feature, nothing downstream inherits it

## D5: Unlinking takes the iD off the profile

The pages say the ORCID iD is linked by signing in, never typed. Keeping it on the profile after the
account is unlinked would leave an iD no one can show was proved, and the pages would say it is
not linked while credits still carried it. Unlinking removes it. Allauth's own refusal to unlink
the only way to sign in still applies.

**ADR:** none — local to this feature, nothing downstream inherits it

## D6: ISNI is stored without spaces

The portal's identifier filter on `main` says an ISNI is stored without the spaces between its
groups. A value typed either way is accepted and stored without spaces, and the check for a value
another profile holds compares without spaces, so the same ISNI can never be stored twice in two
spellings. ResearcherID and ISNI letters are stored in upper case.

**ADR:** none — local to this feature, nothing downstream inherits it

## D7: Saving the rows changes only ResearcherID and ISNI

A profile can hold identifiers of other types, written by an administrator or an import. The rows
offer only ResearcherID and ISNI, and saving them changes only those two, as the prototype does.

**ADR:** none — local to this feature, nothing downstream inherits it

## D8: No ORCID application, no sign-in

On `main` the ORCID sign-in addresses answer 404 when no application is configured. A button that
leads to a 404 is worse than none, so the step and Your identity say ORCID cannot be linked on this
portal. The other identifiers work as usual.

**ADR:** none — local to this feature, nothing downstream inherits it

## D9: The step counts as answered when the person continues

Only the name is required in setting up. Continuing from this step answers it, whether or not
anything was linked or added. The home page's list keeps linking an ORCID iD as left until one is
linked, as the prototype's list does, because the iD is what makes a person citable without doubt.

**ADR:** none — local to this feature, nothing downstream inherits it

## D10: Three stories

Linking an ORCID iD and giving other identifiers are two things a person sets out to do, proved in
different ways (signing in to ORCID against typing a value). Looking over how one signs in and the
emails one holds is a third. Developers gain nothing new to configure: other sign-in providers are
allauth settings that already exist, so there is no developer story.

**ADR:** none — local to this feature, nothing downstream inherits it

## D11: The identifier rows are a form of their own, not the existing UserIdentifierForm

`UserIdentifierForm` on `main` is a model form over the person collection and no view uses it. It
would offer the ORCID iD as a typed type, which this feature forbids. Whether the build adapts it or
replaces it is the plan's call. The behaviour required is FR-010 to FR-014.

**ADR:** none — local to this feature, nothing downstream inherits it

## D12: The ways to sign in and the emails are `c-list` rows, not `c-contributor.row`

`c-contributor.row` draws a contributor's avatar and name. A sign-in method and an email address are
not contributors, so Your identity draws them with `c-list` and a small Cotton component for the
row's name, meta line and action. The prototype's `ob-row` is not ported.

**ADR:** none — local to this feature, nothing downstream inherits it

## D13: One rule says which organizations an email address is at

`Affiliating.has_confirmed_email_at` compares an address's host with an organization's domains.
Your identity needs the same comparison for each address it lists. The comparison moves into one method,
`Organization.has_email_at(address)`, and `has_confirmed_email_at` calls it, so the two cannot
drift apart. Specification 045's behaviour does not change.

**ADR:** none — local to this feature, nothing downstream inherits it

## D14: Reaching the step again

The step honours `?next=confirm` and `?next=profile` as every step does. A person who has finished
setting up and saves the step returns to their editing page, as the where-you-work step does.

**ADR:** none — local to this feature, nothing downstream inherits it

## D15: Linking an iD an unclaimed profile holds leaves the person's own iD alone

D2 leaves the iD on the unclaimed profile, so it cannot also go on the person's. The account is
linked, and an unproved ORCID iD of a different value the person's profile already holds is left as
it is until "Is this you?" resolves the unclaimed profile. The step shows the iD as not linked,
since the profile does not hold the linked account's iD (FR-008).

**ADR:** none — local to this feature, nothing downstream inherits it

## D16: A second ORCID account of another iD is refused

A person can reach the connect again from the connections page while an ORCID account is linked.
A second account with a different iD would leave two proofs and no rule for which the profile
holds. Connecting it is refused with a message, and the person unlinks the first on the
connections page. The same iD again is allowed and links nothing new. Spec.md carries this as a
clarification.

**ADR:** none — local to this feature, nothing downstream inherits it

## D17: The ORCID panel is two components, and its tests sit in their own file

Cotton components are never included with `{% include %}`, and the panel's card and plain forms
differ only in their wrapper. The wrapper is `c-onboarding.orcid-panel` and the inside is
`c-onboarding.orcid-body`, which both draw. The prototype's `ob-why--plain` has no rule in its
stylesheet, so the card's explanation uses `ob-why` alone. The new step's tests are in
`tests/test_contrib/test_onboarding/test_identifiers.py` rather than `test_views.py`, so the
shared test files change only where step numbers moved.

**Revisit if:** a design for the identity page needs the card's explanation to look different.

**ADR:** none — local to this feature, nothing downstream inherits it
