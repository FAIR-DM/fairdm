# FS-022 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/008-plugin-system/spec.md (its Clarifications session)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/008-plugin-system/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/001-fairdm-setup/spec.md (the clarification on how much of the addon system the portal setup feature owns; also in FS-001)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/001-fairdm-setup/decisions.md (D7 and D18, on addons; both are also in FS-001, which holds the rest of the file)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. FR, SC and US numbers are those of the specification the topic came from, linked above. Questions under a **Clarifications** heading were put to the maintainer and are kept as they were answered.

## The plugin system

From 008. This records the audit behind the rewritten `spec.md`, dated 2026-08-17. Each entry states what the
previous specification said, what the code did, which way it was settled and why. It exists so a
later reader can tell a deliberate narrowing from an oversight.

The previous specification was written on 2026-02-17 and implemented the same day. Six months later
the implementation was cut back sharply: the composition class, the validation module and the
navigation data structures were deleted, the base class fell from 507 lines to 274, and eleven test
modules covering composition, navigation, validation, permissions and template resolution went with
them. The reason given at the time, and confirmed during this audit, was that the original had
reinvented facilities the framework already had and solved problems it did not have.

So most of the distance between this specification and the code is not drift. It is a deliberate
reduction that was never written down. What this audit adds is the writing down, plus the parts of
the reduction that went further than intended and left working behaviour missing.

### Clarifications

#### Session 2026-08-17

- Q: The previous specification devoted a user story and eight requirements to a `PluginGroup`
  class that composed several plugins under one prefix and one navigation entry. No such class
  exists. Was its removal deliberate? → A: Deliberate. Composition stays, but a plugin declares
  its additional view classes itself rather than being wrapped by a container. The container was
  one of several abstractions the earlier implementation invented for problems it did not have.
  How a plugin declares those views is settled during planning, not here.
- Q: Tab appearance was specified as a `menu` dict on the plugin class carrying label, icon and
  order. Registration also accepts those as keyword arguments, and only the keyword arguments are
  read. Which is the surface? → A: The decorator. The `menu` dict belonged to an earlier
  dataclass-based navigation system that no longer exists. It is removed rather than deprecated in
  place, because ten plugins currently declare one that nothing reads.
- Q: Does a registered plugin appear in navigation by default, or only when it asks to? → A: By
  default, with an explicit opt out. The previous specification had the opposite default, which
  meant the common case carried configuration.
- Q: Five plugins are registered against `Measurement` and none can be served, because a
  measurement has no page of its own. Is that a defect or the design? → A: The design. A
  measurement is a component of the sample page, so it has no navigation of its own and no
  attachment point. The five registrations are removed.
- Q: A plugin's location record has the same shape but no wiring at all. Same treatment? → A: No,
  wire it. Location detail views need to accept plugins, so the attachment point is real and only
  the wiring is missing.
- Q: Two mechanisms guard a plugin: `check`, a predicate, and `permission`, a permission string.
  What does each decide? → A: `check` decides whether a navigation entry appears, for this user
  and for this record, including narrowing a plugin to one subtype of a polymorphic model. It is
  the navigation package's own mechanism and the plugin system passes it through rather than
  reimplementing it. `permission` decides whether a page may be opened, and it belongs to each view
  class rather than to the plugin, because a plugin's read view and its edit view want different
  answers.
- Q: How do the two interact? → A: They are one decision seen from two sides. A surface that is
  hidden is also refused, and a surface that is refused is also hidden. Splitting them lets an
  author write a predicate to hide a page, forget the permission, and leave it reachable by typing
  the URL, which reads as secured and is not. The rule is fixed here. The mechanism that enforces
  it in both places without duplicating the decision is settled during planning.
- Q: Registration is currently unvalidated: two plugins may claim the same path on one model, and
  the framework serves whichever imported first. Is validation part of this surface, or does it
  belong with the later work on attachment points? → A: Part of this surface. A registration that
  cannot work is refused when it is made, naming what is wrong.
