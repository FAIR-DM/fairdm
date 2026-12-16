# Planning notes: Review profile claims, organisation requests and invitation answers

## The prototype

This feature is specified from the prototype on the `prototype-onboarding` branch, recorded in
https://github.com/FAIR-DM/fairdm/issues/779. Its hand-over is `PROTOTYPE.md` at the branch's root.
This feature is its "8. Review requests as a community manager": the `ReviewRequests` view and
`domain_emails` in `fairdm/contrib/onboarding/views.py`, and the review page. Read it with
`git show origin/prototype-onboarding:<path>`. It is served on http://devserver:8000: sign in as
`community-manager.user@example.com` and open /review/requests/.

It is built last. It depends on "Is this you?" and invitations
(https://github.com/FAIR-DM/fairdm/issues/790, https://github.com/FAIR-DM/fairdm/issues/791), which
create the claims and answers it reviews and build the credits-by-kind component, and on
https://github.com/FAIR-DM/fairdm/issues/787 for organization requests and the service that
approves one.

## Rules set for this build

- No change to any other repository. daisy-cotton and django-mvp-forms stay as they are.
- Reuse the portal's components before drawing new ones.
- Required fields are marked with an asterisk, the rest explained in help text, no "(optional)".
  The decline reason is a Django form field rendered with crispy, not a hand-built input.
- An empty value shows an em dash.
- One card per part, no cards inside cards.

## The look: files to port

Port these, never redraw them from `main`'s components. The page is checked side by side against
the prototype at 390 and 1280 pixels wide, on a fresh seed, signed in as community-manager.user
("Requests to review" at /review/requests/).

| Prototype file | What it makes | Where it lands in `main` (for the plan to confirm) |
|---|---|---|
| `fairdm/contrib/onboarding/templates/onboarding/review/requests.html` | The review page: claims side by side with the domain-email alert, organization requests, invitation answers, each part with its count | The onboarding app's templates, where "Set up a profile in six steps after joining" puts the app |
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` (the `ob-row`, `ob-stack`, `ob-grid-2`, `ob-eyebrow`, `ob-credit-list` rules this page uses) | Spacing, the two-column claim, rows | Replaced by the shared row component, the credits-by-kind component and spacing utilities, per the shared pieces below |

## The shared pieces this feature builds or reuses

In the hand-over's words, so the build's research answers each by name:

- **A row: mark or avatar, name, meta line, actions at the end.** `ob-row` in
  `review/requests.html:59,82` → "`c-list` with `c-contributor.row` and its actions slot, as
  `welcome/affiliations.html` already does. Built by feature 2, reused by all." The organization
  request and invitation answer rows use it.
- **An alert with a title.** `c-alert ... class="items-start"` holding daisyUI's title and text
  pattern in `review/requests.html` → "Kept in fairdm as the prototype draws it: daisy-cotton is not
  changed in this build. A `title` prop on daisy-cotton's alert is filed as
  https://github.com/django-mvp/daisy-cotton/issues/181 and waits for Sam. 'Is this you?' and the
  review page." The confirmed-email evidence on a claim.
- **A record's credits listed by kind.** `ob-credit-list` in `review/requests.html:25`;
  `services.credits_of` → "A Cotton component taking a contributor. Feature 3 builds it, 6 and 8
  reuse it." This page reuses it for the profile side of a claim.
- **Fields with a label, an asterisk when required and help text.** → "Django forms rendered with
  crispy everywhere." The decline reason here.
- **Joining a profile.** `services.join_profile` → "`fairdm/contrib/contributors/services/claiming.py`,
  which has `claim_via_orcid`, `claim_via_email` and `claim_via_token`. Feature 3." Approving a
  claim calls it, and it calls `merge_persons`.

## Things for research and the plan to settle

- The prototype's `is_community_manager` let superusers and Portal Administrators in. `main` has
  `PortalRoles.is_held_by(user, PortalRoles.COMMUNITY_MANAGER)`: use it (decisions D1).
- The prototype's services `verified_emails`, `domain_email` and `orcid_of` sit in
  `fairdm/contrib/onboarding/services.py`. Use whatever the sibling features have already put on
  `main` for the same questions.
- `merge_persons` does not check the discarded profile is unclaimed. The join must (decisions D10).
- Withholding a name has to reach every place the portal names a person: profile and record pages,
  contributor rows, the people list and search, citations and citation downloads
  (`fairdm/core/project/transforms.py`, the dataset citation code), the API serializers
  (`fairdm/api/serializers.py`) and the contributor transforms
  (`fairdm/contrib/contributors/utils/transforms.py`). Find them all, and consider one place the
  name is read from rather than a check in each. `Contribution.in_citation` exists and is not
  enough on its own (decisions D5).
- The prototype's "Requests to review" menu entry goes in the Community group of `fairdm/menus.py`,
  shown only to holders of the role.
