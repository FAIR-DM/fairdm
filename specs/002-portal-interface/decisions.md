# FS-002 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/decisions.md (every section on the pickers, D1 to D33 except D20, D21 and D22, which are about list filters only and are left for FS-010, and D31, which is about the ROR lookup only and is left for FS-005; D8, D12, D13 and D30 bear on the ROR lookup as well)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/spec.md (its Clarifications session, which bears on the pickers)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/base.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/menus.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/conf/settings/addons.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/conf/settings/apps.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/conf/setup.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/apps.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/mvp_accounts/entrance/base.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/cotton/app/dock.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/cotton/app/sidebar/footer.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/contrib/admin/sites.py, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/cotton/entrance/aside.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/fairdm/templates/mvp/error_base.html, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/docs/portal-developers/how-to/look-and-content/link-to-a-legal-document.md and https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/docs/framework/explanation/how-markdown-is-sanitised.md (no specification covered the shell, branding, entrance and legal pages, interface language, partial dates or Markdown, so the reasons for them are taken from the code's comments and the documentation)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. FR, SC, US and AS numbers in the pickers section are those of the 032 specification linked above.

## The shell, branding, entrance and legal pages, and interface language

No earlier specification covered these parts of the interface. Each decision below is the reason
the code or its documentation gives, at the source commit, for how it is built.

### The stylesheet is linked from the base template

FairDM's own stylesheet is linked in `base.html` rather than from any one page's template, so it
reaches every page, plugin views included, since they render inside the base template and cannot
add a `<link>` of their own. It loads after FairDM's Tailwind build, so what it declares wins.
That build takes the place of django-mvp's prebuilt stylesheet: it holds everything that one
does, and the rules of django-mvp-tables and django-literature, which ship no stylesheet of their
own. (`fairdm/templates/base.html`)

### FairDM draws its own dock

django-mvp draws no dock, so FairDM's own is shown below the sidebar's breakpoint. The dock
carries the sidebar's button, so the header has none there. A record's own pages are current on
their list's item, a page only the sidebar reaches is current on Menu, and Profile is the
signed-in person's own profile; someone else's profile is a Menu page. (`fairdm/templates/base.html`,
`fairdm/templates/cotton/app/dock.html`, `MVP_CONFIG["layout"]` in `fairdm/conf/settings/addons.py`)

### The header carries the search, the theme and the language

django-mvp's own shell is used with three changes: a visitor can drag the sidebar wider or
narrower, the header carries the site search before its buttons, and the theme is one button
that steps through light, dark and automatic on each click. The language is chosen in a dialog.
(`MVP_CONFIG["layout"]`, from #825 (Update django-mvp to 0.45.2 and use its default layout))

### The sidebar footer is replaced only to add the profile

FairDM's `cotton/app/sidebar/footer.html` is django-mvp's, which that package documents as the
template to override to change what the footer shows. The only difference is the Profile row
passed into the account menu, drawn after the Account Center and before Log out.

### Headings for registered types decide their own visibility

The Samples and Measurements headings carry a check declared in `fairdm/menus.py` rather than
left to whichever app fills them, because the module is imported by `fairdm.apps` and so the
heading exists even when that app is not installed. flex_menu only hides a container whose
children all resolved invisible, so a heading with no children would otherwise render empty.

### The Admin Guide is shown to whoever can open the administration interface

Not only to somebody carrying `is_staff`, since the administration site also admits a
rights-carrying role holder. The menu calls the site's own `has_permission` rather than
re-deriving the rule. (`fairdm/menus.py`)

### The page title names the portal, never `example.com`

`MVP_CONFIG["site_name"]` is `SITE_NAME`. Without it django-mvp reads the `Site` record, which a
new portal leaves as `example.com`. A name saved in the portal identity is used wherever FairDM
names the portal itself, and the administration interface keeps its own header and title until a
name has been saved. (`fairdm/conf/settings/addons.py`, `fairdm/contrib/admin/sites.py`)

### The entrance and error pages link FairDM's stylesheets themselves

The entrance pages and the error pages do not extend FairDM's `base.html`, so FairDM's stylesheet
and theme are linked in their own templates for them to draw in it. The entrance pane is
decoration only, so nothing in it is needed to sign in, and the portal's name is a paragraph
because the form's heading is the page's only one. Below the `lg` breakpoint the form has the
page. (`fairdm/templates/mvp_accounts/entrance/base.html`, `fairdm/templates/cotton/entrance/aside.html`,
`fairdm/templates/mvp/error_base.html`, from #489 (Lay the entrance pages out in two halves, with
the portal named beside the form))