- Q: The previous specification required a template lookup chain searching model-specific, then
  app-specific, then default locations. Nothing implements it. Rebuild or remove? → A: Remove. A
  plugin is a Django view and template selection is Django's, already overridable per class. The
  chain restated a framework feature in framework-specific terms.
- Q: The previous specification required a template error in one plugin not to prevent others on
  the page from rendering. Is that achievable? → A: It does not apply. Each plugin is a page, not a
  panel within one, so there are no sibling plugins to isolate from. The requirement described an
  architecture the system does not have.

---

### D1 — Composition stays; the container that held it does not

**Previous specification**: User Story 4 and FR-009 to FR-013, FR-015, FR-019, FR-025 and FR-028
described a `PluginGroup` — a class wrapping several plugins, registered in their place, giving them
a shared address prefix and a single navigation entry.

**Code**: no such class. `group.py` was 152 lines and was deleted. What replaced it is a list of
view classes declared on the plugin itself, used once in the whole codebase, documented nowhere and
covered by no test.

**Settled**: the container is gone for good. Composition remains a requirement and moves onto the
plugin, which declares the additional view classes belonging to it.

**Why**: the container existed to hold a relationship the plugin could hold itself. Registering a
wrapper rather than a view meant the registration decorator accepted two unrelated kinds of thing,
and the wrapper then had to forward a permission, a predicate and a navigation entry to the views
it held. Declaring the views on the plugin removes the forwarding and the second kind of thing.

**Left open**: how the declaration is written, and how an additional view's address, permission and
record access are resolved. The current list attribute is the starting point, not the answer, and
is researched during planning.

---

### D2 — The decorator is the only place a navigation entry is declared

**Previous specification**: FR-022 and the Key Entities section described a `menu` dictionary on the
plugin class, with keys `label`, `icon` and `order`.

**Code**: both exist and only one is read. The registry builds the navigation entry from the
decorator's keyword arguments, falling back to the view's page title and icon. It never looks at the
`menu` attribute. Ten plugins across four modules declare a `menu` dictionary that nothing reads,
and eight registrations pass a position that is discarded.

**Settled**: the decorator carries label, icon and position. The `menu` attribute is removed rather
than deprecated, and position is honoured.

**Why**: the dictionary belonged to the deleted navigation system, which built its own tab objects.
The framework's navigation package supplies entries, and the registry is the point where a plugin
meets a model, so it is the natural place to say how the entry should read. Two ways to configure
one thing is what let ten plugins configure it through the way that does nothing.

---

### D3 — A registered plugin appears in navigation unless it declines

**Previous specification**: FR-003 and User Story 2 scenario 4 made a navigation entry conditional
on declaring a `menu` dictionary with a label. No dictionary meant no entry.

**Code**: every registered plugin gets an entry. The function that builds it is annotated as
returning `None` and documented as returning `None`, but every path returns an entry, so the guard
that was meant to skip plugins without navigation never fires. There is no way to decline one.

**Settled**: an entry by default, with an explicit way to decline.

**Why**: attaching a page to a record and wanting it listed is the ordinary case, and the previous
default made the ordinary case carry configuration. The code already had this default, by accident.
What it lacked was the opt out, which a plugin reached only from a button inside another page needs.

---

### D4 — The measurement registrations are removed

**Previous specification**: SC-013 required every core model to support plugin registration.

**Code**: five plugins are registered against `Measurement` and none can be served. The measurement
address configuration never mounts plugin addresses, there is no measurement navigation, and the
measurement detail view is documented in its own docstring as a placeholder deferred to a future
feature.

**Settled**: the five registrations are deleted. A measurement is a component of the sample page and
has no page of its own, so it has no navigation and no attachment point. This is the design, not a
gap.

**Why**: a registration that cannot be served is worse than no registration, because it reads as a
working feature. Keeping them would also have required inventing an attachment point for a record
type that is not meant to have one.

**Consequence outside this specification**: the later roadmap item on attachment points names
measurements as its motivating example and lists serving the measurement plugins as a deliverable.
That premise is wrong and the item is corrected in the same change.

