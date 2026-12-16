# FS-008 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/022-record-contributors-and-access/research.md (every section; fully absorbed)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/research.md (the opening and Contributions; the opening is also FS-007's and FS-011's, and the other sections are FS-007's, FS-011's and FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/research.md (the opening and R2; the opening is also FS-007's, FS-013's and FS-015's, and the other sections are FS-007's, FS-013's and FS-015's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 022 (contributors and access on every core record, now this specification), 009 (contributors and contributions, now FS-004, FS-005 and this specification), 003 (the project record, now FS-007, FS-011 and FS-019), 004 (the dataset record, now FS-007, FS-012 and FS-019), 005 (the sample record, now FS-007, FS-013 and FS-015) and 019 (the contributor pages, now FS-004 and FS-005). Sections of 003 to 006, 009, 018 and 019 that bear on credit and access and are already held in full by another specification are not repeated here: 004's D-006 is in FS-012, 005's D-015 and 018's D17 in FS-013, 006's R7 and D11 in FS-014, 018's D15 in FS-015, 019's D3, D9, D11 and "Private projects and datasets are left out for every viewer" in FS-004 and FS-005. 015 (listing samples and measurements across the portal) is now FS-013, FS-014, FS-015 and FS-016, 017 (portal roles) FS-003, 018 (the record overview pages) FS-009 and FS-011 to FS-015, 020 (editing a profile) FS-004 and FS-005, and 036 (citation downloads) FS-019.

## Contributors and access on every record

From 022. Investigated against `main` at `5998b914` on 2026-10-06, after the prototype was approved. Each
finding ends with what the plan does about it.

### What the screens need, and how each is met

The numbers follow `sketch.md`, "What the screens need from the code".

| # | Need | Finding | Decision |
|---|---|---|---|
| 1 | A level per person per record, read for a whole list | Rights are rows in django-guardian, one per permission per person per record. Reading a level means collecting several rows and inferring it | A `level` field on `Contribution`. One row already exists per contributor per record, and the list already loads it |
| 2 | The level held from records above, and from which | `SamplePermissionBackend` and `MeasurementPermissionBackend` each hard-code a map from their own permissions to the dataset's. Nothing reaches a project | One function walks record, dataset, project and returns the highest level and its source. One backend uses it for every core record |
| 3 | Who counts as able to manage, checked safely | Nothing exists | `managers(record)` in the same module. Changes run in a transaction that locks the record's row first |
| 4 | Whether a person can sign in | `Person.account_state` misreports accounts made by `createsuperuser` or unverified sign-up, as the profile editing specification (now FS-004) found. It settled on "active, and claimed or has signed in" | Reuse 020's rule through one method on `Person` |
| 5, 6 | Two orders, and moving within one | `Contribution` is an `OrderedModel` with a single `order` column across every record. Its `up()` and `down()` would swap with a row on another record | Keep the one column. Order is only ever compared within one record and one kind, so a move swaps the `order` values of two neighbours of the same kind on the same record |
| 7 | Searching a record's contributors, and the portal's people and organizations | Plain name matching is enough at the sizes involved. `Contributor.objects` is polymorphic and can be narrowed by kind | `icontains` on `name`, limited, with a count of what was left out |
| 8 | Roles per record type, in vocabulary order | `CONTRIBUTOR_ROLES` on each core model already holds them in order | Used as is |
| 9 | A link from each overview's People card | `people_url` is set by the project overview only | Set in `RecordOverviewPlugin` for all four |
| 10 | The tab on every registered type | Registering a plugin on `Sample` and `Measurement` already reaches every subtype | As the prototype does |
| 11 | Searching ORCID and ROR | `tasks.py` and `utils/transforms.py` already call `pub.orcid.org/v3.0/<id>` and `api.ror.org/organizations/<id>` with `requests`. Both registries have public search endpoints that need no credentials: ORCID `v3.0/expanded-search` returns given and family names, the iD and institution names; ROR `v2/organizations?query=` returns names, types, locations and status | A small module with two search functions and two fetch-by-identifier functions over `requests`, with a short timeout. No new dependency |
| 12 | Profiles from registry records, without duplicates | `ContributorIdentifier` stores ORCID and ROR values against a contributor | Look the identifier up first. Make the profile and its identifier together when it is absent |
| 13 | Profiles from typed fields | `Person` can be saved with no email and an unusable password, which is how unclaimed profiles already exist. `Organization` has `name`, `city`, `country` and links | Two plain forms |
| 14 | The organization on a credit, never read from the profile | `Contribution.affiliation` already exists as a foreign key to `Organization`. The shared display components fall back to the person's primary organization when it is empty | Use the field. The fallback is removed for credits in `c-contributor.item` and `c-contributor.card.person`, which are given a contribution in exactly the places a record names its people |
| 15 | A person's affiliations with dates | `Affiliation` has `is_primary`, `start_date`, `end_date` | Used as is |
| 16, 17 | Who is credited from each organization, and refusing removal | Derivable from `Contribution.affiliation` | One query per record, in the module that changes contributions |
| 18 | A small organization card | The prototype's `c-contribution.organization` | Kept |

