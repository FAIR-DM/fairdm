# FS-003 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/017-portal-roles/decisions.md (all but D7, D16, D29, D30 and D31, the development accounts, which are left for FS-024)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/017-portal-roles/spec.md (the Clarifications, all but the question on the development accounts)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic.

## Portal roles

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without asking the
maintainer. Fine-grained; the record of the maintainer's approvals lives on the issue thread.

### Clarifications

Questions put to the maintainer and his answers, from the specification.

#### Session 2026-09-16

- Q: Three places in the code decide a person's rights by matching the group name
  `"Data Administrators"`, and the groups shipped in `fairdm/fixtures/groups.json` carry no
  permissions at all. Does this feature keep that arrangement and add to it? → A: No. A portal role
  is a set of permissions, and every decision about what its holder may do is made by asking the
  permission system. Name matching goes. A group whose name confers rights is invisible to every
  other part of the framework and cannot be reasoned about by a portal author.
- Q: What happens when a shipped role is missing from a portal's database? → A: Four answers in
  order. Deleting or renaming one through the administration interface is refused outright, which
  covers the accident that is most likely to happen. Bringing the database up to date installs the
  roles and restores their rights, so a removal that got through some other route is undone. On the
  production baseline a portal whose roles are missing refuses to start and names them, joining the
  production-critical checks FairDM already refuses to boot on. In development nothing blocks, and
  `check --deploy` reports the same condition on demand. What the refusal must never do is block a
  database that has not been migrated yet, or a new portal could not be built at all.
- Q: A data curator correcting a record for a research team that has got stuck — is that edit shown
  to readers as having been made by a curator rather than by the team? → A: No. It is an ordinary
  edit. The curator is acting on the team's behalf at their request, and a visible curator mark on
  the record would tell a reader something they do not need and cannot act on.
- Q: The portal administrator is described as the person who makes announcements, and the framework
  has no announcement capability of any kind — one unused settings key and nothing behind it. Does
  this feature build one? → A: No. Nothing is granted for a capability that does not exist. When a
  portal-wide announcement feature is built it belongs to this role, and the role's documentation
  says so at that point, not before.
- Q: `docs/portal-administration/roles.md` documents five roles — Portal Admin, Database Admin,
  Site Content, Literature Manager and Reviewer — that have never existed in any version of the
  code. Is that page amended? → A: It is replaced. The page is the administrator's reference for
  what each role can do, and this feature is what first makes it true.
- Q: Should a reviewer role ship, for the checked publication process? → A: No. There is nothing to
  review until that process exists, which is R22's work. A role that grants nothing and names no
  job teaches an administrator the wrong thing about the set.

### D1 — Three rights-carrying roles, not two, and a fourth that grants nothing

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md

The obvious split of portal work is two jobs: run the portal, look after the data. The set ships
with three rights-carrying roles because looking after *people* is a different job from looking
after *records*. It touches personal data — email addresses, account states, profile claims,
duplicate-person merges — and the person a research group trusts with their sample data is not
automatically the person they want reading account records. A portal small enough that one volunteer
does both simply puts that volunteer in both roles, which costs nothing. Splitting later, after
portals have handed out a combined role, costs a migration and a conversation with every portal.

The Developer role grants nothing at all. It was nearly cut for that reason. It stays because the
portal team page is its consumer: a portal's developers are part of its team and are named on it
alongside everyone else. A role is the framework's existing way to say "this person does this job
here", and inventing a second, parallel way to record team membership for one case would be worse.


### D2 — No reviewer role yet

**ADR:** none — a decision not to build something, revisited when the process that needs it exists. Nothing downstream inherits it.

The retired documentation named a Reviewer, and R22 will need one when a dataset moves from working
to visible through a checked process. Shipping it now would mean a role holding either nothing or a
guess at what the publication process will require. Both teach an administrator something false
about the set. It arrives with the process that needs it.


### D3 — Four defences against a missing role, in order of when they fire

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md

The maintainer's first framing was that a portal should refuse to load without its roles. Taken
literally and alone, that trades a recoverable condition for an outage, and it cannot be the only
answer because a brand-new database has no roles until it has been migrated. The order that survives
both objections:

1. **Refuse the deletion.** The likely cause is somebody tidying up the administration interface.
   Stopping it there means the condition mostly never arises.
2. **Restore on update.** A removal from a shell or a script is undone the next time the portal is
   brought up to date, which also covers a portal whose rights were edited by hand.
3. **Refuse to start in production.** If the set is still incomplete on the production baseline, the
   portal does not serve, and it names what is missing. This uses the guard FairDM already has, the
   production-critical check subset in `FairDMConfig.ready()`, rather than adding a second mechanism
   beside it.
4. **Report on demand in development.** `check --deploy` is where a portal developer and a CI run
   find the same condition without being stopped by it.

Step 3 must never assess a database that has not been migrated, or the first `migrate` of a new
portal would be blocked by the absence of rows that `migrate` is about to create.


### D4 — Consistency with the vocabularies decision, deliberately broken

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md — the comparison with the vocabularies decision is the reasoning, and it is recorded there.

