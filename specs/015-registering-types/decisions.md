# FS-015 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/002-fairdm-registry/decisions.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/002-fairdm-registry/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/decisions.md (the opening, D-001, D-008, D-009, D-013, the routed-out table and D-017; the opening, D-001, D-009 and the table are also FS-013's; the rest is FS-007's, FS-013's and FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/spec.md (Clarifications, the question on what a portal developer inherits)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/decisions.md (the opening, D1, D5, D8, D9, D10, D12, D13, D14 and D17; the opening, D1, D9, D10, D12 and D17 are also FS-014's; the rest is FS-007's, FS-014's and FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/spec.md (Clarifications, the questions on what a portal developer inherits and on the administrative base)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/decisions.md (the opening, D4, D6, D7, D10, D11, D12, D20, D21, D22 and D26; the opening, D11 and D26 are also FS-013's and FS-014's; the rest is FS-013's, FS-014's and FS-016's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/spec.md (Clarifications, the question on what a type declares for its search; it is also FS-010's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening, the sections on the type badge and on projects and datasets not choosing a template by type, D10 and D15; the opening and the section on projects and datasets are also FS-009's, the badge also FS-013's, D15 also FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on choosing a page by type and on the type badge; also FS-009's and FS-014's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 002 (the registry), 005 (samples), 006 (measurements), 015 (browsing samples and measurements by type) and 018 (overview pages). A section one of them cites that is not in this file is in FS-013 for 005, FS-014 for 006, FS-013, FS-014 or FS-016 for 015, and FS-009 for 018; one about credit and access is in FS-008, and one about what every record carries in FS-007.

## Registering a type and generating its components

From 002. This records the audit behind the rewritten specification, dated 2026-08-17. Each entry states what the
previous specification said, what the code did, which way it was settled and why. It exists so that
a later reader can tell a deliberate narrowing from an oversight.

The previous specification was written in January 2026 across two clarification sessions that
disagreed with each other, and the implementation followed neither consistently. Where the code and
the specification disagreed, the code was not assumed to be right.

### Clarifications (002, session 2026-08-17)

Every question in the old specification's clarifications, as recorded there. FR numbers in them refer to the old 002 specification linked above.

- Q: Should component classes be cached once generated, or regenerated on each request? → A: No
  caching. Generating the components a page needs costs 0.18–1.1 ms depending on field count, and
  Django's own `ModelFormMixin.get_form_class()` regenerates uncached on every request. Caching
  bought nothing measurable and cost the override hook, because a cached attribute is read without
  consulting the method a portal may have overridden.
- Q: Is the public accessor for each component a method or a property? → A: A method,
  `get_<component>_class()`. This is the pattern Django uses throughout its view and mixin layer,
  so it is already familiar, and it is overridable. No property alias is provided: two ways to
  reach one thing is what allowed consumers to drift onto the path that ignores overrides.
- Q: What happens when a configuration declares both a field list and a custom class for the same
  component? → A: `ImproperlyConfigured` at registration, following Django's rule for `fields`
  and `form_class` on `ModelFormMixin`. Silently preferring one and ignoring the other leaves a
  portal developer with a field list that has no effect and nothing to explain why.
- Q: Where does configuration validation live, registration or the Django check framework? → A:
  Registration only. Django runs system checks from management commands, so a check never fires on
  a production WSGI or ASGI boot, which makes it a weaker guarantee than it appears. Registration
  happens at import, so it fails on every start.
- Q: Should validation also check that a field's type suits the component it is listed for, for
  example refusing a field that cannot be filtered? → A: No. Whether a field is usable by a given
  component depends on the backend, the declared lookups and third-party field types, so any rule
  the registry encodes will refuse fields that would have worked. The component libraries already
  raise on their own terms and are correct more often. Validation covers existence and path
  resolution only.
- Q: What happens when code reaches for the configuration of a model that was never registered? →
  A: Raise, naming the model. Returning `None` turns a missing registration into an
  `AttributeError` at a call site far from the cause.
- Q: Should the configuration class remain a dataclass? → A: No. A registration class declares
  class attributes, which is how `Meta` and `ModelAdmin` are written and what portal developers
  expect. A dataclass shadows those attributes with instance defaults and then needs bespoke code
  to copy them back.

### D1 — Component classes are never cached

**Previous specification**: contradicted itself. The 2026-01-08 session settled on generating every
component eagerly at registration. The 2026-01-12 session replaced that with lazy generation cached
by `cached_property`. Neither pass removed the earlier text, so the same document carried
`NFR-002` ("no lazy generation"), `SC-008` ("generated components are cached at startup"), and the
Key Entities note that components "are created eagerly at registration time (not lazily on first
use)", alongside eleven requirements describing lazy generation on first property access.

**Code**: lazy, with six `cached_property` accessors.

**Settled**: no caching at any tier. An accessor generates or resolves its class on every call.

**Why**: measured. Generating the components a page needs costs 0.18 ms for a table and filter set
on a six-field model, and 1.08 ms for a table, form and filter set on a ten-field model, at roughly
0.1 ms per field per component. Rendering a twenty-cell table fragment in the same process costs
0.12 ms, and a real page renders far more than that. Django's own `ModelFormMixin.get_form_class()`
calls `modelform_factory` on every request with no caching, so this is the framework's own pattern
rather than a departure from it. The cache also had a cost that was not obvious: a cached attribute
is read without consulting the method a portal may have overridden, which defeated the override
mechanism described in D2.

### D2 — The accessor is a method, and there is only one of them

**Previous specification**: `FR-023` required component access through properties implemented as
`cached_property`, and named the properties as the API.

**Code**: implemented both. The properties carried the logic. Six one-line methods delegated to
them and were documented as `.. deprecated:: Use the ... property instead.`

**Settled**: `get_<component>_class()` is the only public accessor. The properties are removed
rather than kept as aliases.

**Why**: the method form is the pattern Django uses across its view and mixin layer, so a portal
developer already knows it, and it is overridable where a `cached_property` is not. The previous
arrangement inverted the intent, and the inversion caused real drift: consumers that read the
docstrings moved onto the property and silently lost the ability to honour an override. An alias
would preserve that hazard, so the property is not kept. This was the original intent for the
feature and the previous specification recorded it wrongly.

### D3 — Ambiguous configuration is refused

**Previous specification**: an edge case stated that a custom Form "takes precedence" over field
lists, with no error.

**Code**: matched, silently.

**Settled**: declaring both a component's field list and its custom class raises
`ImproperlyConfigured` while the model is being registered.

**Why**: Django refuses the same combination on `ModelFormMixin` with "Specifying both 'fields' and
'form_class' is not permitted." The silent version leaves a developer holding a field list that has
no effect, with nothing in the logs and nothing to read that explains it. Following Django here
costs nothing and removes a whole class of confusion.

### D4 — Validation happens once, at registration

**Previous specification**: `FR-012` required validating field existence, related-path validity and
type compatibility with the usage context, all at registration time.

**Code**: three partial implementations. `_validate_fields` checked only the first segment of a
related path, so `dataset__nonexistent` registered cleanly. A Django system check module walked the
full path correctly but only runs from management commands, never on a WSGI or ASGI boot. A third
copy sat in a module nothing imported. Type compatibility was implemented nowhere.

**Settled**: validation happens while the model is registered and nowhere else. Every field name is
checked for existence and every segment of a related path is resolved. The system check module is
deleted. Type compatibility is dropped from the specification.

**Why, on placement**: registration runs at import, so it fails on every start including production.
A system check is a weaker guarantee wearing the same clothes. Two half-validators are worse than
one complete one, because each looks like the other's safety net.

**Why, on dropping type compatibility**: whether a field can be used by a component depends on the
backend, the declared lookups and third-party field types. Any rule the registry encodes will refuse
fields that would have worked, and false refusals in a framework are worse than a clear error from
the component library, which already raises on its own terms and is right more often. This narrows a
requirement that was signed off, deliberately, because the strict version cannot be made reliable.

**Cost measured before deciding**: strict validation of every path segment costs 0.0069 ms per
configuration, against 0.0046 ms for the first-segment check already running. For 100 registered
models that is 0.69 ms in total, and 1.7 ms at 250 models.

### D5 — No warnings about field counts