---

### D5 — The location record is wired

**Previous specification**: covered by SC-013 in the same breath as measurements.

**Code**: one plugin registered against the location record, and the line that would mount its
addresses is commented out, referring to an interface that no longer exists.

**Settled**: wire it.

**Why**: unlike measurements, location detail pages are meant to accept plugins, so the attachment
point is real and only the wiring is missing. Its existing address is keyed by coordinates rather
than by identifier, so the mount shape is a planning question.

---

### D6 — The predicate and the permission are different questions

**Previous specification**: User Story 5 and FR-014, FR-016 and FR-017 described permission-based
visibility as one mechanism, naming the attribute `required_permission`.

**Code**: two mechanisms, neither working. The attribute is named `permission`, it gates access but
is never consulted when building a navigation entry, and its object-level branch cannot change an
outcome — the model-level test above it has already established that the user holds the permission
globally, at which point the object-level query returns everything. A user holding only an
object-level permission is refused, which is the reverse of what the specification asked for. The
predicate, `check`, is called two incompatible ways: through the instance with one argument in
dispatch, where binding silently makes the plugin the first argument, and as a plain attribute with
a different signature by the navigation package. Nothing can satisfy both, and the one helper the
package exports for writing predicates refuses every request when used.

**Settled**: both stay, with distinct jobs. The predicate decides whether a navigation entry
appears, for this user and this record, including narrowing a plugin to one subtype of a polymorphic
model. It is the navigation package's own mechanism, passed through rather than reimplemented. The
permission decides whether a page may be opened and belongs to each view class, not to the plugin.

**Why**: the multi-view case forces the split. A plugin's read view and its edit view want different
permissions, so a permission cannot live on the plugin as a whole. A predicate about whether
something should be listed is not the same question and does not decompose per view.

---

### D7 — Hidden implies refused, and refused implies hidden

**Previous specification**: silent. It required permission checks to hide entries and to block
direct addresses, but treated those as two requirements rather than one guarantee.

**Code**: they are neither coupled nor individually correct. A predicate excluding a user hides the
entry and, because of the binding defect above, refuses everyone. A permission the user lacks
refuses the page and shows the entry anyway.

**Settled**: one guarantee. A surface that is not shown is not reachable, and one that is not
reachable is not shown — expressed once and consulted by both navigation and access.

**Why**: this is a security property that fails while looking like it succeeded. An author writes a
predicate to hide a curation page, does not also set a permission, sees the entry vanish, and
concludes the page is restricted. It is reachable by typing the address. The two mechanisms have to
be one decision seen twice, or the surface's most likely misuse produces a published page.

**Left open**: how a per-plugin predicate and per-view permissions combine into a single decision
consulted from two places without duplicating it. Researched during planning.

---

### D8 — Validation is rebuilt, at registration

**Previous specification**: FR-023, FR-026, FR-032, FR-033 and SC-011 required configuration errors
to be detected before runtime with clear messages.

**Code**: nothing validates anything. The validation module was 397 lines carrying ten checks —
missing attributes, duplicate names, address collisions, invalid path characters, malformed
permission strings, missing templates — and it was deleted. Two plugins may claim one path on one
model and the framework serves whichever imported first. Four registrations in the import and export
module pass no model at all and would raise if that module were ever routed. The documentation still
instructs readers to run the check command and lists all ten codes.

**Settled**: rebuilt here, and enforced when the registration is made rather than by the check
framework.

**Why**: this surface is used by people who cannot read the framework's internals, and a
registration that silently does nothing is the failure that let a shipped feature sit inert for six
months. Registration happens at import, so it fails on every start including production; the check
framework runs from management commands, so a check never fires on a production boot. That is the
same reasoning settled for the model registry, and the two should behave alike.

---

### D9 — The template lookup chain is removed

**Previous specification**: FR-006 and FR-007 and User Story 3 required a hierarchy searching
model-specific, then app-specific, then default template locations, respecting polymorphic
inheritance.

