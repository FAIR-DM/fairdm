# Research: FS-044 Set up a profile in six steps after joining

Written while specifying. The full research for the build is added before planning.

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

Not run: the dashboard tests themselves. They need GDAL, which this machine's environment lacks
outside the project's containers. The template and its tests were read instead.