### FairDM links to no legal document

A portal's privacy policy, terms of use and impressum are pages under `/legal/`. FairDM adds no
link to any of them, because it cannot know which documents a portal has. The agreement check
stops nobody until a portal publishes a document that has to be agreed to. `/hijack/` is exempt
from it, because without that an administrator acting as a person who has not agreed could not
go back to their own account. (`docs/portal-developers/how-to/look-and-content/link-to-a-legal-document.md`,
`MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS` in `fairdm/conf/settings/addons.py`, from #488 (Update the
django-mvp packages to their latest releases and add django-mvp-compliance))

### A language mismatch stops the portal before Django's checks

Validation belongs to Django's check framework, except this rule: django-parler enforces it when
any app with a translated model imports, before checks run, and `fairdm.setup()` is the only point
ahead of every such app. A portal may narrow `LANGUAGES` after `setup()` returns, so the app
checks again while models import, where `ready()` would be too late to give FairDM's named error.
(`fairdm/conf/setup.py`, `fairdm/apps.py`)

### A signed-in person's language wins over the browser's

The preferences middleware sits below locale and authentication: it replaces the language
`LocaleMiddleware` chose with the one a signed-in person picked, and applies their timezone.
(`MIDDLEWARE` in `fairdm/conf/settings/apps.py`)

### Markdown is cleaned at each render, by one function

Markdown can carry raw HTML, so FairDM never sends the HTML a Markdown library produces straight
to a page. `fairdm.utils.markdown.markdownify` renders it and then cleans it with nh3,
keeping only the tags, attributes and link schemes the portal's settings allow, and only
the cleaned HTML reaches a visitor. The stored text is the Markdown the author
wrote, unchanged, so a change to the cleaning rules applies to old text without a migration and
the original is never lost. An extension cannot widen what is allowed, because cleaning runs
after the extensions. Anything else that turns a portal's Markdown into HTML, such as the live
preview of an editor a portal adds, calls the same function, so it shows what the page shows and
is never an unclean route to a page. (`docs/framework/explanation/how-markdown-is-sanitised.md`)

History: #313 (Drop GPL-3.0 dependencies: django-invitations and martor) replaced martor with
django-markdownx for the editor and added the sanitising renderer, because django-markdownx's own
renderer does no sanitising. #610 (Remove unused runtime dependencies) removed django-markdownx
and its preview address; a portal that wants a Markdown editor installs it and points its preview
at `markdownify`.

## Record, person and organisation pickers

Rationale too long for the specification, and every ambiguity resolved while it was written.

### D1. What a field offers depends on what it is for

A field that places a record inside another needs edit access: putting a sample into a dataset
changes that dataset, so offering a dataset the person may only view would offer a choice the
save then refuses. A field that links to a record, such as a measurement's sample, needs view
access, because linking reads the other record and changes nothing in it. A filter on a list page
offers public records only, since a filter on a public page is the wrong place to learn that a
private record exists, and the list it filters already decides what the person sees. Each default
can be changed per field, which is what lets a developer build a "my datasets" filter or a
manager-only form.

**ADR:** docs/adr/0038-each-autocomplete-scope-is-its-own-view.md

### D2. A public list's filter offers public records to everyone