**Previous specification**: the 2026-01-08 session settled explicitly on "No limit or warnings, let
developers manage" for the number of columns in a table.

**Code**: shipped a system check warning for any configuration with more than 50 fields.

**Settled**: the specification was right and the code was wrong. The warning goes, along with the
rest of the check module under D4.

**Why**: a portal developer who lists 60 fields has a reason. This is the one adjudication in the
audit where the previous specification was clearer than what replaced it.

### D6 — Duplicate registration reports where the first one was

**Previous specification**: `FR-013` required the model name and the original registration location.

**Code**: raised the error with `original_location="Unknown"` and a `TODO` beside it.

**Settled**: requirement kept, and the module and qualified name of the first registration are
captured when it happens.

**Why**: import order decides which registration arrives first, and that order is not visible from
either file. Without the location the error names a problem the developer cannot locate.

### D7 — Presentation requirements removed as obsolete

**Previous specification**: `FR-018`, `FR-019` and `FR-020` required Bootstrap 5 styling, a
`django_tables2/bootstrap5.html` template and crispy-forms Bootstrap 5 integration.

**Code**: the framework depends on `crispy-tailwind`, and the constitution's Article XIV requires the
interface to be built on the shared application shell using Tailwind and daisyUI.

**Settled**: these requirements are removed rather than restated for Tailwind.

**Why**: they were stale, and they do not belong to this feature in either form. Which stylesheet a
generated component renders under is a property of the theme, and pinning it in the registry's
specification would make a theme change a registry change. The rewritten specification says nothing
about styling.

### D8 — A missing registration raises

**Previous specification**: silent on the question.

**Code**: `Model.config` returned `None` for an unregistered model, and callers such as the
import and export views then dereferenced it.

**Settled**: requesting the configuration of an unregistered model raises and names the model.
`is_registered()` is the way to ask without raising.

**Why**: returning `None` converts a missing registration into an `AttributeError` at a call site
some distance from the cause. Raising at the point of the question names the actual problem.

### D9 — The configuration class is a plain class

**Previous specification**: silent on the question.

**Code**: `ModelConfiguration` was a `@dataclass`. Because subclasses declare class attributes, and
the generated `__init__` sets every field to its default as an instance attribute, the class
attributes were shadowed. Around 80 lines of `__post_init__` then copied them back, with a separate
rule per attribute for deciding what counted as unset.

**Settled**: a plain class with class attributes.

**Why**: a registration class is a declaration, which is how `Meta` and `ModelAdmin` are written and
what a portal developer expects to write. The dataclass fought that shape and then needed bespoke
code to undo itself. Removing the decorator removes the block entirely.

### D10 — Admin registration failures propagate

**Previous specification**: silent on the question.

**Code**: admin site registration was wrapped in a bare `except Exception: pass`, with a comment
calling the failures expected and non-critical.

**Settled**: registration of the admin class is explicit, and any failure propagates.

**Why**: a model whose admin silently failed to register is indistinguishable from one nobody asked
to register. The specification's whole error model is that misconfiguration stops the process.

### D11 — No handling for absent optional dependencies

**Previous specification**: silent on the question.

**Code**: the serializer factory caught `ImportError` and returned the built-in `type` object as a
placeholder. That sentinel then leaked into the API layer, which grew a guard to detect it.

**Settled**: Django REST Framework and the other component libraries are hard dependencies. The
branch and the sentinel are removed.

**Why**: nothing in the packaging makes them optional, so the branch guarded a case that cannot
occur while producing a value that broke a downstream consumer.

### D12 — Two superseded systems removed

**Previous specification**: did not mention either.

**Code**: an earlier inner-class configuration system survived alongside the registry, with its own
metaclass, its own configuration and metadata classes and its own component factories. Nothing read
it: no model used the metaclass, and its options object was never accessed. Separately, a field
resolution module that the specification's own contracts named as the central mechanism had no
importers, while six factory docstrings claimed to use it.

**Settled**: both removed. Tracked and carried out separately so that this feature's work stays
reviewable, and because the removal touches files outside the registry.

**Why**: they are why the registry reads as more complicated than its job. The documentation
describing the unused resolver as central is very likely why it survived, so the documentation was
corrected in the same pass.

### D13 — Five user stories instead of two

**Previous specification**: the 2026-01-12 session narrowed the feature to two stories, registration
and programmatic access, and deleted the rest.

**Settled**: five stories — registration with generated components, replacing one component,
refusing bad configuration, overriding an accessor, and introspection.

**Why**: the narrowing removed scope that belonged to views and was right to remove, but it left the
customisation tiers and the validation behaviour with no story of their own. Both are load-bearing
and both were where the implementation drifted, so each now has acceptance scenarios that would have
caught what went wrong.

### D14 — Test registrations move to concrete subclasses

**Previous specification**: silent. The registry accepts `Sample` and `Measurement` themselves and
any abstract subclass (`registry.py:201-207`), so 23 test constructions across
`tests/test_registry/test_config.py` and `test_registry.py` build configurations against the base
classes directly.

**Settled**: FR-002 stands — only a concrete subclass registers — and those 23 constructions are
rewritten against the concrete test models from `conftest.py`.

**Why**: registering a polymorphic base generates six components for a class no portal stores rows
in, and registers a second admin against it. Article I forbids modifying a pre-existing test without
a recorded decision, and this is that decision. The tests are asserting on a shortcut the suite took
before concrete test models existed, not on behaviour the framework promises.

### D15 — Generated components carry exactly the declared fields

**Previous specification**: SC-001 and SC-002 say so, and the code disagrees.
`SerializerFactory.generate` and `ResourceFactory.generate` prepend `id` unconditionally
(`factories.py:797`, `:871-872`), and the generated table carries a hidden `id` column.

**Settled**: the serializer and the resource carry the resolved field list and nothing else. A
portal that wants an identifier in its API or its export declares one.

**Why**: `id` is the internal primary key, and SC-002 names it as the example of what must not leak.
A framework that silently adds a field to a declared list makes the declaration untrustworthy for
every other field too. The table's hidden `id` column is out of scope here and stays until a portal
asks for it to go — it is not rendered and django-tables2 uses it for row identity.

### D16 — A portal's own admin registration wins

**Previous specification**: silent on the question.

**Code**: `register_admin` wrapped the whole method in `except Exception: pass`. That
did express a real rule — Django's admin autodiscovery runs before registration, so a portal that
wrote `@admin.register(RockSample)` got `AlreadyRegistered`, the exception was dropped, and the
hand-written class survived. The rule was never written down anywhere, and D10 nearly deleted it.

**Settled**: a model already present in the admin site is left alone, and every other failure
propagates.

**Why**: the rule itself is right. A portal that registered an admin class has said which one it
wants, and the registry does not overrule that. What was wrong was expressing it as a swallowed
exception, because the same swallow hid a genuinely broken admin class, which then registered as
nothing and looked identical to a model nobody had registered. Both halves now have tests: an
explicit registration survives, and an admin class that cannot be built raises.

**How it was found**: making the failure propagate, per D10, replaced five hand-written demo admin
classes with generated ones and dropped their fieldsets. The tests caught it.

### D17 — `Model.config` is removed entirely

**Previous specification**: FR-006 says requesting the configuration of an unregistered model must
raise, and that no accessor may return `None` in its place.

**Code**: a `config` classproperty on every core model returned the configuration, or `None` when the
model was not registered.

**Settled**: the shortcut is deleted. `registry.get_for_model()` is the one way to reach a
configuration from Python, and it raises. Templates use the `get_registry_info` tag, which returns
nothing rather than raising.

**Why**: there is no need for a second path to one thing, and this one had both of the costs a second
path brings. It invited exactly the drift this audit exists to remove, and by returning `None` it
turned a missing registration into an error at a call site some distance from the cause. A first pass
tried keeping it non-raising, because four callers relied on that, but keeping a shortcut in order to
keep its own workaround working is not a reason. The four callers are migrated: the two import and
export call sites go through the registry, and the template tag holds the one place where returning
nothing is right, because a template asking what the registry knows is asking rather than asserting.

### D18 — One implementation of the default field list, and three rules settled

**Previous specification**: FR-011 lists the exclusions.

