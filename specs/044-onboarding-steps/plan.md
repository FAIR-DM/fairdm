# Implementation Plan: Set up a profile in six steps after joining

**Branch**: `044-onboarding-steps` | **Spec**: [spec.md](spec.md) | **Research**: [research.md](research.md)

## Summary

A new app, `fairdm.contrib.onboarding`, holds one record per person who has started setting up
(`Onboarding`), the steps this feature delivers in the agreed order of all six, the views of the three steps
this feature delivers (your name, about you, confirm), a full-screen frame ported from the
prototype, a middleware that holds an account with no name at the name step, and the data for the
dashboard's new setting-up place. The dashboard gains one block, `dashboard.setting_up`, drawn
once, which the page's grid lays first on a narrow screen and at the top of the side column from
`lg` up. The three steps owned by other features (organisations, identifiers, "Is this you?")
are added to the steps' tuple when their own work lands, at their fixed position.

## Technical Context

- Python 3.13, Django 6.0, django-mvp 0.41.1, django-mvp-forms 0.11.2, daisy-cotton, crispy forms
  in the `daisyui` template pack, Alpine for the live preview.
- Tests: pytest against the shared test PostGIS, from the worktree's own environment
  (`. ../fairdm-044-env.sh; .venv/bin/python -m pytest <path> -n0`).
- No change to any other repository. No change to the profile edit page (decision D10).

## Constitution Check

- Tests come first, and wording and appearance get none.
- Cotton components, never `{% include %}`. The prototype's panel include becomes a component.
- Every model field has `verbose_name` and `help_text`. Every public name has a Google-style
  docstring. No leading-underscore names. Line length 88. No compatibility aliases.
- Each user-facing string is translatable.
- The look is ported from the prototype and checked side by side at 390 and 1280 pixels before the
  pull request is ready.

## Modules

### `fairdm/contrib/onboarding/models.py`

`Onboarding`: `person` (one to one with the user model, `related_name="onboarding"`), `started`
(set when created), `completed` (null until confirmed), `done` and `skipped` (lists of step keys),
`single_name` (the person said they have only one name). Only `person` is indexed (it is unique);
nothing queries the others. The prototype's `route`, `independent` and `later` fields do not
exist: the first two belong to later work and finishing later is a redirect that records nothing.

`has_name` is the one meaning of "has a name" everywhere (D17): the person's public name is not
empty and the name step is in `done`. It is the opposite of being held (D2). Finish later, Sign
out, which steps open, and the guard on confirming all read it.

Methods on the model: `mark(key, skipped=False)` and `run_of_steps(current)`, which returns, for
each step in `STEPS`, its number, label, URL name, state (`done`, `skipped`, `current` or `to_come`)
and whether it can be opened: a step the person has done, skipped or reached, or any step once
they have a name. Without a name only the name step opens.