**Code**: no chain exists. The single hand-written attempt, on an unrelated base class, reads an
attribute no class defines and would raise; all three templates it would have returned are missing
files. Six per-model template files sit in the tree that no code names and that extend a base
template which does not exist, so none of them could render if they were selected.

**Settled**: removed. Template selection is Django's, overridable per view class. The six unreachable
template files are deleted.

**Why**: a plugin is a Django view. Restating Django's template resolution in framework-specific
terms is the reinvention pattern that motivated the cut back, and the evidence that it was never
load-bearing is that it has been absent for six months without anyone noticing.

---

### D10 — Render-error isolation is removed

**Previous specification**: FR-027 and FR-028 and SC-008 required a template error in one plugin not
to prevent other plugins on the page from rendering.

**Code**: no error handling around rendering anywhere in the package.

**Settled**: removed as inapplicable.

**Why**: each plugin is a page, not a panel composited into a shared page. There are no other
plugins rendering alongside it to be isolated from. The requirement described an architecture the
system does not have and never had.

---

### D11 — The navigation trail stays and is finished

**Previous specification**: FR-004 required a trail showing the record's list, the record and the
plugin.

**Code**: the trail renders with both addresses hardcoded — the list entry points at the site root
and the record entry at a dead anchor — behind comments marking each as unfinished.

**Settled**: kept, with the addresses resolved.

**Why**: the comments record the intent, and a trail whose links do not navigate is worse than no
trail. The nested hierarchy the previous specification asked for, walking from project to dataset to
sample, is not reinstated: nothing in the code ever walked it and no requirement depends on it.

---

### D12 — A plugin registered against several models serves each independently

**Previous specification**: FR-024 required the same plugin class to be registerable for several
model types, and User Story 1 scenario 3 required it to appear on all of them.

**Code**: registration records the class against each model, and then address generation assigns the
model onto the class itself. Whichever model's address configuration imports last wins for every
mount, so one of the two serves the wrong record type. No test exercises it; the one test covering
multi-model registration asserts only that the class appears in each model's list.

**Settled**: the requirement stands and the defect is fixed. Each mount resolves against its own
model.

**Why**: this is the mechanism by which a reusable plugin distributed by an addon attaches to more
than one record type, which is the point of the surface. It has never worked.

---

### D13 — Permission checking delegates to the framework's own call

**Previous specification**: FR-017 required both model-level and object-level permission checks.

**Code**: fifteen lines that test the model-level permission, then import the object-level
permission library and run a query whose result cannot differ, as set out in D6.

**Settled**: one call to the framework's permission check, passing the record. The configured
backends resolve object-level permissions, which is what the object-level library installs itself to
do.

**Why**: the requirement is right and the implementation reimplemented the backend it was already
running. Delegating stops the plugin system from having an opinion about which permission backends a
portal runs.

**Amended 2026-08-17, during planning**: "one call" is wrong. `ModelBackend._get_permissions`
returns an empty set as soon as an object is passed, so `has_perm(perm, obj)` consults only the
object-level backends and would refuse a user holding the permission globally with no object row —
a regression against the code this replaces. The correct expression is two calls,
`has_perm(p) or has_perm(p, obj)`, which is what guardian's own view mixin does. The delegation
principle stands; the single call does not. See `research.md` §2.

---

### Not settled here

- **How additional views are declared and resolved** (D1). The current list attribute works for its
  single use; whether it is the right surface, and how an additional view's address, permission and
  record access resolve, is a planning question.
- **How the predicate and the permissions combine into one decision** (D7). The guarantee is fixed;
  the mechanism is not.
- **The mount shape for location plugins** (D5), whose existing address is keyed by coordinates.
- **Deriving attachment points from model registration**, and a startup report of what attached
  where. Both belong to the later roadmap item and are named out of scope in the specification.

## Addons

From 001. The portal setup feature kept only where an addon's settings sit in the order and what a broken addon does (FS-001); what an addon may rely on, how it is found and how it is packaged were routed to the roadmap item on schema packages, which FS-022 holds. These are the clarification and the two decisions that bear on both.