**Code**: two implementations, both live in the same request path.
`FieldInspector.get_safe_fields()` decided the API's fallback fields;
`ModelConfiguration.get_default_fields()` decided every generated component's. They disagreed on
three points, so the API and the admin could show different default fields for one model.

**Settled**: `FieldInspector.get_default_fields()` is the only implementation, and the configuration
delegates to it. The three disagreements are settled as:

- **`password`** stays excluded, but by exact name rather than by substring, so `password_hint` is not
  caught by accident. It is a named constant a portal developer can read rather than a hidden
  heuristic.
- **Inheritance pointers** are matched as a suffix, not a substring. A field named
  `sample_ptr_note` is a real field and the substring rule dropped it.
- **Non-editable relations** are excluded like every other non-editable field. The carve-out that
  kept them contradicted FR-011 and had no stated reason.

**Why**: the value of a default is that it is predictable. Two of these rules were unpredictable and
the third was a silent disagreement between two copies.

### Not settled here

Existing framework consumers that reach around the registry, most visibly the API building its own
serializers rather than using the registry's, are recorded against their own features. This
specification defines the registry's contract and does not depend on those consumers being corrected
first.

## The sample and measurement bases, and the form and filter a type inherits

From 005. The original specification was written on 2026-01-16, before most of the sample app existed. It
described five layers at once — the polymorphic record, the querysets, the forms, the filters and
the admin — and its file is physically damaged: user stories 3, 4 and 5 each appear twice with
different content, and the `## Requirements` and `### Edge Cases` headings appear twice apiece.

What sets this rewrite apart from the two before it is that most of the disagreement is not about
which document owns what. It is that the code does not work. Nine of its requirements are
implemented by code that cannot run, or that runs backwards, or that validates against a vocabulary
it was never given.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### Clarifications (005, session 2026-08-18)

The original text was written on 2026-01-16, before most of the sample app existed. It described
five layers at once, and the file itself is damaged — three of its user stories and two of its
section headings appear twice, with different content. Each disagreement with the code was settled
and recorded in `decisions.md`; the questions and answers below are the ones that shaped this
document.

Questions taken from the old specification's clarifications: the one on what a portal developer inherits. FR, US and D numbers in them refer to the old 005 files linked above.

- Q: Does this specification own the sample pages, the forms behind them and the filter set behind
  the list? → A: It owns the record, and it owns `SampleFormMixin` and `SampleFilterMixin` because
  those are what a portal developer inherits from rather than what a page constructs. The pages and
  the concrete `SampleForm` and `SampleFilter` belong to the CRUD specification (D-001).

### D-001 — Scope: the record and the reusable mixins, not the portal pages

**Settled by the maintainer, 2026-08-18.**

The original text owned the `Sample` model, its related records, its querysets, its forms, its
filters, its admin and its permissions. The portal pages that create, list and edit samples do not
exist yet — the roadmap's R16 covers them — so unlike projects and datasets there is no sibling
specification to hand the surface to.

The line drawn for projects and datasets was "the record here, the pages and the forms behind them
in the CRUD specification". Applied literally to samples that would push the form and filter
*mixins* out to a document nobody has written. The maintainer settled it on the principle rather
than the wording: **a CRUD specification owns what its pages construct.**

**In scope** — the `Sample` model and its fields, the polymorphic base and its integration with the
registry, the related description, date, identifier and relation records, their controlled
vocabularies, the querysets, the administrative interface, the permission backend that derives a
sample's access from its dataset, and `SampleFormMixin` and `SampleFilterMixin` together with their
wiring into what the registry generates.

**Out of scope, owned by the CRUD specification for samples (R16)** — the list, detail, create,
edit and delete pages, the concrete `SampleForm` and `SampleFilter` those pages would instantiate,
and the view-level permission checks.

The distinction is not arbitrary. `SampleFormMixin` and `SampleFilterMixin` have callers today —
`fairdm_demo`'s `RockSampleForm` and `RockSampleFilter` inherit from them
(`fairdm_demo/forms.py:478`, `fairdm_demo/filters.py:506`). `SampleForm` and `SampleFilter` have
none outside their own docstrings and their tests. The mixins are the live extension point a portal
developer touches; the concrete classes are what a page would build.

### D-008 — The filter mixin declares filters that are silently discarded

**Self-resolved. This is a defect.**

`SampleFilterMixin` is a plain class, not a `FilterSet` (`fairdm/core/sample/filters.py:19`).
django-filter collects declared filters in `FilterSetMetaclass`, which a plain mixin never passes
through, so the `image` filter it declares is dropped and an inheriting filter set receives only
`Meta.fields`.

Confirmed on the demo: `RockSampleFilter` — which inherits the mixin — carries status, dataset,
polymorphic type and its own three fields, and none of the search, description or date filters the
mixin's docstring promises.

The clarification session on the original specification called this mechanism "very important for
proper integration", and it delivers a fraction of what it claims. The requirement is kept and the
mixin is made a real base whose declared filters survive inheritance.

The cross-relationship filters themselves do not come with it. `description` points at
`descriptions__text` and the date filters at `dates__date` (`filters.py:121`, `:128`); the field on
both abstracts is `value` (`fairdm/core/abstract.py:280`, `:297`), so all three raise `FieldError`
whenever used, and all three tests are skipped. They are declared on `SampleFilter`, which leaves
under D-001, and they leave with it.

### D-009 — Preventing direct instantiation of the base record is enforced in one place and bypassed in another

**Self-resolved.**

The old FR-001 requires that only polymorphic subclasses be created, and that forms and the admin
enforce it. The block lives in `Sample.clean()` (`models.py:118`) and in `SampleForm.clean()`
(`forms.py:176`) — both validation-time only. `Sample.objects.create()` is unaffected, and the
framework's own factory does exactly that (`fairdm/factories/core.py:475` declares `model = Sample`).

Kept, and the enforcement moved to where it cannot be walked past. A rule that the test fixtures
break every time they run is not a rule.

### D-013 — The base registry configuration has no users

**Self-resolved.**

`BaseSampleConfiguration` (`fairdm/core/sample/config.py:25`) exists to be inherited by sample type
configurations. Nothing inherits it — every sample configuration in the demo subclasses
`ModelConfiguration` directly (`fairdm_demo/config.py:51`, `:88`, `:212`, `:265`, `:343`), while the
measurement equivalent *is* used (`fairdm_demo/config.py:151`). No test imports it.

Kept and wired up rather than removed. It is the mechanism by which a sample type gets sensible
component defaults without restating them, which is this specification's own registry requirement,
and the demo is the reference a portal developer copies. A base class the reference implementation
ignores is advice nobody takes.

### Routed out

Findings that are real but are not this feature's work:

| Finding | Where it goes |
|---|---|
| The permission gate on every sample management plugin returns `True` unconditionally (`fairdm/core/sample/plugins.py:19`), so Edit, Descriptions, Keywords and Key Dates are ungated | ~~Filed — a view-level check, and D-001 puts those in the CRUD specification~~ **Reversed, see D-015.** Repaired here, as FR-033a |
| `SampleForm`'s `Meta.help_text` should be `help_texts`; all seven help strings are inert (`forms.py:155`) | Leaves with `SampleForm` under D-001 |
| The dataset "add another" widget reverses `admin:core_dataset_add`, which does not exist — `NoReverseMatch` whenever the form renders (`forms.py:60`) | ~~Leaves with `SampleForm` under D-001~~ **Wrong attribution.** Line 60 is inside `SampleFormMixin`, which D-001 keeps in scope. Repaired here |
| `SampleFilter`'s description and date filters name fields that do not exist and raise `FieldError` (`filters.py:121`, `:128`) | Leaves with `SampleFilter` under D-001 (D-008) |
| The polymorphic type filter's choices are hardcoded to `app_label__in=["fairdm_core", "fairdm_demo"]` — `fairdm_core` is not a real app label, and a portal's own app is excluded (`filters.py:150`) | Leaves with `SampleFilter` under D-001 |
| `tests/…/test_admin.py:48` has unreachable code after a `return`, referencing two undefined names | Repaired here — it is a test for a surface in scope |
| Sample list, detail, create, edit and delete pages | R16, the CRUD specification for samples |
| A sample's material (D-012) | Filed as a request in its own right |
| A second relationship type (D-004) | Filed as a request in its own right |