`OnboardingManager` (the model's `objects`): `start(person)` gets or creates the record,
`is_held(user)` is the rule for who is held (D2), and `status_for(person)` returns `None` when the
person never started or has confirmed with nothing left, and otherwise the parts left (each with a label and the
URL name of its step), how many are done and how many there are. With this feature alone the parts
are the name and confirming. The onboarding app is part of FairDM's own `INSTALLED_APPS`, so the
core home view reads `status_for` without a guard.

### `fairdm/contrib/onboarding/steps.py`

`Step` is a frozen dataclass of `key`, `label`, `url_name`, `required`, `skippable` and `citable`
(true where the part makes the person citable and so is listed on the home page: the name, and
later organisations and identifiers). `STEPS` is the tuple of the steps this feature delivers, in
the agreed order of all six: your name, about you, confirm. Each of this feature's steps is added
to the tuple in the group that builds its view, so the name step is the first entry. Where you work,
personal identifiers and "Is this you?" are not in it. The feature that delivers each adds its `Step` to the tuple at
its place in the order, which the developer reference states (D11). Nothing else in the app names
a step by position.

### `fairdm/contrib/onboarding/forms.py`

- `NameForm`: `given_name`, `family_name`, `single_name` (a checkbox), `public_name`. Crispy,
  `form_tag=False`. A given name is required. A family name is required unless `single_name` is
  ticked, in which case it is cleared. Help text explains why the name is asked in parts and what
  the public name is for. No label says optional. The public name's initial value is empty when
  the stored name equals the stored given and family names joined (or the given name alone for a
  single name), so leaving it empty keeps it derived.
- `OtherNameForm` and `OtherNameFormSet`: a given name and a family name per row, deletable, with
  a `joined()` method that gives the stored string. The initial rows come from the existing
  `split_name` in `fairdm/contrib/contributors/plugins/tab_people.py` (last space, a single word
  is a family name), imported or moved to a contributors utility module in the same commit with
  its callers updated. No second splitter is written.
- `AboutForm`: a model form on `Person` with `image` (`ImageInput(aspect_ratio=1, show_input=False,
  height=9, mask="circle")`) and `profile` (`CharactersLeftTextarea`).
- `LinkForm` and `link_formset_class(count)`: one `URLField` (with an added
  `URLValidator(schemes=["https"])`) per row, laid out with `PrependedText("url", "https://")`.
  The initial value drops a leading `https://`. Django's field assumes `https` for a bare address
  and refuses anything that is not a web address. The formset class has `max_num = max(3, count)`
  and `validate_max=True`, where `count` is the number of links stored on the person, read from
  the stored profile on both GET and POST. A profile holding more than three links keeps all of
  them and no row can be added past the third.

### `fairdm/contrib/onboarding/views.py` and `urls.py`

A `StepView` base (login required, starts the record, builds the frame's context: the run of
steps, "Step n of total", Back's address, Finish later or Sign out, the return address) and:

- `StepsIndexView` at `/welcome/`: confirmed goes to the dashboard, otherwise to the first
  installed step not done.
- `NameStepView` at `/welcome/name/`, `AboutStepView` at `/welcome/about-you/` (a `skip` action
  stores nothing and marks the step skipped), `ConfirmStepView` at `/welcome/confirm/`.
- `FinishLaterView` at `/welcome/later/` (POST): with a name, a message and the home page. Without
  one, back to the name step.
- A step opened with `?next=confirm` returns to the confirm step on saving. The value is compared
  with the one fixed string and anything else is ignored. It survives the POST (the form posts to
  its own address with the query string kept) on a refused form as well as on Skip.
- Skipping, confirming and finishing later are POST only, so a GET never records any of them.
- Confirming needs only the name (`has_name`), records `completed`, adds a success message that
  does not claim the profile is live (D5), and goes to the dashboard.
- Every view returns to the step with the person's entries and the errors on a refused form.

URLs use the prototype's addresses so the parity check compares like with like.

### `fairdm/contrib/onboarding/middleware.py`

`OnboardingMiddleware`, after authentication and messages in `MIDDLEWARE`. It redirects to the name
step a `GET` page load from an authenticated, non-superuser account for which `is_held` is true.
A page load is a `GET` whose `Accept` header includes `text/html` and that carries no `HX-Request`
header (read from `request.headers`, since the htmx middleware runs later). It does not redirect
the request when it resolves to an exception: the steps themselves, allauth's pages under the account center (signing out and
confirming an email), the legal pages, static and media files, the administration site, the
language switch, the javascript catalogue and the API. Exceptions are decided from the resolved
view's route and the configured static and media prefixes, not from a hand-kept list of prefixes
that drifts from the URL configuration. It starts the record when it holds an account.

### Templates, components and styles

- `fairdm/contrib/onboarding/templates/onboarding/welcome/base.html`: the frame, ported from the
  prototype's, with its CSS in `static/onboarding/onboarding.css` (only rules for classes the three
  steps and the frame use). Frame markup is carried over, the stray inline styles become utility
  classes.
- `welcome/name.html`, `welcome/about.html` and `welcome/confirm.html`, ported from `name.html`,
  `about.html` and `check.html`. The name step's hand-built fields become the crispy form. The
  live citation preview keeps its Alpine component, reading the form fields. The confirm summary
  shows an em dash for each empty value and has no rows for organisations or identifiers.
- `fairdm/templates/cotton/dashboard/setting_up.html`: `c-dashboard.setting-up`, drawn with
  `c-overview.panel`, the progress bar, and one link per part left. `data-card="setting_up"`.
- `fairdm/templates/fairdm/dashboard.html` gains the block `dashboard.setting_up`, a direct child
  of `.ov-body` and first in the document, so it comes before everything on a narrow screen. The
  rules in `fairdm/static/css/fairdm.css`, scoped to `.dash > .ov-body` so the record pages that
  share `.ov-body` are untouched, place any direct child other than the two columns in the side
  column's first row from `lg` up, and change the grid only when such a child exists (`:has`), so
  a page without the panel is laid out exactly as it is on `main`. The place holds one element:
  a portal that adds to the panel with `{{ block.super }}` puts both inside one element of its own
  (D13). From `lg` up the keyboard reaches the side column's top panel before the main column,
  which is accepted.
- `FairDMHomeView.get_setting_up()` feeds `dash["setting_up"]` from `Onboarding.objects.status_for`.

### Settings and URL configuration