### What the prototype faked, and what replaces it

- **Levels read from guardian rows.** Replaced by the field and the backend above. Guardian rows on
  core records are converted by a data migration and are no longer consulted for those records.
- **Nothing enforced who may open a record.** Projects and datasets already ask
  `has_perm("…view_…", record)` for a private record, and samples and measurements ask
  `visible_to(user)`. The backend makes the first true for level holders. `visible_to` is rewritten
  to ask for the datasets a user holds a level on, directly or through the project. The Contributors
  tab gets the same check its record's overview has.
- **Rights from above shown only.** The backend applies them.
- **No guard against two changes at once.** A row lock on the record inside the transaction.
- **Creator not made a manager.** The project and dataset create pages give the creator the manage
  level in place of five guardian rows. The portal has no page that creates a sample or a
  measurement, so nothing can trigger it for them yet. The service is written so the page that
  will create them calls one function.
- **Fixed ORCID and ROR records.** Replaced by the registry module. The pause that made the
  searching state visible goes with them.
- **Names only.** Registry profiles keep their identifier. Typed profiles keep the optional fields.
- **Affiliation dropped from the edit page.** Restored by the choice the prototype settled on.
- **One stored order.** Stays, read as two.

### Other things the plan needs settled

#### Which permission means which level

Every permission the four core models declare is mapped, so none is left unchecked (FR-043).

| Level | Permissions on the record |
|---|---|
| view | `view_<model>` |
| edit | `change_<model>`, `add_<model>`, `import_data`, `modify_metadata`, `change_<model>_metadata` |
| manage | `delete_<model>`, `add_contributor`, `modify_contributor`, `change_<model>_settings`, `can_publish` |

A permission on a core record that is not in the table is refused, so a new one cannot be added
without deciding its level. A registered subtype's own default permissions are read as the core
model's. The response shapes of the two registries' search endpoints are taken from their public
documentation and are to be confirmed against a recorded real response when the tests are written. `can_publish` sits with manage until the feature that builds publishing
says otherwise.

#### Who may manage contributors

A person at the manage level, or a person who holds `change_<model>` for the whole portal. The
second is how the Data Curator role reaches the tab without the role's permissions changing
(FR-060, FR-062), and it is what a superuser passes.

#### The upgrade

Guardian's user-level rows on the four core models are read once. For each person and record the
highest level any of their rows maps to is written to their contribution, which is made when they
have none. The rows are then deleted. Existing contributions of people with no rows get the view
level. Group-level rows are read the same way: each current member of the group gets the level the
group's rows map to, so nobody loses access (FR-063). Rows are read under the four core content
types and under every registered subtype's, because the API files a subtype's rows under the
subtype. Each contribution is written under the record's own content type. `Contribution.affiliation` changes from `PROTECT` to
`SET_NULL`, so deleting an organization leaves the person credited with none. Each organization a
person is already credited from gets an entry on that record.

#### Moving a record

A dataset's `project`, and a sample's or measurement's `dataset`, can change on their forms. The
check that the record keeps a manager afterwards belongs with the models' validation, where every
form reaches it.

#### Merging

`services/merge.py` moves a discarded person's contributions to the kept one and skips duplicates,
and copies guardian rows. With levels on the contribution, a skipped duplicate has to pass on its
level when it is higher. The service has no path that merges organizations, so the specification's edge case about merged
organizations has nothing to act on.

#### Packages considered

None is added. `django-guardian` stays for organizations and for anything a portal defines.
`django-ordered-model` stays as the base class. `requests` is already a dependency. A typeahead
widget was not needed: the prototype's suggestion list is a native `datalist`.

## Credit on a record

From 003. What the surrounding machinery already provides, and what it constrains. Every claim here was read
out of the repository on 2026-08-18 and carries its citation.

### Contributions