The maintainer's ruling: a public list, such as the portal's project or dataset list, shows public
records to everyone, so its filters offer public records to everyone, signed in or not. A signed-in
researcher gets no private records there, because the list would never show them. A list of one
person's records, such as the projects on their profile, is different: that person sees their
private records as well as the public ones, and everyone else sees the public ones only. Its filter
follows the list. The current django-autocomplete-light views return nothing to anyone not signed
in, which cannot stand for filters visitors use.

**ADR:** docs/adr/0038-each-autocomplete-scope-is-its-own-view.md

### D3. Visibility rules are taken as they are

The rules differ between record types today: a dataset is public when it and its project are
public, while a sample or measurement also needs its dataset to be published. These fields follow
whatever rules FairDM applies when they are built. Bringing the rules into line is R14, and doing
it here would make this feature a second owner of visibility.

**ADR:** none — follows rules owned by R14, nothing new to inherit

### D4. A stored link the person cannot see is kept

A project manager may edit a record that links to a private record they have no access to. Dropping
the link on save would destroy someone else's data. Showing its name would leak it. The field shows
it as a private record and keeps it when the form is saved unchanged. Validation treats the value
already stored on the record as allowed, and every other value must be one the field would offer.

**ADR:** none — a property of the fields, recorded in their reference page

### D5. Groups follow how the person relates to the result

Records group as the person's own, then public, then anything else a portal-wide role lets them
see, because a researcher almost always chooses among their own records. People group by
collaboration, which `Contributor.get_collaborators()` already defines and limits to records the
viewer may open. Organizations group by membership, as `CONTEXT.md` defines it. A record appears
once, in its first group, so a list never repeats itself.

**ADR:** none — presentation of results, recorded in the reference page

### D6. People are never found by email

An email address is personal data that a profile does not publish. Searching by it would let anyone
confirm whether an address belongs to a portal user. Unclaimed profiles are marked instead, which
answers the question searching by email would have been used for: whether this person is already
in the portal.

**ADR:** none — a privacy rule already set by FR-019 and tested

### D7. Vocabulary concepts keep working through a stopgap

Concepts are out of scope because django-controlled-vocabularies will provide a dedicated field.
Removing django-autocomplete-light now would break the keyword filters and the contribution roles
field in the meantime. They move to django-mvp-forms' tom-select widget that needs no view, which
lets the library go in this feature and costs one swap when the concept field lands.

**ADR:** docs/adr/0037-autocomplete-fields-are-built-on-django-tomselect.md

### D8. Data publications, tags and the ROR lookup are in scope

None of them is one of the six record kinds, but each runs on a library this feature removes, so
leaving them out would leave the removal undone. #304 names the data publication field as the one
that most needs a search.

**ADR:** none — scope of this feature only

### D9. The admin moves to Django's own autocomplete

Admin pages are used by staff and already rely on `autocomplete_fields` in several places. The few
that use django-autocomplete-light or django-select2 move to it, rather than to the new fields,
because the admin has its own widget and styling and gains nothing from the portal's.

**ADR:** docs/adr/0037-autocomplete-fields-are-built-on-django-tomselect.md

### D10. Creating a record from inside a form is deferred

#304 asked whether the "add another" capability stays. It is not part of this feature: none of the
fields needs it to be useful, and it brings its own questions about permissions and partially
filled forms. It is listed among the needs expected later, so the fields are designed not to rule
it out.

**ADR:** none — a deferral, listed among later needs in the spec

### D11. The broken widgets are replaced, not repaired

The dataset search on `title`, the two missing addresses, the organization search's `label` and
the unused `data-depends-on` attribute all sit in code this feature removes. Fixing them first
would be work thrown away.

**ADR:** none — local to this feature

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

### D13. Review of the plan: five high findings applied, two put to the maintainer

The review of the plan returned five verified high findings. Three were plan faults and are fixed in
the implementation plan and its task list:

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

### D15. A form built with no request keeps the queryset it was given

**Decision**: A record field used outside any request (a script, a test) validates against
`field.queryset` as the form left it. By default that queryset is empty. `DatasetForm` leaves
every project there when it is built with no request, as its docstring has always said.

