# FS-005 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/spec.md (the clarifications on organisations, affiliations and ownership)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/decisions.md (the organisation, membership, ownership and synchronisation sections)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/spec.md (the clarifications on the organisation's page and on both pages)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/decisions.md (the organisation's page and what both pages share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/spec.md (the clarifications on editing an organisation and on both editing pages)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/decisions.md (every section that bears on editing an organisation)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/spec.md (the clarification the ROR lookup follows)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/decisions.md (the ROR lookup's share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/spec.md (the clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/decisions.md
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/spec.md (the clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/decisions.md

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. Questions under a **Clarifications** heading were put to the maintainer and are kept as they were answered.

## The organisation record, membership and ownership

Every disagreement between the specification written on 2026-02-18 and the code as it stands on
2026-08-20, and how each was settled. Decisions marked **ruled** were settled by the maintainer.
Decisions marked **self-resolved** were settled against the repository's own conventions, the
sibling specifications, or evidence in the code, and are recorded here for veto.

The original text was accompanied by a task list of 174 items, every one of them marked complete.
Those marks are not treated as evidence anywhere below. The clearest reason why: the whole of its
Phase 7, "Organisation Ownership by Authenticated Users", is marked complete, and the mechanism it
describes was deleted by migration `0017_remove_manage_organization_permission`.

### Clarifications

#### Session 2026-08-20

The original text was written on 2026-02-18. It described a system that is substantially not the one
that shipped: nineteen requirements, six user stories, and a task list of 174 items every one of
which was marked complete — including the whole of the organisation-ownership story, whose mechanism
a later migration deleted. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

- Q: The original text scopes itself to "developer-facing" concerns, but the application ships
  browse pages, create pages, nine plugins, forms, widgets, a bulk importer and a component library
  that no requirement mentions. Does this specification own them? → A: No. Views, plugins and
  anything that creates, edits or deletes through the portal are deferred to a later specification.
  The administrative interface stays (D1).
- Q: The document covers four unrelated concerns at once. Should it be split into one specification
  for people and one for organisations? → A: No. The seam is wrong — most of the behaviour lives on
  the shared base, and the relationships cross both types. External identifier synchronisation and
  metadata export are lifted out into their own specifications instead (D2).
- Q: If synchronisation is lifted out, does the identifier record go with it? → A: No. The record
  stays here as data — that a contributor carries typed external identifiers, and the rules on them.
  Fetching, refreshing and recording the outcome of a fetch belong to the synchronisation
  specification (D3).
- Q: Three of the seven fields the original text names for an organisation do not exist. Which are
  wording and which are unbuilt? → A: Logo and URL are wording — they are the shared profile image
  and the shared list of related resources. Organisation type is genuinely unbuilt and stays, drawn
  from the set the ROR registry defines (D6).
- Q: An affiliation is required to carry a "role", and carries a membership type instead. Is a
  person's position at an institution something a portal records? → A: Not for now. "Role" already
  means what a contributor did on a record, and a second unrelated meaning would collide with it
  (D7).
- Q: A portal administrator who is staff but not a superuser is refused management of an
  organisation, and the test suite asserts that refusal is correct. Which is intended? → A: Neither
  is settled here. The requirement's intent is right and its home is wrong — it waits on the
  specification that defines a portal's default administrative roles (D10).

### D1 — Views, plugins and portal editing leave; administration stays

**Ruled.**

The original text scoped itself to "developer-facing aspects: data models, managers, utilities, and
templatetags". The application ships a great deal more than that with no requirement covering any of
it: two browse pages and two create pages (`views/person.py:14`, `:49`, `views/organization.py:15`,
`:36`), nine plugins registered against contributor and record pages (`plugins/person.py`,
`plugins/shared.py`), two filter sets, a bulk spreadsheet importer that calls the live ROR and ORCID
services (`resources.py:9`), ten forms, five widgets and a component library of some twenty
templates.

Views, plugins and anything that creates, edits or deletes through the portal are deferred to a
later specification. The Django administrative interface stays in scope, because with the portal's
own editing pages deferred it is the only way this data is maintained at all.

The template tags `by_role` and `has_role` (`templatetags/contributor_tags.py:7`, `:22`) go with the
views despite the original text naming template tags in its scope line. They exist to render a
contribution list on a page. They are tested and working, and nothing is done to them here.

### D2 — The specification is not split by contributor type; two concerns are lifted out

**Ruled**, against a proposal to split it into one specification for people and one for
organisations.

The seam is wrong. Almost everything the specification is about lives on the shared base
(`models.py:48`) — name, other names, image, related resources, location, configuration, credits,
identifiers. `Person` (`:518`) adds the account, and `Organization` (`:876`) adds a parent, a city
and a country. A split would produce one large specification and one thin one, and the relationships
cross both types: an affiliation *is* the person-to-organisation link, and a contribution links the
base rather than either subclass.

What made the document large was that it bundled four unrelated concerns. Deferring views removes
one. Two more are lifted into specifications of their own:

- External identifier synchronisation, which serves G15, has its own external dependencies and its
  own failure modes.
- Contributor metadata export, which serves G10 and G14.

Both are routed out as feature requests rather than renumbered, so this specification keeps its
number and the branch and issue history that cites it stays valid.

### D3 — The identifier record stays; what fills it leaves

**Ruled.**

`ContributorIdentifier` (`models.py:1200`) is two things: a record in the contributor family — a
person has an ORCID, an organisation has a ROR — and the trigger point for fetching from those
registries, through a lifecycle hook at `models.py:1212`.

The record stays here. The hook, the task, the HTTP clients, the refresh schedule and the outcome of
a fetch belong to the synchronisation specification, and so do the two fields that hold what was
fetched and when (`last_synced` at `models.py:143`, `synced_data` at `:154`), which mean nothing
without it. Those fields are left in place untouched.

### D5 — There was never a model called `OrganizationMembership`

**Self-resolved.**

A clarification in the original text records a "critical constraint": that production databases
already use `OrganizationMembership`, and that migrating those records to `Affiliation` must be
planned so that no data is lost. FR-003a made that migration a requirement, and an edge case asked
how a partial failure would be detected and rolled back.

No model of that name has ever existed in this repository. The string appears nowhere in any Python
file. What existed was `OrganizationMember`, created in `migrations/0001_initial.py:452` and renamed
by `migrations/0012_rename_to_affiliation.py:14` — a single `RenameModel` operation, which is a
table rename. No rows are copied, so no rows can be lost, and there is no partial state to detect.
An alias `OrganizationMember = Affiliation` remains at `models.py:873`.

The requirement and the edge case are dropped as premised on a model that was not there. This is the
clearest instance in the audit of a specification describing an imagined system rather than the
built one.

### D6 — An organisation's logo and URL are wording; its type is real work

**Ruled.**

The original FR-002 names seven fields for an organisation. Three are absent under those names, and
they are not equally absent:

- **Logo** is the shared profile image (`models.py:97`), which the organisation form already labels
  as a logo in its help text. Wording.
- **URL** is served by the shared list of related resources (`models.py:127`), an unvalidated JSON
  list. Loose, but present. Wording.
- **Organisation type** does not exist in any form — no field, no vocabulary, no choices, nothing in
  the models, `choices.py` or any migration.

The first two are corrected in the specification's language. Organisation type is unbuilt work that
stays, and it takes its values from the controlled set the ROR registry defines, since ROR is
already the identifier an organisation carries.

### D7 — An affiliation carries a membership type, not a position

**Ruled.**

The original FR-003 requires "role and time period tracking" on an affiliation. The period is real.
There is no role field. What exists is `type` (`models.py:799`): pending, member, administrator,
owner — an authorisation level, not a job title. A portal cannot record that someone is a professor
or a technician at an institution.

No position field is added. "Role" already means something specific and load-bearing here — the
controlled vocabulary on a contribution saying what someone did on a record, which `CONTEXT.md`
defines as the house meaning. A second, unrelated "role" on affiliation would collide with it. The
requirement is reworded to say membership type. If a portal ever needs positions, that is a later
addition under a different name.

### D10 — Portal administrative roles are a later specification

**Ruled.**

The original FR-010g requires portal administrators to keep full management access to every
organisation. The code does not give it to staff who are not superusers.
`OrganizationPermissionBackend.has_perm` (`permissions.py:98`) delegates to guardian with a comment
claiming it "handles staff/superuser"; guardian short-circuits for superusers only, and Django's
model backend returns nothing at all for an object-level check. The test suite asserts the refusal is
correct (`test_permissions.py:274`).

The result is incoherent in the administrative interface: a staff administrator can open an
organisation's page, because that is a model-level permission, and is then refused the ownership
action on it (`admin.py:451`).

The requirement's intent is right and its home is wrong. Which portal-wide administrative roles exist
and what they may do waits on the specification that defines them, and this document says nothing
about it. Nothing is changed in the code beyond the comment at `permissions.py:98`, which is
corrected so that it stops describing behaviour that does not happen.

### D12 — Deleting a parent organisation no longer deletes its children

**Ruled.**

`Organization.parent` is declared `on_delete=CASCADE` (`models.py:894`). Deleting a university
deletes every department beneath it, their contributor records, and every affiliation pointing at
them. Nothing in the specification says that should happen, and the loss is not recoverable.

Changed to `SET_NULL`, which the field already permits. A deleted parent leaves its children with no
parent, and their members and credits untouched.

### D13 — Ownership is derived, not granted, and the specification follows the code

**Self-resolved.**

The original text requires ownership to be a `django-guardian` object-level permission granted to a
person, synchronised with an owner affiliation by a lifecycle hook. None of that is how it works.
Migration `0017_remove_manage_organization_permission` deleted the permission itself, the stored
guardian rows for it, and the declaration on the model. `Affiliation` carries no lifecycle hook at
all. `OrganizationPermissionBackend` (`permissions.py:102`) instead answers the question at check
time by looking for an owner affiliation.

Settled in the code's favour, and the specification is rewritten to describe derivation. A stored
permission is a copy of a fact, and a copy can fall out of step with what it copied; deriving it
means the two can never disagree, and a demotion takes effect on the next check with no revocation
step to forget. The migration's own docstring gives this reasoning, so the change was deliberate
rather than drift.

Two tests still describe the old mechanism in their names and docstrings while passing because of the
new one (`test_models.py:259`, `:271`), and two comments claim lifecycle hooks are involved
(`test_permissions.py:48`, `:208`). All four are corrected.

### D19 — Tests that assert a defect, or pass for the wrong reason, are rewritten

**Self-resolved.**

The audit reconciled each requirement against a passing test, and several tests turned out not to
cover what their names claim. Each is rewritten as part of the work that touches its subject:

- `test_models.py:76` asserts a person is not claimed after an email address is set. `is_claimed` is
  a plain field that nothing recomputes, so the assertion holds however the code behaves.
- `test_admin.py:223` claims to cover the sub-organisation inline and asserts that the page contains
  either "parent" or "sub". The parent form field alone satisfies it, so it passes with no inline
  present — which is the current state.
- `test_tasks.py:231` claims to cover a 500 from the ROR service. Its mock never raises on
  `raise_for_status`, so the retry path is never entered and the test passes through an unrelated
  branch. Carried to the synchronisation specification with the code it covers.
- `test_transforms.py:47` is named for exporting a person's affiliation and asserts nothing about
  affiliation, behind a comment saying affiliations are not exported. They are. Carried to the export
  specification.
- `test_managers.py:61` claims `claimed()` excludes inactive people. It filters on the claim value
  only, and the test passes because its fixture never sets that value.
- `test_transforms.py:218`, `:228` "validate" a stub by passing it well-formed dictionaries. They
  would pass if the method were deleted. Carried to the export specification.

`ghost()`, `invited()`, `real()` and `active()` have no tests at all, and no test links a credit to a
sample or a measurement.

### Routed out

Findings that are real and are not this specification's work.

- **External identifier synchronisation** — a specification of its own (D2, D3). Carries: the sync
  fires only when an identifier row is created and never when its value changes, because the only
  lifecycle hook is `AFTER_CREATE` (`models.py:1212`); the periodic refresh task exists
  (`tasks.py:166`) and nothing schedules it, there being no beat schedule anywhere in the repository
  and the beat service commented out at `docker-compose.yml:53`; no field records whether a fetch
  succeeded or failed, so a permanently failing identifier is indistinguishable from one never
  tried; `Retry-After` is read into a warning string and discarded (`utils/transforms.py:495`); and
  the task writes `last_synced` twice, the second overwriting the first (`tasks.py:81` against
  `models.py:219`).
- **Contributor metadata export and citations** — a specification of its own (D2, D11).
- **The contributor configuration store, including privacy** — a later specification (D9).
- **Portal administrative roles** — a later specification (D10).
- **The Datasets tab on every contributor page returns a server error.** `ContributorDatasets`
  (`plugins/person.py:74`) sets no page title, so the title falls through to a model attribute the
  class never sets. Confirmed by request against a running portal, not by reading. A view, and so
  deferred by D1, but a live fault and raised as a bug.
- **The administrative claim-link action raises `NoReverseMatch`.** The claiming routes are commented
  out (`urls.py:12`) and the application is included without a namespace
  (`fairdm/conf/urls.py:18`), while the action reverses `contributors:claim-profile`
  (`admin.py:295`). Belongs to FS-006; raised as a bug.
- **Dead code left in place.** Seven names are defined and never imported anywhere, including tests:
  `ContributorFilter`, `PersonSelect2Widget`, `OrganizationSelect2Widget`, `UserIdentifierForm`,
  `UserIdentifierFormSet`, `OrganizationProfileForm` and `UserProfileForm`. One of them,
  `AffiliationForm` (`forms/forms.py:89`), carries a real access-control policy that runs nowhere:
  a new membership is pending if the organisation already has an owner or an administrator, and a
  member otherwise. All are view-layer and are left alone by D1, to be settled by the specification
  that inherits them.
- **A registered plugin with no content and an empty module.** The Network tab
  (`plugins/person.py:118`) renders an empty page, and `plugins/organisation.py` is a zero-byte file
  that `plugins/__init__.py:1` imports. Deferred by D1.

---

### D21 — What the review changed

**One reviewer, four lenses, one round.** The fourth lens exists to challenge the reconciliation,
because deciding a task is already done is the judgement in this work most likely to be wrong and
the only one whose error is silent. It found six ticks that should not have been there, and both of
the two judgement calls it was asked to test came back with an answer worth having.

**Three findings that are defects in the code, not in the plan.**

- **Crediting replaces roles instead of accumulating them.** Both entry points call
  `roles.set()` (`models.py:470` and `models.py:1127`). Crediting the same person a second time
  under a new role silently discards the role recorded the first time. FR-031 requires
  accumulation, `CONTEXT.md` states it as a standing principle, and the test ticked against it
  asserted only that a duplicate pairing raises. Folded into the task that owns the roles field.
- **A fourth site decides claim status from the wrong thing.** D8 listed three; `Person.clean()`
  (`models.py:572`) is a fourth, refusing removal of an email address when the account has a usable
  password and is active rather than when it is claimed. A person who claimed through social login
  can therefore clear their address, and a ghost who was given a password cannot. The test named
  for this behaviour never claims anyone, so it passes whichever way the code reads.
- **The lifecycle hook that withdraws rights does not fire on a queryset delete.** django-lifecycle
  runs `AFTER_DELETE` from the model's own `delete()`, which `QuerySet.delete()` bypasses
  altogether. FR-036 does not qualify how the credit is deleted. Verified in the installed library
  rather than assumed.

**One finding that would have widened access.** The task rewriting the ownership-transfer
administrative action named no authorisation check, while the code it replaces gates on the
object-level right (`admin.py:451`). Someone building from a task list deliberately written as
though the repository were empty would have dropped the gate. The clause is now in the task.

**Both judgement calls, answered.**

- Striking the two tasks that asked for a stored permission record was **right**. The reviewer
  traced every consumer of the permission name: nothing performs a database lookup of the
  permission row, and nothing assigns it, so re-declaring it would reintroduce precisely what
  FR-027 forbids.
- Ticking the credit-withdrawal task was **half right**. The argument that renaming working code to
  match an invented file name is churn holds. The argument that a lifecycle hook and a signal
  receiver are the same mechanism does not, which is the finding above.

**And three that removed work**, which is the direction this review is cheap in: a task asking for
an identifier mapping that already exists and that no requirement asks for is struck; a task adding
three administrative screens is narrowed to the one the story actually describes, which also removes
the bulk-delete surface that made the lifecycle gap reachable; and a clause asking for a related-name
default is dropped from a task that is otherwise complete, because the accessor is already declared
explicitly.

The plan's ordering paragraph said migrations were written first in a single task while the task
list wrote one per story. The task list was right and the paragraph is corrected.

**After the review: 30 of 143 reconciled done, 110 open, 3 struck.**

### D23 — `AffiliationQuerySet.primary()` composes onto the manager despite returning an instance

**Self-resolved**, as the work on composing the managers asked: decide deliberately rather than silently.

`AffiliationQuerySet.primary()` (`managers.py`) returns `.filter(is_primary=True).first()` - an
`Affiliation` instance or `None`, not a queryset. That instruction read this as meaning
`primary()` "cannot be composed by `from_queryset` as it stands" and required a deliberate choice:
make it return a queryset and adjust its callers, or leave it as a manager method and say why.

Checked directly rather than assumed: `Manager._get_queryset_methods` (`django/db/models/manager.py`)
copies any public function defined on the queryset class and wraps it as
`getattr(self.get_queryset(), name)(*args, **kwargs)` — it never inspects the return type. A
`python -c` probe building `models.Manager.from_queryset(DummyQuerySet)` against a queryset whose
method returns `.first()` confirmed the wrapper is copied and callable exactly like any other. So
`primary()` **can** be composed via `from_queryset`, and `AffiliationManager` now is
`models.Manager.from_queryset(AffiliationQuerySet)` like the other two managers this story
touches — no special case.

What does not change: `primary()`'s return type, or any of its three callers (`managers.py`'s own
docstring, `docs/portal-development/contributors.md`, and the two tests in
`TestAffiliationQuerysetMethods` that already asserted `person.affiliations.primary()` returns an
instance or `None`). FR-042 does not name `primary()` — only "current" and "ended" memberships — so
it is outside the parity test's scope; `TestAffiliationQuerysetMethods`'s pre-existing tests are
the regression net for it instead, and they stayed green through the refactor.

