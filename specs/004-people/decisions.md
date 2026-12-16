# FS-004 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/decisions.md (the sections on the contributor record, people, identifiers and fetching; the organisation, membership, ownership, credit, export and duplicate sections are FS-005, FS-008, FS-019 and FS-006)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/spec.md (Clarifications, the questions on people and the shared record)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/decisions.md (the sections on the person page and what both pages share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/spec.md (Clarifications, every question but the two on organisations)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/decisions.md (the sections on editing a person and what both editing pages share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/spec.md (Clarifications, every question but the two on organisations alone)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/decisions.md (every section but D9 and D14, which are about the setting-up step)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/046-personal-identifiers/spec.md (Clarifications, every question but the one on when the step counts as answered)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. Where the 009 file used one number twice (D32), both keep it.

## The contributor record and the person as account

From 009. Every disagreement between the specification written on 2026-02-18 and the code as it stands on
2026-08-20, and how each was settled. Decisions marked **ruled** were settled by the maintainer.
Decisions marked **self-resolved** were settled against the repository's own conventions, the
sibling specifications, or evidence in the code, and are recorded here for veto.

The original text was accompanied by a task list of 174 items, every one of them marked complete.
Those marks are not treated as evidence anywhere below. The clearest reason why: the whole of its
Phase 7, "Organisation Ownership by Authenticated Users", is marked complete, and the mechanism it
describes was deleted by migration `0017_remove_manage_organization_permission`.

### Clarifications (009, session 2026-08-20)

Questions put to the maintainer and their answers, as recorded in the old specification. FR, US and D numbers in them refer to the old 009 files linked above.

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
- Q: A four-state account machine is required and none of it exists in code. Build it? → A: Not as
  stored state. The state is derivable from what is already stored, and a stored copy alongside
  would be a second truth to drift. It becomes a readable, filterable derivation, and "banned"
  becomes "inactive" (D8).
- Q: Per-field privacy controls are built and nothing anywhere calls them. Keep, enforce or drop?
  → A: Replace. The privacy field becomes a general-purpose configuration field whose contents a
  later specification settles, and the unused visibility method goes (D9).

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

### D4 — The polymorphic base is specified for the first time

**Self-resolved.**

The original document's Key Entities section describes Person, Organization, Contribution and
Affiliation. It does not mention `Contributor` at all, although it is a concrete model with its own
table from which both Person and Organization inherit (`models.py:48`), and although it holds most
of the fields the specification's own requirements describe. The repository's glossary has had it
right the whole time (`CONTEXT.md`, "Contributor, Person, Organization").

Specified as it is built. This is the single largest omission the audit found, and it is the reason
several requirements read as though they applied to one subclass when they apply to both.

### D8 — The account state is derived, and "banned" becomes "inactive"

**Ruled.**

The original FR-007 requires a "4-state machine (Ghost → Invited → Claimed → Banned)". Three of the
states are real and derived — the queryset methods `ghost()`, `invited()` and `claimed()` exist
(`managers.py:150`, `:161`, `:128`) — and none of the machinery does. There is no state field, no
enumeration and no transition guard anywhere in the application. "Banned" is an ad-hoc check of
`is_active` inside the claiming services (`services/claiming.py:70`, `:153`, `:220`).

No stored state is added: three fields already determine the answer, and a stored copy beside them
would be a second truth to drift out of step. The state becomes a readable accessor with a matching
filter, so that a developer does not need to know which fields to combine. "Banned" is reworded to
"inactive", which is what the flag actually means.

The four states are made a total function so they cannot overlap: inactive if the account is
deactivated, otherwise claimed, otherwise invited if an email address is present, otherwise ghost.

Three places currently decide claim status from something other than the stored value, and all three
are corrected: the administrative filter reads the email address (`admin.py:23`), the default
privacy branch reads the email address and the active flag (`models.py:546`), and `claimed()`
includes deactivated accounts by accident rather than by decision (`managers.py:132`).

### D9 — Privacy settings become a general configuration store

**Ruled.**

The original FR-009 requires privacy controls "enforced" on sensitive fields. The data half is
built: a `privacy_settings` field (`models.py:184`) and `get_visible_fields(viewer)` (`models.py:473`)
resolving public, authenticated and private per field. The enforcement half does not exist. Nothing
in the codebase calls `get_visible_fields` — not a view, a serializer, a template or the
administrative interface. Every test calls it directly on the model. There is also no `phone` field
anywhere, so one of the two fields the requirement names is imaginary.

`privacy_settings` becomes a general-purpose `config` store whose contents this specification does
not define, and `get_visible_fields` is removed along with the default-seeding branch in
`Person.save()`. What belongs in the configuration store, including any privacy policy and its
enforcement at a response boundary, is a later specification's work. `phone` is dropped rather than
added: nothing references it, and collecting researchers' telephone numbers is a liability no
requirement justifies.

Removing the method is safe to the extent that anything is: it has no callers outside the model and
its own tests, verified across the whole tree.

### D14 — The manager is composed from the queryset

**Self-resolved.**