`Contribution` (`fairdm/contrib/contributors/models.py:1068`) is a generic-foreign-key join with
`roles` as a `ConceptManyToManyField` onto the shared role vocabulary. `Project.contributors` is a
`GenericRelation` to it, so iterating it yields contributions rather than contributors, and a
contribution's roles are read with `contribution.roles.all()`.

`BaseModel.add_contributor()` (`fairdm/core/abstract.py:80`) creates the contribution and sets roles
by name. The project create view already calls it with Creator, ProjectMember and ContactPerson
(`fairdm/core/project/views.py:110`).

A DataCite transform for contributors already exists — `Contributor.to_datacite()`
(`fairdm/contrib/contributors/models.py:335`) emitting `name`, `nameType` and `nameIdentifiers` — and
so does a schema.org one, `Contributor.to_schema_org()` (`:349`). Export reuses both rather than
re-deriving them.

`DataciteContributorRoles` already exists in `fairdm/core/choices.py:89`, which is what makes the
role vocabulary expressible in DataCite's terms without a new table.

## Rights over a record before levels

From 005. Four questions the specification deferred, settled against primary sources and against the code
rather than assumed. Dates are 2026-08-18/19.

### R2 — Why object permissions fail on a specimen type, and how to fix it

**Answer: normalise the object to its base instance before the guardian check, in one shared
backend, and take raw guardian out of the backend chain.**

Verified against a live database rather than inferred:

| Call | Result |
|---|---|
| `assign_perm("change_sample", user, rock_sample)` | `Permission.DoesNotExist` |
| `assign_perm("change_sample", user, rock_sample.get_non_polymorphic_instance())` | succeeds |
| `user.has_perm("sample.change_sample", rock_sample)` | `WrongAppError` |
| `user.has_perm("sample.change_sample", rock_sample.get_non_polymorphic_instance())` | `True` |

The mechanism: permissions are declared on `Sample`, app label `sample`; a portal's specimen type
lives in its own app, so `RockSample` has app label `fairdm_demo`.
`guardian.backends.ObjectPermissionBackend.has_perm` compares the permission's app label against
both the instance's app label and its content type's, and raises when neither matches
(`guardian/backends.py:99`). `WrongAppError` subclasses `GuardianError`, not `PermissionDenied`, so
Django's `_user_has_perm` does not catch it.

`SamplePermissionBackend` sits at position 5 in `AUTHENTICATION_BACKENDS`
(`fairdm/conf/settings/auth.py:47`), behind raw guardian at position 3. **It is never reached for a
specimen type, so its whole permission map is dead code.** `OrganizationPermissionBackend` at
position 4 delegates any non-organisation object straight back into the same guardian path, so
reordering alone cannot fix it — a denial still falls through to a raising backend.

On the assignment side the failure is different from what the skipped tests claim: guardian
resolves the content type of `RockSample`, then looks for a `change_sample` permission under it.
That row does not exist, because `change_sample` belongs to the `sample.sample` content type. The
skip reasons in both the sample and the measurement test files misattribute this to `WrongAppError`.

Options weighed and rejected:

- **Check under the subclass's own app label** (`fairdm_demo.change_rocksample`) — breaks dataset
  inheritance, and the four permissions declared in `Sample.Meta.permissions` do not exist for
  subclasses at all, since Django `Meta` is not inherited in multi-table inheritance. `import_data`
  would become unassignable.
- **Reorder the backends** — fixes the granted path only; denials still reach a raising backend.
- **Catch `WrongAppError` in the sample backend** — the backend is never reached, and the
  permission row cannot be stored anyway.
- **`GUARDIAN_GET_CONTENT_TYPE`** — fixes both sides globally, but retargets every guardian call and
  breaks the API's subclass-scoped permission scheme.
- **Direct foreign-key permission models** — guardian selects them by content type, so one declared
  against `Sample` would not be chosen for a `RockSample`. Every portal type would need its own
  table.

**Adopted:** a guardian-derived backend that normalises the object through the existing
`get_non_polymorphic_instance` helper (`fairdm/core/utils.py:28`) **only when** the permission's app
label mismatches the instance's own but matches its polymorphic base's. The gate matters: applied
unconditionally, `Organization` would normalise to `Contributor` and orphan every existing
organisation permission. Raw guardian leaves the backend chain so that no backend can delegate
around the normalisation, and the sample, measurement and organisation backends re-parent onto it.

Measurements carry the identical defect and inherit the fix. That is not scope creep — the fix is
one shared backend and cannot be written for samples alone without leaving a blind delegator in
front of it.
