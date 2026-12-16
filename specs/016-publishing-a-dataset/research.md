# FS-016 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/research.md (the opening, R1 and R13; the opening and R1 are also FS-013's and FS-014's, and the opening FS-015's; R2, R3, R6, R7, R9 to R12 and R14 are FS-013's and FS-014's, and R4, R5 and R8 FS-015's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 015 (browsing a portal's samples and measurements by type, which added the published flag), 014 (managing a dataset through the portal, whose requirement on publication 015 superseded) and 018 (the record overview pages). FR, US and SC numbers refer to the old specification of the section they are in. 015's other sections are in FS-013 and FS-014 (the listings) and FS-015 (navigation and a type's search fields); 014's and 018's are in FS-008, FS-009, FS-011 to FS-015, FS-017, FS-019 and FS-024. R17, R18, R21 and R22 are items of the repository's roadmap (`docs/ROADMAP.md`).

## The published flag and where it is read

From 015. Phase 0 output. Each item resolves one technical unknown left open by `plan.md`'s Technical
Context, or records the codebase fact the design decision rests on. Judgement calls with a "why"
long enough to matter belong in `decisions.md`, not here — this file is about what the code
already does and what the framework already offers.

### R1 — Where the publication filter lives

**Question**: FR-011 needs "record if and only if its dataset is published" applied identically
everywhere a listing reads records. Where should that live so it cannot be bypassed by a future
caller?

**Finding**: `Dataset` already has this exact shape for `visibility` — `DatasetManager.get_queryset()`
excludes `PRIVATE` at `fairdm/core/dataset/models.py:182-183`, and `Dataset.objects` is the default
manager, while `Dataset.all_objects` is the explicit escape hatch used by admin and staff-facing
code (`fairdm/core/dataset/admin.py:227`). `Sample` and `Measurement` have no equivalent today —
their managers filter nothing (`fairdm/core/sample/managers.py`, `fairdm/core/measurement/managers.py`).

**Decision**: add `published()` **queryset methods**, not manager-level default filtering, on
`SampleQuerySet` and `MeasurementQuerySet` (`Sample.objects.published()`,
`Measurement.objects.published()`). Not a new default manager, for two reasons: (1) unlike
`Dataset.objects`, `Sample.objects`/`Measurement.objects` are read throughout the codebase — the
API viewsets, the admin, the demo — and are not safe to narrow by default without a wider audit
this feature does not own (FR-006: "nothing outside the listings specified below MUST read the
flag"); (2) a queryset method composes cleanly with the registry-generated filterset's `.qs`
without fighting a default-manager override, and is grep-discoverable as exactly what a collection
view calls. `Measurement.objects.published()` filters on `dataset__published`, its own dataset —
never `sample__dataset__published` (FR-012, D3).

### R13 — `Dataset.published` field shape (FR-001–007)

**Finding**: `visibility` (`fairdm/core/dataset/models.py:239-245`) is the closest sibling field —
`IntegerField` with choices, because it has two named states with room to grow. `published` per
D2/FR-005 is a plain boolean with no states, no workflow, no transitions.

**Decision**: `models.BooleanField(_("published"), default=False, db_index=True, help_text=_("..."))`.
`db_index=True` because every listing's queryset filters on it directly (R1) — this is the field
FR-011 tests on every request, unlike a field indexed only for admin convenience. Added directly to
`Dataset`, not a mixin (FR-001 — "on `Dataset`"; no other model gets one). Admin: add to
`fieldsets` (`admin.py:180-219`, a new field near `visibility` at line 188 or its own section),
`list_display` and `list_filter` (FR-003, and D2's "admin and nothing else" is satisfied by adding
no form/view surface elsewhere).