`fairdm.contrib.onboarding` in `INSTALLED_APPS`, the middleware in `MIDDLEWARE` and the app's URLs
included in `fairdm/conf/urls.py` before `fairdm.core.urls`.

### Documentation

- `docs/users/set-up-your-profile.md`: the steps, finishing later, confirming. Written in the
  group that introduces each step.
- `docs/developers/reference/onboarding-steps.md`: `STEPS`, `Step`, the agreed order of all six
  and how a later feature adds its step at its place. Written with the steps module.
- `docs/developers/reference/dashboard-page.md` and the how-to: the new place, its position in
  page order, its column behaviour and that it holds one element.
- `specs/043-dashboard-home/spec.md`: FR-013's list of places gains the new place.
- `CHANGELOG.md` entries under Added.

## Tests

All in classes named for the subject, in modules mirroring the source. Wording, layout and the
order of sections get no test.

- `tests/test_contrib/test_onboarding/test_models.py`: `mark` records done, a skipped step is
  also done and skipped, marking again moves a step from skipped to done, one record per person;
  `run_of_steps` states and openability with and without a name; `is_held` for a nameless
  account, a started account without the name step done, a superuser, a named account that never
  opened a step, a confirmed account; `status_for` is `None` for a person who never started and
  for one who confirmed, and lists the name and confirming for one who started with no name and
  the one part left once the name is done. Built with `OnboardingFactory` (in
  `fairdm/factories/`) and an `onboarding` fixture in the package's `conftest.py`. The test
  package has an `__init__.py` like its siblings.
- `tests/test_contrib/test_onboarding/test_forms.py`: the name form's required parts and the
  single-name case, the public name filled from the two names and left derived when the stored
  name equals them joined, the other names' initial rows from `split_name` (last space, single
  word), a link refuses `http://` and a non-address, accepts a typed `https://` without doubling
  it, gets `https` for a bare address, a stored `http://` link is refused on saving, the formset
  keeps more than three stored links and refuses a fourth row posted past three stored (total
  forms four against three stored).
- `tests/test_contrib/test_onboarding/test_views.py`: through the test client, one test per
  acceptance scenario of User Story 1 the views decide (3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15,
  16, 17, 18, 19, 20), the step's answer on a refused form keeps entries, a person with no name
  has no later step offered and no Finish later, a message uses the portal's messages (21),
  `?next=` values other than the fixed one are ignored. A named account with a record and no name
  step done is offered Sign out, not Finish later, and POST of Finish later returns it to the name
  step. Confirming leaves `is_active`, `is_claimed` and the profile fields unchanged (FR-014).
  Each field is rendered with a label and an error with its field's description (22).
- `tests/test_contrib/test_onboarding/test_middleware.py`: scenarios 1 and 2 and the edge cases:
  not a superuser, not a post, not an htmx request, not a request whose `Accept` has no `text/html` (event stream,
  JSON), not the steps and the
  exceptions, a named account with no record is untouched, an account that has not saved the name
  step is held once it has started, a confirmed account is not held.
- `tests/test_views/test_generic.py`, `TestDashboard`: `get_setting_up` is `None` for a visitor
  who never started and for one who confirmed, and otherwise the parts, the done count and the
  total.
- `tests/test_templates/test_dashboard.py`: the panel lists each part left with its link and the
  count, appears once in the document, is absent when nothing is left, and takes no space.
- `tests/test_templates/test_dashboard_places.py`: a template extending the dashboard that fills
  the new place with its own element shows it and not the panel, one that empties it shows
  nothing, one that keeps the panel with `{{ block.super }}` inside one element of its own shows
  both, and one page (the test portal page that already fills `getting_started`) renders for a
  person with setting up left and shows both that content and the panel; the direct children of
  `.ov-body` are exactly the main column, the side column and what the place draws; the existing
  checks of `.ov-main` and `.ov-side` pass unchanged.
- `tests/test_browser/test_onboarding.py`, marked `e2e`: one path, from the name step to the
  dashboard, for the live preview and the add and remove of rows.

## Order of work

1. The app, record, steps and the developer reference (group 1).
2. The frame and the name step with finishing later (group 2).
3. About you (group 3).
4. Confirm, change and return (group 4).
5. The hold (group 5).
6. The dashboard place, its data and panel, with its documentation (group 6).
7. The place proven from a portal template (group 7).

Groups 2 to 5 each write `views.py`, `urls.py` and `onboarding.css`, so they run one after
another.

## Look check before review

Ported markup and CSS are compared with the prototype's at 390 and 1280 wide, on a copy of the
same seeded data: the name step, about you, confirm and the home page with setting up left. This
is a build step before the pull request is marked ready and is not a task.
