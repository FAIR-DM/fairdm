# Research: FS-044 Set up a profile in six steps after joining

Read against `main` on 2026-12-01, with the prototype on `prototype-onboarding` as the agreed
design (`PROTOTYPE.md`, "2. Onboarding in six steps", "The shared pieces", "The look").

## Assumptions checked

Each one is something the specification takes as already working on `main`, checked against the
code at the commit the branch starts from.

| Assumption | How it was checked | Result |
|---|---|---|
| An email sign-up on `main` gets an account with no name | Read `fairdm/contrib/contributors/forms/account.py` (`SignupForm` adds only a crispy helper to allauth's form, which asks for email and password) and `Person.save` in `fairdm/contrib/contributors/models.py`, which fills `name` from `first_name` and `last_name` | Holds. The public name is empty after an email sign-up |
| `Person` has the fields the steps write: `first_name`, `last_name`, `name`, `alternative_names` (a list of strings), `profile`, `links` (a list), `image` | Read `Contributor` and `Person` in `fairdm/contrib/contributors/models.py` | Holds |
| The profile edit page accepts `http://` links and any number of them, and other names one per line | Read `PersonProfileForm` in `fairdm/contrib/contributors/forms/profile.py` (`LinesField` with `URLValidator(schemes=["http", "https"])`, no limit) | Holds. Hence the edge cases on stored links and stored other names |
| The dashboard has a named `dashboard.getting_started` place, empty, at the top of the wide column, and a portal can replace any place | Read `fairdm/templates/fairdm/dashboard.html` and FS-043's FR-013 to FR-015; `tests/test_templates/test_dashboard_places.py` fills `dashboard.getting_started` | Holds. The place belongs to issue 769, so setting up takes a new one |
| django-mvp's formset component draws tabular rows with an add button and respects `max_num` | Read `mvp/templates/cotton/mvp/form/formset/index.html` in django-mvp 0.41.1, the version locked in `uv.lock` (`layout` prop with `tabular`, `add-label`, `formset.max_num` in its Alpine state) | Holds |
| django-mvp-forms provides `ImageInput`, `CharactersLeftTextarea` and the daisyUI layout for crispy's `PrependedText` | Imported from django-mvp-forms 0.11.2 (as locked) in a fresh environment; found `mvp_forms/templates/daisyui/layout/prepended_appended_text.html`; `crispy_forms.bootstrap.PrependedText` imports | Holds |
| A `URLField` typed without a scheme gets `https://` | `forms.URLField().clean("example.org")` on Django 6.0.9 returns `https://example.org` | Holds |
| daisy-cotton has the steps, progress and alert components the frame uses, and django-mvp its messages and brand logo | Listed the installed templates: `cotton/steps/`, `cotton/progress.html`, `cotton/alert.html`, `cotton/mvp/messages.html`, `cotton/mvp/brand/` | Holds |
| `c-list` and `c-contributor.row` exist on `main` | Found `fairdm/templates/cotton/list/` and `fairdm/contrib/contributors/templates/cotton/contributor/row.html` | Holds |
| The shared test database and the project's environment run the dashboard tests | `tests/test_templates/test_dashboard_places.py` run from the worktree against the shared PostGIS | Holds. Six tests pass |

## Planning notes, answered

Each of the maintainer's notes (`planning-notes.md`) answered under its own words.

| Note | Adopted? | Reason |
|---|---|---|
| A row: mark or avatar, name, meta line, actions at the end becomes `c-list` with `c-contributor.row` | Adopted for the pieces, **not used by this feature** | Nothing in the three steps or the panel is a contributor row: the confirm step is a labelled summary and the panel is a list of parts left. The first sibling that lists people or organisations (the organisations step, FS-045) adopts the two components, which are on `main` already. Nothing is built here |
| "Why we ask" is daisy-cotton's alert as it is, and the form field's help text | Adopted | The name step carries one `c-alert` for why a name is asked in parts. Every other explanation is a field's help text |
| Fields with a label, an asterisk when required and help text are crispy forms everywhere | Adopted | The name step's fields and the about you step's fields are Django forms drawn by crispy's `FormHelper` in the daisyUI pack, so the prototype's hand-built "What should we call you?" becomes a form field. This is the first use of crispy on the steps. FS-045 to FS-048 are the second use |
| Repeatable rows with an add button are django-mvp's `c-mvp.form.formset` | Adopted | Other names (`OtherNameFormSet`) and links (`LinkFormSet`). This is the first use. FS-046 and FS-045 reuse it for identifiers and organisations |
| A web address with https:// is a plain `URLField` with crispy's `PrependedText` | Adopted | `HttpsInput`, `HttpsField` and the widget template are not ported. The field's own clean rejects `http://` and refuses a non-web address. A person who types `https://` in front of the address typed gets it dropped before the field cleans, so it is never doubled |
| Profile image is django-mvp-forms `ImageInput(aspect_ratio=1, show_input=False, height=9, mask="circle")` | Adopted | As `PersonProfileForm` uses it. First use on the steps |
| The home page draws the onboarding panels twice. One copy once the dashboard can order its sidebar above the main column on a phone | Adopted | The panel's place is one block, drawn once. The page's grid puts it first on a narrow screen and at the top of the side column from `lg` up (decision D13) |
| Inline `style=` attributes stand in for spacing utilities | Adopted | The ported templates use Tailwind and daisyUI utilities. The ported CSS file keeps only the rules for classes the frame, fields and summary use |

## What already exists

One line per piece the plan would write, with the first place on the checklist where the search
stopped.

- **The steps' frame, the run of steps and the progress bar**: daisy-cotton's `c-steps`,
  `c-steps.step` and `c-progress`, django-mvp's `c-mvp.brand.logo` and `c-mvp.messages`. Installed
  packages. The frame template is new, ported from the prototype's `welcome/base.html`.
- **A card holding the step**: daisyUI's card classes as the prototype uses them. The browser and
  the installed stylesheet.
- **Name, biography, links and image fields**: `Person` on `main` already stores each. The
  prototype's forms are rebuilt as crispy forms (a new module, `fairdm/contrib/onboarding/forms.py`).
- **Repeatable rows**: `c-mvp.form.formset`. An installed package.
- **A profile image input**: `ImageInput` in django-mvp-forms. An installed package.
- **A biography counter**: `CharactersLeftTextarea` in django-mvp-forms. An installed package.
- **A web address with a fixed prefix**: `PrependedText` and its daisyUI layout. Installed packages.
- **A message**: `django.contrib.messages` and `c-mvp.messages`. Installed packages.
- **Holding a signed-in account at a page**: no middleware on `main` does this.
  `mvp_compliance.middleware.AgreementMiddleware` holds an account at a page until it agrees, and is
  read as the pattern for what is exempt. A new middleware in the new app. Nothing installed fits,
  because the condition is this portal's.
- **The record of which steps are done**: no model on `main`. A new model, `Onboarding`.
- **The list of steps**: nothing on `main`. A new small module in the new app holding `Step` and
  the tuple `STEPS`.
- **The steps' base view, the model's methods and manager, the links and other-name forms**: new
  code in the new app. The one thing that exists is `split_name` in
  `fairdm/contrib/contributors/plugins/tab_people.py`, which splits a name at its last space as the
  spec wants, and is reused.
- **The dashboard's panel**: a new component in `fairdm/templates/cotton/dashboard/`, beside the
  existing ones, drawn with `c-overview.panel`, which exists on `main`.

## Unknowns settled

- **Where the new app lives**: `fairdm/contrib/onboarding`, label `onboarding`, as the prototype's
  app, added to `INSTALLED_APPS` after `fairdm.contrib.identity`. The `identity` app is the portal's
  identifier vocabulary and is not the place for setting up.
- **How the later steps plug in**: each later step's feature adds its own `Step` to `STEPS` at its
  place in the agreed order (decision D11).
- **How the home page learns what is left**: the view's `get_dashboard_context` gains one entry,
  `dash["setting_up"]`, as FS-043 built every other panel's data. The prototype's `onboarding_tasks`
  template tag is not ported.
- **The hold**: a middleware after authentication and messages, answering only a `GET` full page
  load. Its exceptions are matched on the resolved address, not a fixed list of prefixes, where the
  prototype listed prefixes.
- **A stored link that is not `https://`**: shown in full under the prefix and refused on saving
  with an error that names the fix. A prefix already typed is never doubled.