### D-017 — Blocking the base record is a factory change with a guard attached

**Self-resolved at review.**

The guard is small. The cost is that the framework's own sample factory builds the base record, and
two further factories reach it without naming it, so about 140 call sites across fourteen test files
create a row the specification forbids.

The review caught the ordering. The block sat in the first story and the factory work in the
last, which would have left the suite red for the length of the run. Both now sit together, and the
retargeting is its own task rather than an implied cost of the guard.

The factory design is settled the way that keeps the dependency direction right: the framework ships
an abstract sample factory and the reference implementation ships the concrete ones. A concrete
factory in the framework would make it import its own demo application.

From 006. The original specification was written on 2026-02-16 as a companion to the sample specification, and
its own task list stopped part-way through: twenty-seven items ticked, four left open, and five of
its eight user stories reached GitHub as issues. It described seventy-two requirements across five
layers, twelve of which described the tests rather than the feature.

Unlike the sample rewrite, the vocabularies here are already correct — the metadata models draw from
measurement-scoped collections and have done since the sample work passed through. What this
rewrite found instead is a feature whose extension points do not connect: the mixins a portal
developer is meant to inherit carry almost nothing, the registry does not wire them into what it
generates, and the administrative base class the framework configures is not the one the registry
enforces or builds on.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-19. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### Clarifications (006, session 2026-08-19)

The original text was written on 2026-02-16 as a companion to the sample specification, and its own
task list stopped part-way through. Seventy-two requirements described five layers at once, twelve
of them describing the tests rather than the feature. Each disagreement with the code was settled
and recorded in `decisions.md`; the questions and answers below are the ones that shaped this
document.

Questions taken from the old specification's clarifications: the ones on what a portal developer inherits and on the administrative base. FR, US and D numbers in them refer to the old 006 files linked above.

- Q: Does this specification own the measurement pages, the form behind them and the filter set
  behind the list? → A: It owns the record, and it owns `MeasurementFormMixin` and
  `MeasurementFilterMixin` because those are what a portal developer inherits from rather than what
  a page constructs. The pages and the concrete `MeasurementForm` and `MeasurementFilter` belong to
  the CRUD specification (D1).
- Q: The registry validates a supplied measurement admin against a two-line class, while the class
  the framework actually configures is a different one entirely, and a component the registry
  generates inherits the two-line one. Which is the real base? → A: The configured one. The
  two-line class and the parent admin beside it are unreachable duplicates and go (D5).

### D1 — Scope: the record and the reusable mixins, not the portal pages

**Settled by the maintainer, 2026-08-19.**

The original text owned the `Measurement` model, its metadata records, its queryset, its form, its
filter set, its admin and its permissions. The pages that create, list and edit a measurement do not
exist yet — roadmap item R16 covers them — so as with samples there is no sibling document to hand
the surface to.

The line is the one settled for samples: **a CRUD specification owns what its pages construct.**

**In scope** — the `Measurement` model and its fields, the polymorphic base and its integration with
the registry, the description, date and identifier records and their vocabularies, the queryset, the
administrative interface, the permission backend deriving a measurement's access from its dataset,
and `MeasurementFormMixin` and `MeasurementFilterMixin` together with their wiring into what the
registry generates.

**Out of scope, owned by the CRUD specification (R16)** — the list, detail, create, edit and delete
pages, the concrete `MeasurementForm` and `MeasurementFilter` those pages would instantiate, and the
view-level permission checks.

The evidence is the same shape as it was for samples. `MeasurementFormMixin` and
`MeasurementFilterMixin` are what a portal developer inherits. `MeasurementFilter` has no caller in
framework code at all — the one apparent reference, at `fairdm/views/base.py:262`, is a line inside
a docstring example.

**ADR:** none — a scope boundary for this specification alone, superseded when the pages land

### D5 — One administrative base, not two

**Settled by the maintainer, 2026-08-19. This is a defect.**

There are two administrative classes for measurement types and the framework uses the wrong one.

- `fairdm/core/measurement/admin.py:54` defines `MeasurementChildAdmin`: 176 lines carrying the
  inline editors, the fieldsets, the autocomplete configuration and the read-only fields.
- `fairdm/core/admin.py:33` defines `MeasurementAdmin`: two attributes, no configuration at all.
  Beside it sits a second `MeasurementParentAdmin` whose registration is commented out.

The registry points at the two-line class in both places it matters. Its validation of a supplied
administrative class requires inheritance from it (`fairdm/registry/config.py:377`), and the class
it generates for a type supplying none inherits from it (`fairdm/registry/factories.py:803`). I
supplied the configured class to a configuration and it was refused, with a message naming a class
that carries nothing.

The consequence is that a portal registering a measurement type and writing no administrative class
of its own gets none of the configuration this feature built. Samples take the same code path and
get their real base (`factories.py:799`).

The old text is not innocent here. Its FR-042 describes `MeasurementChildAdmin` as "the base class
defined in fairdm/core/admin.py, currently named MeasurementAdmin", so it intended one class and a
rename. What was built instead was a second class, and nothing was repointed.

Settled: **the configured class is the base.** The two-line class and the duplicate parent admin
beside it are removed, and the registry's validation and generation both point at the configured
one. FR-015 and FR-045 carry this.

The existing registry tests do not catch it, because they alias the two-line class under the other's
name to make their assertions (`tests/test_registry/test_config.py:641`) — a test passing for a
reason other than the behaviour it names.

**ADR:** none — a defect adjudication; the configured base was always the intended one

### D8 — The registry does not wire the mixins into what it generates

**Self-resolved, 2026-08-19. This is a defect, and it is the largest omission this rewrite found.**

The maintainer's instruction for this rewrite was that the mixins stay in scope "plus any wiring
required to hook them into the registry system". That wiring exists for samples and does not exist
for measurements at all.

`fairdm/registry/factories.py:186` builds a generated form on `SampleFormMixin`, and `:492` builds a
generated filter set on `SampleFilterMixin`, so a specimen type supplying neither still receives the
mixins' widgets, dataset scoping and declared filters. There is no measurement equivalent anywhere
in the file. I generated the components for a registered measurement type and confirmed it: the form
carries neither mixin, and the generated filter set carries only the three filters the framework
derives from the model's own fields.

So the mixins reach only those portal developers who write their own form and filter classes, which
is precisely the group that needed them least.

Settled in the specification's favour by FR-028 and SC-006, which are the measurement wording of the
requirement the sample specification already carries.

**ADR:** docs/adr/0006-generated-components-carry-the-framework-mixins.md

### D9 — Guidance text on the measurement form does not reach the form

**Self-resolved, 2026-08-19. This is a defect, and the second instance of it.**

`MeasurementForm.Meta` declares `help_text` (`fairdm/core/measurement/forms.py:150`). The attribute
Django reads is `help_texts`. All four strings are inert: instantiating the form gives an empty
guidance string for `name`, and the other three fields fall back to what the model says.

The identical mistake was found in `SampleForm` during the sample rewrite and fixed there. Nobody
looked for it anywhere else. FR-029 carries the requirement.

**ADR:** none — a mistyped attribute name, fixed in place

### D10 — A control on the measurement form refers to an address that does not exist

**Self-resolved, 2026-08-19. This is a defect, and the second instance of it.**

The "add another dataset" control wraps its widget with `reverse_lazy("admin:core_dataset_add")`
(`fairdm/core/measurement/forms.py:64`). No such address exists; the dataset application's is
`admin:dataset_dataset_add`. I resolved both: the first raises, the second returns
`/admin/dataset/dataset/add/`.

Because the reversal is lazy it raises when the control renders rather than at import, and nothing
renders it — which is why a green suite has never noticed. The same defect was fixed in
`fairdm/core/sample/forms.py:64` during the sample rewrite, and again nobody carried the fix
across.

FR-030 generalises it: every address a form's controls refer to must resolve.

**ADR:** none — a broken address, fixed in place

### D12 — The measurement type filter offers the wrong types

**Self-resolved, 2026-08-19. This is a defect.**

The filter that narrows by measurement type draws its choices from every content type in two named
applications, `fairdm_core` and `fairdm_demo` (`fairdm/core/measurement/filters.py:151`). The
measurement record's own application is labelled `measurement`, so the base is absent from that
list; every unrelated record in those two applications is present; and a portal's own measurement
types, which live in the portal's application, can never appear.

