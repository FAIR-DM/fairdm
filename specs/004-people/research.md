# FS-004 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md (every section but R1, R6 and R7, which are about organisations)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/research.md (every section but "Libraries", the organisation map)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/research.md (every section but "Website and other links" and "A parent that would form a loop", which are about organisations)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/research.md (one-to-one)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md).

## The contributor record and the person as account

From 009. Questions the plan needed answered before the work could be ordered. Each was resolved against a
source that can be checked, and the source is named.

### R2 — Composing a manager from a queryset when the manager is also a user manager

**Finding.** `from_queryset` works unchanged for a user manager, and the repository already does the
equivalent everywhere else: `fairdm/core/dataset/models.py:159`,
`fairdm/core/sample/models.py:134`, `fairdm/core/measurement/models.py:50`.

The contributors application is the outlier. `UserManager` (`managers.py:9`) inherits
`BaseUserManager` and `PrefetchPolymorphicManager`, overrides `get_queryset` to return
`PersonQuerySet`, and then hand-writes six methods that do nothing but forward
(`managers.py:77`–`:99`). `PersonQuerySet` is defined below the manager that names it, which works
only because the reference sits inside a method body.

**Resolution.** `UserManager` is built as
`BaseUserManager.from_queryset(PersonQuerySet)` composed with the polymorphic prefetch manager, with
the queryset defined above it. The six forwarding methods are deleted rather than rewritten. Nothing
about `create_user`, `create_superuser` or `create_unclaimed` changes — those are manager
responsibilities and stay on the manager.

### R3 — What replacing the privacy field with a configuration field does to existing rows

**Finding.** A rename preserves the column and its contents; a new field plus a drop does not.
`privacy_settings` currently holds, at most, a single key seeded by `Person.save()` — `email` set to
`public` or `private`. Nothing reads it.