**Revisit if:** a future caller wants to chain a further queryset method after `.primary()` — that
caller needs a queryset, not an instance, and `primary()` would need either a rename (e.g.
`primary_qs()`) or a genuine return-type change with its callers updated, which this story does not
do.

### D27 — Primary-membership atomicity is tested by patching the base `Model.save`

**Ruled (US5).**

`TestPrimaryAffiliationDemotionIsAtomic` needs to prove that the demotion of a person's old
primary affiliation and the save of the new one either both happen or neither does. There is no
natural way to make the second half of `Affiliation.save()` fail without a real, unrelated
database error, so the test monkeypatches `django.db.models.Model.save` - confirmed by walking
`Affiliation.__mro__` to be the first `save()` actually reached below `Affiliation`'s own override,
since `fairdm.db.models.Model` (via `LifecycleModelMixin`) does not define its own `save()` - to
raise `IntegrityError`, then asserts the demotion `.update()` was rolled back with it.

This is a legitimate use of a mock under the repository's testing rule ("mock only what is slow, non-deterministic,
or has side effects you cannot control"): the alternative was forcing a real constraint violation
mid-save, which would have meant asserting a specific unrelated failure mode rather than the
atomicity property itself. The test asserts an outcome (the old primary is still primary after the
failed save), not a call sequence.