The registry already knows which types are registered and the administrative interface already asks
it. FR-032 requires the filter to ask it too.

**ADR:** none — follows from ADR 0006; the registry is the source for what is registered

### D13 — The filter mixin declares none of the filters it advertises

**Self-resolved, 2026-08-19. This is a defect.**

`MeasurementFilterMixin` documents itself as providing filtering by dataset, by sample, by
measurement type, a general search, description text and date ranges
(`fairdm/core/measurement/filters.py:20`). It declares none of them. Every one is declared on the
concrete `MeasurementFilter` below it, which D1 places out of scope.

A filter set built from the mixin alone carries three filters, all of them derived automatically
from the model's fields. There is no general search, no description filter and no date range.

This is the same shape as the sample rewrite's finding and its opposite in cause. There the mixin
declared its filters and the library's metaclass never collected them, because a plain mixin carries
no declared filters for the metaclass to find. Here the mixin declares nothing to lose. Both leave a
portal developer inheriting an extension point that does not extend anything.

The filters move onto the mixin, which is what FR-026 requires and what D1 makes necessary: the
substance has to live in the part that stays.

**ADR:** none — the mixin now declares what its own documentation claimed

### D14 — The framework's own fixtures create a record the specification forbids

**Self-resolved, 2026-08-19. This is a defect.**

FR-001 of the old text required direct creation of a bare measurement to be prevented. The model's
validation does refuse it (`fairdm/core/measurement/models.py:111`), but validation does not run on
a direct create, and `MeasurementFactory` is declared against the bare record
(`fairdm/factories/core.py:597`), so the framework's own fixtures produce exactly what the
specification forbids. The measurement test suite relies on this.

The sample specification settled the same question and closed it: creating a bare sample is refused
through validation, through a form, through the administrative interface and through the manager,
and the framework's fixtures do not create one. `SampleFactory` now refuses.

The measurement wording is FR-011 and SC-002, matching it.

**ADR:** none — a fixture defect, fixed in place

### D17 — What the review changed

**Reviewed 2026-08-19, one review from four angles. Verdict: changes requested, all applied.**

The fourth angle exists to challenge the reconciliation of the old requirements with the code, and it earned its place: **ten of the
thirty-four requirements marked as already met did not survive it.** Every reversal is the same shape, and it is the shape
the reconciliation rule already names — a citation proves a test exists, not what the test checks.

- **The cascade test deletes the measurement before it deletes the dataset**
  (`tests/.../test_models.py:293`), so its assertion holds whatever `on_delete` says. Three tasks
  rested on it. A sound test for the same behaviour was sitting forty lines further down, and it
  covers the cross-dataset case as well.
- **The form's refusal of a bare record passes for an unrelated reason.** The form is built with a
  private dataset and no request, so the dataset choice alone invalidates it. Deleting the refusal
  leaves the test green. It also surfaced that the refusal is written twice — once on the form and
  once on the record — so the message renders twice.
- **The administrative narrowing by dataset, sample and type is not implemented at all.**
  `list_filter` carries only `added` on both classes, and all three tests that appear to cover it
  call the query set directly, never touching the administrative fixture they accept.
- **Two query-count ticks were tautological**, one asserting a bound the unoptimised path already
  meets on a single row, the other citing a row count its test does not create.

Two findings were not about the reconciliation and both are kept.

**The specification was wrong about inline row limits.** FR-041 capped every inline at the size of
its vocabulary, which for contributions would have limited how many people a measurement can credit
— contradicting FR-008 in the same document. The requirement is amended: the cap applies to the
three records whose type comes from a vocabulary, and never to contributions.

**The filter mixin offers every private dataset's name to anyone.** It assigns the unfiltered
manager to the dataset choices with no reference to the requesting reader, and the plan would have
carried that into every filter set the registry generates. The form mixin beside it already does
this correctly, and says why in a comment. The filter mixin is brought into line. The identical
line on the sample filter is released code and is routed out as issue #226 rather than repaired
here.

The review also found that the only test of a measurement's own address wraps its request in a
bare `except` that reports a skip, so any breakage there has been invisible. A new test replaces it.

**One thing the review could not record.** The format its findings were recorded in allowed no
field naming the angle a finding came from, and no general notes, though the review's instructions
asked for both. The review kept to the format and carried the angle as a prefix in each claim. The
instructions and the format disagree, and the instructions are the newer of the two.

**ADR:** none — a record of what the review changed

## A type's declared search fields

From 015. The specification says what a reader gets. This records the judgements behind it: what was
ambiguous, which way it was settled, and why. Rationale short enough to sit in a requirement is in
the specification instead.

The short version: `fairdm/contrib/collections` already tries to be this feature and is not trusted
to be any part of it. It has no tests, no page template of its own, a redirect view resolving to
addresses that do not exist, a plugin no registration reaches, and a README describing a
configuration style the registry stopped using. More seriously, it serves records from private
datasets to anonymous visitors today. This feature owns the app and is judged on behaviour, not on
what it preserved.

### Clarifications (015, session 2026-09-01)

Questions taken from the old specification's clarifications: the one on what a type declares for its search. The rest are about what a listing shows (FS-013, FS-014) and publishing (FS-016). FR numbers in them refer to the old 015 specification linked above.

- Q: Search, sorting and indexes belong to R17. Does this feature stop at the page and wire up
  whatever the framework already generates? → A: No, it takes part of R17. Each type declares the
  fields its search covers, a sensible default applies where the author declares nothing, and the
  fields searched are indexed. What it does not take is ranking, tolerance of partial words, or
  search across record types. Those stay with R17 and will upgrade every listing at once.

### D4 — Search is declared per type, and the defaults are indexed

**Ambiguity**: R17 owns search, sorting and filtering across the portal. A listing with no search
is unusable, but building search here risks doing R17 badly and early.

**Settled**: this feature takes the declaration and the indexes. A registration says which fields
its type's search covers, the record's name is searched where it says nothing, and every field the
framework searches by default is indexed. Ranking, tolerance of partial or misspelled words, and
search spanning more than one record type stay with R17.

**Why the split falls there**: the part R17 cannot retrofit is the declaration and the schema. If
each type has not said what it means to search it, R17 has nothing to upgrade, and adding indexes
to a populated portal later is a migration nobody wants to run. The part R17 must own is the
matching itself, because a ranked, typo-tolerant, cross-type search is one mechanism serving every
listing, and building a lesser version of it per listing now is how a portal ends up with two.

**What the shell already gives**: the application shell searches across declared field paths,
related paths included, with OR semantics across words. This feature configures that from the
registration rather than building anything equivalent, per Article XIII.

**Where the index obligation stops**: on the fields the framework itself searches by default. A
field a model author adds is the author's to index, and the documentation says so. Enforcing it
would mean the framework rejecting a registration over a performance property, which is a rule that
fires on correct code.

**ADR:** docs/adr/0016-the-framework-indexes-the-fields-it-searches-by-default.md

### D10 — `search_fields` is a plain attribute, not a seventh generated component

**Ambiguity**: `ModelConfiguration` generates six components — form, table, filterset, serializer,
resource, admin — through one `COMPONENTS` table and one factory pattern each. Search could be
added the same way.

**Settled**: `search_fields` is a plain declared list, validated the same way `fields` already is,
consumed directly by the view.

**Why**: the six existing components each produce a class through a factory. Search produces
nothing to instantiate — it configures the application shell's own `SearchMixin`, which already
takes a plain `search_fields` list on any view. Forcing it into the `COMPONENTS` shape would build
a factory that generates nothing, which is the wrong abstraction for what is otherwise a two-line
pass-through, per Article XIII.

**ADR:** none - an application of the existing rule to configure the shell rather than rebuild it; the registry gains no new pattern from it.

### D11 — What the review changed before any code was written

The plan was reviewed against the approved specification, the existing code and the constitution
before implementation began. Thirteen findings were raised and every one is settled below, with the
artefact that now carries it. Two were high severity, and both were verified against the resolved
package in this project's environment rather than taken on the review's word — which changed the
remedy twice.

**Applied to the design.**