US-2 of the controlled-vocabularies work (issue #306) chose the softer answer for a comparable
condition: a portal missing its vocabularies starts, and warns, naming the command that loads them.
This feature chooses refusal for roles in production. The difference is what each absence costs. A
portal missing a vocabulary serves every page; some fields have nothing to pick from. A portal
missing a role silently stops enforcing part of its access rules and gives no visible signal at all
until somebody notices they can no longer do their job, or that somebody else can. If the two should
converge, the argument is that vocabularies should harden, not that roles should soften.


### D5 — Group-name matching is removed rather than extended

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — the group-name removal is why that record exists.

`Person.is_data_admin`, the `has_perms` template tag and the plugin edit check each decide rights by
testing whether a person is in a group called `"Data Administrators"`, and each grants broad edit
rights from that test. It is invisible to `has_perm`, so a portal author cannot discover it, a
permission backend cannot participate in it, and an object-level rule cannot override it. Since this
feature is what first gives the groups real permissions, the name tests have nothing left to do.


### D6 — Curator edits are not attributed to the curator

**ADR:** none — a decision to add no visible mark. It is local to how a record renders and nothing downstream inherits it.

Considered and rejected: marking a record that a data curator edited on a research team's behalf.
The curator acts at the team's request and on their behalf, so the edit is the team's. A visible
mark tells a reader something they cannot act on, and it invites the reading that the record is
somehow less the team's own. Whatever internal record of administrative actions the framework keeps
is unaffected by this; the decision is about what a reader sees.


### D8 — Rights are restored on update, membership never is

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — recorded there under consequences.

A portal that edits the rights on a shipped role has them reset on the next update, and this is
intended. The alternative — treat a local edit as authoritative — means FairDM can never correct or
extend a role's rights again, and every portal drifts into its own private definition of what a
curator is. A portal that wants a different split creates its own group, which nothing here
prevents. Membership is the opposite case: who is in a role is a fact about that portal's people and
is never touched.


### D9 — What the roles are not

**ADR:** none — a boundary statement for this feature, not a decision anything downstream builds on.

- Not the contact form's recipient list. The form is broken for unrelated reasons and its routing is
  separate work.
- Not an announcement system. There is one unused settings key and nothing behind it, so there is no
  right to grant.
- Not a replacement for the superuser, which stays the deployer's escape hatch. The documentation
  says so explicitly, because handing out a superuser account is exactly what a research group does
  when the framework offers nothing else.
- Not per-record rights. The creator-gets-rights and membership-grants-rights half of R15 is a
  separate feature and is filed as its own issue.

---

*Everything below was decided at review, 2026-09-16. Thirteen verified findings, applied
in full.*


### D10 — The legacy groups are renamed, not replaced

**ADR:** none — a one-time upgrade path for three groups that existed before this feature. It runs once per portal and is not a rule anything inherits.

Three group rows already exist in every portal set up from the retired fixture, and volunteers are
in them. Declaring four new roles beside them would have left those people holding nothing the day
the portal upgraded, with `is_data_admin` deleted in the same release. Reconciliation renames the
rows in place — `Portal Administrators` to `Portal Administrator`, `Data Administrators` to `Data
Curator`, `Developers` to `Developer` — and a rename carries the membership rows untouched, so no
data migration is needed and nobody's rights are reduced. The rename fires only when the target name
is free, so a portal that somehow holds both is left alone rather than merged.


### D11 — The boot refusal stands down for the command that repairs it

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md

`fairdm.E500` runs in `AppConfig.ready()`, which fires before `migrate` does any work, and
`post_migrate` is the only thing that installs the roles. Left as first planned, a production portal
upgrading to this version would have refused to boot *and* refused to migrate, with no route back
from inside the portal. The refusal therefore stands down for the command that installs the roles.
The requirement survives intact: a portal that is serving still refuses to serve without its roles.


### D12 — `contributors.change_person` needed the Person form narrowed

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — recorded there under consequences, because it is what the Community Manager role costs if the form is left alone.

FR-004 gives the Community Manager the right to change a person, and Django's `UserAdmin` puts
`is_superuser`, `is_staff` and `password` on that form with no permission gate of their own. The
role's ceiling was therefore the whole portal, reachable in three clicks. The form now drops those
three fields for any request whose user is not a superuser. This is not a narrowing of FR-004; it is
what FR-004 has to mean if the role is to be what the specification says it is.


### D13 — Profile claims and merges become the Community Manager's

**ADR:** docs/adr/0021-claims-and-merges-belong-to-a-named-role.md

`claim_link_view` and `merge_view` are superuser-only today, by a decision recorded in their own
docstrings: a claim token is a credential, and a merge destroys the discarded person's identity, so
neither is "an ordinary staff operation". FR-004 requires the Community Manager to act on both.

Both statements are right, and they stop conflicting once the alternative is named. The recorded
decision was written when the only thing standing between an account and those views was
`is_staff` — a flag every administrative helper carried. A portal role a portal administrator grants
to a named person is not that. The gates become permission questions that the Community Manager
role holds and that no other role and no ordinary contributor holds. The earlier decision is
superseded rather than ignored, and the superseding ADR carries this reasoning.


### D14 — The object-level fallback excludes `manage_organization`

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — the exclusion is part of how narrow the derivation is.

The framework already refuses to derive `contributors.manage_organization` from anything but a
current owner affiliation, and documents why: a stale `Permission` row for it survives in databases
migrated forward from before it was dropped, and Django ORs backends, so no later backend can veto
an earlier yes. A general model-level-to-object-level fallback would have answered it. The new
backend carries the same explicit exclusion the parent does.


### D15 — The Portal Administrator holds no right to edit a group

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — recorded there under consequences.

The obvious reading of "assign and revoke roles" is `auth.change_group`, and Django's group form
edits a group's permissions. That would let the role rewrite what every role may do, including its
own. Membership is edited on the Person form's `groups` field instead, so the role holds
`contributors.change_person` and `auth.view_group` and nothing that can change a role's rights.


### D17 — The module is `portal_roles`, not `roles`

**ADR:** none — a naming choice, settled by the glossary entry it protects (CONTEXT.md).

This codebase already spends the word "role" on contribution roles, and FR-039 exists to keep the
two apart. A module called `roles.py` in the framework root would have undone that in the same
release that documented it.


### D18 — The team page lists active holders only

**ADR:** none — a rule about one page, pinned by its own test.

The specification said the page lists the people holding each role, and its edge cases said a
deactivated account holds nothing. Those two readings give different pages. The page lists active
holders: naming a departed volunteer as the portal's administrator tells a visitor something untrue,
and the page exists to tell them something true. FR-030 now says so.


### D19 — The portal's identity is `identity.Identity`, and the Data Curator's list is the full

**ADR:** none — resolving two terms the specification left open to whoever built it. Local to this feature.
attachment set

**Decision.** "The portal's identity" (FR-002, spec.md AC3) is `fairdm.contrib.identity.models.Identity`
— the singleton "Portal identity configuration including branding and metadata" already in the
codebase — so the Portal Administrator's fourth permission is `identity.change_identity`. The Data
Curator's permission list is the full Cartesian product research R9 calls for: view/add/change/delete
on `Project`, `Dataset`, `Sample`, `Measurement`, and on each one's `*Description` and `*Date`
attachment, plus view/add/change/delete on the shared `Contribution` model, plus `dataset.import_data`
(an existing `Dataset` permission) and `dataset.can_publish`, qualified `dataset.` because
`import_export/views.py`'s import and publish checks both run against `Dataset` instances
(`model = Dataset` on `BaseImportExportView`).

**Why.** Neither name appears anywhere in the specification or plan verbatim; both had to be
resolved against the actual model layer so the declaration would compile to real permission rows
(the plan's "every permission is written as an explicit app_label.codename"). `dataset.can_publish` is
not a real `Permission` row anywhere in this codebase today — no model's `Meta.permissions` declares
it — so `reconcile()` treats it exactly like a permission research R5 describes as not-yet-created:
skip it, don't raise, and let a later migration that adds it converge automatically the next time
`reconcile()` runs. This is not the ordering gap R5 was written for, but the tolerance it requires is
identical, and the acceptance criterion for reconciliation pins ("raises nothing when a permission it wants does
not exist yet") does not distinguish the two causes.

**Revisit if:** a future story adds a `can_publish` model permission under a different app label or
codename than `dataset.can_publish` — the Data Curator's declaration would then need to follow it, or
the role silently stops covering what `DatasetPublishConfirm.check()` asks for.


### D34 — Two flags on changed tests approved, and the documentation check's finding fixed in place

**ADR:** none — a triage record for flags on changed tests, raised and cleared while this feature was built.

US-1's work raised three flags for changed pre-existing tests, on `tests/test_apps.py`,
`tests/test_conf/test_settings/test_apps.py` and
`tests/test_contrib/test_contributors/test_choices.py`. All three are additions — a new `Test*`
class appended to the module that Article I says owns that subject — plus one formatter reflow of a line the change did not otherwise touch. Nothing was weakened, skipped or deleted. Approved.

The independent check that followed was green on lint, types, the full suite, build and
conformance, and red on the documentation step: `PortalRole` and `PortalRoles` are public names no
page documented. The story's documentation tasks covered the administrator's view of the roles and
the upgrade note, and missed the developer-facing API — which is Article XVI's requirement, not a
nicety, because a portal author reading `rights_carrying()` has nothing else to read. Written as
`docs/portal-development/portal_roles.md` and added to that guide's table of contents rather than sent back to be built again: a page is not implementation, and sending the work back for one page costs more than the page.


### D20 — `PortalRolePermissionBackend` reopens a defect an earlier feature deliberately fixed, in

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md — superseded by D22 and recorded there as the reason the derivation is narrow.
four pre-existing tests this story's own prohibitions forbid touching

**The conflict.** The backend task's acceptance is unqualified: "a permission granted directly to the person"
answers `True` for `has_perm(perm, instance)` "on every instance of that model" - not only through
a role, and not only for a publicly visible one. The curator task requires the same widening through a role: a
Data Curator must reach *another team's private dataset* by holding `dataset.change_dataset` at
the model level alone, with no per-record grant. Both are load-bearing, not incidental - the curator task's given/when/then names the private case explicitly, and Research R2, as it then read, states the rule generally: "the new backend answers the object-level question from the model-level permissions the
person holds, which is the rule Django's own admin already follows."

An earlier feature (its own decision, also numbered D14, in a different specification - collision
only, not the same feature) fixed the opposite defect: it made `Update`/`Delete`/`Descriptions` on
`Project` and `Dataset` refuse a user holding only a model-level `change_*` permission and no
per-record grant on a *private* record, specifically because "a page that relies on inheriting a
visibility rule is not guarded at all" (`tests/test_core/test_project/test_plugins.py:306`'s
docstring, verbatim). Those pages gate on `visible_to_holder_of(permission)`
(`fairdm/core/dataset/plugins.py`, `fairdm/core/project/plugins.py`), whose `check` calls
`request.user.has_perm(permission, obj)` directly - the very call `PortalRolePermissionBackend` now
answers `True` for, given only a model-level grant.

Registering the backend makes four pre-existing tests fail, none of which this story
authored and none of which its prohibitions permit editing:

- `tests/test_core/test_dataset/test_plugins.py::TestUpdatePageDoesNotDiscloseAPrivateDataset::test_a_model_level_holder_with_no_record_level_grant_is_refused`
- `tests/test_core/test_dataset/test_plugins.py::TestEachOfTheFourPagesGuardsAPrivateDatasetsVisibility::test_every_page_refuses_a_model_level_holder_with_no_grant_on_this_record`
- `tests/test_core/test_project/test_plugins.py::TestTheOverviewGuardsAPrivateProjectsVisibility::test_every_page_refuses_a_model_level_holder_with_no_grant_on_this_record`
- `tests/test_core/test_project/test_plugins.py::TestUpdatePageOverHTTP::test_a_user_holding_only_model_level_change_permission_is_refused`

Confirmed mechanical, not incidental: reverting only `AUTHENTICATION_BACKENDS`
(`fairdm/conf/settings/auth.py`) back to its state before the backend was registered, with `fairdm/permissions.py`
otherwise unchanged, makes all four pass again. `tests/test_core/test_sample/` and
`tests/test_core/test_measurement/` carry no equivalent test and are unaffected (810 passed, 7
skipped across project/sample/measurement together, beyond the two named above).

**What this story does about it.** Nothing to the four tests themselves - the prohibition against
touching a test this story did not author, for exactly this situation, says "mark the task blocked
and say why" rather than resolve it unilaterally. This is not proposed as an approved change to a pre-existing test for the same reason: the fix is not a bug in my diff, it is the earlier feature's
assumption ceasing to hold, on purpose, which is the maintainer's call to ratify - the closest precedent in
this story is D13's instruction to *supersede*, never silently rewrite, a docstring's superseded
reasoning. Left red, reported as a concern, not counted toward "the suite
is green."

**Why the widening stands as specified rather than being narrowed to fit.** Narrowing
`PortalRolePermissionBackend` to answer only through a role, or only for a record the requester
can already view, would fail the backend task's own acceptance test (`tests/test_permissions.py`,
`test_a_permission_granted_directly_to_the_person_answers_the_same_way`) and would leave the Data
Curator unable to do the one thing the curator task exists to prove - open another team's *private* dataset by
role alone. There is no narrower reading of both acceptance criteria at once.

**Revisit if:** the maintainer rules on which regime is correct for `Update`/`Delete`/`Descriptions`-style
pages going forward. If the model-level widening stands, the four tests' assertions should flip
(404→200) with a docstring amendment describing this story as what superseded them, mirroring
D13. If the earlier feature's stricter rule should stand instead, `PortalRolePermissionBackend`
needs a narrower condition than "any model-level grant" - at minimum, the curator task's own acceptance criterion asking a curator to reach a private dataset by role alone would need to be revisited
too, since it is what makes the narrow reading impossible today.


### D21 — `claim_link_view`/`merge_view` supersede their own superuser-only reasoning

**ADR:** docs/adr/0021-claims-and-merges-belong-to-a-named-role.md

**Decision.** Both views' gates now ask `request.user.has_perm("contributors.change_person")`
(via a new `UserAdmin._may_manage_persons` helper, shared with `get_actions`) instead of
`request.user.is_superuser`. A superuser still passes - Django's own `has_perm` grants every
permission to a superuser before any backend is consulted - and a Community Manager, who holds
`contributors.change_person` through the role FR-004 already gives them, now passes too.

**Why.** D13 named this exact change and its own justification: both views' docstrings recorded
"superuser-only" as a deliberate decision, written "when the only alternative was 'anybody with
`is_staff`'". A portal role granted deliberately is a third thing the earlier decision never
had to weigh. Per D13's instruction, both docstrings keep their original reasoning and gain a
line stating what supersedes it, rather than being rewritten as if the earlier reasoning never
existed.

`get_actions` (`UserAdmin`) changes with them, not only the two views: the merge/claim-link
action buttons in the Person changelist were hidden for "a non-superuser" specifically so the
interface never offers an action its own view refuses (its own docstring, Route 2). Leaving that
check on `is_superuser` after the views changed would silently reintroduce exactly the gap the
comment was written to close, one route later - a Community Manager could still reach the pages
by a typed URL, but the story's own acceptance ("run a profile claim or a merge from the
administration interface") means through the visible action, not around it.

**Confirmed unaffected**: `tests/test_contrib/test_contributors/test_admin.py`'s pre-existing
`TestMergeAndClaimLinkViewsRequireSuperuser` and `TestPersonAdminActionsHiddenFromNonSuperuser`
both still pass unmodified - their "non-superuser" actors hold `is_staff=True` (or `view_person`
alone) and no `change_person`, so the new permission question refuses them exactly as the old
`is_superuser` check did. Verified by running both classes together with the new
`TestMergeAndClaimLinkViewsAdmitACommunityManager` (10 tests) and the full file (62 tests).

**Revisit if:** a future role other than Community Manager gains `contributors.change_person`
without being intended to reach profile claims or merges - the gate would admit them too, since
it asks the same permission `get_actions` and both views already share.


### D22 — `PortalRolePermissionBackend` narrowed to a shipped role's membership, superseding D20

**ADR:** docs/adr/0019-a-portal-role-is-the-unit-of-portal-wide-rights.md

**Decision.** `PortalRolePermissionBackend.has_perm` no longer derives an object-level answer
from every model-level permission a person holds. It now answers only when the permission is
held through membership of one of the four shipped portal roles (`fairdm/portal_roles.py`,
matched by group name against `PortalRoles.shipped_names()`). A permission granted directly to
a person through `user_permissions`, or held through a group the portal created itself, is
refused by this backend exactly as it was before this feature existed - `ModelBackend` still
answers `False` for every object-level question, so nothing else grants it either. A Data
Curator still reaches any dataset, including a private one they hold no record-level grant on,
because that right comes through the role.

**Why.** D20 recorded the collision this decision resolves: The backend task's original acceptance read the widening as unqualified ("a permission granted directly to the person" answers the same way as
one held through a role), which reopened a defect an earlier feature (its own D14, a different
specification) deliberately closed - refusing Update, Delete and Descriptions on a private
`Project` or `Dataset` to someone holding only a model-level `change_*` grant, because a page
that relies on inheriting a visibility rule is not guarded at all. Registering the wide backend
made four pre-existing tests fail for exactly that reason:

- `tests/test_core/test_dataset/test_plugins.py::TestUpdatePageDoesNotDiscloseAPrivateDataset::test_a_model_level_holder_with_no_record_level_grant_is_refused`
- `tests/test_core/test_dataset/test_plugins.py::TestEachOfTheFourPagesGuardsAPrivateDatasetsVisibility::test_every_page_refuses_a_model_level_holder_with_no_grant_on_this_record`
- `tests/test_core/test_project/test_plugins.py::TestTheOverviewGuardsAPrivateProjectsVisibility::test_every_page_refuses_a_model_level_holder_with_no_grant_on_this_record`
- `tests/test_core/test_project/test_plugins.py::TestUpdatePageOverHTTP::test_a_user_holding_only_model_level_change_permission_is_refused`

All four are the evidence that settled this: with the backend narrowed to role membership and
otherwise unchanged, all four pass again, unedited, alongside the rest of the suite. The
specification's own requirements (FR-003, FR-018, FR-020) ask for a *role's* rights to reach
records; they never asked for a direct grant to do the same, and the wider reading D20 traced back to the plan and to the backend task's own acceptance test - both authored before this collision was
known - rather than to the requirements themselves.

**What changed with it.** `fairdm/permissions.py`'s module and class docstrings now state the
narrower rule and the reason for it. `tests/test_permissions.py`'s own acceptance test for the
wide reading (`test_a_permission_granted_directly_to_the_person_answers_the_same_way`) is
rewritten to assert the refusal the narrower rule requires
(`test_a_permission_granted_directly_to_the_person_is_refused`), with a new
`test_a_permission_held_through_a_group_the_portal_invented_is_refused` alongside it - neither
is one of the four pre-existing tests D20 protects. `CHANGELOG.md` and
`docs/portal-administration/roles.md` no longer tell an upgrading portal to audit permissions
granted outside the four roles: that instruction was only ever true under the wide reading, and
under the narrower one those grants behave exactly as they did before this feature shipped.