**Why**: `DatasetForm` validated against every project when built without a request, and tests
already pin that. The sample and measurement forms assign nothing, so they offer nothing then.

**Revisit if**: a caller builds a form without a request and expects the person's own records.

**ADR:** none — an implementation detail of the fields

### D16. Tests that pinned the old dataset and project widgets are replaced across six files

**Decision**: The tests expecting the add-another wrapper or a plain select on the sample,
measurement and dataset forms were rewritten to expect the new fields. They sit in the sample,
measurement and dataset form tests, `test_sample/test_config.py` and `test_registry/test_factories.py`.
The two classes that only checked the add-another URL were removed with the wrapper.

**Why**: Each one asserted the widget of a field this story moves, so each had to change with it.
Nothing else in those files was touched.

**Revisit if**: a person reviewing the change wants the registry and config tests kept for the generated-form story.

**ADR:** none — test housekeeping

### D17. Each concrete record view names its own value_fields

**Decision**: `SampleAutocompleteView` and `MeasurementAutocompleteView` each set
`value_fields = DATASET_RECORD_FIELDS` on their own class, not on their shared base.

**Why**: django-tomselect's `__init_subclass__` replaces `value_fields` with an empty list on any
subclass that does not set it in its own `__dict__`, so a base class's list never reaches the
concrete view and the rows came back without type, local ID or dataset.

**Revisit if**: django-tomselect inherits the list.

**ADR:** none — a workaround for a library quirk inside the views

### D18. The measurement form refuses a sample of another dataset

**Decision**: `MeasurementFormMixin.sample` is `SampleChoiceField(depends_on="dataset")`, which
accepts only a sample of the dataset submitted with the form (AS 2.5). The older test
`test_form_handles_cross_dataset_sample_reference` and the portal docs on cross-dataset
measurements assume the opposite. The test was not edited and now fails.

**Why**: the task's instructions and AS 2.5 require the refusal; the test is not one this story may change.

**Revisit if**: cross-dataset measurements are to stay possible through forms. Then `depends_on` for
the measurement's sample is dropped, or the old test and docs are rewritten.

**ADR:** none — superseded by D27 after the maintainer's ruling

### D19. A filter hands its field the filter set's request

**Decision**: `RecordMultipleFilter.field` sets `given_request` on the field it builds, from the
filter set's own request. The field reads its person from the form's request, then
`given_request`, then the current request.

**Why**: a django-filter form has no `request`, so a filter set built with `request=` in a script, a
test or a view that skips the middleware would otherwise offer and accept nothing.

**Revisit if**: the filter set's form carries the request, as FairDM's own record forms do.

**ADR:** none — an implementation detail of the filters

### D23. People and organizations have one address and are offered at one scope

**Decision**: `PersonAutocompleteView` and `OrganizationAutocompleteView` share a base that is not a
record view. Each has the single address `autocomplete:person-public` and
`autocomplete:organization-public`. Their fields declare `scopes=("public",)`, so the single field
defaults to `public` like the multiple one and any other scope raises `ValueError`. The base answers
`for_scope()` with itself and `offered()` with every contributor of the kind (people without
superusers), so the shared field code needs no change beyond reading `scopes`.

**Why**: a person or an organization has no visibility, so there is nothing for a scope to decide.

**Revisit if**: a portal can hide a profile.

**ADR:** none — recorded in the reference page

### D24. A collaboration counts only through a record the searcher can open

**Decision**: the people listed first are `get_collaborators()` over the searcher's credits on records
the record views offer at the `view` scope. A credit with no level on a private record opens nothing,
so a person met only there is not grouped.

**Why**: AS 5.7. The profile page's list of visible credits answers a different question, what a
profile may name, and counts a private record the searcher holds as not visible.

**Revisit if**: `get_collaborators()` takes a queryset of records instead of credits.

**ADR:** none — follows the CONTEXT.md definition of collaborator

### D25. A filter naming `email` offers nothing, as any other field outside the allow-list

**Decision**: `f` and `e` naming `email` get the library's allow-list answer, an empty page, and
`ordering` naming it is ignored. Nothing special is written for `email`.