- *Suppressing a sample's name did not suppress its link.* django-tables2 composes the `linkify`
  anchor around whatever a render method returns, so a placeholder string still shipped an address
  for an unpublished record. The column drops `linkify=True` and builds its own anchor only when the
  sample's dataset is published (research.md R2), and the test asserts the absence of
  the anchor, not just of the name.
- *The measurement listing kept a per-row query.* Three of its columns read through
  `sample.location`, which the planned `select_related` did not cover. The queryset now names
  `sample__location`, the redundant `prefetch_related("sample")` goes with it, and the flat-query
  proof covers the measurement listing as well as the sample listing (research.md R3).
- *A queryset method was called but never defined.* Scoping generated filter choice lists to
  published records touches three querysets, not two, because every registered type has a foreign
  key to `Dataset`. `DatasetQuerySet.published()` is now specified and built before
  any story runs.
- *The switcher had no template to render into.* Deleting the app's unused table template left the
  view falling back to the shell's own, which has no seam for the control. The app keeps one page
  template of its own, `listing.html`, created before the switcher is built (research.md R12).
- *The name index reaches four models, not two.* `name` is declared once on the shared abstract
  base, so indexing it there also indexes `Project` and `Dataset`. Both already search that column
  from their own listings, so the reach is recorded as intended under Article IX and all four
  migrations are named deliverables, rather than narrowed to leave two live
  listings searching an unindexed column.
- *The index check could never pass.* It introspected a multi-table-inheritance child's table, where
  an inherited column does not live. It now introspects the parent tables.
- *The empty state set a hook the reader never sees.* The table attribute gates the block; the words
  come from two view attributes. Both are now overridden and the test asserts the rendered words
  (research.md R11).
- *Declaration validation was narrower than the requirement.* A misspelled path was refused, but a
  number or a date resolved cleanly and would have failed on the visitor's first search. Validation
  now also requires the resolved field to be a text field (research.md R4).
  D12 records why it is a test of the field's type and not of the lookup it supports.
- *An empty navigation group would still render.* The menu library only evaluates suppression for a
  node that has children to process, so a portal with no registered types of a kind kept the
  heading. Each node gets its own check, and the test uses a registry with no such types
  (research.md R8).
- *Four stories write the same two modules.* They land in sequence rather than concurrently, and the
  shared surfaces are listed where the dependency order is stated.
- *A deferral could be settled now, and removes work.* Nothing outside the app references the three
  overview routes, so the views, templates and routes are deleted outright rather than deferred
  (research.md R12).
- *The research described existing behaviour wrongly.* The sample render method already exists and
  returns the type's verbose name; it is quoted verbatim now, so its body is replaced rather than
  duplicated (research.md R2).

**Settled inside the existing requirement.** The one remaining finding held that publishing a
dataset that is still marked private exposes its records. The requirement is explicit that
publication is independent of visibility and is the sole test for a record's presence in a listing,
and that was gated deliberately — so the rows are correct and no filter is added. The real defect
was the dataset column's link, which is now suppressed under D3's extension above.

**ADR:** none - a record of what the review changed, not a decision with a life beyond this run. The four findings that were architectural are carried by ADRs 0015, 0016 and 0018.

### D12 — Searchability is a question about a field's type, not about its lookups

The check that decides whether a declared `search_fields` entry is acceptable asks
`isinstance(field, (models.CharField, models.TextField))`. The obvious alternative — asking whether
the field supports the case-insensitive substring lookup that search actually performs — reads as
the more principled test and does not work at all.

Django registers `IContains` on `Field` itself, not on the text field classes. So
`get_lookup("icontains")` returns a lookup class for a `DecimalField`, a `BooleanField`, a
`DateField` and an `IntegerField` alike, verified against all of them in this project's own
environment. A validator written that way accepts every field there is, and the requirement it
exists to enforce would be silently unenforceable — the failure mode that matters, because the
declaration is refused at import precisely so nobody discovers the problem on a visitor's first
search.

The type test also has a precedent in the codebase. `FilterFactory._get_search_fields`
(`fairdm/registry/factories.py:648-656`) already decides which of a model's fields are searchable,
and it decides it this way. Two different answers to "is this field searchable" in one framework is
the more expensive outcome than either answer being imperfect, so the new validator matches the
existing one. Where the line should sit — whether a `SlugField` or a `UUIDField` belongs on the
text side — is one decision in one place, and moving it later moves both.

**ADR:** none - folded into docs/adr/0016-the-framework-indexes-the-fields-it-searches-by-default.md, which states the type test and why a lookup test cannot work.

## A type's place in navigation, and its listing

From 015.

### D6 — The switching control does not carry terms across

**Ambiguity**: a reader who has narrowed a sample listing and jumps to a measurement listing might
reasonably expect their search to follow.

**Settled**: the destination opens unnarrowed.

**Why**: the terms are chosen against a different type's fields. A filter on an ice core's drill
depth means nothing on a heat-flow measurement, and a search term that matched a sample's name will
usually match no measurement at all. Carrying them across produces an empty listing that looks
broken. Carrying only the ones that happen to exist on both types produces a listing narrowed by a
rule the reader cannot see, which is worse.

**ADR:** none - the behaviour of one control, with nothing downstream inheriting it.

### D7 — Addresses and their names

**Ambiguity**: the existing listings sit under `collections/samples/<slug>/` and
`collections/measurements/<slug>/`, named `<slug>-collection`. ADR 0010 governs record addresses,
and the portal's other listings are named `project-list` and `dataset-list`.

**Settled**: listings keep an address prefix of their own, distinct from the record addresses ADR
0010 governs, and their URL names follow the `<name>-list` convention the portal's other listings
already use. A duplicate address is refused at import naming both types.

**Why**: a listing is not a record, so ADR 0010's record-address convention does not reach it, and
folding listings in beside `samples/<uuid>/` would put a slug and an identifier at the same position
in the path. The naming change is the part with an argument against it. It is churn with nothing
visible to show, and it is made anyway because a break with the repository's own convention is
treated here as a defect rather than a preference, and one reverse lookup is the whole cost.

**ADR:** docs/adr/0017-listings-are-addressed-and-named-apart-from-records.md

### D20 — The navigation tests swap `AppMenu` for an isolated `Menu`, not `override_settings(INSTALLED_APPS=...)`

**Decision:** the empty-registry test and the missing-node test both monkeypatch
`fairdm.contrib.collections.apps.AppMenu` to a fresh, detached `flex_menu.Menu` instance for the
duration of the test, rather than using `override_settings` to remove `fairdm.contrib.collections`
from `INSTALLED_APPS` as the acceptance criteria's wording suggested.

