# Decisions: Review profile claims, organisation requests and invitation answers

The issue and the accepted prototype left these open. Each was settled from the prototype, the
sibling specifications and the code on `main`, and is recorded here with why.

## D1. Only holders of the Community Manager role use the page

The prototype let a superuser and a Portal Administrator in as well. `main` decides role holding in
`PortalRoles.is_held_by()` (`fairdm/portal_roles.py`), which reads group membership only and says a
superuser in no group holds no role, and `Person.is_editable_by()` already gives the Community
Manager alone the right to edit a profile nobody can sign in to. The page follows `main`, so the
portal has one answer to "who is a community manager".

**ADR:** none — local to this feature, nothing downstream inherits it.

## D2. A claimant is emailed the outcome; the decline reason is optional

The prototype lists "telling a claimant the outcome" as faked and as this feature's to do properly.
Its decline field asks for a reason "for their email" but does not require it, and the prototype's
other forms mark nothing required there. The email is sent on approval and on decline, and carries
the reason when one was given.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D3. Organization requests are not emailed

"Take control of an organisation's page and manage its people" lists the outcome of a request on
the page where the person manages organizations and leaves emailing out, because no screen covers
it. Deciding a request here changes its status, which that page already shows. Emailing only the
community manager's decisions would treat the two deciders differently.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D4. Approving an organization request gives the standing that feature defines

Owner when the organization has no owner, administrator otherwise, as the sibling specification
says. A request approved after the organization gained a manager therefore makes an administrator,
never a second owner.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D5. Withholding a name hides it everywhere the portal names people, and keeps the credit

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

## D6. A withheld name is kept, not overwritten

The prototype overwrote the name, other names, biography and links. Overwriting cannot be undone,
and a person may change their mind or the decision may be wrong. The details stay in the portal's
own data. A screen to show the name again exists in neither the prototype nor `main`, so it is named
under the boundary rather than added.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

## D7. Personal identifiers are withheld with the name

An ORCID iD names a person as surely as their name does. Withholding the name while publishing the
iD would not do what the person asked.

**ADR:** docs/adr/0052-withholding-a-name-moves-the-details-and-leaves-a-placeholder.md

## D8. "Dealt with" changes nothing but the review state

The prototype's "Dealt with" only marks the answer reviewed. Removing or moving a wrong credit is
done on the record by the people who manage it, which the portal already offers, and a profile may
be credited correctly on other records.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D9. Credits follow the portal's visibility rules

The prototype's credit list named every record, private ones included. `main` names only records
the viewer may see on a profile (`Contributor.get_visible_contributions()`), and a Community Manager
holds no right to open a private record. The review page follows the same rule.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D10. Joining refuses a profile somebody can sign in to

`join_profile` (`fairdm/contrib/contributors/services/claiming.py`) is the service that joins a
credited profile to an account. It locks the profile and refuses one that is claimed, deactivated or
gone, and writes the outcome to the claiming log, failures included. Between a claim and its review
the profile may be claimed by ORCID iD or email, so the page joins through it and the join refuses
then, leaving only a decline. The page adds no check of its own.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D11. A second decision on the same item changes nothing

The prototype answered a second decision with a "not found" page. The page says the item was
already decided instead, and the first decision stands.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D12. Empty values show an em dash

The prototype showed "No affiliation" for an empty organization list. The rule for this build is an
em dash for an empty value.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D13. Three stories

Deciding a claim, deciding an organization request and acting on an invitation answer are three
things a community manager sets out to do, each with its own outcome for a different person. The
email to the claimant, the evidence alert and the refusals are scenarios under them.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D14. Withholding moves the details out of the profile, and the profile keeps a placeholder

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

## D15. The page replaces the admin as the place a decision is made

The claim admin's approve and decline actions, and the invitation admin's "mark as dealt with"
action, decided without an email, without the reason and without a second decision changing nothing.
They are removed. The admin only lists claims, invitations and withheld profiles: adding, changing and deleting there are refused, so a decision cannot be made or undone outside the page.

Three existing sign-up tests in `test_adapters.py` were reflowed by the formatter and are otherwise unchanged. The contributors admin smoke test, which pins the set of registered admins, gains a case for the new `WithheldProfile` admin.

The tests of the removed claim and invitation admin actions in `tests/test_contrib/test_onboarding/test_admin.py` are removed with the actions. The test that the lists open stays, and the new tests assert the list-only behaviour.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D16. The page lists organization requests that go to the community

`Managing.approve_request` and `decline_request` decide the requests that go to an organization's
managers and refuse the rest. They take which decider the request must be waiting for, so the page
decides the requests that go to the community through the same method and the same standing rules.
The organization's own people page still lists only the ones that go to its managers.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D17. Withholding refuses a profile somebody can sign in to

A person who objected may have been claimed another way before the community manager acts. Clearing
the name of an account in use would damage it, so withholding refuses such a profile and the answer
can only be kept or dealt with.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D18. The page's credits are what a profile page lists

`credits_of` lists the records a visitor may open and counts the rest. A Community Manager holds no
right to open a record that is not public, so the same list is the answer to "which credits does the
community manager see" (spec clarification, D9).

**ADR:** none — local to this feature, nothing downstream inherits it.

## D19. A mail failure does not undo a decision

The claimant's email is sent when the decision commits, with `robust=True`. A failure is logged and
the decision stands. A decision is the community manager's act; the email is its notice.

**ADR:** none — local to this feature, nothing downstream inherits it.

## D20. An organization request is declined without a reason

The prototype's organization row has Approve and Decline only, and no email goes to the person, so a
reason has nowhere to go. `Managing.decline_request` still takes a note, which the page leaves empty.

**ADR:** none — local to this feature, nothing downstream inherits it.