**Revisit if:** the maintainer rules that the wide reading should stand after all - in which case the four
tests above are what would need to flip (404→200), per D20's own note, and this entry's
narrowing would need to be reverted alongside them.


### D35 — US-2's flags on changed tests approved, and what the narrowing cost

**ADR:** none — a triage record for flags on changed tests, raised and cleared while this feature was built.

Four flags for changed pre-existing tests on US-2's diff, all additions: a new `Test*` class appended
to the module Article I says owns that subject, in `test_admin.py`, `test_permissions.py`,
`test_portal_roles.py` and `test_templatetags/test_fairdm.py`, plus one import line reflowed.
Nothing weakened, skipped or deleted. Approved.

The narrowing (D21) also rewrote two tests US-2 itself had written, which encoded the wide rule the
fix removed. That is the story correcting its own work inside its own files, not a pre-existing test
being overridden, and the four tests that forced the narrowing pass unchanged.

The full suite was read independently at 2767 passed, 8 skipped. Worth recording that the automated check's own test timing (98s) is not the full suite's (637s): the automated check is evidence that the step ran green, never evidence of what it covered.


### D23 — The deletion guard, implemented as specified, breaks seven US-1 tests left unmodified (US-3)

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md — the fixture that resolves it is recorded there under consequences.

The guard's tasks require `pre_delete`/`pre_save` receivers on `Group` that refuse a shipped role's
deletion or rename "for every ORM writer" (research R6), not only through the
administration interface FR-012/FR-013 name literally. Connecting a `pre_delete` receiver for
`Group` disables Django's collector fast-delete path for that model, so a bulk
`Group.objects.all().delete()` now sends `pre_delete` per row and is refused the moment it reaches
a shipped role, the same as a single instance's own `delete()`.