### Clarifications

#### Session 2026-08-13 (retrospective audit)

- Q: How much of the addon system does this feature own? → A: Only where addon settings sit in the precedence order and what happens when an addon is broken. What an addon may rely on, how it is discovered and how it is packaged belong to R27.

### D7 — Addons keep a thin slice


**Spec said**: FR-010 and FR-011 covered addon configuration declaration, discovery and
documentation.

**Code did**: implemented all of it — `conf/addons.py`, the `__fdm_setup_module__` protocol,
fail-fast in production and warn-and-skip in development, with its own tests.

**Settled**: this feature owns only where an addon's settings sit in the precedence order and what a
broken addon does. What an addon may rely on, how it is discovered and how it is packaged move to
R27.

**Why**: an addon is one of the layers, so omitting it entirely would leave the precedence order —
this feature's central claim — untestable. Everything beyond its position in that order is a separate
contract that R27 is going to grow.

**ADR:** none — roadmap routing. R27 owns the addon contract.

---

### D18 — an addon's settings are applied to a private copy of the scope, and that copy holds only settings


**FR-021, FR-022. Recorded when US-6 was finished, 2026-08-14.**

`split_settings`' `include()` executes a settings module directly against whatever dictionary it is
given, so an addon that raises partway through its own setup module leaves everything it wrote up to
that point in the composed scope. FR-022 says such an addon is treated as unloadable — failing the
boot in production, warned about and skipped elsewhere — and "skipped" is not true of a scope that
kept half its writes. Layer 3 therefore applies each addon to a private scratch copy and merges it
into the caller's scope only when the module returns.

**The copy is a deep one, and only of settings.** Two separate corrections, both made before US-6 was finished:

1. **Deep, because a shallow copy shares the object `INSTALLED_APPS += [...]` mutates.** The
   first implementation argued this but shipped no test that distinguished the two: the fixture
   addon rebinds a name before raising, which a shallow copy already isolates. A new test adds a fixture
   that appends to `INSTALLED_APPS` in place, and a shallow scratch scope reds it.
2. **Only settings, because merging the copy back rebinds whatever it copied.** As delivered,
   `_scratch_scope` copied every mutable container in the caller's scope — the portal's own imports
   and helpers, and `__builtins__`, which is a dict rather than a module in an imported module — and
   the success path merged all of them back over the originals. A portal that imports a list or dict
   shared with one of its own modules and appends to it after the `setup()` call would have been
   appending to a copy nothing else could see: precisely the surprise this feature exists to remove.
   Django reads uppercase names and nothing else, so the copy is confined to those and everything
   lowercase stays in the scratch scope by reference, which makes merging it back a no-op. A test covers it.

**An internal signature changed to keep the error message useful.** `discover_addon_setup_modules`
and `load_addons` return `(addon_name, path)` pairs rather than bare paths, so a failure applying a
module can still name the addon it came from. This is internal to `fairdm.conf` with one consumer
and does not touch the `__fdm_setup_module__` protocol, which R27 owns.

**ADR:** none — the isolation an addon's settings get is part of the addon contract, which R27 owns. Recorded here so R27 inherits the reasoning rather than rediscovering it.

## Rulings during the review of this specification

From the maintainer's rulings of 2026-12-16, made on the pull request that wrote this specification. The case below was listed among the 008 specification's edge cases, with no outcome given.

- **The same plugin class registered twice against one record type is refused** (ruled by the
  maintainer on 2026-12-16). The portal refuses to start, with the same `PluginRegistrationError`
  as two plugins claiming one name. Registering one class against two different record types stays
  allowed (FS-022 US-4). Today the second registration is accepted: `validate_against_existing` in
  `fairdm/contrib/plugins/checks.py` skips the comparison with the same class
  (`if other is plugin_class: continue`), and `PluginRegistry.register` appends it again, so the
  class is listed twice for that record type. Filed as
  https://github.com/FAIR-DM/fairdm/issues/901.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