**Why**: the task's instructions read "change nothing". The ordering case does change nothing. For `f` and `e`
the allow-list already refuses the request, which is the answer every other address gives.

**Revisit if**: a filter on `e` that names a disallowed field should be dropped instead of refused.

**ADR:** none — follows from the allow-lists in ADR 0039

### D26. The person form no longer passes `is_current` when it adds an affiliation

**Decision**: `PersonCreateForm.save()` creates the affiliation with `organization` and `is_primary`
only. The form's "Current affiliation" checkbox is left in place and has no effect.

**Why**: `Affiliation` has no `is_current` field, so the old call raised `TypeError` whenever an
affiliation was chosen. The model has no way to record "past" without an end date.

**Revisit if**: the checkbox should ask for an end date.

**ADR:** none — a defect fix

### D27. A measurement may name a visible sample from another dataset

The maintainer kept FR-006 of the measurements specification (006, now FS-014) on 2026-10-21: a measurement may name a sample from another
dataset. 032's FR-007 and FR-010 still hold: no field accepts a record its user may not see.
006 says nothing about whether the person linking may see the sample. The one existing test of
the cross-dataset case created the other dataset with the factory's private default and gave the
user no access to it. That fixture detail is incidental to what the test checks. The test now gives
the user view access to the other dataset, and still asserts that the cross-dataset sample is
accepted. Linking a private sample nobody has let you see would name it to you, so it stays refused.

**ADR:** none — the meeting point of two specs' rules, recorded here and in the test

### D28. A tag is offered by the record's content type as well as its key

**Decision**: `TagAutocompleteView.offered()` matches a tag item to a record by the key and by the
content type of the record's model and its subclasses, never by the key alone.

**Why**: a tag item holds the record's key as text, and the keys of different tables are equal
integers. By key alone, a private dataset's tag was offered because a public project had the same
key. A test builds that case. Samples and measurements are tagged under their concrete subclass,
so the view takes every model that subclasses the record's model.

**Revisit if**: tagging moves to one table for all record kinds.

**ADR:** none — an implementation detail of the tag view

### D29. The publication view and field have no scope

**Decision**: `PublicationAutocompleteView` and `PublicationChoiceField` offer and accept every
literature item, and `for_scope()` on the view returns the view itself.

**Why**: a literature item has no visibility of its own, so no rule can narrow it. The field
still never calls django-tomselect's `clean()` (D13).

**Revisit if**: literature gains a visibility.

**ADR:** none — local to the publication field

### D30. The keyword page tests read the form's value, and the ROR field keeps the value as chosen

**Decision**: two existing keyword page tests read `option[selected]` out of the old tag widget's
markup. django-tomselect renders an empty `<select>` and fills the options with script, so they now
read the form's value on the page's context, and the `chosen` helper only they used is removed.
`RorChoiceField.clean()` returns the value stripped and otherwise as chosen, the ROR address
unchanged, since `Organization.from_ror()` takes either form.

**Why**: the task's instructions let tests that pin the replaced widgets change. The form's value is what the
page was showing as chosen.

**Revisit if**: the tag control's script-built options need a browser test.

**ADR:** none — test housekeeping

### D32. `owner` selects the profile address, `type` is a model, the multiple field defaults to view

**Decision**: a record field given `owner` (a person or a key) is served by one extra address per
kind, `autocomplete:<kind>-profile`, which reads `owner` from the request. The profile scope offers the
records the owner holds at least view on, private ones only when the person searching is the owner.
`owner` cannot be given with `scope`, and people and organizations take neither. `type` is the model
of a registered sample or measurement type; it is sent as a constant `polymorphic_ctype` filter, which
the views already allow, and validated through `offered(type=)`. Both single and multiple fields now
default to `view`, as decision D4 of the implementation plan (https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/plan.md) says; the list filters still pass `public`.

**Why**: the owner is a request-time fact the page cannot be trusted to name, so it lives on one
address and is checked again by `offered()` when the form validates. The multiple field defaulting to
`public` contradicted D4 and the planned test scenario of a multiple field offering a private record the
person may view.