**Revisit if:** `Affiliation` or its base classes ever define their own `save()` between
`Affiliation.save()` and `django.db.models.Model.save()` in the MRO - the patch target would need
to move with it, and a silently-unpatched `save()` would make the test pass without exercising
anything.
---

### D33 — One consolidated migration, generated once the stories merged

**Self-resolved.**

Five stories changed models at the same time on separate branches. Had each generated its own
migration they would have produced five leaves against the same parent, to be merged and renumbered
by hand for no benefit — the test settings stub `MIGRATION_MODULES`, so no story's tests need a
migration to pass.

Each story was therefore told not to run `makemigrations`, and to say in its report where a task's
text had asked for one. One migration was generated here, after all five merged, covering every
schema change the feature makes: the organisation type field, the parent link's delete rule, four
indexes, and four named constraints. `makemigrations --check` is clean and the system checks pass.

This is what Article IX asks for anyway — migrations consolidated per pull request — reached by
withholding them rather than by squashing afterwards.

### D34 — US8: the duplicate default-identifier accessor is left in place, not merged

**Self-resolved.**

`Contributor` carries two accessors that run the identical query -
`get_default_identifier()` (`models.py:241`) and a `default_identifier` property
(`models.py:244-247`). Only the method is called anywhere else in the codebase - every template
(`cotton/contributor/icon.html`, `person/identifier.html`, `organization_card.html`) and every
call site in `utils/transforms.py` uses `get_default_identifier()`; the property has no caller.

The work asked for a test of "the accessor" and confirmation that it is declared, not for the
two to be reconciled into one. Neither request names the property, and the work on US8 was not to touch
`utils/transforms.py` or to rename an existing method to match a task's wording where the
substance already matches under another name - the reverse of that same discipline argues against
quietly deleting a second one on my own initiative. Both are left in place; the dead property is
named in this story's report for whoever next touches `Contributor`.

**Revisit if**: a future story adds a second caller of `default_identifier` (the property), or is
explicitly asked to consolidate the two.

### D40 — The ownership transfer action's new-owner field is a Django ActionForm, not an intermediate page

**Self-resolved**, US10.

`transfer_ownership_action` is a bulk `@admin.action` on `OrganizationAdmin`, selecting from the
organisation changelist. Once it actually performs the transfer (rather than redirecting with an
instruction), it needs to know which member becomes the new owner - information a queryset of
selected organisations does not carry.