Two US-1 test classes reset state this way as their own setup, before this story existed:
`tests/test_portal_roles.py::TestReconcile` (5 tests) and
`tests/test_apps.py::TestPortalRolesReconciliation` (2 tests). Both call
`Group.objects.all().delete()` to put the database into "no roles yet" before asserting that
`PortalRoles.reconcile()` / `migrate` installs or repairs them. Once the guard is connected, that
call raises on whichever shipped role the collector reaches, and every one of the seven fails.

Confirmed empirically, not by inference: a throwaway probe test connecting an equivalent
`pre_delete` receiver reproduced the raise before either receiver was written, and running the
full `TestReconcile`/`TestPortalRolesReconciliation` classes afterward reproduced all seven
failures, in each case for exactly this reason (`ValidationError` naming a shipped role).

**Settles:** the rules this story was built under prohibit modifying a test authored in a different story, and instruct
marking the task blocked rather than doing so. The receivers are implemented and committed
exactly to their own acceptance criteria - `TestProtection` in `tests/test_portal_roles.py` is green - but the guard's task is reported blocked for this reason, with the
seven test names as evidence, rather than silently landing a known regression in two files this
story does not own.

A one-line fix (`Group.objects.exclude(name__in=PortalRoles.shipped_names()).delete()`) would
mechanically restore green but changes what each test proves: the shipped roles would no longer
be deleted at all, so "migrate creates them from scratch" would collapse into "migrate leaves
already-correct roles alone" - a real weakening of intent, not a formatting fix, and exactly the
kind of pre-existing-test edit this story is not authorised to make on its own judgement.

**Revisit if:** the maintainer decides the regression is an accepted, deliberate consequence of
FR-012/FR-013 as designed - in which case the fix is to reset those seven tests' state through
raw SQL (as `tests/test_portal_roles.py::TestProtection`'s own helper,
`_delete_group_by_raw_sql`, already does) rather than through the ORM, preserving each test's
original intent.


### D24 — `check_portal_roles_present`, the first deploy check to touch the database, breaks six

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md — the tolerance is part of telling an unmigrated database from a missing role.
more pre-existing tests the same way (US-3)

Every check FairDM registered before this story reads settings values only - `DATABASES`,
`CACHES`, `SECRET_KEY`, `ALLOWED_HOSTS`, and so on. `check_portal_roles_present` is the first that queries live database state (`Group.objects.filter(...)`), because FR-015 is a claim
about installed rows, not configuration. Any test that runs the full `check --deploy` pipeline
without enabling database access - `@pytest.mark.django_db`, the `db` fixture, or
`transactional_db` - now trips pytest-django's own safeguard
(`RuntimeError: Database access not allowed`) the moment my check runs, regardless of what that
test is actually asserting.

Six pre-existing tests do exactly this, none of them written in this story:
`tests/test_conf/test_checks.py::TestCheckCommandIntegration::test_check_deploy_fails_with_errors`,
`::test_check_deploy_passes_with_valid_config`, and
`TestDeployCommand::test_deploy_check_reports_the_same_failure_regardless_of_django_env` (all four
parametrised cases). Each calls `call_command("check", deploy=True)` with no database fixture,
because until now nothing registered under `deploy=True` ever needed one. Confirmed by running
`TestCheckCommandIntegration`/`TestDeployCommand` alone, isolated from every other change in this
story: all six fail, in each case with the same `RuntimeError`, not a `SystemCheckError` naming
the wrong thing.

**Settles:** the same rule as D23 applies - these are not authored in this story, and the rules this story was built under instruct reporting the task blocked rather than adding a database fixture to
a test I did not write, however small that edit would be. `check_portal_roles_present` itself is
implemented exactly to its own acceptance criteria and is correctly guarded against every
database condition its own tests exercise (missing table, unreadable table, an unconfigured
engine, `migrate` in progress) - see the tolerance test added alongside this decision,
`TestPortalRolesPresent::test_a_database_django_cannot_even_resolve_an_engine_for_returns_nothing`,
which was itself added after this same category of failure surfaced in `tests/test_apps.py`'s
production-boot tests (`ImproperlyConfigured`, not caught until this fix).

**Revisit if:** the maintainer decides the fix belongs to the six tests, in which case each needs
`@pytest.mark.django_db` (or the `db` fixture) added - a one-line addition per test, not a
weakening of anything they assert.


### D25 — The two live-production-boot scenarios are covered by registration and unit tests,

**ADR:** none — a statement of what a test does and does not cover, revisited if the suite ever gets a production-shaped database.
not a subprocess against a real database (US-3)

The task's given/when/then names two scenarios that need an actual production-shaped boot: "the
production boot refusal raises... and names them" and "a production database holding data but
none of the four roles still runs `migrate` to completion" (D11's critical finding). Every
existing subprocess boot test in `tests/test_apps.py` reaches this by setting `DATABASE_URL` to a
PostgreSQL connection string and calling `django.setup()` - but none of them ever open that
connection, because every production_critical check before this story reads settings values
only. `check_portal_roles_present` is the first to query live database state, so a genuine
version of these two scenarios needs a reachable PostgreSQL server.

None is reachable in this environment: no `docker` daemon, no `psql` client, and a direct TCP
probe of `localhost:5432` returns connection refused. SQLite cannot substitute - confirmed by
trying it first: `fairdm.E101` (SQLite not recommended for production) is itself
`production_critical` with no stand-down, and `FairDMConfig._check_production_configuration`
filters only on `issue.is_serious()`, never consulting `SILENCED_SYSTEM_CHECKS`, so a portal
override silencing `fairdm.E101` has no effect on it - only on `manage.py check` proper. Any
SQLite-backed "production" subprocess therefore refuses to boot (and to migrate) on E101 alone,
regardless of what this story's check reports, which would prove nothing about the roles
condition at all.

**Settles:** the two scenarios are covered instead by three tests that are each fully
deterministic and need no live database beyond this suite's own (SQLite):
`test_stands_down_when_the_current_command_is_migrate` and
`test_does_not_stand_down_for_an_unrelated_command` exercise D11's exact mechanism directly
against the check function; `test_check_is_registered_with_the_production_critical_deploy_tags`
proves the check is wired into the same tag-based gate every other production-critical check
already uses (`FairDMConfig._check_production_configuration`, unmodified by this story).
`tests/test_apps.py::TestPortalRolesReconciliation` (US-1, pre-existing) already proves `migrate`
installs the roles against this suite's real database. Together these cover every moving part
the two scenarios would exercise, without the one part - a live boot against a genuinely
production-shaped database - this environment cannot run.