**Revisit if**: a filter declared on a class needs the owner of the page it is drawn on. The field
takes `owner` at construction, so such a filter builds its field per request.

**ADR:** none — recorded in the reference page

### D33. The three libraries are gone from FairDM; django-select2 stays installed through django-mvp

**Decision**: django-autocomplete-light, django-select2 and django-addanother leave `pyproject.toml`, `INSTALLED_APPS`, the URL conf and the cache settings. `uv.lock` drops the first and third. django-select2 stays in the lock because django-mvp depends on it, so it is installed but nothing in FairDM, the demo, the tests or the docs names it. `suggest_widget` for a relation now answers the plain `Select` and `SelectMultiple`. The `.select2` rule in `fairdm/contrib/identity/static/configuration/admin.css` stays: Django's own admin autocomplete draws a `select2` element and the rule sizes it in the admin's flex rows.

**Why**: the migration guide tells a portal to declare any of the three itself. FairDM cannot remove a package another dependency requires.

**Revisit if**: django-mvp drops django-select2, or the admin stylesheet gets a rule of its own for the admin's autocomplete.

**ADR:** docs/adr/0037-autocomplete-fields-are-built-on-django-tomselect.md

### Clarifications

#### Session 2026-10-21

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in [decisions.md](decisions.md).

- Q: Which private records does a field offer? → A: It depends on what the field is for. A field
  that places a record inside another, such as the dataset a new sample goes into, offers the
  records the person may edit. A field that links to a record offers the records the person may
  view. A filter on a public list, such as the portal's project or dataset list, offers public
  records only. A developer can change any of these defaults.
- Q: Does a signed-in researcher see their own private records in a public list's filter? → A: No.
  A public list shows public records to everyone, so its filter offers public records to everyone,
  signed in or not. Someone who is not signed in gets public records from every field, and nothing
  from a field that offers only records the person may edit.
- Q: What about a list of one person's records, such as the projects on their profile? → A: That
  person sees their private records and their public ones, and everyone else sees the public ones
  only. A filter on such a list offers the same: the person's private records when they are the
  one viewing, and public records to anyone else.
- Q: What counts as public? → A: The rules FairDM already applies when the feature is built. A
  project is public when its visibility is public. A dataset is public when it and its project are
  public. A sample or measurement is public when its dataset is public and published and not in a
  private project. Making these consistent everywhere is R14.
- Q: A record already links to a private record the person editing it cannot see. What does the
  field do? → A: It keeps the link, shows it as a private record without its name, and never
  offers it in a search. Saving the form unchanged keeps the link.
- Q: Someone holds a portal-wide role that lets them view every record, such as Data Curator. What
  do they get? → A: Every record their role allows, with the records they contribute to grouped
  first.

- Q: What does a field show when its caller is over the limit? → A: django-tomselect's standard
  failure message, since django-tomselect cannot show another without FairDM copying its script.
  The server's answer says when to try again. A proper "searching is paused" message is tracked
  in #554 (agreed with the maintainer on 2026-10-21, after the review).
- Q: Does an organization result show its ROR identifier? → A: No. It shows its place. The
  maintainer ruled this in the sketch review, and a ROR identifier typed exactly still finds the
  organization.

- Q: May the measurement form's sample field offer a sample from another dataset? → A: Yes. FS-014 (then FS-006,
  FR-006) lets a measurement name a sample from a different dataset, and the maintainer confirmed
  on 2026-10-21 that it stays. The chosen dataset only puts its own samples first.

## Where the code differs

- **`fairdm.contrib.autocomplete` was rebuilt in place, not removed.** The 032 specification's
  removal requirement, its measure that no module refers to `fairdm.contrib.autocomplete`, and its
  list of breaking changes said the app, its `autocomplete/` addresses and its names were gone.
  The app, the `autocomplete/` prefix and the `autocomplete` namespace remain
  (`fairdm/conf/urls.py`, `fairdm/contrib/autocomplete/urls.py`); only the old
  `autocomplete:concept`, `autocomplete:contributor` and `autocomplete:organization` names are
  gone. The research's "Decisions settled here" records the choice: the app exists, is installed
  and owns the namespace, so its views and fields were replaced in place, in #542 ("Autocomplete fields for records, people and organizations"). `CONTEXT.md` ("Autocomplete field")
  agrees with the code.