**Why:** `fairdm.menus.menus` — the module whose import declares the real `Samples`/`Measurements`
nodes on the real `AppMenu` — is only ever imported as a side effect of
`fairdm.contrib.collections.apps` importing `fairdm.menus` at module load. By the time any test
runs, that import has already happened once, for the whole test process; Python's module cache
means a second, mid-test `apps.set_installed_apps()` call (`override_settings`'s actual mechanism
for `INSTALLED_APPS` — confirmed in `django/test/utils.py`) does not re-run that side effect for
whichever apps stay installed, and does not undo it for the one being removed either, because the
already-created `MenuItem` objects are mutated in place, not rebuilt. The real `AppMenu` singleton
would carry its already-populated children throughout the override, and a test built on that
mechanism would pass or fail independently of anything this story built. Swapping in an isolated
`Menu` gives full control over exactly what nodes exist before `populate_data_collection_menu()`
runs — pre-created-empty for the empty-registry test (FR-040, mirroring `menus.py`'s unconditional declaration),
entirely absent for the missing-node test (FR-041/R8's "renamed or absent node") — and is provably free of
cross-test leakage: the swap is a `monkeypatch.setattr`, reverted automatically, and the isolated
`Menu` is detached (`.parent = None`) from the real `flex_menu` root immediately after construction.

**Revisit if:** a later story needs to prove FR-041's literal claim (the *entire* navigation, not
only Samples/Measurements, renders with `collections` uninstalled) — that would need the
`fairdm.menus import` moved off `fairdm.contrib.collections.apps` so it stops depending on that
app's install status at all, which is a change to `fairdm/menus/menus.py` / `apps.py`'s import
graph outside this story's scope,
which forbade editing `fairdm/menus/menus.py`.

**ADR:** none - test construction, local to the tests that carry it.

### D21 — FR-041, what was fixed and what is only asserted statically

**Decision:** `fairdm/apps.py` now imports `fairdm.menus` at module level, so the site navigation is
declared by the framework's own app config rather than as a side effect of
`fairdm.contrib.collections.apps`. `TestNavigationDoesNotDependOnThisApp`
(`tests/test_contrib/test_collections/test_apps.py`) asserts that import is present, that the menu
module is loaded once the framework config is, and that the core headings exist. It does **not**
boot a portal with the collections app uninstalled.

**Why the fix:** `fairdm.menus.menus` declares Home, Projects, Datasets, Literature, Community and
Documentation as well as the two headings this feature populates, and until now the single module
importing it anywhere in the codebase was the collections app's own `apps.py`. A portal that dropped
that optional app would have got no navigation at all — not a crash, simply an empty tree. FR-041
names exactly this: loading the navigation must not depend on that application's start-up. The
import is at module level rather than in `ready()` because `fairdm.menus.menus` imports no models,
only translation, `flex_menu` and `mvp.menus`.

**Why the assertion is static:** the honest test is a boot that never loads the app, and neither
route to one works here. `override_settings(INSTALLED_APPS=...)` calls `apps.set_installed_apps()`,
which re-runs no module imports and undoes no import side effects, so the already-declared menu
would still be standing and the test would pass with or without the fix. A subprocess boot on a
settings module with the app filtered out does not get far enough to answer the question: it fails
in `research_vocabs`, which reads a cache alias (`vocabularies`) that `tests/settings.py` does not
define, at a point in app loading it apparently does not reach in the ordinary configuration. That
is a property of the test settings, unrelated to the navigation, and chasing it belongs in its own
piece of work rather than inside this story.

**Revisit if:** the test settings gain a `vocabularies` cache alias, or the suite gains a fixture
that boots a second settings module — either makes the real test cheap, and it should replace the
source-level assertion at that point.

**ADR:** none - a defect with one correct answer, not a choice between options; the import is guarded by its own test.

### D22 — The switcher landed with the listing template, not in a commit of its own

**Decision:** the switcher's rendering, its count-gate (`{% if %}` only past one combined entry) and
its two translated group headings all went into `listing.html` when that template was created, not held back for a
separate commit.

**Why:** the task that created the template creates one file, and its own acceptance criterion already names the switcher's
placement ("so the switcher renders under the heading") as part of what makes that task done. A Django
`{% block %}` cannot be committed half-written across two commits when the second half is the body
of an `{% if %}` the first half opens — there is no intermediate state of that template that parses
without also deciding the gate and the headings. The change that put the switcher's entries in the context (the same commit boundary as always) is what
made the block's data real; the template's structure was already complete before that change landed, verified by
running the pre-existing (non-switcher) view tests against it while `sample_listings`/
`measurement_listings` were still absent from context (they render as an empty, ungated switcher via
`{% with sample_count=sample_listings|length ... %}`, never raising).

**Revisit if:** a future story needs to add a second gate to the same block independent of the template's
placement — at that point the file has enough independent history that a further change is its own
commit again, this one just could not be split at the seam the task list drew.

**ADR:** none - a commit-boundary note, spent on the commit it describes.

### D26 — The feedback round before merging, and the two calls inside it that were not obvious

**Decision:** The maintainer opened the pages himself before merging and sent five pieces of
feedback on the listing tables. They landed as five changes, one commit each, and they are a feedback
round rather than a seventh user story: no issue, no spec change, and every one of them corrects
something this feature's own tasks already delivered.

- **Column classes** — a column's CSS class was the field's own name, unnamespaced. A model field called
  `status`, `badge` or `link` therefore emitted a class the DaisyUI stylesheet already owns, and the
  header rendered as that component. The class is now `col-<name>`; the field-type class is
  untouched.
- **Headerless columns** — `verbose_name=False` on the three headerless columns printed the literal word "False".
  `BoundColumn.verbose_name` tests `is not None`, so `False` passes straight through.
  `verbose_name=""` is the idiom that renders empty.
- **Column order** — sample listings lead with the dataset and location icons, via `SampleTable.Meta.sequence`.
  `MeasurementTable` is deliberately not reordered.
- **The switcher** — the switcher sits inline with the page title as a small button labelled "Switch".
- **Header tooltips** — a column header carries its field's `help_text` as a `title` attribute.

**The location column was not the defect it looked like.** The report was that a sample without a
location still showed a linked icon. Reproducing it first showed django-tables2 never calls a
column's render method at all when the accessor resolves to `None` — it substitutes the column's
`default`, which was the table-wide `—`. So the cell was already unlinked, and the actual defect
was the placeholder. `default=""` fixes that. Two consequences follow rather than being separate
choices: `linkify=True` had to come off, because `render_location` now returns its own anchor and
would otherwise be double-wrapped; and `render_location` takes `value` instead of `record`, because
the two subclasses reach the location through different accessors (`location` and `sample.location`)
and `value` is the resolved object either way.

**`better_row_classes` is now `configure_column_attrs`.** The method sets the header tooltip as well as the row classes once the header tooltips land, and the old name no longer described it.

**ADR:** none - five corrections to this feature's own surface, each with its own test, spent when
the branch merges. The one general rule among them - a falsey column header should be omitted rather
than printed - belongs to the shared template's own package and is filed there as django-mvp#319.

## A type's own overview page and its badge

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about choosing a page by type and the type badge. The rest are about what all four record pages share (FS-009) or one record's page (FS-011 to FS-014). FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-25

- Q: Projects and datasets have no subtypes. Do their pages look for a type's own template the way
  samples and measurements do? → A: No. A portal changes a project or dataset page by overriding
  the template in the usual way and filling the same `overview.` blocks. Choosing a template by
  record type exists for samples and measurements only, because those are the records portals
  subclass.

#### Session 2026-09-29: review of the working prototype

- Q: Where does a measurement's "About this type" content go? → A: Into a dialog that opens from the
  type badge in the header, and the card is gone. A sample's type badge works the same way, since
  both read the same registry description. A type the registry does not describe has a plain badge.

### A sample's type badge opens the registry's description too

The review moved the measurement type's description into a dialog on its badge. Samples read the
same registry description through the same helper, so the sample page does the same rather than
keeping a card the measurement page no longer has.

### Projects and datasets do not choose a template by type

Samples and measurements are polymorphic, and portals subclass them, so a type needs somewhere to
put its own fields. Projects and datasets have fixed schemas that portals do not extend. A portal
that wants a different project page overrides the template the usual way, and the shared
`overview.` blocks give it the same points to change as a sample type has.

### D10 — The type dialog is written out in `type_badge.html`

`c-modal` draws a `<dialog>` with no accessible name, and the description of a sample or
measurement type opens in one. The include now writes the same markup itself with an `aria-label`,
so the dialog is announced by the type's name.

**Revisit if:** `c-modal` names its dialog.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D15 — A typed overview asks the base model's manager, never the subtype's

`TypedOverviewPlugin.check` used `type(obj).objects.visible_to(...)`. A portal's sample type may
declare a plain `QuerySet` manager with no `visible_to` (the demo documents exactly that), which
made the page raise instead of opening for the team or answering "not found". Registration refuses
a classmethod `check`, so a subclass that names its `base_model` gets a `check` built around that
model when it is defined. A subclass with no `base_model` refuses every record, so a forgotten
`base_model` fails closed.

**Revisit if:** the plugin base learns to call a bound permission method, in which case `check`
can become an ordinary method again.

**ADR:** none — applies ADR 0015 (a record's own dataset decides) to the typed page's check; no new rule.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Registering a type and generating its components

- **There are five generated components, not six, and no import and export resource** (002: US-1 scenario 4, FR-008, SC-001 to SC-004, SC-007, NFR-002, the Key Entities "Component", D1, D2 and the research's "What each component library needs" and "Measured cost of generating components", all of which name six components or a resource; the old roadmap item R2 does too). `COMPONENTS` in `fairdm/registry/config.py` holds `form`, `table`, `filterset`, `serializer` and `admin`, and `ModelConfiguration` has no `get_resource_class()`. A type's spreadsheet columns are `get_table_schema()`, built from `resource_fields` by `fairdm.contrib.import_export.schema.build_table_schema` (FS-018). Why: the resource component went when import and export were rebuilt (https://github.com/FAIR-DM/fairdm/pull/701). Two tests still carry the old count in their names (`TestResourceFieldsWithoutAResourceComponent` and `test_all_six_accessors_issue_no_queries` in `tests/test_registry/test_config.py`).
- **The configuration has more than the six accessors 002 lists** (FR-008: "exactly six accessors"). Besides the five component accessors it has `get_search_fields()` (a type's declared search fields, from 015) and `get_table_schema()` (FS-018). Neither returns a generated class, and both are overridable like the rest.
- **A model already in the admin site keeps its own admin** (FR-007: "Registering a model MUST register its admin class with the Django admin site"). `FairDMRegistry.register_admin` leaves a model already in `admin.site._registry` alone and lets every other failure propagate, as D16 settled. FR-007 was not amended when D16 was taken.
- **A configuration's description does not default to the model's verbose name** (FR-027). `get_display_name()` defaults to the verbose name, title-cased; `get_description()` falls back to `"Configuration for <Model>"`. Nothing records why, and nothing in FairDM reads either. FS-015 states the intent in US-9, which is not built.
- **A measurement type built on the framework's measurement base cannot replace one component, and is named "Measurement"** (002 US-2: "Needing one custom component must not cost a developer the other five"; FR-027; 006 FR-014). `BaseMeasurementConfiguration` (`fairdm/core/measurement/config.py`) declares `form_fields`, `table_fields` and `filterset_fields`, so a subclass that sets `form_class`, `table_class` or `filterset_class` is refused by the field-list-and-class rule (D3) unless it first resets the inherited list to `None`, which nothing documents. It also declares `display_name = "Measurement"`, so every measurement type that declares none is named "Measurement". FS-015 states the intent in US-8 and US-9, which are not built.
- **The registry's and the base configurations' docstrings show attributes that do not exist.** The examples in `FairDMRegistry` and `register()` (`fairdm/registry/registry.py`) use `list_fields`, `detail_fields` and `filter_fields`, and the example on `BaseSampleConfiguration` calls `registry.register(RockSampleConfiguration)`, which takes the model first. No decision above changed the attributes; the examples were not updated.

### The sample and measurement bases, and the form and filter a type inherits

- **The description and date filters are on the sample filter mixin** (005 D-008: "They are declared on `SampleFilter`, which leaves under D-001, and they leave with it"). `SampleFilterMixin` (`fairdm/core/sample/filters.py`) declares `q`, `status`, `dataset`, `description`, `date_after` and `date_before`, reading `descriptions__value` and `dates__value`, so every sample type inherits them, as `MeasurementFilterMixin` does under 006 D13.
- **The mixins' dataset and sample filters offer public records to everyone** (006 D17: "The filter mixin offers every private dataset's name to anyone", and the filter mixin "is brought into line" with the form mixin, which scopes its choices to the requesting reader). Both mixins declare `dataset` (and the measurement mixin `sample`) as a `RecordMultipleFilter` at `public` scope, so a visitor and a signed-in researcher are offered the same public records. What a list's filter offers is FS-010's rule. The listings narrow every filter's choices further, to published records (`PublishedChoicesMixin`, FS-013 and FS-014).
- **The form mixins scope the dataset by contribution level, and offer it on an existing record only to its managers** (005 FR-036 and 006 FR-027's "datasets that user may add samples to"). `SampleFormMixin` and `MeasurementFormMixin` offer `Dataset.all_objects.accessible_to(user, ContributionLevel.EDIT)`, and withhold the field from someone who may not manage an existing record (`ManagerOnlyFieldsMixin`). Why: rights over core records became contribution levels (FS-008).
- **The "add another dataset" control is gone** (005's routed-out table and 006 D10). Neither form mixin draws a link to the administration interface, so no address it refers to can fail to resolve.
- **The sample type filter is still limited to two application labels** (005's routed-out table: "The polymorphic type filter's choices are hardcoded … Leaves with `SampleFilter` under D-001"). `SampleFilter.__init__` still offers content types in `fairdm_core` and `demo` only, so a portal's own sample types are never offered there, while `MeasurementFilterMixin` reads `registry.measurements` (006 D12). `SampleFilter` is used by the site search and the record tabs. Where the type filter of a sample list is offered is FS-013's.
- **The old two-line measurement admin is gone, and so is the duplicate parent admin** (006 D5). `fairdm/core/admin.py` now holds only the description and date inlines; the registry checks a supplied admin against `fairdm.core.measurement.admin.MeasurementChildAdmin` and generates from it.

### A type's declared search fields

- **A type's declared search fields add to the defaults rather than replacing them** (015 FR-024, FR-025, US-3 scenario 3; D4's "the record's name is searched where it says nothing"; R4's `get_search_fields()` returning `self.search_fields or ["name"]`). `ModelConfiguration.get_search_fields()` returns the fields every record of its kind is searched by (a sample's `name`, `local_id` and `uuid`, a measurement's `name` and `uuid`: `SEARCH_FIELDS` in each filter module) followed by the declared ones. A word held only by one of those defaults therefore still finds the record. Why: https://github.com/FAIR-DM/fairdm/pull/536; 015 was not amended.
- **The search is the filter set's `q` filter, not the view's `search_fields`** (R4: "`DataTableView` sets `self.search_fields = self.model_config.get_search_fields()`"). `get_filterset_class()` hands `get_search_fields()` to the generated filter set, whose `q` filter (`SearchFilter`) searches them, and the listing searches through it.
- **Not every field searched by default is indexed** (015 FR-027, D4, R5, ADR 0016). `name` carries `db_index=True` on the shared base, but `local_id` has no index, and a b-tree index on `name` does not serve the case-insensitive substring search. FS-010 holds the index requirement as not built yet.

### A type's place in navigation, and its listing

- **The switcher is a row of tabs above the table** (015 FR-042: "a control in its heading"; D22, D26's "a small button labelled 'Switch'"; R9's two lists, `sample_listings` and `measurement_listings`). `DataTableView.get_listing_entries()` builds one list for the listed kind, and `collections/listing.html` draws it with `<c-list.type-tabs>` (`fairdm/templates/cotton/list/type_tabs.html`) in place of the table's title bar. Each tab names a type and counts its records; choosing one swaps the page's content in place. A record's Samples and Measurements tabs use the same row (FS-013, FS-014). With one type of a kind, there is one tab, marked current. Why: the record tabs that came after 015 (the old 023 specification, now in FS-013 and FS-014).
- **The navigation module moved** (R8, D20, D21: `fairdm/menus/menus.py`). The navigation is declared in `fairdm/menus.py`, imported by `fairdm/apps.py`. Its `Samples` and `Measurements` entries carry a check (`_has_registered`) that hides each when nothing of its kind is registered, and `CollectionsConfig.populate_data_collection_menu()` creates either one with the same check when a portal has removed it.
- **A navigation entry is named by the model's plural verbose name** (015 FR-037: "the type's plural display name from its registration"). `populate_data_collection_menu()` labels each entry with `config.get_verbose_name_plural()`, which reads the model's `verbose_name_plural`; a registration's `display_name` is not used.
- **What a listing shows changed under it** (D26 on the listing's columns; FR-052, which forbade any download). What a listing shows, its columns and its export menu are FS-013's and FS-014's, and recorded there.

### A type's own overview page and its badge

- **The dialog shows the type's authority as the schema's maintainer** (018 FR-043: "the schema's maintainer"). `TypedOverviewPlugin.get_type_info()` reads the registry's description (`metadata.description`, else the configuration's `description`), `metadata.authority`, `metadata.citation` (its DOI made a doi.org link) and `metadata.keywords`. `overview/includes/type_badge.html` names the authority as the maintainer of the schema; `ModelMetadata.maintainer` is not shown.
- **A sample's dialog shows as much as a measurement's** (018 US-3 scenario 11: "a dialog shows the registry's description of the type"; US-4 scenario 8 lists more for a measurement). Both pages include the same `type_badge.html` with the same `type_info`, so a sample type's dialog also shows its keywords, its authority and its protocol citation when the registry has them.