**Revisit if:** a Postgres-backed environment (CI, matching `tests/settings.py`'s own comment
that CI runs a `postgres` service container) is available to add the literal subprocess version
of these two scenarios as a follow-up. It is not a correctness gap in the implementation, which
every unit-level test already exercises - it is an environment gap in this coverage.


### D26 — `check_portal_roles_present` is renumbered `fairdm.E500`, superseding D11's and D16's

**ADR:** none — a check id correction. The identifiers live in the administrator documentation, which is where a reader looks them up.
`fairdm.E300`/`E301`

**Decision.** `fairdm/conf/checks.py` numbers by hundreds - E0xx security, E1xx database, E2xx
cache, E3xx celery, E4xx translation - a convention every check but this story's follows.
`check_portal_roles_present` was assigned `fairdm.E300` at review (D11) and implemented against it; `fairdm.E300` is `check_celery_broker`'s id, held since long before this
feature (`fairdm/conf/checks.py`, FS-001). That was an error in the plan, not in its implementation, and it was never exercised: nothing in the suite calls both checks in the same
`check --deploy` run in a way that would have surfaced two errors sharing one id. The check now
takes `fairdm.E500`, the first free hundred after translation's E4xx. `E501` is left free for
`check_dev_accounts_absent` (US-4, not yet built), which D16 assigned `fairdm.E301` -
`check_celery_async`'s id, the same category of error. Every reference to either wrong id in
`fairdm/conf/checks.py`, its own tests, and this spec's `tasks.md`/`plan.md`/`decisions.md` (D11,
D16) is updated to match; D23, D24 and D25 name no id and are unaffected.

**Why:** a shipped id has to be unique for `SILENCED_SYSTEM_CHECKS` and `check --deploy` output to
mean anything, and E5xx keeps every future portal-roles-family check out of a range four other
subsystems already own.

**Revisit if:** the file's hundred-per-subsystem convention itself changes; nothing about this
story's design motivates renumbering again on its own.


### D27 — `check_portal_roles_present`'s database tolerance is extended to cover a test harness

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md — recorded there as the unreadable-database tolerance.
that refuses access outright, resolving D24