FR-013 required a queryset composed onto the manager "via the `UserManager.from_queryset` pattern".
The pattern is not used. `UserManager` overrides `get_queryset` and then hand-writes six one-line
proxy methods (`managers.py:19`, `:77`–`:99`), with the queryset class defined below the manager
that references it. The repository uses the real pattern in every core model
(`core/dataset/models.py:159`, `core/sample/models.py:134`, `core/measurement/models.py:50`), so the
contributors application is the outlier.

Settled in the specification's favour. Conforming removes six methods that exist only to forward, and
removes the possibility of the two surfaces disagreeing.

### D16 — The contributor weight is removed

**Self-resolved.**

`Contributor.weight` (`models.py:165`) is a stored ranking score, and `calculate_weight`
(`models.py:305`) computes one from credit count, profile completeness and whether an identifier is
present. Nothing calls `calculate_weight`, nothing orders by `weight`, and no test touches either.
Every row therefore carries the default, permanently.

Removed, along with `calculate_weight` and `calculate_profile_completion`, which serves only it. The
field exists to sort contributors in public lists, and public lists are deferred by D1. A ranking
that is never recalculated is not a head start for that later work; it is a value that looks
meaningful and is not. The model docstring also advertises a lifecycle hook, `update_weight`, that
does not exist.

### D17 — Search by expertise is dropped

**Self-resolved.**

FR-013 required the manager to support "search by expertise". There is nothing to search: the
contributor docstring at `models.py:67` advertises a `keywords` field of controlled-vocabulary terms,
and no such field is defined anywhere in the application. The person filter set offers active, staff,
name, city, country and affiliation, and nothing resembling expertise.

Dropped. Adding a keyword vocabulary to contributors is a capability in its own right rather than a
manager method, and no requirement here justifies it. The misleading docstring is corrected along
with the several other stale claims in it.

### D18 — Internationalisation is kept for what this specification owns

**Self-resolved**, following the line `003-core-projects` D-014 already drew.

FR-020 required internationalisation for names in non-Latin scripts. What exists is that the fields
are `CharField`s and Python strings are Unicode. Five tests cover Chinese, Arabic, Cyrillic, mixed
and apostrophe-bearing names, and each asserts only that the stored name equals the two inputs joined
by a space, which tests string concatenation. Nothing reads the language field when rendering a name,
and the display helper hard-codes given-then-family ordering and takes a name's first code point as
its initial (`models.py:682`).

Kept for the surfaces this specification owns: field labels and help text, vocabulary labels,
administrative labels and validation messages, all translatable. Name rendering by script is a
display concern and goes with the views deferred by D1. The requirement is reworded so that it stops
claiming more than it delivers.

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
  asserted only that a duplicate pairing raises. Folded into the work on the roles field.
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
object-level right (`admin.py:451`). Someone
implementing from a task list deliberately written as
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

### D22 — US1 accepted on independent verification, without a completion report

**Self-resolved**, and recorded because it is a gap rather than a clean pass.

The process running US1 was killed after its last commit and before it wrote its completion report,
so the story produced no record of the working methods it followed and no self-reported evidence. Re-running the story
would discard seventeen commits of sound work; accepting it on the strength of those commits would
be accepting a story on its own say-so, which is the one thing the completion report exists to prevent.

So it was verified independently instead, and this entry records exactly what that verification
covered:

- The full suite: **2016 passed, 13 skipped**, against a baseline of 2011 passed, 13 skipped.
- The check for weakened or removed tests raised one flag, on `tests/test_contrib/test_contributors/test_models.py`. It is
  fully accounted for: fifteen tests were removed and all fifteen are the privacy tests the plan
  authorised removing by name, D9 having removed the behaviour they cover. Comparing every test function
  present in both `main` and the branch, **no surviving test body changed** — so nothing was
  weakened, only the dead set deleted. The flag is approved on that basis, per that
  check's provision for a legitimate refactor.
- `makemigrations --check` reports no changes for the contributors application. The seven
  migrations the story added are consistent with the models, and they are consolidated into one migration when
  the stories are merged (D33).
- The two removals were confirmed in the source: the configuration store exists at `models.py:180`,
  and `privacy_settings`, `get_visible_fields`, `weight`, `calculate_weight` and
  `calculate_profile_completion` are gone from a file that carried sixteen references to the first
  two on `main`.

**What is not covered:** whether the process followed the working methods it was given. That is unprovable now,
and no record of it is kept rather than one being assumed. Every later story in this feature
carries its completion report normally.

### D24 — The real-contributors and active-accounts filters needed no code change

**Self-resolved.**

