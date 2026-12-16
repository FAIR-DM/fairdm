# FS-005 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/research.md (the organisation sections: R1, R5, R6, R7 and what was not researched)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/research.md (the whole file; the person page's share is also in FS-004)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/020-profile-editing/research.md (every section but the one on a person's own profile, which is FS-004's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/research.md (the ROR lookup's share)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/045-affiliations-with-ror/research.md
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/047-organisation-management/research.md

Each section below keeps its own R-numbers and its own references to D-numbers. A D-number in a section refers to the decisions section of the same topic in [decisions.md](decisions.md).

## The organisation record, its hierarchy and ROR types

Questions the plan needed answered before the work could be ordered. Each was resolved against a
source that can be checked, and the source is named.

### R1 — Which organisation types ROR defines, and whether an organisation has one or several

**Finding.** ROR schema 2.1 defines exactly nine, as an enumeration on `types`:

`education`, `funder`, `healthcare`, `company`, `archive`, `nonprofit`, `government`, `facility`,
`other`.

Read from the schema itself rather than from documentation about it —
`ror-community/ror-schema/ror_schema_v2_1.json`, the `types` array's `items.enum`.

**The one thing that does not carry across.** In ROR, `types` is an **array**: one organisation may
be both a `funder` and a `government` body, and many are. The decision taken here is a single
selection, which is a deliberate narrowing. It is the right narrowing for now — a portal displaying
and filtering by institution kind wants one answer, and nothing in this specification consumes more
than one — but it means an organisation synchronised from ROR in future has to choose which of its
types to keep. That choice belongs to the synchronisation work (#244), and is recorded as an
assumption in the specification rather than left to be discovered there.

**Shape.** A `TextChoices` enumeration, not a controlled vocabulary. The repository reserves
vocabularies for multi-valued scientific terms bound through `ConceptManyToManyField`, and uses
plain choices for small fixed framework sets — `Visibility` in `fairdm/utils/choices.py` is the
precedent. Nine stable values selected one at a time is the second case.

### R5 — Whether the identifier uniqueness rule already exists

**Finding.** It does. `migrations/0007_add_unique_type_constraints.py` adds
`UniqueConstraint(fields=("related", "type"))`, preceded by
`0006_cleanup_duplicate_types.py` which clears existing violations. So "a contributor carries at
most one identifier of a given type" is enforced at the database level today.

**Resolution.** No work beyond a test. The audit found no test covering it, and a constraint with no
test is a constraint that can be dropped by an unrelated migration without anything noticing.

### R6 — Listing sub-organisations in the administrative interface

**Finding.** `Organization.parent` is a self-referential foreign key with
`related_name="sub_organizations"` (`models.py:894`). Django's `InlineModelAdmin` requires
`fk_name` when a model has more than one foreign key to the parent model; here there is exactly one,
so `fk_name="parent"` is not strictly required but is stated for clarity. The inline is over
`Organization` itself.

The existing commented-out attempt (`admin.py:86`) is the shape needed. What it lacks is a reason it
was commented out, and nothing in the history says. The likely cause is recursion in the change
form, which a read-only inline with no add permission avoids.

**Resolution.** A read-only inline listing sub-organisations, with adding and deleting disabled.
Re-parenting an organisation happens on that organisation's own page, which is where the parent
field lives, so an editable inline here would offer a second route to the same fact.

The existing test asserts that the page contains the string "parent" or the string "sub"
(`test_admin.py:223`), which the parent form field alone satisfies. It is replaced by an assertion
on the inline's presence in `ModelAdmin.inlines`.

### R7 — Whether changing the parent key to `SET_NULL` needs more than an `AlterField`

**Finding.** No. The field is already `null=True, blank=True` (`models.py:894`), so `SET_NULL` is
valid without a schema change beyond the constraint's delete rule, and no existing row is affected —
the change alters what happens on a future delete, not any stored value.

**Resolution.** A single `AlterField`. The test that matters is behavioural rather than structural:
delete a parent, and assert the child survives with a null parent and with its members and credits
intact.

### What was not researched, and why

- **How to fetch from ORCID and ROR.** Lifted out with #244.
- **How to render a citation.** Lifted out with #245.
- **What belongs in the configuration store.** Lifted out with #246.
- **Which portal roles exist.** Lifted out with #247.
- **Whether the derived ownership permission is the right mechanism.** Settled by D13 against the
  code and its migration, which carries the reasoning. The alternative — stored permission rows —
  was already tried in this repository and deliberately removed.

## The organisation's page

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

### Libraries

No new library. The organization's map uses the MapLibre include FS-009 added.

## Editing an organisation

Read against `main` at 27a7b65c on 2026-10-01. There are no planning notes and no sketch for this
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

#### Lists in a form

No form field for a list of strings exists in the package. Alternative names and links are short
lists typed by hand, so a text area with one entry per line is enough, and it needs no JavaScript.
Languages are chosen from a fixed list, so they are a multiple-choice field over the ISO 639-1
codes the model's validator accepts, named in the reader's language.

#### Website and other links

The form offers "Website" as one field and "Other links" as a list. They are stored together in
`links`, the website first. Reading the form back, the first link is the website. This keeps the
stored shape as it is, so nothing that reads `links` changes and there is no migration.

#### A parent that would form a loop

The specification says the administration interface already refuses this. It does not: nothing in
`Organization.clean` or the admin checks the chain. The guard goes into `Organization.clean`, so
the portal's editing page and the administration interface both get it, and the form reports it
on the parent field.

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

## The ROR lookup field

Read against `origin/main` at 7d020a36, with the approved sketch at 7a4f2e4d on top.

### The maintainer's planning notes (the parts that bear on the ROR lookup)

#### Build on django-tomselect and django-mvp-forms

**Adopted.** django-tomselect 2026.6.2 is added as a runtime dependency. django-mvp-forms 0.6.0,
already a dependency, draws its widgets as daisyUI selects and lists a result under the heading
its `optgroup` key names, through its own `django_tomselect/tomselect.html`. That template only
wins while `mvp_forms` sits above `django_tomselect` in `INSTALLED_APPS`, so the order is set
there and a comment says why. `django_tomselect.middleware.TomSelectMiddleware` is added, because
a model-backed field reads the current request when it validates and when it labels a stored
value. The stylesheets and the script are linked once in `fairdm/templates/base.html`, as the
django-mvp-forms README asks.

#### Single and multiple, ready to use

**Adopted.** `fairdm.contrib.autocomplete.fields` holds a single and a multiple field for each of
projects, datasets, samples, measurements, people and organizations, plus the data publication
field, the tag field and the ROR field. Each one names its view by address, and the addresses are
registered in `fairdm.contrib.autocomplete.urls`, which `fairdm/conf/urls.py` already includes.
A developer adds a field to a form and writes nothing else.

#### Resistant to abuse

**Adopted.** Every field's view counts requests per caller with Django REST framework's
`SimpleRateThrottle`, which FairDM already depends on and already uses for its API
(`fairdm/api/throttling.py`). Four new scopes, `autocomplete_anon_burst`, `autocomplete_anon_day`,
`autocomplete_user_burst` and `autocomplete_user_day`, sit in the same
`REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` a portal already sets for its API, so there is one place
to change limits. A signed-in caller is counted by account and anyone else by network address,
exactly as the API counts them. The defaults (60 a minute and 3,000 a day for a visitor, 120 a
minute and 10,000 a day signed in) leave a person typing into several fields far inside the
limit. A refused request answers 429 with `Retry-After` before any query runs.

Each request's cost is set by the view, never by the request (FR-022): the page size is fixed at
20 and django-tomselect's `page_size` parameter is ignored, a search is cut to 100 characters,
and no page past the 25th is served. Tom Select waits 300 ms after the last keystroke before it
asks (`load_throttle`, django-tomselect's default) and nothing is asked below two characters, so
a ten-letter word sends at most a request or two (SC-004).

### What the sketch needs and what it faked (the ROR lookup's row)

| From `sketch.md` | Met by |
|---|---|
| ROR lookup | A view over the existing `fairdm.contrib.contributors.services.registries.Ror.search`, behind the same limits (FR-025) |

### Gaps in dependencies

Tracked together in one issue in this repository, opened in the build, describing each gap in
the package that owns it:

1. django-mvp-forms' counted control copies its two words only for its own widget. FairDM copies
   them for django-tomselect's.
2. django-tomselect refuses the empty first-page request once a minimum search length is set.
   FairDM lets it through.
3. django-tomselect's option renderer can only substitute values, so a result with a picture or an
   optional line has to be drawn on the server. FairDM keeps a copy of `render/option.html` with
   one added branch.
4. django-tomselect shows one fixed message, in fixed colours, for any failed search, so a field
   cannot say that searching is paused (FR-021). Put to the maintainer.

### What already exists (the ROR lookup's row)

```
ROR search behind a field          · 3, package · django_tomselect.autocompletes.AutocompleteIterablesView over fairdm/contrib/contributors/services/registries.py Ror.search
```

## Saying where you work

The full investigation is done when the feature is planned. This file holds what was checked while
specifying.

### Assumptions checked

Each was checked against `main` at `dcafea51a` by reading the code and the tests that cover it.
The test suite could not be run on the machine the specification was written on, because the GDAL
library is missing there.

| Assumption in the specification | Where on `main` | Result |
|---|---|---|
| An affiliation has a type of pending, member, administrator or owner, a primary flag, and partial start and end dates | `Affiliation` in `fairdm/contrib/contributors/models.py` | Holds. `start_date` and `end_date` are `PartialDateField`s. |
| One affiliation per person and organization, and one primary affiliation per person | `Affiliation.Meta.constraints`, `Affiliation.clean` | Holds. Both are database constraints. |
| Saving a primary affiliation clears the previous one | `Affiliation.save` | Holds, in one transaction. |
| A pending or ended primary affiliation names no organization | `Person.primary_affiliation`, tests `test_a_pending_or_ended_primary_affiliation_names_no_organization` and `test_a_pending_primary_affiliation_names_its_organization_nowhere` | Holds. |
| An organization's people list leaves out pending and ended affiliations | `plugins/organisation.py` `get_queryset`, test `test_pending_and_former_members_are_listed_for_no_viewer` | Holds. |
| An ended owner affiliation confers no ownership | `AffiliationQuerySet.owners` | Holds. Basis of D5. |
| A new affiliation is pending when the organization has managers | `AffiliationForm.save` in `forms/forms.py` | Holds, counting owners and administrators without checking the end date. This feature counts current ones only (D2). |
| The person's editing page leaves affiliations out and tells them where email and sign-ins are managed | `PersonProfileForm.Meta.fields` in `forms/profile.py`, `contributors/plugins/update.html`, test `test_the_page_links_to_the_account_centre` | Holds. The notice is where D9 adds organizations. |
| The Contributors tab has an affiliation picker: ORCID record first, the person's, then the portal's, a typed name as a new row | `plugins/tab_people.py` `affiliation_flow` and `affiliation_results`, `cotton/contributor/tab/affiliation_results.html`, `pick.html`, `foot.html`, `new_row.html`, `contributors/tab/sheets/affiliation_search.html` | Holds. ROR results are a separate step there (`stage=ror`), not a group in the list. The prototype adds the group through new context, so the tab's own steps render as before. |
| ROR is searched and fetched on `main` | `Ror` in `services/registries.py`, `Organization.from_ror` | Holds. The search returns active organizations with display name and detail. It does not return domains, which the build adds (planning notes). |
| ORCID affiliations are read on `main` | `Orcid().affiliations` in `services/registries.py` | Holds for name, ROR ID, whether current and the end year. Start date and department are not read (D11). |
| A partial date can be checked against today and compared with another | django-mvp-forms 0.11 `PartialDateField.limit` and `PartialDateField.span` | Holds. `span("2020-03")` gives 1 to 31 March 2020 and `span("2020")` the whole year, which is what FR-006's comparison at each date's precision uses. |
| Request to join on an organization's page does nothing yet | `contributors/overview/organization.html`, drawn with `c-actions.pending` | Holds. Nobody can add their own affiliation on `main`. |

### Planning notes answered

| Note | Adopted? | Reason |
|---|---|---|
| The prototype's step, form and helpers are the design | Adopted for the screens, **not adopted for the code** | The prototype's faked ORCID records, its own ROR client and its department kept in `person.config` are replaced by `Orcid`, `Ror` and a field on `Affiliation` |
| Port the page and the two partials | Adopted | The page stays a template. The two partials become Cotton components, because the standard is components and never `{% include %}` |
| The prototype's changes to `affiliation_results.html` and `pick.html` | Adopted, as optional inputs | Every new input is optional, so the Contributors tab renders as before. Its own tests are the check |
| CSS rules the step uses | Adopted | Only the rules `onboarding.css` still lacks are added |
| Organization picker (portal plus ROR) | Adopted | Built here from the tab's own markup. FS-005 reads `picker.py` and the service, and the plan names it as the second use |
| A partial date | Adopted as it is | `PartialDateField` and `PartialDateInput` from django-mvp-forms 0.11 |
| A row with actions at the end | Adopted | `c-list` with `c-contributor.row` and its actions slot. This is the first feature to use them, as FS-006's research recorded |
| Fields with a label, an asterisk and help text | Adopted | Crispy renders the form |
| ORCID and ROR records | Adopted | `Orcid().affiliations` and `Ror`. No second client |
| Duplication to remove | Adopted | `create_organization` and `organization_from_ror` in `services/affiliating.py` are the one place organizations are added |
| No change to any other repository | Adopted | |
| Reuse components first | Adopted | The only new components are the picker and the details step, both the tab's markup given a different page |
| Required fields marked, no "(optional)", an em dash for empty, one card per step | Adopted | The step sits in the frame's one card |
| Where the department is stored (D8) | Settled | `Affiliation.department`, a `CharField`. It is read from the affiliation, so it follows the one person at the one organization |
| Where ROR's domains are kept | Settled | In the organization's `synced_data`, which a sync from ROR already fills with the raw record that carries `domains`. An organization without them is fetched once and the record stored |
| Reading the start date and department from ORCID (D11) | Settled | `Orcid.affiliations_from` reads `start-date` and `department-name` from the same entry it reads the end date from, and returns them with the row |
| The `independent` answer (D10) | Settled | `Onboarding.independent`, a boolean on the record FS-006 built |

### What the build rests on, checked

| Assumption | Where | Result |
|---|---|---|
| The ROR v2 record has `domains` | `tests/test_contrib/test_contributors/recorded/ror-record.json` and `ror-search.json` | Holds. `Ror.record_of` does not read it yet |
| ORCID gives a start date and `department-name` in each employment summary | ORCID's public API schema. The recorded activities answer holds neither, so the build adds them to its test data | Holds in the schema. `Orcid.affiliations_from` reads only the end date |
| An organization has a `parent` | `Organization.parent` in `models.py` | Holds. D3 reads it |
| A person's confirmed addresses are allauth `EmailAddress` rows with `verified=True` | allauth, used by the account centre | Holds |
| Another person's affiliation cannot be reached by guessing its key | Each action filters `person=request.user` | Built as FR-015 |
| `StepView` follows `?next=confirm` only | `RETURN_PARAM` and `RETURN_VALUE` in `views.py` | Holds. The plan adds one more value, `profile` |

### The prototype read

`AffiliationsStep` in the prototype's `fairdm/contrib/onboarding/views.py` was read in full, with
`AffiliationDetailsForm` and the ROR and domain helpers in `services.py`. Where it differs from
what this specification requires, the decision is in `decisions.md`: ending an owner affiliation
(D5), where the department is stored (D8), and the managers counted (D2).

## Managing an organisation and adding one

Written with the specification. The build's full research adds to it.

### Assumptions checked

Each behaviour the specification takes from `main` was read in the code on `main` at
`dcafea51a`.

| Assumption | Where it was checked | Result |
|---|---|---|
| A person holds one affiliation per organization | `Affiliation.Meta.constraints` (`unique_affiliation_person_organization`) and `Affiliation.clean()` in `fairdm/contrib/contributors/models.py` | Holds. Taking control raises an existing affiliation rather than adding one. |
| Affiliation types are pending, member, administrator and owner | `Affiliation.MembershipType` | Holds: 0 to 3. No new type is needed. |
| An ended affiliation gives no right to manage | `Organization.is_managed_by()` filters `affiliations.current()`, which is `end_date__isnull=True` | Holds. |
| Owner and administrators may edit the profile, and community managers too | `Organization.is_editable_by()` | Holds. The people page's access follows the same people. |
| Handing ownership on is a single step that demotes the owner to administrator and refuses an ended, pending, unjoined or deactivated member | `Organization.transfer_ownership()` | Holds. Covered by `tests/test_contrib/test_contributors/test_models.py`. |
| The organization page offers a Manage menu with members shown as not available | `contributors/overview/organization.html`, `can_manage` from `Organization.is_managed_by()` in `plugins/overview.py` | Holds: "Manage members" and "Update from ROR" are disabled items today. |
| People already wait as pending members with no page to approve them | `AffiliationForm.save()` in `forms/forms.py` makes a new affiliation pending when the organization has an owner or administrator | Holds. Only the Django admin can approve them today. Note: FS-006 settled this for the step where people say where they work: only current managers count, and it decides the affiliation's type itself. The older form is not used by this feature. |
| Writing an administrator or owner affiliation in the Django admin needs `manage_organization`, which only an owner holds | `OrganizationPermissionBackend` in `permissions.py`, `admin.py` | Holds. The portal page lets any manager make managers (decisions D2). |
| An organization creation view exists | `OrganizationCreateView` in `views/organization.py` | Exists but no URL routes to it. |
| The prototype's take-control routes | `control_route()` and `TakeControl.post()` on `prototype-onboarding` | Manager, then managers, then email domain, then community manager, in that order. |
| An organization without registry domains takes its parent's | `domains_of()` on `prototype-onboarding`, then `Organization.domains()` on `main` after FS-005 | Holds. FS-005 delivered the lookup: an organization with a registry identifier uses the registry's list, and only one with no identifier takes its parent's. The spec's FR-005 is read that way. |

### Planning notes answered

| Note | Answer | Reason |
|---|---|---|
| Port the four pages, never redraw them | **Adopted** | Each page keeps the prototype's cards, order and wording. Its rows become `c-list` with `c-contributor.row`, as the where-you-work step draws them. |
| The row component | **Adopted** | `c-list` with `c-contributor.row` and its actions slot is on `main` (FS-005). The prototype's `ob-row` is not ported. |
| Fields built by hand in the new-organization and take-control pages | **Adopted** | Both become Django forms drawn with crispy. |
| The organization picker | **Adopted** | `AffiliationPicker` and the tab's results component are reused. The picker gains a second use that leaves out the person's ORCID record and sends a row to the page for taking control, or fills in a parent. |
| Initials mark | **Adopted** | `c-contributor.avatar` draws an organization. |
| A web address with `https://` in front | **Adopted** | A `URLField` laid out with crispy's `PrependedText` in this feature's plain form. The about step's field template exists only because formset rows ignore a helper's layout, which does not apply to a form. |
| ORCID and ROR records | **Adopted** | `Ror` in `services/registries.py` and `Organization.domains()`. |
| One service adds an organization and makes its owner | **Adopted** | `Affiliating.create_organization`, extended with a parent, a website and a description. |
| The older `OrganizationSearch` and `org_results.html` | **Adopted** | They exist only on the prototype branch, so there is nothing to delete on `main`. |
| Inline `style=` attributes | **Adopted** | Spacing utilities and the stylesheet's existing classes. |
| `OrganizationCreateView` and its form | **Adopted** | Replaced and deleted. See decision D12. |
| The prototype's services against `Organization.is_managed_by()` and its siblings | **Adopted** | `control_route`, `make_manager`, `approve_request`, `managers_of`, `role_in`, `domain_email`, `domains_of` and `verified_emails` become one service class over `AffiliationQuerySet.managers()`, `Organization.domains()` and `Organization.transfer_ownership()`. `organization_for_ror` is `Ror().profile`. |
| The Community menu entry | **Adopted** | An item beside People and Organizations, shown to signed-in people. |
| "Manage members" disabled item | **Adopted** | It becomes a link to the people page. "Update from ROR" stays disabled. |
| Development data | **Adopted** | A seed command, `seed_organization_management`, in the demo app. |

### What already exists

| Piece | Where the search stopped |
|---|---|
| Rows with a mark, name, meta line and actions | This repo: `c-list`, `c-contributor.row`, `c-contributor.avatar` |
| The organization picker | This repo: `AffiliationPicker`, `c-contributor.tab.affiliation-results`, `c-contributor.tab.pick` and `c-onboarding.affiliation-search` |
| An organization from a registry record, its domains and parent's domains | This repo: `Ror().profile`, `Organization.domains()` |
| A confirmed email at an organization | This repo: `Affiliating.has_confirmed_email_at` and `Organization.has_email_at` |
| Current managers | This repo: `AffiliationQuerySet.managers()` and `owners()`, `Organization.is_managed_by()`, `is_editable_by()` |
| Handing ownership on | This repo: `Organization.transfer_ownership()` |
| Adding an organization and making its owner | This repo: `Affiliating.create_organization`, extended here |
| A `URLField` laid out with `https://` in front | An installed package: crispy's `PrependedText` in the daisyUI pack. The about step's field template is for formset rows only |
| The page frame, page title and lead | This repo: `FairDMTemplateView` with `page_view.html` |
| The record of a request to manage | New code: one model, `OrganizationRequest` |
| The service that decides who manages an organization | New code: `Managing` |
| The four pages and the form | New code, ported from the prototype |