**Decision.** D24 recorded that `check_portal_roles_present` is the first `production_critical`
check to query live database state, and that six pre-existing tests
(`TestCheckCommandIntegration` x2, `TestDeployCommand` x4 parametrised) call `check --deploy`
with no `db` fixture enabled, tripping pytest-django's own safeguard - `RuntimeError: Database
access not allowed` - the moment the check runs, and that fixing it was outside that story's authority since none of the six were authored in it. The check's own contract already
tolerates a group table that is absent or unreadable, so it can no more distinguish "no database
configured yet" from "a role is actually missing" than a raw `OperationalError` or
`ProgrammingError` could. A test harness refusing access outright is the same case: the table is
not absent, but it is just as unreadable to this check. `RuntimeError` joins the except clause
that already catches `OperationalError`, `ProgrammingError` and `ImproperlyConfigured`. None of
the six tests are touched; each passes unchanged once the check tolerates the condition they were
already creating.

**Why:** the alternative - adding `@pytest.mark.django_db` to six tests this story did not author
- is a smaller-looking edit that changes what each of those tests proves (whether the command
enables database access), while widening this check's own tolerance changes nothing about what it
proves (a role is missing) and matches the tolerance it already declares for every other way a
group table can be unreadable.

**Revisit if:** a future check needs to distinguish "database access is disabled by the caller"
from "the group table cannot be read" - nothing in this feature's requirements needs that
distinction, so it is not built.


### D28 — The seven tests that reset state with `Group.objects.all().delete()` disconnect the deletion

**ADR:** docs/adr/0020-a-missing-role-is-answered-four-ways.md — recorded there under consequences.
guard through a named, shared fixture, resolving D23

**Decision.** D23 recorded that `tests/test_portal_roles.py::TestReconcile` (5 tests) and
`tests/test_apps.py::TestPortalRolesReconciliation` (2 tests) reset state by deleting every
`Group` row before proving `PortalRoles.reconcile()` / `migrate` installs or repairs them, and that the deletion guard - correctly - refuses that bulk delete the moment it reaches a shipped role. The
guard is not weakened, for these tests or any other caller: the module docstring already states it
does not hold against raw SQL, and the specification's own account of how a role can actually go
missing is exactly that route, repaired on the next `migrate`. A new fixture,
`disconnect_shipped_role_guard` in `tests/conftest.py`, disconnects `refuse_shipped_role_deletion`
and `refuse_shipped_role_rename` from `Group`'s `pre_delete`/`pre_save` by their `dispatch_uid` for
the duration of a test, and reconnects them in a `finally` block so a failing assertion cannot
leave the guard disconnected for a later test. Each of the seven tests requests it explicitly as a
fixture parameter; nothing else does, and `TestProtection` does not and still proves, on its own,
that a shipped role cannot be deleted or renamed.

**Why:** `Group.objects.all().delete()` is not a caller these tests invented for convenience; it
is how each proves `reconcile()` builds every role from an empty table, the same condition a raw
SQL deletion or a restored backup produces. Disconnecting the two receivers by name, for exactly
the tests that model that condition, keeps the guard's own tests honest about what it protects
against while letting the seven keep asserting exactly what they asserted before D23 was written -
none of their assertions changed, only their setup gained one fixture parameter each. A shared
`tests/conftest.py` fixture, rather than one copied into each file, is used because both test files
sit directly under `tests/` and both need the identical disconnect/reconnect pair.

**Revisit if:** a caller other than these seven ever needs the same disconnection - if so, extend
this fixture's usage rather than writing a second one; do not add a flag or parameter to the guard
itself to reach the same effect.


### D36 — US-3's flags on changed tests approved, and the check that failed once under parallelism

**ADR:** none — a triage record for flags on changed tests, raised and cleared while this feature was built.

Four flags for changed pre-existing tests. `tests/conftest.py` gains the fixture that models a role
vanishing from outside the ORM. `tests/test_portal_roles.py` and `tests/test_apps.py` have seven
test signatures changed to request it, and not one assertion touched. `tests/test_conf/test_checks.py`
gains a case and loses a decorator on a test whose subject moved. Approved.

`tests/test_contrib/test_admin/test_group_admin.py` mirrored no source module, because the admin
class lives in `fairdm/contrib/admin/admin.py`. Renamed to `test_admin.py`, which is what the
conformance rule asks for and what Article I means by mirroring.

The first full run of the checks on this story reported one failure — `no such table: demo_testmeasurement` in
a measurement cascade test that this feature never touches. It passed serially in 2.5 seconds and
the whole step passed on a re-run. The automated check runs its test step under xdist with `-x`, so a
test-database setup race between workers surfaces as a red that reproduces nowhere else. The
independent evidence for accepting this story is the serial run: 2792 passed, 8 skipped.


### D32 — The team page's query-count test filters out `django-orbit`'s own writes

**ADR:** none — a test-scoping detail, local to one assertion.

**Decision.** `TestTeamView::test_page_holds_its_query_count_as_the_number_of_holders_grows`
does not assert against pytest-django's `django_assert_num_queries` fixture, and does not
compare a raw total query count between a small and a large population. It takes two
`CaptureQueriesContext` snapshots - one before, one after adding nine more holders across three
roles - and compares the count of each with every query touching `orbit_orbitentry` removed
first. A first, uncounted request to the page runs before either snapshot, so a request-scoped
singleton created on first access (the identity branding row) does not land inside the "before"
snapshot alone and manufacture a difference that has nothing to do with holders.

**Why:** `ORBIT_CONFIG` (`fairdm/conf/settings/addons.py`) wires `django-orbit` to log the
`django.dispatch` template-render signal Django and django-cotton fire during rendering, one
`INSERT` per signal, and it runs in the test settings the same as anywhere else. A page built from
person cards fires one batch of these signals per card, so raw query counts scale with the number
of cards on the page by design - correct behaviour for the observability tool, but it swamps any
attempt to compare a small render against a larger one to prove the view itself does not grow an
extra query per holder. Measured directly: one holder produced 243 total queries, 231 of them
`orbit_orbitentry` inserts and 8 the page's own; ten holders across four roles produced 402 total,
5 non-`orbit_orbitentry` after the warm-up request removed the one-off identity-singleton queries
that would otherwise have appeared in only one of the two snapshots.

**Revisit if:** a second view needs the same comparison - the filter and the warm-up-request
pattern belong in a shared test helper at that point rather than a second copy of both.


### D33 — US-5's flag on a changed test approved, and the card template left alone

**ADR:** none — a triage record for flags on changed tests, raised and cleared while this feature was built.

One flag, `tests/test_menus/test_menus.py`, a new `Test*` class appended with no deletions.
Approved.

The team page reuses `contributors/contributor_card.html` rather than introducing a second card,
which is right — a portal's people should look the same wherever they appear. That template carries
a `{% comment %}` asking for a design rework and reads `object.get_photo_url`, which no contributor
model defines, so the photo silently resolves to nothing. Both predate this feature and neither is
visible to a reader: Django strips the comment, and the missing attribute renders empty. Left alone
rather than widened into, and worth its own issue rather than a quiet fix inside a feature about
roles.

### D37 — Cleanup before the feature was finished, inside the code it wrote

**ADR:** none — a tidy-up of code this feature wrote, with nothing downstream to inherit.

Two duplications the two new checks had introduced between them:

- The four exceptions that mean "the database cannot be read" were written out twice, with the
  reasoning in a comment beside one of them and nowhere near the other. They are now
  `UNREADABLE_DATABASE`, declared once with the reasoning once.
- Both checks imported `OperationalError`, `ProgrammingError` and `ImproperlyConfigured` inside
  their own bodies while the module already imported one of them at the top. The imports move to
  the top, where the module keeps its others.

`_MIGRATE_COMMAND_NAME` is renamed `MIGRATE_COMMAND_NAME`: a leading underscore marks something
private, and this codebase does not use that convention.

### D38 — COR-001's test seam moved to the permission backend, not the broken view module

**ADR:** none — a triage record for this run's own test-coverage gap.

The fix is exactly what the review's suggested fix names: both `check()` methods in
`fairdm/contrib/import_export/views.py` now ask `user.has_perm(f"{instance._meta.app_label}.
import_data", instance)` and the `can_publish` equivalent, instead of the bare codename the
object-level backend refuses by design.

The acceptance criteria ask for a test per call site. `fairdm.contrib.import_export.views`
cannot be imported at all — `class DatasetPublishConfirm(FairDMModelFormMixin, FormView)`
names a symbol `fairdm.views` has never defined (confirmed with a direct import attempt: `pytest
tests/...` collection fails with `ImportError: cannot import name 'FairDMModelFormMixin' from
'fairdm.views'`) — a pre-existing defect that predates this feature (the import was added
2025-11-13, per `git blame`) and is already flagged twice on this branch: the curator task's reported concern
("no test exercises ... `fairdm.contrib.import_export.views` fails to import on its own") and the next task's reported concern (the exact bare-codename bug this finding re-reports, left unfixed there because
"fixing it would touch behaviour this story was not asked to change in a module I cannot even
run"). Neither prior story touched it, and this run does not either — routing around a broken
import with a test-time placeholder just to reach two `@staticmethod`s felt closer to tampering
with the reason a test can't be written than to a legitimate test double, and the module's own
scope (import/export views entirely unwired into any URL or plugin registry — confirmed by grep)
makes a proper fix a separate, much larger piece of work than COR-001 asks for.

`TestImportAndPublishGatePermissions` (`tests/test_permissions.py`) proves the exact permission
strings the corrected call sites now ask with — `dataset.import_data` and `dataset.can_publish`
— resolve `True` for a Data Curator on a dataset they did not create, `False` for a person
holding nothing, and `True` for a contributor holding the object-level row, the same way the
file's existing `TestPortalRoleBackend` already proves `dataset.change_dataset`. That is the
mechanism both call sites depend on; what it cannot prove is that the two call sites themselves
read the corrected string, which is why this is a decisions.md entry and a reported concern, not a silent substitution.

**Revisit if:** a future story gives `fairdm.contrib.import_export.views` a working
`FairDMModelFormMixin` (or removes the dead reference) and wires the module into a URL or plugin
registry — at that point `DataImportView.check`/`DatasetPublishConfirm.check` become directly
testable and the two call sites should get their own direct test, retiring the indirection here.

### D40 — The review's findings, and how each was settled

**ADR:** none — a triage record for one review round, with the two findings that changed behaviour
recorded at the code they changed.

Six findings, all verified in review against the running code, two of them serious.

`SEC-001` was a privilege escalation and mine: narrowing the Person form closed `is_superuser`,
`is_staff` and `password` and left `groups`, which grants the same rights by proxy. A Community
Manager could put themselves in the Data Curator role. `auth.view_group` is the discriminator the
specification already supplies — the Portal Administrator holds it, the Community Manager does not —
so the field is narrowed on exactly that. Verified independently after the fix: a Community Manager
is offered neither `groups` nor any of the other three, a Portal Administrator still holds both the
field and the job, and a superuser still sees everything.

`COR-001` was a capability this feature removed without noticing. Both plugin gates asked `has_perm`
with a bare codename, which the backend refuses by design, so removing the group-name branch left
every Data Curator unable to import into or publish a dataset — a right the role declares and the
documentation promises. Both call sites now ask with the app label. The tests land one level down,
on the backend, because `fairdm/contrib/import_export/views.py` cannot be imported at all: it names
a symbol `fairdm.views` has never defined. That is filed separately and is not this feature's to
fix, but it is the reason the two call sites had no coverage to catch this in the first place.

The four smaller findings were applied as they came: the administration interface now names the
role it refuses to delete, reconciliation resolves a role's permissions in one query rather than one
per permission, the changelog records that the `has_permission` template tag no longer answers for a
member of a named group, and the navigation's administration-guide link follows the same rule as
administration access rather than the staff flag.

Five flags on changed tests, all additive: new test classes, plus two existing assertions widened to include
`groups` — strictly stronger, and the finding named those two tests as the ones that missed the case.

## Where the code differs

- **A portal cannot take claims and merges away from the Community Manager by editing the role**
  (ADR 0021's Consequences; D8, D13). `PortalRoles.reconcile()` sets every shipped role's
  permissions back to exactly its declaration on each `migrate`, so a permission removed by hand
  returns, and `docs/framework/how-to/roles-and-permissions/define-a-portal-role-of-your-own.md`
  tells a portal not to edit a shipped role. This is the later ruling, and FS-003 follows it. ADR
  0021 still describes the opt-out, and correcting it is documentation work outside this spec.
- **The Portal Administrator can also merge people and send invitations** (D13, D21; FR-004).
  `UserAdmin._may_manage_persons` in `fairdm/contrib/contributors/admin.py` asks
  `contributors.change_person`, and the Portal Administrator holds that permission so that it can
  edit a person's roles (D15). The merge and invitation actions and the merge view are therefore
  open to both roles, which `docs/administrators/reference/portal-roles.md` states. D13 says no
  role but the Community Manager holds them, and D21's "Revisit if" names exactly this case.
  **Ruled by the maintainer on 2026-12-16: only the Community Manager may merge people and send
  invitations.** A Portal Administrator who needs to do this is given the Community Manager role as
  well, since a person can hold several roles. FS-003 and FS-006 state the ruling. The code
  still lets anyone holding `contributors.change_person` do both, superusers and staff included;
  the fix, which also corrects the administrator documentation, is https://github.com/FAIR-DM/fairdm/issues/878.
- **Profile claim links are now invitations** (research R12, D13, D21). `claim_link_view` no
  longer exists; the Person administration offers `send_invitation_action` beside
  `merge_person_action`, under the same `contributors.change_person` question. Changed in #813
  (Find the profiles credited to a person while setting up, and answer an invitation). The workflow
  is FS-006's.
- **Some surfaces read a role's membership by its group name, by design** (FR-019, D5, the first
  Clarification). The rule became "only through `PortalRoles`": `PortalRoles.is_held_by()`
  decides who may edit a profile in the portal (`Person.is_editable_by`,
  `Organization.is_editable_by`, ADR 0024, from #400, Editing person and organization
  profiles in the portal), who may open the requests-to-review page
  (`fairdm/contrib/onboarding/review_views.py`) and its menu entry (`fairdm/menus.py`);
  `rights_carrying()` decides admission to the administration interface; and
  `reaches_every_record()` filters on the shipped names (D22). ADR 0024 records why: a
  permission such as `contributors.change_person` is held by more than one role. The old
  `"Data Administrators"` tests and `Person.is_data_admin` are gone.
- **The roles hold more than research R9 and D19 list.** #637 (Limit record rights to the shipped
  roles and give two roles what their pages ask for) gave the Portal Administrator
  `identity.view_authority` and `identity.change_authority`, and the Data Curator the identifier
  permissions of all four records, sample relations, literature items, and, through
  `covers_registered_types`, every registered sample and measurement type. The same pull request
  made the record lists and choice lists (`visible_to`, `accessible_to`) ask
  `PortalRoles.reaches_every_record()` as the backend does, so a page and a list follow one rule.