**Resolution.** `RenameField` to `config`, then `AlterField` for the new help text, and a data
migration that empties the column. The rename keeps the operation reversible and keeps Django from
treating it as a drop-and-add. The contents are cleared because the one key they can contain
describes a policy this specification removes, and leaving it would be a stale instruction to
whatever eventually reads the store (#246).

Nothing outside this repository is affected: `privacy_settings`, `get_visible_fields`, `weight` and
`calculate_weight` appear nowhere in `ghfdb-portal` or `django-literature`, the two consumers
available to check.

### R4 — Making a derived account state both readable and filterable

**Finding.** A Python property cannot be filtered on, and a stored field would be the second truth
D8 rejects. The two have to be written separately and kept in step, which is the standard Django
shape for a derived state: a property for reading one record, an annotation or a queryset method for
selecting many.

**Resolution.** A `state` property on the person returning a member of a `PersonState` text
enumeration, and one queryset method per state on `PersonQuerySet`. The property is the definition;
each queryset method expresses the same condition in the database.

Because the two express the same rule twice, they are tested against each other rather than
separately: a fixture containing every state asserts that filtering for a state returns exactly the
people whose property reports it, and that the four filters partition the population. That test is
what stops the pair drifting, and it is cheaper than any abstraction that would prevent the
duplication.

The precedence is fixed so the states cannot overlap: inactive, then claimed, then invited, then
ghost.

### R5 — Whether the identifier uniqueness rule already exists

**Finding.** It does. `migrations/0007_add_unique_type_constraints.py` adds
`UniqueConstraint(fields=("related", "type"))`, preceded by
`0006_cleanup_duplicate_types.py` which clears existing violations. So "a contributor carries at
most one identifier of a given type" is enforced at the database level today.

**Resolution.** No work beyond a test. The audit found no test covering it, and a constraint with no
test is a constraint that can be dropped by an unrelated migration without anything noticing.

### R8 — What removing the ranking score costs

**Finding.** Nothing reads it. `weight` (`models.py:165`) is stored, `calculate_weight`
(`models.py:305`) computes it, and no caller exists — not an ordering, not a view, not a test, not a
downstream package. `calculate_profile_completion` (`models.py:292`) has one caller, which is
`calculate_weight`. Every row therefore holds the default of 1.0.

**Resolution.** Remove all three with a `RemoveField`. The public list this was built to order is
deferred by D1, and that work is better served by a ranking that is computed than by a column that
looks computed and is not.

### What was not researched, and why

- **How to fetch from ORCID and ROR.** Lifted out with #244.
- **How to render a citation.** Lifted out with #245.
- **What belongs in the configuration store.** Lifted out with #246.
- **Which portal roles exist.** Lifted out with #247.
- **Whether the derived ownership permission is the right mechanism.** Settled by D13 against the
  code and its migration, which carries the reasoning. The alternative — stored permission rows —
  was already tried in this repository and deliberately removed.

## The person's page

From 019.

### The prototype is the design source

Both pages were reviewed with the maintainer over six rounds on a working prototype, and the
specification was written from what that review settled. Implementation starts from that code.

### What the prototype lacks

Measured on the merged branch (98a231c7) on 2026-10-01:

- 6 of 3,282 tests fail: five render an include the prototype replaced with a component, one
  expects the `account-center` address that changed with django-mvp 0.25.1.
- `deptry` reports `PIL` imported without being declared.
- The docs check reports six undocumented public names.
- The pages have no tests of their own, and neither do the model methods added for them.

### Findings in the existing code

- `Dataset.objects` is `DatasetManager`, which excludes private datasets
  (`fairdm/core/dataset/models.py`, `DatasetManager.get_queryset`). It does not look at the
  dataset's project.
- `ProjectQuerySet.get_visible()` returns public projects (`fairdm/core/project/models.py`).
- Samples and measurements share `visible_to(user)` (`fairdm/core/managers.py`).
- `AffiliationQuerySet.current()`, `.past()` and `.owners()` exist
  (`fairdm/contrib/contributors/managers.py`). `Affiliation.MembershipType` orders pending, member,
  administrator, owner.
- The contributor tabs `ContributorProjects` and `ContributorDatasets` return
  `self.base_object.projects.all()` and `.datasets.all()`, with no visibility filter
  (`fairdm/contrib/contributors/plugins/person.py`).
- `Statistics` and `Network` are registered on `Contributor` in the same module.
- Identifier resolver addresses for three types are wrong in `IdentifierLookup` (#386). The page
  reads `ContributorIdentifier.resolver_url`, which returns nothing for an address that is not
  `http`, so those types are listed without a link until #386 is fixed.

## Editing a profile

From 020. Read against `main` at 27a7b65c on 2026-10-01. There are no planning notes and no sketch for this
feature, so everything below is what the plan needs settled.

### What exists

- **The record.** `Contributor` holds `image`, `name`, `alternative_names`, `profile`, `links`
  and `lang`. The three lists are JSON fields. `Organization` adds `type`, `parent`, `city` and
  `country`. There is no separate website field: an organization's website is one of its links,
  and the checklist's "A website" item is met by any link.
- **The pages to edit from.** `contributors/overview/person.html` and `organization.html`, drawn
  by the `Overview` plugin in `fairdm/contrib/contributors/plugins/overview.py`. The edit action,
  the "Edit details" menu entry and the two "write it" prompts in the About card are disabled
  stand-ins (`c-actions.pending`, `menu-disabled`). The checklist component, `c-card.readiness`,
  already draws a "Fix" link for any item that carries a `url`.
- **The pattern for an editing page.** Projects and datasets each register an `Update` class as an
  additional view of their `Overview` plugin: `Plugin` plus `FairDMUpdateView`, mounted at
  `update/`, with a `check(request, obj)` that decides who may open it. `Plugin` is a
  `PermissionRequiredMixin`, so the check runs on every request, GET and POST alike. A visitor
  is redirected to sign in and a signed-in user without the right gets a 403
  (`handle_no_permission` in Django's `contrib/auth/mixins.py`). An additional view is governed
  by its own `check`, not its owner's.
- **Who keeps an organization.** `Organization.is_managed_by(user)`: a current affiliation of type
  administrator or owner. FS-005 uses it for the checklist and the management menu.
- **Account states.** `Person.account_state` is one of inactive, claimed, invited and ghost. Only
  "claimed" is a person with an active account.
- **The Community Manager role.** A group named `Community Manager`, declared in
  `fairdm/portal_roles.py` with `contributors.change_person` and `contributors.change_organization`.
- **Image uploads.** `fairdm.core.image_utils.validate_image_file_size` refuses a file over 5 MB
  with a message that says the limit, and `ProjectForm` shows how the image field is declared.
- **Unused code in the way.** `Contributor.get_update_url()` reverses `contributor-update`, a name
  no URL carries. `UserProfileForm` in `forms/person.py` is used by nothing and offers first and
  last name, which the specification does not.

### What had to be settled

#### The right to edit cannot be a Django permission

`contributors.change_person` is held by the Portal Administrator role as well as the Community
Manager, and the specification gives Portal Administrators no right to edit in the portal. The
rule also depends on the state of the profile being edited, which a model-level permission cannot
express. So the rule is written once, as a method on the record, and asks for membership of the
Community Manager role by name.

#### Superusers

The existing organization permission backend lets a superuser manage any organization. The
specification lists who may edit and ends "nobody else", and SC-003 holds every seeded account,
the superuser included, to exactly that list. The editing pages therefore give a superuser
nothing extra. The administration interface, where a superuser can change any record, is
untouched.

#### A person's own profile when the account is signed in but not marked claimed

Only an active account can sign in (`ModelBackend.get_user` returns nothing for an inactive user,
and allauth's backend inherits it), so "the signed-in user is this person" is the test for editing
your own profile. A community manager's right cannot rest on `account_state` alone: `is_claimed`
is set only by the claiming and merge services, so an account made with `createsuperuser`, or by
signing up where email verification is off, is active and in use while still reading as invited.
The test is therefore: the account is inactive, or the person is not claimed and has never signed
in.

#### Lists in a form

No form field for a list of strings exists in the package. Alternative names and links are short
lists typed by hand, so a text area with one entry per line is enough, and it needs no JavaScript.
Languages are chosen from a fixed list, so they are a multiple-choice field over the ISO 639-1
codes the model's validator accepts, named in the reader's language.

#### Leading to the field

Each form field has a stable element id (`id_image`, `id_profile`, and so on). A checklist item's
"Fix" link is the editing page's address with that id as its fragment, so the browser scrolls to
the field.

#### How a portal changes the fields

There is no way to replace a registered page's form from a portal's own code. allauth's
`ACCOUNT_FORMS` setting, which this package already sets, is the model: a setting that maps a name
to a dotted path. `FAIRDM_PROFILE_FORMS = {"person": ..., "organization": ...}` does the same for
the two editing pages, and a portal subclasses the shipped form to add or drop fields.

#### Migrations and dependencies

None of either. No stored field changes.

## Linking ORCID, other identifiers and Your identity

From 046.

Written while specifying. The full investigation is the build's.

### Assumptions checked

Each was checked on `main` at `dcafea51a`, by reading the code or running it.

| Assumption | How it was checked | Result |
|---|---|---|
| allauth's email, connections, set-password and change-password pages are routed under the Account Center | `reverse()` for `account_email`, `socialaccount_connections`, `account_set_password`, `account_change_password` and `account-center`, run in the development image | Routed at `/account-center/email/`, `/account-center/3rdparty/`, `/account-center/password/set/`, `/account-center/password/change/` and `/account-center/` |
| The ORCID sign-in address is FairDM's wrapper, which answers 404 without an application | `resolve("/account-center/orcid/login/")`, and `fairdm/contrib/contributors/views/orcid.py` | The wrapper resolves first. It turns `SocialApp.DoesNotExist` into a 404 |
| Connecting ORCID after joining puts nothing on the profile | Counted receivers of allauth's `social_account_added` and `social_account_removed` in the development image, and read `SocialAccountAdapter` | No receivers. Only `save_user`, at sign-up, writes the ORCID identifier |
| A signed-in person connecting ORCID is not guarded from the claim path | Read `SocialAccountAdapter.pre_social_login` and `claim_via_orcid` | Not guarded: it claims an unclaimed profile holding the iD and connects the ORCID account to it, whatever the login's process. Decided in D2 |
| allauth refuses to link an account already linked to another account | Read `allauth/socialaccount/internal/flows/connect.py`, `do_connect` | Refused with `connected_other` |
| allauth refuses to unlink the only linked account without a password or a confirmed email | Read `validate_disconnect` in the same file | Refused with `no_password` or `no_verified_email` |
| An identifier value is unique across identifier tables, and one per type per contributor | Read `AbstractIdentifier` in `fairdm/core/abstract.py` and `ContributorIdentifier.clean` | Both hold: `value` is unique, `clean` checks every identifier model, and a constraint allows one row of a type per contributor |
| ISNI and ResearcherID are concepts the contributor identifier type accepts | Read `tests/fixtures/vocabularies/identifier-types.ttl` (the published vocabulary's copy) and `ContributorIdentifier.type` | Both are members of the contributor collection the field is limited to. The person collection holds only ORCID iD and ResearcherID |
| A new ORCID identifier fetches the ORCID record and fills only a blank name | Read `ContributorIdentifier.dispatch_sync_task`, `sync_contributor_identifier` and `apply_orcid_record` | As assumed |
| No view lets a person edit their own identifiers | Searched for uses of `UserIdentifierForm` and `UserIdentifierFormSet` | Defined in `fairdm/contrib/contributors/forms/forms.py`, used nowhere |
| The Account Center menu can take a new entry | Read `mvp_accounts/menus.py` and the prototype's `onboarding/menus.py` | `AccountCenterMenu` takes a `MenuGroup` of `AccountEntry` items, as the prototype adds |
| ISNI is stored without spaces | Read `IdentifierFilter` in `fairdm/api/filters.py` and `AbstractIdentifier.get_absolute_url` | The filter matches a value with its spaces removed, as ISNI "is written in groups of four and stored without them". The resolver address strips spaces too |

### The build's investigation

Read against `main` at `4d3c455b2`, after specifications 044 and 045 were delivered.

#### What the planning notes asked, answered

- **The prototype's screens and code.** Adopted as the design. The step, Your identity, the
  identifier rows and the ORCID panel are rebuilt on `main`'s parts. Its test provider, its
  provider switch and its `services.py` fakes are not carried over.
- **The ORCID provider.** Adopted: allauth's `orcid` provider, which `main` configures. The
  claim-on-connect guard is tested with it (decision D2).
- **One ORCID panel.** Adopted: one Cotton component draws the step's section and Your identity's
  card.
- **Rows with `c-list` and `c-contributor.row`.** Adopted for the ways to sign in and the email
  addresses, which are rows of a mark, a name, a meta line and an action. `c-contributor.row`
  takes a contributor, which a sign-in method and an email are not. The plan therefore draws these
  rows with `c-list` and its list items, not with `c-contributor.row` (decision D12).
- **Alert and help text.** Adopted: `c-alert` where the step explains why, the field's help text
  elsewhere.
- **Crispy for the rows.** Adopted: the rows' helper draws the fields, as the links' rows do.
- **ORCID and ROR records through the existing fetch.** Adopted: a new ORCID identifier queues
  `sync_contributor_identifier`, so linking reaches the record through it.

#### What already exists

| Piece the plan needs | Where the search stopped |
|---|---|
| Sign in to ORCID | An installed package: allauth's `orcid` provider and `provider_login_url` with `process="connect"` |
| Whether an ORCID application is configured | An installed package: `get_adapter().list_apps(request, provider="orcid")` |
| Unlinking and its refusals | An installed package: allauth's connections page and `validate_disconnect` |
| Email addresses and whether they are confirmed | An installed package: allauth `EmailAddress` |
| Which organizations an email shows a person works at | This repo: `Organization.domains()` and the host rule in `Affiliating.has_confirmed_email_at` (FS-005). The rule is lifted into a method both read (decision D13) |
| The frame, `StepView`, `?next=` return, `Onboarding.mark` | This repo, FS-006 |
| Repeatable rows | An installed package: django-mvp's `c-mvp.form.formset` with `layout="tabular"` |
| A row with an action at its end | This repo: `c-list` |
| A web-address row | Not needed: no identifier is a web address |
| The ORCID icon | This repo: `c-icons.orcid` |
| Checking a value is held by another profile | This repo: `AbstractIdentifier.clean` loops over every identifier model. Its comparison is exact, so the spaces-free comparison an ISNI needs is new code in one service |
| ResearcherID and ISNI constants | This repo: `fairdm/core/vocabularies.py` holds `ISNI`. `RESEARCHER_ID` is new code beside it |
| Linking puts the iD on the profile, unlinking takes it off | New code: one service class and two receivers |
| The guard on connect | New code in `SocialAccountAdapter.pre_social_login` |
| The identifier rows' form and formset | New code: `UserIdentifierForm` is a model form over the person collection that offers ORCID as a typed type, so it is not adapted (decision D11) |
| Your identity page | New code: a view, a template and the menu entry |

#### Findings that shape the plan

- `social_account_added` is sent only by `SocialLogin.connect`, which a sign-up never calls, so the
  receiver never runs on the sign-up path that already writes the iD.
- `social_account_removed` is sent by `disconnect` after the account is deleted, with the deleted
  account, so the receiver reads its `uid` to find the identifier to take off.
- An identifier held by the person already (linking the same iD again) needs no write.
- A person's confirmed-email rule: FS-005 reads only verified addresses. Your identity
  lists every address, so the organization note on an address is read per address.
- `AffiliationsStepView.next_url` returns the editing page for a person who finished setting up.
  The identifiers step does the same, so Your identity is not the only way back for them (D14).
- Migrations: none. The feature stores nothing new.