The obvious pattern for that shape of problem is an intermediate confirmation page (the same shape
`merge_view` already uses for merging people), but that needs a new form class and a new template,
and both `forms/` and `templates/` are out of scope for this feature (D1). `ModelAdmin.action_form`
is the mechanism Django ships for exactly this: it renders extra fields inline in the existing
action bar (`admin/actions.html` already loops over `action_form`'s fields), so a plain
`forms.ModelChoiceField` declared in `admin.py` is enough - no new file anywhere. The action reads
`request.POST["new_owner"]` directly rather than binding and validating the form, which is how
Django's own action-form examples do it; validation is `Organization.transfer_ownership()`'s job
(it already raises `ValidationError` if the chosen person is not a member), not this field's.

Revisit if: the action ever needs to filter the `new_owner` choices down to the selected
organisation's own members before submission - `action_form` fields are static across the whole
changelist and cannot see which rows are checked, so that would need JS or a real intermediate page
after all.

## The organisation's page

Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* in `spec.md`.

### Clarifications

#### Session 2026-10-01

- Q: Two more tabs, Statistics and Network, render blank pages today. Do they stay? → A: No. Both
  are removed until they have content. The overview already shows the roles and the collaborators
  those tabs were meant for.
- Q: Does a contributor's page follow the side column order FS-009 set for record
  pages? → A: No. That order belongs to the four record pages. A contributor has no Details card,
  because the facts it would hold are in the header, and no funding or citation card, because a
  person or an organization is not a citable research output. The order for these two pages is
  given in FR-019 and FR-027.
- Q: Who counts as a member of an organization on its page? → A: A person with a verified
  affiliation to it that has not ended. Pending requests and former members are not shown or
  counted.
- Q: Whose work does an organization's page count? → A: Its own: the projects it owns, the projects
  and datasets it is credited on, and the datasets inside the projects it owns. What its members
  did under their own names is not rolled up into it.
- Q: Are the pages translatable? → A: Yes. Every label, notice and placeholder is marked for
  translation, language names are shown in the active language, and dates and numbers follow the
  active locale.

### Private projects and datasets are left out for every viewer

The agreed rule was that a page never names a record the viewer cannot open. That leaves one case
open: a viewer who is on the team of a private project the person is credited on could open it, so
the rule alone would list it for them. The specification leaves it out anyway. The prototype shows
public records only, the page's own empty-state text speaks of "public" projects, and a profile that
changes with the viewer is hard to reason about: the person could not tell what a visitor sees by
looking at their own page. Private work stays reachable from the project.

The collaborators and the role counts are different. They are worked out from credits on all four
record types, and samples and measurements have no visibility of their own, so those follow what
the viewer may open through the dataset.

### The checklist follows the affiliation, not the portal role

A portal role such as Community Manager may give someone the right to change any organization. The
checklist and the management menu are still shown only to the organization's own owner and
administrators. The checklist is advice to the people responsible for one record. Portal staff
manage organizations from the administration interface, and showing them a checklist on every
organization would make it noise there.

### The organization's map is left out when no location is recorded

FS-009 shows every card a page has and lets it say what is missing. The organization's
map is the exception here. Its city and country are already in the header, so an empty map card
would repeat "no location" beside a header that may well name one.

### Removing the Statistics and Network tabs

Both tabs exist today and render blank pages. Neither was part of the reviewed prototype. Leaving
them beside a finished overview would put two dead ends on every contributor, so they are removed.
Their intended content (role counts, collaborators) is on the overview. A statistics page with real
content is a later feature.

### The sizes of the lists are requirements

Five records, ten members and eighteen collaborators were each settled in review, and each decides
what a visitor sees and what is counted instead. They are stated as requirements so the tests pin
the behaviour at the limit. How the lists look is not specified.

### What the specification leaves to the prototype

Wording, icons, colours, badge styles and spacing were reviewed on the prototype and are not
restated. A requirement here says what the page tells a reader, and the prototype branch
`sketch/contributor-profiles` shows how it was agreed to look.

### D1. The build starts from the prototype

The prototype branch is merged onto the build branch and its markup, copy and layout are kept.
Tests are written against the specification's scenarios, and a test that fails drives a fix.

**ADR:** none. The same approach as FS-009, local to how this feature was built.

### D2. One plugin class, no mixin

The prototype's `ContributorOverviewMixin` has a single user. It is folded into the registered
`Overview` plugin.

**ADR:** none. A local simplification, nothing downstream inherits it.

### D3. A public dataset inside a private project is not listed

The prototype filters datasets on their own visibility. The glossary says a private project hides
everything beneath it, so a contributor's page checks the project as well.

**ADR:** none. It applies an existing rule and adds no new one.

### D4. The pending-action tests follow the component, and the badge tests go

`overview/includes/pending_action.html` became the `c-actions.pending` component. Three existing
tests move to it unchanged in what they assert. Two expected a "Coming soon" badge on the button,
which the maintainer removed in review of the prototype; they are deleted.

**ADR:** none. A test maintenance record.

### D5. Pillow is declared directly

The development data command draws placeholder logos with Pillow, and FairDM's image fields need
it at run time already.

**ADR:** none. It records an existing dependency, and changes no behaviour.

### D6. Review: what was applied and what is carried

One reviewer, three lenses, one round. Two high findings were applied as plan edits: the page head
keeps an affiliation only when the header shows it, and each contributor has one model source for
its public projects and one for its public datasets, read by the overview and by both tabs. The
medium and low findings were applied too: the project check extends to samples and measurements,
the `account-center` cause is named with its fix, the tab module's strings become lazy, and the
mixin fold and tab removal move behind the tests that pin the page. One is carried as a watch
item: samples and measurements are resolved to ids, not loaded as objects.

**ADR:** none. A record of the review, with each change made in the plan.

### D9. The two public sources are `get_public_projects` and `get_public_datasets`

**Decision:** `Contributor.get_public_projects()` and `get_public_datasets()` return the credited
public projects and the credited public datasets outside private projects. The overview page, its
cards and figures, both tabs and `get_visible_contributions` read them. The dataset rule is a
`DatasetQuerySet.get_visible()` method, matching `ProjectQuerySet.get_visible()`.

**Why:** a count then cannot disagree with the list behind its link, and Organization can override
the two methods in the organization story without touching the pages.

**Revisit if:** a contributor ever needs a different public rule per record type.

**ADR:** none. Two method names local to the contributors app.

### D11. An organization's two sources match credits with a subquery, not a join

**Decision:** `Organization.get_public_projects()` and `get_public_datasets()` filter on
`Q(pk__in=<credited records>) | Q(owner=self)` (and `project__owner=self` for datasets) and then
apply `get_visible()`. They do not join through the contributions and call `distinct()`.

**Why:** a join on the credits repeats a record the organization both owns and is credited on, and
`distinct()` on a queryset the tabs then order and annotate invites duplicate or reordered rows. The
subquery keeps the result one row per record, so a figure equals the entries behind its link
(SC-003) without a second pass.

**Revisit if:** the credited subquery shows up as a slow query on a portal with very many credits.

**ADR:** none. A query-shape choice inside one method.

### D12. The seed command already reached the organization states, so it is unchanged

**Decision:** the work adds tests for the three organization states FR-033 names and changes nothing in
`seed_profiles`.

**Why:** the command already seeds an organization with a logo, ROR ID, location, parent,
sub-organizations, members and owned projects, one the signed-in user owns, and one with nothing
recorded. The new tests fail when each of those is removed from the command.

**Revisit if:** FR-033 names a further organization state.

**ADR:** none. A record that nothing changed.

### D14. The two old plugin templates are deleted

**Decision:** `person/plugins/overview.html` and `organization/plugins/overview.html` are removed.

**Why:** the `Overview` plugin names its templates in `get_template_names`, so nothing resolves
them. A search of the templates, the Python code, the tests and the documentation found no
reference to either path.

**Revisit if:** a portal extends one of them; the changelog entry for this branch would then need a
removal note.

**ADR:** none. Removal of unused files.

### D15. One test added when the work was finished, written directly

Checking the requirements against the tests found FR-032 untested for organizations: the people
who keep a record are offered writing its description, as not yet available. One parametrised
test was added directly, without a separate piece of work for it, because it is a single test with no design
content.

**ADR:** none. A test maintenance record.

### D16. Review findings fixed directly

The code review approved with no critical or high finding. Its two medium and four low findings
were each a few lines, so they were fixed directly: the two tabs load
the counts their cards draw, three component tables in the documentation gained their missing
attributes, an unclaimed and deactivated profile shows no account date, an organization's page no
longer computes role counts it never shows, a past affiliation no longer carries the primary
badge, and a link that is not a web address is left off the links card.

**ADR:** none. A record of the review's fixes.

## Editing an organisation

Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* in `spec.md`.

### Clarifications

#### Session 2026-10-01

- Q: The request named data curators as the people who edit organization profiles alongside owners.
  FS-003 gives the Data Curator role rights over research records and nothing over
  people or organizations. Which role edits them? → A: The Community Manager, which FS-003 already
  gives the right to change person and organisation records. The Data Curator role is not widened.
- Q: Who counts as an organization's administrator? → A: A person whose affiliation to it is of the
  owner or administrator type and has not ended, the same people FS-005 shows the organization's
  checklist to. An ordinary member, and an owner or administrator whose affiliation has ended, may
  not edit.
- Q: A community manager corrects a person's profile or an organization. Is the edit marked as
  theirs anywhere a reader can see? → A: No. It is an ordinary edit, as FS-003 ruled for a curator
  correcting a research record. The edit does not change whether the profile is claimed or the account active.
- Q: May an organization be made part of itself, or of one of the organizations beneath it? → A:
  No. Either choice is refused and the editor is told why.
- Q: A field such as an organization's name may have been filled from ROR. May it be edited by
  hand? → A: Yes. Refreshing from ORCID or ROR is not built, so nothing overwrites a hand edit, and
  what happens when a refresh meets one is for the specification that builds refreshing.

### Community managers get the edit action but not the checklist

FS-004 and FS-005 show the completeness checklist and the management menu only to the people
responsible for one record, so that portal staff do not see a checklist on every profile they open.
That stands. A community manager is offered the edit action alone.

### Portal administrators are not given the right

The Portal Administrator role can change person records in the administration interface today. The
maintainer named one role for editing in the portal, so the specification keeps to it. A portal
that wants its administrators to edit profiles puts them in the Community Manager role as well.

### Identifiers are not typed in

A ROR identifier and an ORCID iD both carry a meaning beyond their text: FS-004 distinguishes an ORCID
iD the person authenticated from one that was typed. Letting either be entered on an editing page
would blur that, so both stay where they are set today.

### Hand edits to fields filled from ORCID or ROR are allowed

Nothing refreshes a record from its registry yet, so there is nothing for a hand edit to conflict
with. Marking such fields now would describe behaviour that does not exist.

### A parent that would form a loop is refused

An organization that is part of itself, directly or through others, breaks every page that walks
the chain upward. Nothing guarded this before, so the rule goes on the model (D6 below).

### Decisions made while planning and building

### D1. Built while another pull request was open

Work on a repository waits while any pull request is open, and #383 (the overview image banner)
was. The maintainer said to build alongside it. The two touch different templates, apart from the
shared overview skeleton, which this feature does not change.

**ADR:** none. A scheduling record for this run.

### D2. The right to edit is a method on the record, not a Django permission

`contributors.change_person` is held by Portal Administrators as well as Community Managers, and
the specification gives Portal Administrators nothing. The rule also depends on the state of the
profile. `is_editable_by(user)` on the record states the whole rule in one place and the page and
the overview both ask it.

**Revisit if:** a third kind of editor is added, at which point a permission backend may read
better than a growing method.

**ADR:** docs/adr/0024-the-right-to-edit-a-profile-is-asked-of-the-record.md

### D3. Superusers get nothing extra on the editing pages

The specification lists who may edit and ends "nobody else", and SC-003 holds every seeded account
to that list. A superuser changes any record in the administration interface, as before.

**ADR:** docs/adr/0024-the-right-to-edit-a-profile-is-asked-of-the-record.md

### D5. The website is the first stored link

There is no website field and FS-005's checklist counts any link as "A website". The form offers
"Website" and "Other links" and stores them together, website first, so the stored shape and
everything that reads it stay as they are.

A consequence: clearing the website and saving makes the next link the website when the form is
reopened, and an organization imported from ROR with only a Wikipedia address shows that as its
website.

**Revisit if:** a website needs to be told apart from other links anywhere but this form.

**ADR:** none. No stored shape changes.

### D6. The parent loop guard goes on the model

The specification says the administration interface already refuses a parent that would form a
loop. It does not. The check goes into `Organization.clean`, so the editing page and the
administration interface both refuse it.

**ADR:** none. A validation rule, stated in the model's own docstring.

### D7. Lists are typed one per line

Alternative names and links are short hand-typed lists. A text area with one entry per line needs
no JavaScript and no new dependency. Languages are a multiple choice over ISO 639-1.

**ADR:** none. A form detail.

### D8. A setting names the two forms

`FAIRDM_PROFILE_FORMS` maps `person` and `organization` to dotted paths, as allauth's
`ACCOUNT_FORMS` does for the account forms this package already configures. A registered page's
form cannot otherwise be replaced from a portal's own code.

**Revisit if:** registered pages gain a general way to be replaced.

**ADR:** none. One setting, documented in the developer guide, following a setting the package already uses.

### D10. Review: what was carried instead of changed

- An owner may make their organization part of any other organization, which then lists it among
  its sub-organizations. The specification forbids only loops. Left as specified, and noted for
  the specification that covers organization membership.
- The parent field is a plain select unless the package already has an organization picker.
- A deactivated editor is signed out by Django, so a page test of one expects the redirect to
  sign in. The inactive check stays in `is_editable_by` for portals whose sign-in backend keeps
  inactive users signed in.

**ADR:** none. Review notes for this feature.

### D11. The shipped fallback form lives on the page, the default in the setting

`FAIRDM_PROFILE_FORMS` ships with a `person` entry (the documented default). `Update` also keeps
its own `shipped_forms` map, so a portal that deletes the setting or names only another kind still
gets the shipped form without the setting being read back through a default.

**Revisit if:** the organization form lands and the two maps start to drift; the page could then
read the setting's default instead.

**ADR:** none. Where a default lives, local to one class.

### D14. The saved message crashed the page a save returns to

Saving a profile redirects to the overview with a success message. The message list is drawn by
django-mvp's `messages` component, which hands each message's `level_tag` to the alert as its
variant and icon name. `MESSAGE_TAGS` in `fairdm/conf/settings/apps.py` still held the old
Bootstrap-era mapping (`"success alert-success"`), so the tag was not an icon name and the overview
raised `IconNotFoundError` for as long as a message was waiting. The first story's tests stopped at
the redirect and never opened the page it leads to. The setting is removed, so Django's own tags
(`success`, `error`, `warning`, `info`, `debug`) reach the component. Nothing in `fairdm/` or `demo/`
reads `message.tags`.

This is outside the files the story names. It is a separate commit so it can be reverted alone, and
the two tests that open the page after a save (`TestReturnToTheOverview`) fail without it.

**Revisit if:** a portal's own templates style messages by the old tag strings.

**ADR:** none. Removal of an unused setting, named in the changelog.

### D15. The parent field uses the package's organization picker

`AffiliationForm` already selects an organization with django-autocomplete-light's `ModelSelect2`
against `autocomplete:organization`, so the parent field uses the same widget. The two select2
widgets in `forms/widgets.py` are multiple choice and do not fit a single parent. The picker
searches every organization, the one being edited included, and the refusal then arrives as an
error on the field naming the reason (code `parent_loop`) instead of the generic "not a valid
choice" a narrowed queryset would give.

**Revisit if:** the picker should hide the organizations that would be refused.

**ADR:** none. A widget choice for one field.

### D16. Editing an organization requires an active account

`Organization.is_editable_by` is `is_managed_by(user)` and `user.is_active`. `is_managed_by` alone
does not look at the account, and an inactive account must not keep the right even where the
sign-in backend lets it stay signed in (D10). There is no superuser or community manager term in
this story.

**ADR:** none. Covered by the record of who may edit, ADR 0024.

### D17. One base form for the two profile forms

An error the model raises for a field the form lacks is attached to the form as a whole, in
`ProfileForm._update_errors`, which both profile forms extend. Overriding `_update_errors` keeps
Django's own handling for every error on a field the form has, and the page needs nothing more. The
`form_tag = False` line both forms repeated moved into the same base.

**Revisit if:** a third kind of form needs the same, at which point it is already shared.

**ADR:** none. A base class local to one module.

### D18. A stored ROR address fails the model's own check

`Organization.clean` matches a stored ROR identifier against `^0[a-z0-9]{6}[0-9]{2}$`, the bare
identifier. `update_identifier` stores `synced_data["id"]`, and ROR's records give that as the full
address (`https://ror.org/02nr0ka47`), which fails the check: `full_clean` on an organization holding
it reports an error on `identifiers`. With the fix in D17 such an organization shows a form-level
error and cannot be saved from the editing page. The seeded organizations store bare identifiers
and are not affected. Left alone, because the check is outside this story's files and the right
answer (accept the address, or store the bare identifier) is the model's to settle. Reported when the
work was handed over.

**ADR:** none. A defect record, fixed by D19.

### D19. A stored ROR address validates

`Organization.clean` removes a leading `https://ror.org/` from a stored ROR value before matching
the bare-identifier pattern, so both forms validate and a malformed value of either form still
fails on `identifiers`. `update_identifier` is unchanged and still stores the address it is given,
as D18 left it. This settles the open point D18 reported.

**Revisit if:** the model should store only the bare identifier, which would be a data migration.

**ADR:** none. A validation detail on one field.

### D20. A manager's page has no disabled edit entry

Everyone who sees the management menu or the About card's prompt on an organization may edit it,
so the disabled versions of the edit entry and the prompt had no viewer and were removed.

**ADR:** none. A template cleanup.

### D21. The migration smoke test fails now and then, on main as well

`tests/test_smoke.py::TestMigrations::test_every_model_change_has_a_migration` failed in one of
four full parallel runs on main and at the same rate on this branch, and passes alone. It is not
caused by this feature and is left for its own fix.

**ADR:** none. A defect record for another piece of work.

### D22. Review findings fixed directly

The code review approved with no critical or high finding. Five of its seven low findings were a
few lines each and were fixed directly: the two documentation pages that said
three seeded accounts now say five, the photo and logo fields refuse formats the page does not
name, a list field accepts at most 50 lines, the developer guide says a form that keeps the
website field has to keep the links field, and the test that posted fields the page does not
carry now posts real model fields and checks each stored value.

Two were carried. A stored record that fails the model's validation on a field the page does not
carry cannot be saved from the page, and the message does not yet say where to correct it. An old
script for a contribution dialog looks for a message class the removed setting used to supply,
and the dialog it belongs to already depends on a library the package no longer loads.

**ADR:** none. A record of the review's fixes.

### D23. The editing forms are grouped into sections

Asked for by the maintainer when walking the pages: the fields read as one undivided run. Each
form now names its sections, and short related fields share a row on a wide screen (given and
family name, type and parent, city and country). The grouping is drawn with the fieldset the page
shell already styles. It has no test, because it is judged by eye.

**ADR:** none. A layout choice.

### D24. One column, and no heading on a form's first group

The maintainer tried the photo and logo in a column of their own and ruled it out: the forms are
a single column drawn by the crispy layout. He also ruled that a form never starts with a titled
fieldset, because the heading draws as a divider at the very top of the form. Each form's first
group is therefore drawn with no heading, and headings start at the second group. A person's
links sit under "About you": a heading over one field was removed at his request.

**ADR:** none. A layout choice.

## The ROR lookup field

### Clarifications

#### Session 2026-10-21

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in [decisions.md](decisions.md).

- Q: What does a field show when its caller is over the limit? → A: django-tomselect's standard
  failure message, since django-tomselect cannot show another without FairDM copying its script.
  The server's answer says when to try again. A proper "searching is paused" message is tracked
  in #554 (agreed with the maintainer on 2026-10-21, after the review).

### D8. Data publications, tags and the ROR lookup are in scope

None of them is one of the six record kinds, but each runs on a library this feature removes, so
leaving them out would leave the removal undone. #304 names the data publication field as the one
that most needs a search.

**ADR:** none — scope of this feature only

### D12. Field addresses are public, so they are limited

The maintainer's ruling: these addresses serve public pages, so anyone can call them, and they must
stand up to someone hammering them. The API already limits each caller over a short window and over
a day, counted by account or by network address, with rates a portal sets. The field addresses get
limits of their own on the same pattern rather than sharing the API's, because a person typing
sends requests in quick bursts the API's rates were not set for, and a busy search box should not
use up someone's API allowance. Limits alone are not enough: a single request asking for ten
thousand results or a search text of ten thousand characters can be costly, so the field, not the
request, decides the page size, the search length, how deep the pages go and what narrowing is
allowed. A refused request is refused before any search runs, so being over the limit costs the
portal almost nothing.

**ADR:** docs/adr/0039-autocomplete-addresses-are-limited-per-caller.md

### D13. Review: five high findings applied to the plan, two put to the maintainer

The review returned five verified high findings. Three were plan faults and are fixed in
the plan:

- django-tomselect rebuilds the view it validates against without its `as_view()` arguments, and
  with the current page's search and filter parameters. Each scope is now its own view class, and
  FairDM's fields validate through the view's `offered()` with their own settings.
- The person view accepted `e=` and `ordering=` on any field, which could test whether an email
  belongs to a user. django-tomselect's own allow-lists replace the custom one.
- The ROR and tag fields could not save a ROR ID or a new tag, because django-tomselect validates
  against an unsearched list. Both fields validate by form instead.

Every medium and low finding was taken: limits and caps on all seven views, both fields defaulting
to `view`, one profile address per kind, tags drawn only from records the requester may view, a
fallback rate when a portal's settings lack a scope, the merge page's script, the demo's
django-select2 uses, a timed seed for SC-002, and four smaller edits.

The two spec findings (the "searching is paused" message of FR-021, and FR-018 still naming an
organization's ROR after the sketch removed it) went to the maintainer.

**ADR:** docs/adr/0038-each-autocomplete-scope-is-its-own-view.md

### D14. The autocomplete rates live on their throttle classes, not in the API's rate dictionary

**Decision**: The four autocomplete throttles carry their default rates as `default_rate` and
read `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` only when a portal gives a scope there.
`fairdm/api/settings.py` is unchanged.

**Why**: `tests/test_api/test_throttling.py` pins that dictionary to exactly the API's four scopes
(`test_the_four_throttles_are_the_ones_the_api_applies`), and a test written for another story
cannot be edited here. The fallback the plan asks for already gives a portal the defaults without
any entry, and a portal that wants other figures adds the four scopes to its own dictionary.

**Revisit if**: that test is widened to the eight scopes, when the defaults can move into the
shipped dictionary beside the API's.

**ADR:** docs/adr/0039-autocomplete-addresses-are-limited-per-caller.md

### D30. The keyword page tests read the form's value, and the ROR field keeps the value as chosen

**Decision**: two existing keyword page tests read `option[selected]` out of the old tag widget's
markup. django-tomselect renders an empty `<select>` and fills the options with script, so they now
read the form's value on the page's context, and the `chosen` helper only they used is removed.
`RorChoiceField.clean()` returns the value stripped and otherwise as chosen, the ROR address
unchanged, since `Organization.from_ror()` takes either form.

**Why**: the work allowed tests that pin the replaced widgets to change. The form's value is what the
page was showing as chosen.

**Revisit if**: the tag control's script-built options need a browser test.

**ADR:** none — test housekeeping

### D31. The ROR lookup shows the standard message when ROR is down

AS 8.3 asked the ROR field to say that the lookup is unavailable. django-tomselect shows one fixed
message for every failed search, the gap the maintainer agreed on 2026-10-21 for request limits
(FR-021). The ROR lookup takes the same ruling: the address answers 503, the field shows
django-tomselect's standard failure message, and the form still saves. The fourth gap in #554
covers both.

**ADR:** none — the same ruling as FR-021, applied to the second place it reaches

## Saying where you work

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
its owner are tasks of this feature, reused by managing an organisation, below.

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
what refusing removal prevents. Handing on is under managing an organisation, below.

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

## Managing an organisation and adding one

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
- Q: Can a manager make other managers, or only the owner? → A: Any manager can make a member a
  manager and a manager a member, as the issue and the prototype have it. Only the owner hands
  ownership on. Nobody changes their own standing, and the owner is never made a member or
  removed.
- Q: What happens to a person who is declined as a member or removed? → A: Their affiliation to
  the organization is removed, so it no longer appears on their profile. They can add the
  organization again, which waits for the managers once more.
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

### D2. Any manager makes managers, only the owner hands ownership on

The issue says managers make managers and the owner hands ownership on. The prototype lets any
manager promote a member or demote a manager other than the owner. `main`'s Django admin lets only
the owner write an administrator affiliation (`manage_organization` is owner-only). The portal page
follows the issue and the prototype. The admin's stricter rule is left as it is: this feature does
not change the admin.

**ADR:** none — local to this feature, nothing downstream inherits it

### D3. Owner or administrator on approval

The prototype's `approve_request` makes the person owner when the organization has none and
administrator otherwise. Taking control by email is open only when nobody manages the organization,
so it always makes an owner. Kept as the prototype has it.

**ADR:** none — local to this feature, nothing downstream inherits it

### D4. Declining or removing someone removes their affiliation

The prototype deletes the affiliation in both cases, while one of its messages says the person's
profile still names the organization. The code is what it does, so the spec takes the code's
behaviour: the affiliation goes, and the person can add the organization again, which waits for the
managers once more. The alternative, ending the affiliation, would put a false end date on the
person's record.

**ADR:** none — local to this feature, nothing downstream inherits it

### D5. No email when a request is decided

The prototype promises an email but sends none, and no prototype screen or existing page covers it.
The outcome shows in the person's list of requests. Emailing it is left out and named under the
spec's boundary.

**ADR:** none — local to this feature, nothing downstream inherits it

### D6. Community managers can act on the people page, except handing ownership on

The prototype opens the people page to community managers, and `main` already lets them edit any
organization's profile (`Organization.is_editable_by()`). Handing ownership on stays with the owner,
as the prototype's own check has it.

**ADR:** none — local to this feature, nothing downstream inherits it

### D7. Requests waiting for a community manager are recorded, not decided, here

The issue sends them to a community manager. The page where a community manager decides them is
https://github.com/FAIR-DM/fairdm/issues/788's. This feature records the request and shows it as
waiting.

**ADR:** none — local to this feature, nothing downstream inherits it

### D8. Hand ownership only to another manager

`main`'s `Organization.transfer_ownership()` accepts any current, verified, joined, active member.
The prototype offers the action only on manager rows and says the owner hands ownership to another
manager. The spec follows the prototype. The model's own checks stay as they are.

**ADR:** none — local to this feature, nothing downstream inherits it

### D9. Members who have not joined cannot be made managers

The prototype hides the action for them, and `transfer_ownership()` already refuses a profile
nobody has joined. Nobody can sign in to such a profile, so it cannot manage anything.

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

### D12. The unrouted creation view and form are removed

**Ambiguity.** `OrganizationCreateView` and `OrganizationCreateForm` exist on `main` and nothing
routes to them.

**Chosen.** The new form replaces them, and they are deleted with their tests when nothing else
reads them.

**Why.** Two forms that add an organization would drift apart, and the service FR-017 asks for is
the one place that adds one.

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
`Organization.domains()` on `main` (D3 under saying where you work, above) does that only for an organization with no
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

### D19. The people page's rows are a component of their own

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

### D20. The new-organization form asks a kind and a city, and refuses a name the portal holds

**Ambiguity.** The service takes a kind and a city and does not refuse a name the portal already
holds, so a second post of the same name would add a second organization. The spec asks for a name
and a kind, and the picker offers no new row for a name the portal holds.

**Chosen.** The form asks a required kind and an optional city beside the name, website and
description. It refuses a name the portal holds, in any case, with an error on the name.

**Why.** The page then agrees with the picker, and a double click or a second visit cannot add a
silent duplicate.

**ADR:** none — local to this feature, nothing downstream inherits it

## Where the code differs

What the code on this branch does where a section above no longer describes it, and, where the
history shows it, why.

- **A ROR refresh overwrites a hand edit of the place** (editing, the clarification on fields
  filled from ROR and "Hand edits to fields filled from ORCID or ROR are allowed"; the
  organisation's page, "Update from ROR"). Both said nothing refreshes a record from its registry.
  #642 ("Refresh contributor profiles from ORCID and ROR and record each fetch's outcome") built
  the weekly refresh. `apply_ror_record` in `fairdm/contrib/contributors/tasks.py` calls
  `RORTransform.import_location`, which sets `city`, `country` and `location` from ROR's record
  whenever it names a place, so a manager's correction of those fields is put back at the next
  refresh. The name is filled only when blank. The ORCID side fills only a blank name. In the
  administration interface an organisation with synced data shows its name, other names, links,
  city and country read-only (`OrganizationAdmin.get_readonly_fields`), while the portal's editing
  form offers them. #642 records no decision on which should win. The
  organisation's Manage menu still shows **Update from ROR** as not available yet.
  **Ruled by the maintainer on 2026-12-16: synchronisation with ROR is on or off for the whole
  organisation**, because "either you want to sync the record or you don't". It is on by default for
  an organisation with a ROR ID. Editing the place by hand (city, country or map point, the only
  fields the refresh writes apart from filling a blank name) turns it off; editing anything else
  leaves it on. While it is off, the weekly refresh does not touch the organisation. Only the
  organisation's managers see the state, as a small synchronised or not-synchronised symbol next to
  the place on its page, with at most a short tooltip; visitors see nothing. A manager turns it back
  on with one action, **Sync with ROR**, which puts back ROR's values for the place and starts the
  weekly refresh again. FS-005 states the ruling as US-13. Since #642 the code has no such state:
  the refresh overwrites a hand edit of the place on every successful fetch. The work, including
  agreeing the symbol's look with the maintainer before it is built, is https://github.com/FAIR-DM/fairdm/issues/879.
- **An organisation's type may be empty, and ROR fills none** (the organisation record, D6 and R1;
  the clarification on logo, URL and type). `Organization.type` is `null=True, blank=True`, so
  nothing refuses an organisation without one. `RORTransform().import_data`, which `Ror().profile`
  and the refresh use, does not read ROR's `types`, so an organisation added from ROR has no type
  until someone sets it. The organisation's page lists the type as a checklist item (#385, "Overview pages for people and organizations"), its editing page offers it (#400, "Editing
  person and organization profiles in the portal"), and adding an organisation by name requires a
  kind (#794 and #792).
- **Synchronisation, routed out of the organisation record, was built** (the organisation record,
  "Routed out", first bullet; D19's bullet on `test_tasks.py:231`; "What was not researched"). #642
  made the identifier's hook run after a create and after a change of value or type, created the
  weekly periodic task when the portal is migrated, added `sync_status` and `sync_error`, made
  `record_fetch()` and `record_failed_fetch()` the only writers of `last_synced`, honoured
  `Retry-After`, and rewrote the retry test to answer a real 500.
- **The portal and the administration interface disagree on who manages an organisation** (the
  organisation record, D13 and the clarification on staff administrators). In the portal the owner
  and the administrators with a current affiliation manage it (`Organization.is_managed_by`), and
  any of them makes managers, since #792 ("Take control of an organisation's page and manage
  its people"). In the administration interface `manage_organization` is still answered by
  `OrganizationPermissionBackend` from a current owner affiliation alone (and for superusers), and
  `AffiliationForm` in `admin.py` needs it to write an administrator or owner affiliation. Managing
  an organisation, D2, left the administration interface as it was. The `Affiliation` docstring
  still says the owner type "maps to `manage_organization`" and says nothing of administrators.
- **The sub-organisations inline is editable** (the organisation record, R6). `SubOrganizationInline`
  is a `TabularInline` over `name` with `extra = 0` and no override of the add or delete
  permissions, so names can be changed and rows added from the parent's page. It was built that way
  in the work this file's organisation record describes, and the history records no reason.
- **Dead code named under "Routed out"** (the organisation record). `PersonSelect2Widget` and
  `OrganizationSelect2Widget` went with #542 ("Autocomplete fields for records, people and
  organizations"), and `UserProfileForm` with #400. `ContributorFilter`, `UserIdentifierForm`,
  `UserIdentifierFormSet` and `AffiliationForm` in `forms/forms.py` still have no caller, and a
  second `OrganizationProfileForm` in `forms/organization.py` is read only by its own test, while
  the portal's form is the one in `forms/profile.py`. `plugins/organisation.py` is no longer empty:
  it holds the Members tab (#385).
- **The organisation page's list of what is not available yet is shorter** (the organisation's
  page, "Removing the Statistics and Network tabs" and the sections around it). Edit details and the
  prompt to write a description work (#400), and Manage members leads to the people page (#792). A
  Community Manager who does not manage the organisation sees an Edit details button in place of the
  Manage menu (#400). Update from ROR and Request to join are still not available.
- **The findings in the organisation page's research describe the code before #385.** The Projects
  and Datasets tabs now list public records through `get_public_projects()` and
  `get_public_datasets()`, Statistics and Network are gone, and #386 (the broken resolver
  addresses) is closed.
- **The editing page also offers coordinates** (editing an organisation, the field list behind D23).
  `OrganizationProfileForm` in `forms/profile.py` carries `location`, shown as Coordinates under
  Location, added by #501 ("Capture, store and query locations as geospatial data").
- **The parent field is FairDM's own organisation field** (editing, D15). It is
  `OrganizationChoiceField`, built on django-tomselect, since #542, which removed
  django-autocomplete-light and the `autocomplete:organization` address.
- **The setting names both forms** (editing, D8 and D11). `FAIRDM_PROFILE_FORMS` in
  `fairdm/conf/settings/auth.py` ships with an `organization` entry beside `person`, added in #400
  when the organisation form landed. `Update.shipped_forms` still holds both as a fallback.
- **The editing research's "unused code in the way" is gone** (editing, research "What exists").
  `Contributor.get_update_url()` reverses `contributor:overview-update`, and `UserProfileForm` was
  removed (#400).
- **No form the portal ships has a ROR lookup** (the ROR lookup field, D8, D30 and D31; its
  clarification). The form it served, `OrganizationCreateForm` with its `from_ror` field, had no
  address, and #792 deleted it with `OrganizationCreateView` (managing an organisation, D12).
  Organisations are now added from ROR through the organisation picker and `Ror().profile`.
  `RorChoiceField` and `autocomplete:ror` (`RorAutocompleteView`) remain, behind the same limits as
  the other field addresses, for a portal's own forms, and are documented in
  `docs/framework/reference/forms-and-filters/record-fields.md`.
- **Adding an organisation by name can make it primary** (saying where you work, D14). Since #794
  ("Add, end and remove the organisations you work at, with ROR") delivered it,
  `Affiliating.create_organization` makes the owner affiliation primary when the person chooses it
  or has no current affiliation (`is_primary=primary or first`), the same rule as `affiliate`. D14's
  "without marking it primary" does not describe the code, and nothing records the change.
- **A portal row on the manage page is a link** (managing an organisation, D13). Since #852 ("Match
  the onboarding screens to the approved design and fix record tabs, DataCite XML and the docs"),
  `cotton/onboarding/organization_results.html` draws each portal organisation as a link to its
  take-control page. Only a ROR row asks the pick address, which adds the organisation and answers
  with `HX-Redirect`. Rows that choose a parent still fetch a fragment.
- **The manage page's rows are not `c-contributor.row`** (managing an organisation, research
  "Planning notes answered"). The manage page draws `c-onboarding.organization-row` and the people
  page `c-onboarding.person-row` (D19), both added in #792.
- **The Community menu entry was removed and put back** (managing an organisation, FR-001's
  research). #825 ("Update django-mvp to 0.45.2 and use its default layout") took "Manage an
  organisation" out of the Community menu. #852 put it back after Team, for anyone signed in, so the
  code matches these sections again.
- **The field limits' defaults live on their throttle classes** (the ROR lookup field, research
  "Resistant to abuse"). The four scopes are not in the API's shipped rate dictionary:
  `fairdm/contrib/autocomplete/throttling.py` gives each class a `default_rate`, read when a
  portal's `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` names no rate for its scope, as D14 there
  records.
- **The ROR lookup asks from three characters** (the ROR lookup field, research "Resistant to
  abuse", which says nothing is asked below two). `RorChoiceField` sets `minimum_query_length=3`, as
  the developer reference says, and the organisation picker asks ROR from three characters too
  (`ROR_MIN_CHARACTERS` in `fairdm/contrib/onboarding/picker.py`).