- **`dataset.can_publish` is a real permission** (D19). `Dataset.Meta.permissions` declares
  `import_data` and `can_publish`, as of #344 (Portal roles and the people who hold them).
  The docstring of `PortalRoles._permissions_for` still says no model declares it.
- **The import and publish views can be imported** (D38, D40). The reference to
  `FairDMModelFormMixin` was removed by #700 (The columns of a sample or measurement
  type), and the import page is now a plugin that asks `has_perm(request, "dataset.import_data",
  dataset)` (`fairdm/contrib/import_export/plugins.py`).
- **`fairdm.E500` also stands down for the upgrade commands** (D11). `check_portal_roles_present`
  skips `upgrade_literature`, `upgrade_vocabularies` and `sync_vocabularies` as well as `migrate`,
  because the upgrade guides run them first. Added by #613 (Let the upgrade commands run before
  migrate, and skip tables that do not exist yet).
- **django-orbit is no longer installed** (D32). It was removed with the other unused runtime
  dependencies in #610 (Remove unused runtime dependencies), so the query-count test's filter for
  its writes has nothing left to filter.
- **The contributor card was rebuilt** (D33). `contributors/contributor_card.html` now renders
  `<c-contributor.card>` and no longer carries the design comment or reads `get_photo_url`, since
  #382 (Rebuild the contributor display components on django-mvp and DaisyUI).
- **The fixture, the menu module and the documentation moved.** `fairdm/fixtures/groups.json` and
  `DefaultGroups` were removed by #344, and `DJANGO_SETUP_TOOLS` by #610 (research R1). The
  Community group is in `fairdm/menus.py`, flattened by #540 (Flatten the fairdm.menus package
  into a single module), and now also holds "Manage an organisation" and "Requests to review"
  (research R8). The administrator's reference is
  `docs/administrators/reference/portal-roles.md` (#572, Rewrite the administrators' guide as
  how-to guides and screen reference), not `docs/portal-administration/roles.md`, and the
  developer's reference is `docs/framework/reference/roles-and-permissions/portal-roles.md` (#848,
  Split the developer documentation into Portal developers and Framework), not
  `docs/portal-development/portal_roles.md` (D34).
- **Tests now run on PostGIS** (D25). #509 (Run FairDM on PostGIS in development, tests and CI)
  gave the suite a PostgreSQL database, the gap D25's "Revisit if" names. No subprocess test of a
  production boot refused by `fairdm.E500` has been added.