- **Measurements take plugins** (the plugin system: the clarification on the five plugins
  registered against `Measurement`, D4 and its consequence for the roadmap; research §0's note
  that `Measurement` "is not routed"). `docs/adr/0007-every-record-has-a-page-of-its-own.md`
  reversed D4: every record kind has its own address and page, measurements included, and "the
  plugins removed under the earlier ruling become buildable again". `fairdm/core/measurement/plugins.py`
  registers the measurement's `Overview`, `fairdm/core/measurement/urls.py` mounts the
  measurement's plugins at `measurements/<uuid>/`, and the six shared editing pages in
  `fairdm/core/editing.py` are registered on `Measurement` as on the other three record types.
  The overview pages' specification gave the measurement page the same tab strip "so all four
  records look and extend alike, and a measurement plugin added later has somewhere to go". The
  text of R18 in `docs/ROADMAP.md` still repeats the premise D4 wrote into it ("a measurement is a
  component of the sample page rather than a record with a page of its own").
- **There is no location record to wire** (the plugin system: the clarification "A plugin's
  location record has the same shape but no wiring at all", D5, research §3, and "Not settled
  here" on the mount shape for location plugins). `docs/adr/0032-a-location-is-a-value-on-each-record.md`
  replaced the `Point` model with location fields on `Sample`, `Measurement` and `Organization`;
  `fairdm.contrib.location` holds only the old model's migrations. So D5 is obsolete. Research
  §3's general answer is what was built: `registry.declare_addressing(model, route, lookup)`
  declares how a record of a model appears in an address, the default is the route `<str:uuid>`
  with the lookup `{"uuid": "uuid"}`, `Plugin.get_base_object` finds the record by the declared
  lookup, and `reverse` fills the lookup in from the record (`fairdm/contrib/plugins/registration.py`,
  `base.py`, `utils.py`). `demo/plugins.py` still shows, in its module docstring, an example
  registered against `Location`.
- **An additional view takes nothing from its plugin's predicate** (the plugin system: the
  clarification "How do the two interact?" as it applies to additional views; D7; research §2's
  paragraph "Corrected after review", which has `can_open` consult the owning plugin's predicate;
  the 008 specification's FR-019 and its fifth story). `docs/adr/0012-every-page-states-its-own-access-rules.md`
  decided the other way: every registered page states its own permission and visibility rule, and
  none inherits either from the page it belongs to. `Plugin.has_permission` asks
  `can_open(self.__class__, request, base_object)`, and `as_view` binds `plugin_class` on the
  instance, never on the class, so `can_open` reads only the view's own `check` and `permission`
  (`fairdm/contrib/plugins/access.py`, `base.py`). The line in `can_open` that looks up
  `plugin_class` on the class finds nothing in production; the one test that exercises it,
  `test_extra_view_inherits_the_owning_plugin_predicate` in
  `tests/test_contrib/test_plugins/test_access.py`, sets it on the class itself. The guarantee
  that what is shown is what opens holds page by page: a plugin's tab and its page both ask
  `can_open` of the plugin, and an additional view has no tab and answers for itself, so one with
  no rule of its own opens for a user its plugin refuses.
- **Any Django model accepts plugins, not only a core record** (the plugin system: the 008
  specification's FR-027 and its fourth story's fourth scenario, which refuse "something that is
  not a core model"). `validate_models` in `fairdm/contrib/plugins/checks.py` refuses only a value
  that is not a Django model class, and FairDM relies on that: the person and organisation pages'
  plugins are registered against `Contributor` (`fairdm/contrib/contributors/plugins/`), which is
  not one of the four core records. A model with no mounted attachment point is accepted and its
  plugins are never served; reporting that is R18's.
- **Permissions are one call, answered from levels and portal roles** (the plugin system: D13 and
  its amendment, research §2 "The object-level permission trap", "Query cost" and "Consequences for
  `decisions.md`"). `has_perm` in `fairdm/contrib/plugins/access.py` makes the single call
  `request.user.has_perm(permission, obj)` that D13 first described, and remembers the answer for
  the rest of the request, keyed by the permission, the model's label and the record's primary key
  rather than `id(obj)`, which CPython reuses. The "two calls" of the amendment are not made. On a
  project, dataset, sample or measurement the answer comes from the person's level on the record
  (`RecordLevelBackend`, `docs/adr/0025-a-level-on-the-contribution-decides-rights-over-a-core-record.md`),
  which replaced the django-guardian rows the research read, and a model-wide permission counts on
  a record only when it is held through one of the shipped portal roles
  (`PortalRolePermissionBackend` in `fairdm/permissions.py`, last in `AUTHENTICATION_BACKENDS`).
  A permission granted to a person outside those roles gives no right on any record, which is the
  outcome the amendment set out to avoid, now intended.
- **A plugin over another model reads the record's model unless it says otherwise** (the plugin
  system: the 008 specification's FR-008 and its second story's first scenario, that registration
  does not override a view's object resolution). `Plugin.get_queryset` in
  `fairdm/contrib/plugins/base.py` returns the served record type's `all_objects` whenever the view
  sets no `queryset`, so a stock update view over another model that names only `model` resolves
  its object from the record's model. `docs/framework/how-to/extending-pages/add-pages-to-a-plugin.md`
  tells a developer to override `get_queryset` or set `queryset` in that case. Reading the record's
  own model through `all_objects` is what ADR 0012 records ("A record fetched for a page is fetched
  without filtering"); no decision records the case of another model. FS-022 US-2 keeps the intent
  that a view which names its own model keeps its own resolution.
- **The `menu` dictionary is still declared in one place** (the plugin system: D2, "The `menu`
  attribute is removed rather than deprecated", and its clarification on tab appearance; D9 on the
  template lookup chain). Registration reads only the decorator's keywords, and `menu=False`
  declines the entry, but `OverviewPlugin` in `fairdm/core/plugins.py` still sets
  `menu = {"label": ..., "icon": ..., "order": 0}`, and its docstring tells a developer to configure
  the tab through it and to rely on "hierarchical resolution" of templates. Nothing reads it:
  `Plugin.menu` now holds the record type's navigation menu, bound to each mount. `demo/plugins.py`
  teaches `menu = {...}` in its examples too. D2's fallback to the view's page title is not what
  runs either: an entry with no label takes the plugin's name with hyphens as spaces, in title case
  (`PluginRegistry` in `fairdm/contrib/plugins/registration.py`).
- **The defects the research found are fixed** (the plugin system: research §0, §1 "What exists",
  §2 "Why nothing an author can write works today" and "Follow-ons outside this feature").
  `menu_check` in `fairdm/contrib/plugins/access.py` wraps `can_open` for the navigation package
  and hides an entry, logging the error, when a check raises; `fairdm/templates/base.html` passes
  `object=object` to the record's menu; `resolve_check` reads `check` with `inspect.getattr_static`,
  and registration refuses a `classmethod`. Additional views are flat patterns named
  `<plugin>-<view>`, each mount is bound to its own model by `as_view(registered_model=...)`, and
  the record is `base_object`, separate from `self.object`. `get_plugin_url` no longer exists, the
  import and export plugins register with `@plugins.register(Dataset, menu=False)`
  (`fairdm/contrib/import_export/plugins.py`), and the old guide the research names was replaced by
  `docs/framework/how-to/extending-pages/create-a-plugin.md` and
  `docs/framework/reference/plugins-and-addons/plugins.md`.
- **An addon package that cannot be imported does not stop a production portal** (addons: D7,
  D18; the portal setup specification's FR-022). This item is also in FS-001.
  `discover_addon_setup_modules` in `fairdm/conf/addons.py` logs an `ImportError` and carries on in
  every environment, and an addon with no `__fdm_setup_module__` is only warned about, also in every
  environment. Only a setup module that `validate_addon_module` rejects, and a setup module that
  raises while it is applied, stop the boot, in every environment but `development`. FS-001 US-6
  keeps the intent that any addon that cannot be loaded stops a production portal.