- **The default request rates are higher than the research gives** ("Resistant to abuse": 60 a
  minute and 3,000 a day for a visitor, 120 a minute and 10,000 a day signed in).
  `fairdm/contrib/autocomplete/throttling.py` sets 60 a minute and 5,000 a day for a visitor, and
  240 a minute and 50,000 a day for a signed-in caller. The figures were set in #542 itself and
  have not changed since; git history records no reason. The rates live on the throttle classes,
  not in `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`, as D14 records.
- **django-select2 is no longer installed at all** (D33: "django-select2 stays installed through
  django-mvp"). It left `uv.lock` in #607 (Install django-literature 0.3 from PyPI and open its
  catalogue from the Literature menu). The `.select2` rule in
  `fairdm/contrib/identity/static/configuration/admin.css` remains, for the admin's own
  autocomplete.
- **The publication search reads django-literature's `Item`, not a CSL item** (research, "What
  the sketch needs and what it faked": `title__icontains`, `item__DOI__iexact` and
  `item__author__icontains` on `LiteratureItem`). `PublicationAutocompleteView` searches
  `literature.Item` on `title__icontains`, `item_names__name__family__icontains` and
  `item_names__name__literal__icontains`, and puts a DOI typed exactly first, with any `doi:` or
  `https://doi.org/` prefix removed. Changed in #607, which pointed dataset references at
  `literature.Item` and made the publication autocomplete read an item's fields rather than the
  old CSL JSON.
- **The tag search is a model view over `Tag`** (research, "What already exists": an
  `AutocompleteIterablesView` over `taggit.models.Tag`). `TagAutocompleteView` is an
  `AutocompleteModelView` with `model = Tag`, as built in #542, so the tags offered can be limited
  to those on records the person may reach (D28). `TaggedItem` moved to the `fairdm` app when
  `fairdm.contrib.generic` was removed (commit 86caadc31, "Move TaggedItem and KeywordForm out of
  fairdm.contrib.generic and remove the app").
- **Vocabulary concepts on record forms now have their own field** ("Vocabulary concepts wait for
  their own field", D7). The keyword filters on the lists and the contribution roles field still
  use `mvp_forms.widgets.TomSelectMultiple(counted=True)` as D7 describes. The concept fields on
  record forms are django-controlled-vocabularies' own, whose search `fairdm/conf/urls.py` mounts
  at `vocabularies/`, added in #609 (Store controlled terms as vocabulary addresses and remove
  django-research-vocabs).
- **A sample or measurement in a private project is never public** (research, "Decisions settled
  here", "Public, per kind": a sample or measurement is public when its dataset is public and
  published). Since #629 (Hide every dataset and record inside a private project), a dataset in a
  private project and its records answer a stranger as though they did not exist, and the record
  fields, including whether a record is marked private, apply the same rule. The clarification
  "What counts as public" already names it.
- **The measurement form's sample field prefers the dataset rather than depending on it** (D18).
  `MeasurementFormMixin` builds `SampleChoiceField(prefer="dataset")`, which lists the chosen
  dataset's samples first and accepts any sample the person may view. D27 records the
  maintainer's ruling that replaced D18, delivered in #542.
- **A profile filter is now wired** (research, "What the sketch needs and what it faked": "No
  profile page has a filter today, so none is wired"). On a contributor's own page, the record
  list tabs give each record filter `owner`, so the person sees their own private records there;
  on anyone else's page the filters are `public`, and on a project or dataset page `view`
  (`scope_filters` in `fairdm/contrib/collections/plugins.py`). Added in #412 ("Record list
  tabs are shared across the pages that need them").