The tasks "Add the real-contributors filter to `PersonQuerySet`" and "Add the active-accounts
filter to `PersonQuerySet`" both carry a "built-without-tests" annotation, not a "never-built" one.
`real()` already existed at `managers.py:16` (excluding `is_superuser=True` and the anonymous
placeholder, exactly FR-041's real-contributors filter) and `active()` already existed at
`managers.py:27` (`is_active=True`, exactly FR-041's active-accounts filter) before this story
touched anything. Neither method's substance needed to change - only the missing tests, which the
story adds.

Under the instruction against rewriting code that already exists, both tasks are recorded
as `done` with no accompanying commit: their evidence points at the pre-existing code and at
the commits adding their tests, rather than at a commit that does not exist for a change that was never
required.

**Revisit if:** a future review finds `real()` or `active()` do not in fact match FR-041's wording -
that would mean the "built-without-tests" annotation was wrong, not that this decision was.

### D25 — `ghost()`, `invited()` and `claimed()` were corrected in place, not replaced

**Self-resolved**, per the instruction against renaming existing methods merely because a
task names them differently.

The work needed a filter for every one of `account_state`'s four states, mirroring its precedence
exactly. Three of the four names already existed (`ghost()`, `invited()`, `claimed()`), and D8 had
already named their defect: none of them checked `is_active`, so a deactivated person with an
email, for example, matched `invited()` as well as (now) `inactive()` - not the mutually exclusive
partition FR-014 and its partition test require. Rather than leave these three as they were and add three more
differently-named methods, `is_active=True` was added to each of the three, and `inactive()` was
added as the fourth, new method. This is the same correction D8 names for `claimed()`
(`managers.py:132`) applied consistently to its two siblings, not a new decision.

What did not change: `real()`, `active()` and `unclaimed()`. None of the three belongs to the
four-state partition - `unclaimed()` is a coarser, two-way claim split that several other tests
still rely on (`tests/.../test_managers.py::TestPersonQuerysets`), and narrowing it would have
changed behaviour no task in this story asked for.

The pre-existing test `test_claimed_excludes_inactive_with_email`
(`tests/test_contrib/test_contributors/test_managers.py`) was not touched - it happened to pass
before this change for the wrong reason (its inactive fixture defaulted `is_claimed=False`, so
`is_claimed=True` alone already excluded it) and continues to pass for the right one now.

**Revisit if:** a future story wants `unclaimed()` to also respect deactivation - that is a
deliberate widening of its contract, not a bug in this one, because nothing today asks `unclaimed()`
to be part of the four-state partition.

### D26 — No migration generated for the indexed claim flag

**Self-resolved**, per an explicit instruction for this story.

The task asked for a migration adding the claim column and its index. The column already exists
(migration 0014); only `db_index=True` is new, and the instruction forbids generating a migration
for it — four sibling US stories are changing contributor models concurrently in their own
worktrees, and one migration per story would produce a fan of leaves that would otherwise have to be
merged by hand. The consolidated migration is made when the stories are merged (D33). The test settings stub `MIGRATION_MODULES` for this app, so the suite builds
tables straight from the models and every test in this story passes with no migration present.

**Revisit if:** the consolidated migration is generated and `makemigrations --check`
still reports a pending change for `contributors.Person.is_claimed` afterward - that would mean the
index was missed rather than deferred.

### D30 — `username = None`, accepting the fallback-display side effect it exposes

**Self-resolved.**

The task called the pre-existing `username = Contributor.__str__` "shadowed rather than removed" and
asked for removal. Both already remove the field from the model (`Person._meta.get_fields()`
already excluded `username` before this change — Django's `ModelBase` treats any non-`Field`
override the same way), so the substantive requirement was already met. The difference is what
the *class attribute* resolves to: `Contributor.__str__` is a function, and Django templates
auto-call a zero-arg callable attribute, so `contributor.username` in
`fairdm/templates/cotton/components/object_card.html:50` and `self.request.user.username` in
`fairdm/views/generic.py:26` were both silently reading `self.name` through it as a fallback.

Changed it to the documented Django pattern (`username = None`) anyway, because that is what the task
and the review actually asked for, and the alternative — leaving a function sitting in a
field-shaped attribute so that two out-of-scope call sites keep working by accident — is worse than
the risk. Both files are under D1's templates/views deferral and out of this story's reach to fix
directly.

**Effect:** for a `Person` whose `first_name`/`last_name` are both blank, `contributor.username`
and `self.request.user.username` now resolve to `None` (renders empty) instead of falling back to
`.name`. No existing test asserts on `.username` in either location, and the full suite run for
this story's completion report is the check that nothing broke.

**Revisit if:** the empty-name edge case turns out to matter in practice - the two call sites
should read `.name`/`.get_full_name_display()` directly rather than lean on `.username`, which is
a one-line fix in each file, filed as a concern rather than made here.

### D31 — Email uniqueness moves from a field flag to a `Meta.constraint`, not alongside it

**Self-resolved.**

The task asked for a case-insensitive `UniqueConstraint`. The field already carried `unique=True`
(case-sensitive). Removed the field flag rather than keeping both, because a case-sensitive index
and a case-insensitive functional index over the same column would both exist to answer the same
question, and Article II asks for the simplest design that satisfies the spec — one mechanism, not
two overlapping ones.

Declared `Person`'s new `Meta` as `class Meta(AbstractUser.Meta):` rather than a bare `class Meta:`.
`Person` declares no `Meta` today and so implicitly inherits `AbstractUser.Meta`
(`verbose_name`/`verbose_name_plural` = "user"/"users") because `AbstractUser` is abstract — verified
directly: `Person._meta.verbose_name` reads `"user"` before this change. A bare `Meta` would have
silently reset both to Django's `Person`-derived defaults ("person"/"persons"), a behaviour change
no task asked for. Subclassing preserves them; verified unchanged after the edit with the same
read.

**Revisit if:** a later story wants `Person`'s admin/API-facing label to read "person" instead of
"user" — that is a one-line `verbose_name` override on this same `Meta`, not a reason to revisit
the constraint.

### D32 — `UserManager` keeps its name; `create_user` is the only addition

**Self-resolved.**

The task describes "a `PersonManager` built with `Manager.from_queryset(PersonQuerySet)` and mixing in
`BaseUserManager`". The class that exists — `UserManager(BaseUserManager,
PrefetchPolymorphicManager.from_queryset(PersonQuerySet))` — already does exactly this; its
`from_queryset` composition landed in the US9/US10 manager-rewrite (`efeefa9`, merged into this
branch ahead of this story), after this story's task list and its "hand-written proxies" annotation
were written. Under the instruction against renaming to match a task's wording when the
substance already matches, and against touching `managers.py` beyond what the tasks name, it keeps
its existing name. The one genuine gap — no `create_user` — is the only addition this task makes.

**Revisit if:** a future story renames the manager for an unrelated reason; there is no standing
reason to rename it for this one.

### D32 — The account's email keeps `unique=True` alongside the case-insensitive constraint

**Self-resolved**, correcting a story's own deviation when the stories were merged.

FR-009 requires an email address to be unique across people, and the plan requires that uniqueness to be
case-insensitive so that two people cannot take the same address in different case. The story
implementing it removed the field-level `unique=True` on the grounds that a case-sensitive index and
a case-insensitive constraint answer the same question twice.

That reasoning is sound about indexes and wrong about Django. `auth.W004` checks the flag on the
field named by `USERNAME_FIELD`, not `Meta.constraints`, so removing it made the system checks
report that the portal's login field is not unique. A warning that says the account identifier may
be ambiguous is not one to silence.

Both are kept. The case-insensitive constraint is the stronger rule and the one that actually stops
two people sharing an address; the flag exists so that Django's own contract for an authentication
field is satisfied by the means Django reads. The cost is one redundant index on a column that is
looked up on every sign-in, which is not a column where an extra index is a burden.

### D33 — One consolidated migration, generated once the stories merged

**Self-resolved.**

Five stories changed models at the same time in separate worktrees. Had each generated its own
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

The tasks ask for a test of "the accessor" and confirmation that it is declared, not for the
two to be reconciled into one. Neither task names the property, and the instructions for US8 forbid touching
`utils/transforms.py` and forbid renaming an existing method to match a task's wording where the
substance already matches under another name - the reverse of that same discipline argues against
quietly deleting a second one on my own initiative. Both are left in place; the dead property is
named as a concern in this story's completion report for whoever next touches `Contributor`.

**Revisit if**: a future story adds a second caller of `default_identifier` (the property), or is
explicitly asked to consolidate the two.

### D41 — The `default_auto_field` declaration is cosmetic, not functional

**Self-resolved.**

The task and its annotation both treat `ContributorsConfig` lacking `default_auto_field` as a
gap. It is not, functionally: Django's `AppConfig.default_auto_field` already falls back to the
project-wide `DEFAULT_AUTO_FIELD` setting (`fairdm/conf/settings/database.py:26`) for any app
that does not declare its own — verified by removing the declaration and re-running the new
test asserting it, which still passed.

Declared it anyway, to match every sibling FairDM app (`autocomplete`, `theme`, `plugins`,
`collections`), which all declare it explicitly despite the same fallback applying to them. The
value is convention and defence against a future change to the global setting, not a present
defect fixed.

## The person's page

From 019. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (019, session 2026-10-01)

Questions put to the maintainer and their answers, as recorded in the old specification. FR numbers in them refer to the old 019 specification linked above.

- Q: A person is credited on a private project that the viewer happens to be a member of. Does the
  person's page list it for that viewer? → A: No. Projects and datasets appear on a contributor's
  page only when they are public, for every viewer, the person themself included. A profile is a
  public statement about someone's work, and it should read the same to the person as to the
  visitor they send the link to. Private work is reached from the project, not from a profile.
- Q: The frequent collaborators and the role counts are worked out from credits. Which credits? →
  A: Only credits on records the viewer may open. Someone who shares nothing but a private record
  with the person is not named as a collaborator, and a role held only on private records is not
  counted.
- Q: The Projects and Datasets tabs beside the overview list everything the contributor is credited
  on, private records included. The overview's cards and figures link to them. Do they change? → A:
  Yes. Both tabs follow the same rule as the overview, so following "view all" never names a record
  the overview left out.
- Q: Two more tabs, Statistics and Network, render blank pages today. Do they stay? → A: No. Both
  are removed until they have content. The overview already shows the roles and the collaborators
  those tabs were meant for.
- Q: Does a contributor's page follow the side column order FS-009 sets for record
  pages? → A: No. That order belongs to the four record pages. A contributor has no Details card,
  because the facts it would hold are in the header, and no funding or citation card, because a
  person or an organization is not a citable research output. The order for these two pages is
  given in FR-019 and FR-027.
- Q: When is an ORCID iD shown as verified? → A: When the person has signed in to the portal with
  that ORCID account. An iD that somebody typed in is shown as unauthenticated, following ORCID's
  display guidelines.
- Q: Are the pages of unclaimed profiles and inactive accounts public? → A: Yes. The credit they
  hold stays public, so the page does too, with a notice saying which state the profile is in.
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

### D4. The pending-action tests follow the component, and the badge tests go

`overview/includes/pending_action.html` became the `c-actions.pending` component. Three existing
tests move to it unchanged in what they assert. Two expected a "Coming soon" badge on the button,
which the maintainer removed in review of the prototype; they are deleted.

**ADR:** none. A test maintenance record.

### D6. Review: what was applied and what is carried

One reviewer, three lenses, one round. Two high findings were applied as changes to the plan: the page head
keeps an affiliation only when the header shows it, and each contributor has one model source for
its public projects and one for its public datasets, read by the overview and by both tabs. The
medium and low findings were applied too: the project check extends to samples and measurements,
the `account-center` cause is named with its fix, the tab module's strings become lazy, and the
mixin fold and tab removal move behind the tests that pin the page. One is carried as a watch
item: samples and measurements are resolved to ids, not loaded as objects.

**ADR:** none. A record of the review, with each change made in the plan.

### D7. FairDM keeps the `/account-center/` address

django-mvp 0.25.1 moved its landing page to `account/` inside its own URL module. FairDM declares
its own `account-center/` route to that view, so the address people already use stays.

**ADR:** none. It preserves existing behaviour across a dependency update.

### D8. The `account-center` route comes after the includes

The plan put FairDM's own `account-center/` route ahead of the `mvp.urls` include. With the route
first, `reverse("account-center")` still returned `/account-center/account/`: Django reverses a name
to the last pattern that carries it. The route now follows the `dac.urls` include. Requests to
`/account-center/` match no pattern inside the includes, so they reach the route either way.

**ADR:** none. It preserves existing behaviour across a dependency update.

### D13. The checklist's affiliation item and a person's location follow the header

**Decision:** `Person.get_profile_completeness()` counts a primary affiliation only when it is
verified and has not ended, and `Person.get_location_display()` reads the same affiliation. The
location filters `affiliations.all()` in Python so a listing that prefetches affiliations still
costs no query per person.

**Why:** the header and the schema.org description already name an organization only for a verified,
current primary affiliation. The checklist marked a pending request as in place while the header
showed no organization, and the public location method named the organization of a pending or ended
primary affiliation, the same gap `to_public_schema_org` had. The person's card in listings calls
the location method, so it needed to stay prefetch-friendly.

**Revisit if:** `primary_affiliation()` itself is changed to apply the rule, which would let both
methods read it.

**ADR:** none. It applies the rule the header already follows to two more places.

### D14. The two old plugin templates are deleted

**Decision:** `person/plugins/overview.html` and `organization/plugins/overview.html` are removed.

**Why:** the `Overview` plugin names its templates in `get_template_names`, so nothing resolves
them. A search of the templates, the Python code, the tests and the documentation found no
reference to either path.

**Revisit if:** a portal extends one of them; the changelog entry for this branch would then need a
removal note.

**ADR:** none. Removal of unused files.

### D16. Review findings fixed directly

The code review approved with no critical or high finding. Its two medium and four low findings
were each a few lines, so they were fixed directly rather than as a separate story: the two tabs load
the counts their cards draw, three component tables in the documentation gained their missing
attributes, an unclaimed and deactivated profile shows no account date, an organization's page no
longer computes role counts it never shows, a past affiliation no longer carries the primary
badge, and a link that is not a web address is left off the links card.

**ADR:** none. A record of the review's fixes.

## Editing a profile

From 020. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (020, session 2026-10-01)

Questions put to the maintainer and their answers, as recorded in the old specification.

- Q: The request named data curators as the people who edit organization profiles alongside owners.
    FS-003 gives the Data Curator role rights over research records and nothing over
  people or organizations. Which role edits them? → A: The Community Manager, which FS-003 already
  gives the right to change person and organisation records. The Data Curator role is not widened.
- Q: May a community manager edit any person's profile? → A: Only when the person does not have an
  active account. A person with an active account maintains their own profile and nobody else edits
  it in the portal. In any other state the community managers maintain it: a profile nobody has
  claimed, one whose owner has been invited and has not yet signed in, and one whose account has
  been deactivated, whether by its owner or by an administrator.
- Q: An account is deactivated and later made active again. Who maintains the profile then? → A:
  The person, from the moment the account is active again. Whatever a community manager changed in
  between stays as it was left.
- Q: A community manager corrects a person's profile or an organization. Is the edit marked as
  theirs anywhere a reader can see? → A: No. It is an ordinary edit, as FS-003 rules for a curator
  correcting a research record. The edit does not change whether the profile is claimed or the account active.
- Q: A field such as an organization's name may have been filled from ROR. May it be edited by
  hand? → A: Yes. Refreshing from ORCID or ROR is not built, so nothing overwrites a hand edit, and
  what happens when a refresh meets one is for the specification that builds refreshing.
- Q: Is a person's name on their profile the same name their credits show? → A: Yes. There is one
  record, so a changed name appears on every credit, list and citation that names the person.
- Q: Citations and exported metadata are built from a person's given and family name, not from
  the name they are publicly known by. Are those on the editing page? → A: Yes, both, next to the
  name the person is publicly known by.

### An invited person's profile is maintained by community managers

The maintainer ruled that a person with an active account maintains their own profile and that in
any other state the community managers do. A person who has been invited and has not yet signed in
has no active account, so their profile falls to the community managers until they do.

### Regaining an active account takes the profile back

The right to edit is checked again on save. A profile claimed, or an account made active again,
while a community manager has the editing page open refuses that save, because the record is now
its owner's. Changes a community manager saved before that stay as they were left.

### Community managers get the edit action but not the checklist

FS-004 and FS-005 show the completeness checklist, and FS-005 the management menu, only to the people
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

### Decisions made while planning and building

#### D1. Built while another pull request was open

Work on a repository waits while any pull request is open, and #383 (the overview image banner)
was. The maintainer said to build alongside it. The two touch different templates, apart from the
shared overview skeleton, which this feature does not change.

**ADR:** none. A scheduling record for this run.

#### D2. The right to edit is a method on the record, not a Django permission

`contributors.change_person` is held by Portal Administrators as well as Community Managers, and
the specification gives Portal Administrators nothing. The rule also depends on the state of the
profile. `is_editable_by(user)` on the record states the whole rule in one place and the page and
the overview both ask it.

**Revisit if:** a third kind of editor is added, at which point a permission backend may read
better than a growing method.

**ADR:** docs/adr/0024-the-right-to-edit-a-profile-is-asked-of-the-record.md

#### D3. Superusers get nothing extra on the editing pages

The specification lists who may edit and ends "nobody else", and SC-003 holds every seeded account
to that list. A superuser changes any record in the administration interface, as before.

**ADR:** docs/adr/0024-the-right-to-edit-a-profile-is-asked-of-the-record.md

#### D4. Editing your own profile is tested on who is signed in

Only an active account can sign in, so the signed-in user being the person is enough. A community
manager may edit a person whose account is inactive, or who is not claimed and has never signed
in. The account state alone would hand them the profiles of people who signed up without email
verification, or were made with `createsuperuser`, since nothing marks those accounts claimed.

**ADR:** none. Local to this feature.

#### D7. Lists are typed one per line

Alternative names and links are short hand-typed lists. A text area with one entry per line needs
no JavaScript and no new dependency. Languages are a multiple choice over ISO 639-1.

**ADR:** none. A form detail.

#### D8. A setting names the two forms

`FAIRDM_PROFILE_FORMS` maps `person` and `organization` to dotted paths, as allauth's
`ACCOUNT_FORMS` does for the account forms this package already configures. A registered page's
form cannot otherwise be replaced from a portal's own code.

**Revisit if:** registered pages gain a general way to be replaced.

**ADR:** none. One setting, documented in the developer guide, following a setting the package already uses.

#### D9. A person's given and family names are on the editing page

Citations and exported metadata are built from the given and family names where they are set, so
a page that edited only the display name would leave citations uncorrected. The maintainer ruled
that both go on the page, and the specification's field list and FR-007 say so.

**ADR:** none. A field list, stated in the specification.

#### D10. Review: what was carried instead of changed

- An owner may make their organization part of any other organization, which then lists it among
  its sub-organizations. The specification forbids only loops. Left as specified, and noted for
  the specification that covers organization membership.
- The parent field is a plain select unless the package already has an organization picker.
- A deactivated editor is signed out by Django, so a page test of one expects the redirect to
  sign in. The inactive check stays in `is_editable_by` for portals whose sign-in backend keeps
  inactive users signed in.

**ADR:** none. Review notes for this feature.

#### D11. The shipped fallback form lives on the page, the default in the setting

`FAIRDM_PROFILE_FORMS` ships with a `person` entry (the documented default). `Update` also keeps
its own `shipped_forms` map, so a portal that deletes the setting or names only another kind still
gets the shipped form without the setting being read back through a default.

**Revisit if:** the organization form lands and the two maps start to drift; the page could then
read the setting's default instead.

**ADR:** none. Where a default lives, local to one class.

#### D12. The ISO 639-1 code list is a module constant

The languages field offers the same codes the model's validator accepts. The set lived inside the
validator function, so it moved to `ISO_639_1_CODES` in `validators.py` and the function reads it
there. No behaviour of the validator changed.

**ADR:** none. A constant moved within its module.

#### D13. Checklist links changed three existing overview tests

The person checklist now links the photo, biography and links items to their fields (FR-017).
Three existing tests asserted that the ORCID item's link was the checklist's only link, so they
now assert on the ORCID link itself: it is present while the item is missing, and gone once ORCID
is connected. The links to the editing fields are asserted in full by the new tests in
`TestPersonOverview`. Named here because the plan allowed changing only tests that pinned a
disabled stand-in; these pinned the absence of links the story adds.

**ADR:** none. A test maintenance record.

#### D14. The saved message crashed the page a save returns to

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

#### D17. One base form for the two profile forms

An error the model raises for a field the form lacks is attached to the form as a whole, in
`ProfileForm._update_errors`, which both profile forms extend. Overriding `_update_errors` keeps
Django's own handling for every error on a field the form has, and the page needs nothing more. The
`form_tag = False` line both forms repeated moved into the same base.

**Revisit if:** a third kind of form needs the same, at which point it is already shared.

**ADR:** none. A base class local to one module.

#### D21. The migration smoke test fails now and then, on main as well

`tests/test_smoke.py::TestMigrations::test_every_model_change_has_a_migration` failed in one of
four full parallel runs on main and at the same rate on this branch, and passes alone. It is not
caused by this feature and is left for its own fix.

**ADR:** none. A defect record for another piece of work.

#### D22. Review findings fixed directly

The code review approved with no critical or high finding. Five of its seven low findings were a
few lines each and were fixed directly rather than as a separate story: the two documentation pages that said
three seeded accounts now say five, the photo and logo fields refuse formats the page does not
name, a list field accepts at most 50 lines, the developer guide says a form that keeps the
website field has to keep the links field, and the test that posted fields the page does not
carry now posts real model fields and checks each stored value.

Two were carried. A stored record that fails the model's validation on a field the page does not
carry cannot be saved from the page, and the message does not yet say where to correct it. An old
script for a contribution dialog looks for a message class the removed setting used to supply,
and the dialog it belongs to already depends on a library the package no longer loads.

**ADR:** none. A record of the review's fixes.

#### D23. The editing forms are grouped into sections

Asked for by the maintainer when walking the pages: the fields read as one undivided run. Each
form now names its sections, and short related fields share a row on a wide screen (given and
family name, type and parent, city and country). The grouping is drawn with the fieldset the page
shell already styles. It has no test, because it is judged by eye.

**ADR:** none. A layout choice.

#### D24. One column, and no heading on a form's first group

The maintainer tried the photo and logo in a column of their own and ruled it out: the forms are
a single column drawn by the crispy layout. He also ruled that a form never starts with a titled
fieldset, because the heading draws as a divider at the very top of the form. Each form's first
group is therefore drawn with no heading, and headings start at the second group. A person's
links sit under "About you": a heading over one field was removed at his request.

**ADR:** none. A layout choice.

## Linking ORCID, other identifiers and Your identity

From 046. Each decision below was made while specifying, from the issue, the prototype and the code on
`main`. They are the places most likely to need a different answer.

### Clarifications (046, session 2026-12-01)

Questions put to the maintainer and their answers, as recorded in the old specification. D numbers in them refer to the decisions below.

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
  page's list of what is left, come with this feature, as FS-006 and FS-021 leave them to it.
- The prototype's notice on Your identity about profiles credited to the person's ORCID iD or
  emails comes with "Is this you?", which it leads to.
- Your identity's note on which organization an email shows a person works at uses FS-005's
  domain rule, which is built before this feature.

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

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The contributor record and the person as account

- **A contributor carries no location** (D2's list of shared fields, "location"). `Contributor` in `fairdm/contrib/contributors/models.py` has no location field. Only `Organization` carries one (`location`, a `PointField`), and a person's location is read from their primary organisation (`Person.get_location_display()`). Why: #501 ("Capture, store and query locations as geospatial data") and `docs/adr/0032-a-location-is-a-value-on-each-record.md`, which made a location a value on each record that has one rather than a shared location record.
- **Fetching from ORCID and ROR is built, scheduled and recorded** (D3's "those fields are left in place untouched", and every point of "Routed out" under external identifier synchronisation). `ContributorIdentifier.dispatch_sync_task` now runs after a create and after an update that changes `value` or `type`; `seed_refresh_task` creates a weekly "Refresh profiles from ORCID and ROR" task on migrate, Mondays at 03:00, only when missing; `Contributor` gained `sync_status` and `sync_error`, written only by `record_fetch()` and `record_failed_fetch()`, and `last_synced` is the date of the last fetch that worked; a 429 with `Retry-After` retries after that wait. Why: #642 (Refresh contributor profiles from ORCID and ROR and record each fetch's outcome), which also found that the hook had never run at all, because `ContributorIdentifier` listed `LifecycleModelMixin` after its model base.
- **The person's pages are built** (D1's deferral of views and plugins, and "Routed out" on the Datasets tab's server error and the empty Network tab). The overview, editing, Projects and Datasets tabs are specified here; both tabs set their titles, and the Statistics and Network tabs are gone. Why: #385 and #390 ("Overview pages for people and organizations"), then #392 and #400 ("Editing person and organization profiles in the portal"). `plugins/organisation.py` now holds an organisation's Members tab.
- **The claim-link administrative action is gone** ("Routed out", the action that raised `NoReverseMatch`). `UserAdmin` offers `send_invitation_action` and `merge_person_action` instead. Why: #813 (Find the profiles credited to a person while setting up, and answer an invitation).
- **Some of the dead code is gone, some is still there** ("Routed out", dead code left in place). `PersonSelect2Widget` and `OrganizationSelect2Widget` were removed by #542 ("Autocomplete fields for records, people and organizations"), and `UserProfileForm` by #400. `ContributorFilter` (`filters.py`), `UserIdentifierForm` and `UserIdentifierFormSet` (`forms/forms.py`) are still defined and still used by nothing. `AffiliationForm` in `forms/forms.py` is imported by nothing either; the administration interface defines its own `AffiliationForm` in `admin.py`.
- **The configuration store's and the claim flag's help texts quote the specification** (D9, D26). `Contributor.config` reads "This specification does not define its contents", and `Person.is_claimed` cites "decisions.md D8, Article IX". Both are shown in the administration interface. The decisions stand; the wording was carried into the help text.

### The person's page

- **The ORCID iD is marked authenticated for any linked ORCID account** (Clarifications: "When the person has signed in to the portal with that ORCID account"). The page and the checklist read `Person.orcid_is_authenticated`, which is true when the person has any social account of provider `orcid`, whatever iD their profile holds. Your identity reads `Identifying.orcid()`, which also needs the profile to hold that account's iD. No later decision records the difference.
- **The identifier addresses are fixed** (research, "Findings in the existing code": three resolver addresses wrong in `IdentifierLookup`, #386). `IdentifierLookup` in `choices.py` holds `https://` resolver bases, and `AbstractIdentifier.get_absolute_url` removes an ISNI's spaces. Why: #484 (Fix identifier addresses, the location page and the project keyword filter).
- **The tabs filter what they list, and two are gone** (research, "Findings in the existing code": the Projects and Datasets tabs return `.projects.all()` and `.datasets.all()`, and Statistics and Network are registered). `ContributorProjects` and `ContributorDatasets` read `get_public_projects()` and `get_public_datasets()`, and only Overview, Projects, Datasets and, for an organisation, Members are registered in `plugins/`. Why: this feature's own build, #385 and #390.

### Editing a profile

- **A refresh now exists, and for a person it never overwrites an edit** (Clarifications, "Refreshing from ORCID or ROR is not built, so nothing overwrites a hand edit"; "Hand edits to fields filled from ORCID or ROR are allowed"). The weekly refresh and the fetch on a new identifier run (#642). For a person, `apply_orcid_record` fills the name, given and family names only when the name is blank, so nothing a person or a community manager typed is replaced. For an organisation, `apply_ror_record` sets city, country and location on every fetch, which is FS-005's to settle.
- **The setting ships both forms** (D11, "`FAIRDM_PROFILE_FORMS` ships with a `person` entry"). `fairdm/conf/settings/auth.py` names both `person` and `organization`. `Update.shipped_forms` still keeps its own map as the fallback D11 describes. Why: #400, which added the organisation form.
- **Links are `https://` only, at most three** (D22, "a list field accepts at most 50 lines"; research, "A link MUST be a web address"). `PersonProfileForm.links` uses `link_validator()` (`URLValidator(schemes=["https"])`) and `MAX_LINKS = 3`, raised to the number already stored so a longer stored list is kept. Alternative names keep the 50-line limit. Every stored entry is checked on save, so a profile holding an `http://` link must be corrected before it saves. Why: #852 (Match the onboarding screens to the approved design and fix record tabs, DataCite XML and the docs), which applied the rule the setting-up step already used.
- **The unused code in the way is gone** (research, "What exists": `Contributor.get_update_url()` reverses a name no URL carries, and `UserProfileForm` is used by nothing). `get_update_url()` reverses `contributor:overview-update`, and `UserProfileForm` no longer exists. Why: #400.

### Linking ORCID, other identifiers and Your identity

- **Spaces are removed anywhere, not only between groups of four** (D6, Clarifications on how an ISNI is stored). `Identifying.normalise()` upper-cases a value and removes every space before matching it, so an ISNI or a ResearcherID typed with spaces in other places is accepted too. No later decision records it.
- **`UserIdentifierForm` was neither adapted nor removed** (D11, "Whether the build adapts it or replaces it is the plan's call"; research, "No view lets a person edit their own identifiers"). The identifier rows are the onboarding app's own form and formset, and `UserIdentifierForm` and `UserIdentifierFormSet` stay in `fairdm/contrib/contributors/forms/forms.py` with no caller.
- **The step's tests are in `test_views.py`** (D17, "its tests sit in their own file"). `tests/test_contrib/test_onboarding/test_identifiers.py` does not exist and never reached `main`. While #804 ("Link ORCID and add other personal identifiers") was built, a commit titled "keep the step's tests in the module of the views they test" moved them into `tests/test_contrib/test_onboarding/test_views.py`, where `TestIdentifiersStepSaves`, `TestOrcidPanel`, `TestIdentityPageOpens` and the other classes for this feature live.
