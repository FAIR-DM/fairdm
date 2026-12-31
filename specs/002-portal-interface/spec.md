# FS-002: The portal's interface

**Serves**: G5 (A modern, extensible interface that every portal gets by default, with no frontend work), G6 (Core records can be created and edited by hand through the portal), G12 (Private and public data sit side by side, controlled per object), G22 (Contributors use a portal in their own language and regional conventions)

Every page a FairDM portal serves sits inside one application shell, built on django-mvp: a sidebar holding the portal's navigation, a header with the site search, the theme button and the language switcher, a dock on narrow screens, and the account menu. The portal carries an identity (its name, description and logos) and names the authority that runs it, and these appear on the entrance pages, where a visitor signs in, and wherever the portal names itself. Legal documents are published under `/legal/`. The interface follows the visitor's language where the portal offers it. Forms across the portal share the same parts: pickers that search for a project, dataset, sample, measurement, person, organisation, publication or tag and offer only what the person may see, partial dates, and Markdown text that is cleaned before it is shown. A portal developer gets all of this from `fairdm.setup()` and `fairdm.conf.urls`, and changes it through settings and template overrides rather than by building it.

## User stories

### US-1 — A developer starts a portal with a complete interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer calls `fairdm.setup()` in the settings and uses `fairdm.conf.urls`. Every page, including an addon's and a plugin's, renders inside the shell with the portal's navigation, stylesheets and scripts, before the developer writes a template.

1. **Given** a new portal, **When** any page renders, **Then** it extends FairDM's `base.html`, which extends django-mvp's `mvp/base.html`, and links FairDM's stylesheets, htmx, the JavaScript translation catalogue and the picker scripts.
2. **Given** a page rendered by a plugin view, **When** it renders, **Then** it is inside the same shell, with the plugin's own media added.
3. **Given** a portal that ships its own template at a path FairDM ships, **When** the page renders, **Then** the portal's template is used, because a portal's apps come before FairDM's.
4. **Given** an error page, **When** it renders, **Then** it carries FairDM's stylesheets and theme. **Given** `DEBUG = True`, **Then** `/400/`, `/403/`, `/404/` and `/500/` show each error page.

### US-2 — A developer changes the portal's look — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** `MVP_CONFIG["theme"]` set after `fairdm.setup()`, **When** a page renders, **Then** it uses the named default theme, and the theme button switches to the named dark theme. **Given** `choices`, **Then** the button offers those themes.
2. **Given** a theme name that matches nothing, **When** a page renders, **Then** it falls back to the default theme without an error.
3. **Given** a theme other than `fairdm` and `fairdm-dark`, **When** a record card, badge or page top is drawn, **Then** a project uses `info`, a dataset `success`, a sample `secondary` and a measurement `accent`, unless the theme sets the eight record colour properties.
4. **Given** the portal's own `brand/logo.svg`, `brand/logo_dark.svg`, `brand/icon.svg`, `brand/icon_dark.svg` and `brand/favicon.svg` in its static files, **When** a page renders, **Then** they replace FairDM's.
5. **Given** `manage.py mvp_pwa_icons` run after replacing the icon, **When** a visitor installs the portal as an app, **Then** it carries the new icons. **Given** `MVP_CONFIG["pwa"] = False`, **Then** the "Install the app" entry and its heading are gone.

### US-3 — A developer changes the entrance pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a portal that ships `cotton/entrance/aside.html`, **When** the sign-in page renders wider than the `lg` breakpoint, **Then** the pane shows the portal's template, which receives `name`, `description`, `authority` and `authority_url`.
2. **Given** a portal that ships `mvp_accounts/entrance/base.html`, **When** any entrance page renders, **Then** the portal's layout is used.
3. **Given** a window narrower than the `lg` breakpoint, **When** an entrance page renders, **Then** the pane is left out and the form has the page.

### US-4 — A developer links to a legal document — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a published document with the slug `terms-of-use`, **When** a template reverses `mvp_compliance:document` with that slug, **Then** the link opens `/legal/terms-of-use/` showing the version in force.
2. **Given** a slug that names no document, or a document with nothing published, **When** its link is opened, **Then** the answer is "not found", to a visitor and a signed-in person alike.
3. **Given** a portal with no published document, **When** any page renders, **Then** FairDM draws no link to a legal document and nobody is asked to agree to anything.

### US-5 — A developer offers the portal in the languages its community uses — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** `LANGUAGES` narrowed in the portal's settings, **When** `PARLER_LANGUAGES` or `PARLER_DEFAULT_LANGUAGE_CODE` names a code outside it (or without a base code in it), **Then** the portal stops with `fairdm.E400`, naming both settings.
2. **Given** message catalogues in the portal's `project/locale/`, **When** a page renders in that language, **Then** the portal's and FairDM's own text is translated.

### US-6 — A developer adds a picker to a form or filter — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer imports a field from `fairdm.contrib.autocomplete.fields` and puts it on a form, or wraps it in a filter from `fairdm.contrib.autocomplete.filters`. They write no view, address or script.

1. **Given** a form with `ProjectChoiceField()` and nothing else configured, **When** it is rendered and searched, **Then** it offers projects the person may view.
2. **Given** a multiple field, **When** several records are chosen and the form is saved, **Then** every chosen record is saved.
3. **Given** a field with `scope="public"`, **When** a researcher with private records searches it, **Then** none of their private records is offered. **Given** `scope="edit"`, **Then** only records they may edit are offered.
4. **Given** a sample field with `type` set to a registered sample type, **When** it is searched, **Then** only samples of that type are offered.
5. **Given** a field with `depends_on` naming another field, **When** that field has a value, **Then** only records related to it are offered and accepted, and the field clears when the value changes.
6. **Given** a field with `owner` set to a person, **When** that person searches it, **Then** their private records and public ones are offered. **When** anyone else searches it, **Then** only public records are offered.
7. **Given** a registered type whose generated form or filter has a relation to a project, dataset, sample or measurement, **When** it renders, **Then** it uses the matching picker with no configuration.
8. **Given** `depends_on`, `prefer`, `type` or `scope` a field cannot take, **When** the field is created, **Then** it raises `ValueError`.

### US-7 — A developer stores a partial date or Markdown text — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a model field `fairdm.db.fields.PartialDateField`, **When** a form is generated for the model, **Then** it draws FairDM's partial date form field, with the model field's label and help text, required unless the model field is blank.
2. **Given** a text field holding Markdown, **When** a template prints it through `{{ value|safe_markdown }}`, **Then** the page shows the rendered, cleaned HTML, and the template needs no `|safe`.
3. **Given** a Markdown extension added to `FAIRDM_MARKDOWN_EXTENSIONS`, **When** text is rendered, **Then** the extension applies, and any tag or attribute it emits outside the cleaner's rules is removed.

### US-8 — A visitor finds their way around the portal — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a visitor on a wide screen, **When** a page renders, **Then** the sidebar lists Home, Projects, Datasets, Samples and Measurements (each only when a type of that kind is registered), Literature, and the Community, Documentation and Resources headings.
2. **Given** a visitor who is not signed in, **When** the sidebar renders, **Then** "Manage an organisation" and "Requests to review" are not listed, and the footer offers a log-in button.
3. **Given** a signed-in Community Manager, **When** the sidebar renders, **Then** "Requests to review" is listed. **Given** someone who may open the administration interface, **Then** "Admin guide" is listed.
4. **Given** a narrow screen, **When** a page renders, **Then** a dock shows Home, Projects, Datasets, Profile (Log in for a visitor, returning to the page) and Menu, which opens the sidebar. The item for the section the page is in is marked current.
5. **Given** a signed-in person, **When** they open the account menu in the sidebar footer, **Then** it has the Account Center, their profile, and Log out.

### US-9 — A Portal Administrator sets the portal's identity and authority — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a Portal Administrator in the administration interface, **When** they save the portal identity's name, short name, description, keywords, logos and icons, **Then** they are stored on the one portal identity, which cannot be added to or deleted.
2. **Given** a saved portal name, **When** the entrance pages, the home page or the administration interface render, **Then** they show it. **Given** none, **Then** the entrance pages and home page show `SITE_NAME`, and the administration interface keeps its own header and title.
3. **Given** a saved description, **When** the entrance pane renders, **Then** it shows it, else `PORTAL_DESCRIPTION`, else no description.
4. **Given** an authority with a name and an address, **When** the entrance pane renders, **Then** it says "Run by" the authority, linked to its address. **Given** an authority with no name, **Then** the line is left out.
5. **Given** a portal with several languages in `PARLER_LANGUAGES`, **When** the name, short name or description is saved in each, **Then** each language shows its own, falling back to English.

### US-10 — A visitor reads a legal document — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a published document, **When** a visitor opens `/legal/<slug>/`, **Then** they read the version in force. **Given** `?version=<number>`, **Then** they read that published version.
2. **Given** a signed-in person, **When** they open the Agreements entry of the Account Center, **Then** they see the versions they have accepted.

### US-11 — A visitor chooses a theme and a language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** any page, **When** the visitor presses the theme button, **Then** the theme steps through light, dark and automatic, and the choice is remembered in their browser.
2. **Given** a portal offering several languages, **When** the visitor chooses one in the language dialog, **Then** the following pages use it. **Given** a signed-in person, **Then** the choice is also stored as their language preference.
3. **Given** a date shown as precisely as it was recorded, **When** the page is in another language, **Then** the date follows that language's formats.

### US-12 — A researcher chooses where a new record goes — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a researcher who can edit a private dataset, **When** they search the sample form's dataset field for part of its name, **Then** it is offered. A public dataset they cannot edit, and a private dataset they cannot see, are not.
2. **Given** offered datasets, **When** the results are shown, **Then** each gives its project and whether it is private.
3. **Given** a dataset chosen, **When** the form is saved, **Then** the sample belongs to it. **Given** the identifier of a dataset they cannot edit submitted anyway, **Then** the form is refused and nothing is saved.
4. **Given** a researcher who can edit a private project, **When** they search the dataset form's project field, **Then** it is offered, and projects they cannot edit are not.
5. **Given** more matches than a page holds, **When** the researcher asks for more, **Then** the next page is offered.

### US-13 — A researcher chooses the sample a measurement was made on — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a dataset chosen on the measurement form, **When** the researcher searches the sample field, **Then** that dataset's samples come first in a group of their own, followed by other samples they may see.
2. **Given** a sample's local ID or an identifier it carries typed exactly, **When** results are shown, **Then** that sample is first. Each result gives its type, local ID and dataset.
3. **Given** a visible sample from another dataset, **When** it is chosen and saved, **Then** the measurement names it. **Given** a sample the researcher may not see submitted anyway, **Then** the form is refused.

### US-14 — A researcher chooses a person or an organisation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** organisations, **When** a researcher searches by part of a name or an alternative name, **Then** the matches are offered. **Given** a ROR identifier typed exactly, **Then** that organisation is first.
2. **Given** a researcher with a current, verified affiliation, **When** a search matches that organisation, **Then** it is in "Your organizations", ahead of the rest. Each organisation shows its city and country.
3. **Given** a person the researcher is credited alongside on a record they can open, **When** a search matches them, **Then** they are in "People you have worked with", ahead of the rest. A collaboration only through a private record the researcher cannot open does not count.
4. **Given** a person, **When** someone types that person's email address, **Then** the person is not offered, and no result shows an email address.
5. **Given** a person nobody has claimed, **When** they are offered, **Then** the result marks them as unclaimed. Each person shows their picture, primary affiliation and ORCID iD.

### US-15 — A researcher links a dataset to its data publication — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** publications in the portal's literature, **When** the researcher types part of a title or an author's name, **Then** the matches are offered, each with its authors and year.
2. **Given** a DOI typed exactly, with or without a `doi:` or `https://doi.org/` prefix, **When** results are shown, **Then** that publication is first.
3. **Given** a publication chosen, **When** the form is saved, **Then** the dataset links to it.

### US-16 — A researcher tags a record — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a tag in use on a record the researcher may view, **When** they type part of it, **Then** it is offered. A tag in use on no record they may view is not.
2. **Given** a tag nobody has used, **When** they type it and confirm, **Then** it is added when the form is saved. Reopening the form shows the record's tags chosen.

### US-17 — A researcher records a date as precisely as they know it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a partial date field, **When** the researcher types `2019`, `2019-05` or `2019-05-14`, **Then** it is stored with year, month or day precision, and stray hyphens are dropped.
2. **Given** a stored partial date, **When** a page shows it, **Then** it shows the year alone, the month and year, or the full date, in the active language's formats.

### US-18 — A researcher writes a description in Markdown — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

1. **Given** a description, profile or note written in Markdown, **When** its page renders, **Then** it is shown formatted.
2. **Given** Markdown holding a script tag, an event-handler attribute or a `javascript:` link, **When** it renders, **Then** those are removed, and the stored text is unchanged.

### US-19 — A user reads FairDM's own interface in their language — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1029 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/876

A researcher whose portal offers French chooses French and reads FairDM's menus, buttons, page headings and messages in French, without the portal's developer translating FairDM's text themselves (R31).

**Acceptance scenarios**

1. **Given** a portal offering a language FairDM ships a message catalogue for, **When** a user chooses that language, **Then** FairDM's own interface text is shown in it.
2. **Given** a portal that adds its own catalogue for the same language, **When** a page renders, **Then** the portal's translation of a FairDM string is used in place of FairDM's.

## Behaviour

### The shell and navigation

- `fairdm/templates/base.html` extends `mvp/base.html`. It links `css/fairdm-tailwind.css` (which replaces django-mvp's prebuilt stylesheet), `css/daisy-cotton-ext.css`, `css/fairdm-theme.css`, `css/fairdm.css` and the tom-select stylesheets, and loads htmx, `jsi18n/`, the export and import scripts and, deferred, django-tomselect's script. An autocomplete control that starts at once, as a list filter's does, waits for that script. It fills `app.header.tray` with a record's plugin menu and `app.dock` with FairDM's own dock.
- `MVP_CONFIG["layout"]`: a resizable sidebar; the header carries `mvp.actions.search`, then `mvp.actions.theme-cycle` and `mvp.actions.language-switcher-modal`; below the breakpoint the header has no sidebar button, because the dock's last item opens the sidebar.
- `fairdm.menus` extends django-mvp's `AppMenu`: Home, Projects, Datasets, Samples and Measurements (collapses, hidden while nothing of that kind is registered), Literature, then **Community** (People, Organizations, Team, "Manage an organisation" for a signed-in person, "Requests to review" for a Community Manager), **Documentation** (API, User guide, Admin guide for whoever `admin.site.has_permission` admits) and **Resources** ("Install the app", present while `MVP_CONFIG["pwa"]` is set).
- `c-app.dock`: Home, Projects, Datasets, Profile or Log in, Menu. A record's pages are current on their list's item; a page only the sidebar reaches is current on Menu; the person's own profile pages are current on Profile.
- `cotton/app/sidebar/footer.html` replaces django-mvp's footer to add a Profile row between the Account Center and Log out.
- `mvp/error_base.html` links FairDM's stylesheet and theme, because the error pages extend django-mvp's base directly.

### Theme and branding

- `MVP_CONFIG["theme"]` defaults to `fairdm` and `fairdm-dark`, defined in `css/fairdm-theme.css`. The choice stays in the visitor's browser. Each core record type has a colour, `--color-entity-<type>` and `-tint`, used only as a line or surface beside the named type, through the `record-<type>` and `record-tag` classes. Badges are pills; `badge-keyword` draws a keyword.
- `fairdm.contrib.identity` holds two singletons, edited in the administration interface and never added or deleted there: `Identity` (translated `name`, `short_name`, `description`; `keywords` from vocabularies; light and dark logo and icon) and `Authority` (translated `name`, `short_name`, `description`; `url`, `contact`; the same images). Uploads go to `identity/<model>_<filename>`. A Portal Administrator holds `change_identity`, `view_authority` and `change_authority`.
- `Identity.portal_name()` returns the saved name, else `SITE_NAME`. `MVP_CONFIG["site_name"]` is `SITE_NAME`, so page titles never read the `Site` record.
- The context processor `fairdm.utils.context_processors.fairdm` gives every template `config`, `identity` (`identity.portal` is the portal identity, `identity.authority` the authority), `page_config` (`PAGE_CONFIG` with the uploaded images and the saved name layered over `brand`) and `registry`.
- `MVP_CONFIG["brand"]["icon_resolver"]` is `fairdm.utils.brand.icon_url`: the browser tab gets `brand/favicon.svg`, everywhere else `brand/icon.svg`. The installable app's images are `brand/pwa/`, drawn by `mvp_pwa_icons`.

### Entrance and legal pages

- Every entrance page (sign in, create an account, reset a password, confirm an email address, the second step of two-factor sign-in) uses FairDM's `mvp_accounts/entrance/base.html`: daisy-cotton-ext's `c-sign-in.split` with the form beside a pane drawn over `c-background.aurora` and `c-background.grid`. The forms are django-mvp-accounts'.
- The pane, `c-entrance.aside`, shows "Research data portal", the portal's name as a paragraph (the form holds the page's only heading), the description, and "Run by" the authority. Nothing in it is needed to sign in.
- django-mvp-compliance is installed with its `AgreementMiddleware` after authentication and its URLs under `legal/`: `mvp_compliance:document` (everyone), `mvp_compliance:agree` and `mvp_compliance:agreed` (signed in). FairDM ships no documents and adds no link to any. `/hijack/` is exempt from the agreement check. Who is asked to agree, and the check at sign-up, are FS-006's.

### Interface language

- `LANGUAGE_CODE = "en"`, `USE_I18N = True`; `LANGUAGES` is Django's default unless a portal sets it. `LocaleMiddleware` chooses the language, then django-mvp's `PreferencesMiddleware` replaces it with a signed-in person's stored language. `/i18n/` serves `set_language`; the setting-up redirect lets `set_language` and `javascript-catalog` through.
- FairDM ships a German catalogue, `fairdm/locale/de/LC_MESSAGES/django.po` with its compiled `django.mo`, found as the `fairdm` app's own `locale` directory and included in the built package. `LOCALE_PATHS` (default `project/locale/` under the portal's root) is searched first, so a portal's translation of a string replaces FairDM's. The German text is a machine draft awaiting a native speaker's read.
- `PARLER_LANGUAGES` offers `en`, `fr` and `de` for translated fields, falling back to `en`. `fairdm.setup()` and app loading refuse a `PARLER_LANGUAGES` or `PARLER_DEFAULT_LANGUAGE_CODE` naming a code `LANGUAGES` lacks (`fairdm.E400`), because django-parler would fail before checks run.
- `LOCALE_PATHS` is the portal's `project/locale/`. Dates and numbers do not yet follow regional conventions everywhere (R31).

### Pickers

- `fairdm.contrib.autocomplete.fields` holds a single and a multiple field for each of projects, datasets, samples, measurements (`ProjectChoiceField`, `ProjectMultipleChoiceField`, and so on), people and organisations, plus `PublicationChoiceField` and `TagsField`. `RorChoiceField` is FS-005's. Each field names its own address under `autocomplete/`; nothing else is wired.
- **Scope** decides what a record field offers: `edit` for a field that places a record inside another, `view` (the default) for one that links to a record, `public` for a filter on a public list (the default of `RecordMultipleFilter` and `TagFilter`), and `profile`, chosen by `owner`, for a list of one person's records. Each scope has its own view class and address, so a request cannot widen it. A visitor who is not signed in is offered public records only, and nothing by an `edit` field. People and organisations have one scope, `public`, and take neither `owner`, `depends_on` nor `prefer`. What counts as public, and who may view or edit, are FS-008's.
- `depends_on` narrows to records matching another field's value, read from the form's own data on submit. `prefer` lists them first without narrowing; the measurement form's sample field uses `prefer="dataset"`. `type` keeps one registered sample or measurement type.
- A field accepts a value only when it would offer that record to the same person, and refuses any other with `invalid_choice`. It never uses django-tomselect's own validation. A value already stored on the record is kept when submitted unchanged, and shown as "Private record" with no name when the person cannot see it; it is never offered in a search. Outside any request a field validates against its own queryset, empty by default.
- **Searching**: projects and datasets by name; samples by name, local ID and identifier value; measurements by name and local ID; people by name and alternative names; organisations by name and alternative names; publications by title and author's name; tags by name. An exact UUID, local ID, sample identifier, ORCID iD, ROR identifier or DOI is listed first. Email addresses are never searched or shown, and superusers and the anonymous account are never offered.
- **Results** are grouped: the `prefer` group, the person's own, public, then any others a portal-wide role lets them see; a record appears once, in its first group. A record result gives `private`; a dataset its project; a sample or measurement its type, local ID and dataset; a person their picture, primary affiliation, ORCID iD and whether unclaimed; an organisation its city and country, no identifier. Rows are drawn on the server with autoescaping.
- **Look**: the search box sits in the dropdown; a multiple field shows a checkbox per option and a count ("3 datasets") instead of chips; only `TagsField` draws chips. Search starts at two characters, waits 300 ms after the last keystroke, and the first page loads when the field opens. A search with no matches says so, and a shorter one says how much to type.
- **Limits**: 20 results a page whatever the request names, no page past the 25th, search text cut at 100 characters, only the filters a view allows and no request ordering. Four throttles per caller, counted by account or network address, with scopes `autocomplete_anon_burst`, `autocomplete_anon_day`, `autocomplete_user_burst` and `autocomplete_user_day` read from `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`, each falling back to its class's default. Over a limit the answer is 429 with `Retry-After`, before any search, and the field shows django-tomselect's standard failure message (#554). A failed search answers 500 with an empty list. A sample field's first page answers in under a second with 100,000 samples, also while another caller is being refused.
- `TagsField(scope="view", allow_new=False)` offers a tag only when it is in use on a record the record fields of that scope would offer, matched by content type and key. The record forms' free keywords take `allow_new=True`; `TagFilter` never adds.
- `PublicationChoiceField` offers and accepts every literature item; a publication carries no visibility.
- Every FairDM form and filter that chooses one of these records uses the pickers: the sample and measurement forms' dataset (`edit`) and the measurement form's sample, the dataset form's project (`edit`) and data publication, the project form's owner, the person, contribution and organisation forms' organisations, the person merge and ownership transfer, the list filters (FS-010) and generated forms and filters (FS-015). The admin uses Django's `autocomplete_fields`.
- django-autocomplete-light, django-select2 and django-addanother are not dependencies of FairDM. The pickers are built on django-tomselect with django-mvp-forms' styling; `mvp_forms` sits above `django_tomselect` in `INSTALLED_APPS` so its templates win, and `TomSelectMiddleware` gives model widgets the request.

### Partial dates and Markdown

- `fairdm.db.fields.PartialDateField` (django-partial-date) stores a year, a year and month, or a full date. Its form field, `fairdm.forms.PartialDateField`, is a text input masked `****-**-**` with the placeholder `yyyy-mm-dd`; it strips leading and trailing hyphens and cleans empty to `None`. Model forms built on FairDM's base map the model field to it. `format_partial_date` writes one as precisely as it was recorded (`SHORT_DATE_FORMAT`, `YEAR_MONTH_FORMAT` or the year).
- `fairdm.utils.markdown.markdownify` is the one place Markdown becomes HTML: the `markdown` library with `FAIRDM_MARKDOWN_EXTENSIONS` (extra, nl2br, smarty, sane_lists, pymdownx magiclink and tilde), then `nh3`, which keeps only the tags in `ALLOWED_HTML_TAGS`, the attributes in `ALLOWED_HTML_ATTRIBUTES` and the link schemes in `ALLOWED_URL_SCHEMES`, and gives links `rel="noopener noreferrer"`. The defaults leave out `img`, so no image loads from another server, and allow only `https` and `mailto` links. The `safe_markdown` filter calls it; so must any editor preview a portal adds. Text is stored as written and cleaned at each render.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **FairDM draws its own dock**, because django-mvp draws none, and its last item opens the sidebar.
- **The entrance pages link FairDM's stylesheets themselves**, because they do not extend FairDM's base template.
- **FairDM adds no link to any legal document**, because it cannot know which documents a portal publishes.
- **A `PARLER_LANGUAGES` mismatch stops setup**, because django-parler enforces it when a translated model's app imports, before Django's checks run.
- **Pickers are built on django-tomselect** and every other autocomplete library is gone (docs/adr/0037-autocomplete-fields-are-built-on-django-tomselect.md).
- **What a picker offers depends on what it is for, and each scope is its own view and address**, so neither a request nor validation can reach a wider one (docs/adr/0038-each-autocomplete-scope-is-its-own-view.md).
- **A public list's filter offers public records to everyone**, signed in or not; a list of one person's records offers that person their private ones.
- **A stored link the person cannot see is kept and shown without its name.**
- **People are never found by email.** A person who looks after accounts sees unclaimed profiles marked. Nobody else is told who has signed in, and a person's search result names them by `uuid`, never by database key.
- **Picker addresses are public, so they are limited per caller** and the field, not the request, sets every cost (docs/adr/0039-autocomplete-addresses-are-limited-per-caller.md).
- **A measurement may name a visible sample from another dataset**; the chosen dataset only puts its samples first.
- **Markdown is cleaned at render, never at save**, so a change to the rules reaches old text and nothing written is lost.

## Out of scope

- The Account Center, sign-in methods and preferences pages: django-mvp, with the person's own parts in FS-004.
- Sign-up, the terms check and the setting-up steps: FS-006.
- The roles and the Team page: FS-003.
- The ROR lookup and `RorChoiceField`: FS-005.
- Filtering a list by a related record, and the header's site search: FS-010.
- Who may view or edit a record, and what is public: FS-008.
- Keywords from vocabularies and their concept fields: FS-007. The contribution roles field: FS-008.
- A type's entries under Samples and Measurements, and generated forms and filters: FS-015.
- The plugin menu in the header and overview panels: FS-022.
- The home page and dashboard: FS-021.
- `fairdm.setup()` and its other checks: FS-001. Admin tools: FS-023.
- Creating a related record from inside a form, a picker for any registered model, pickers for licences and places, finding people and organisations outside the portal from a picker, records held by another portal (R29) and ranked matching (R17): not built.

## Code

- `fairdm/templates/base.html`, `fairdm/templates/mvp/error_base.html`, `fairdm/templates/cotton/app/` (dock, dock item, sidebar footer)
- `fairdm/menus.py`, `fairdm/conf/settings/addons.py` (`MVP_CONFIG`, `PAGE_CONFIG`, `FAIRDM_MARKDOWN_EXTENSIONS`), `fairdm/conf/settings/apps.py` (language, middleware, context processors)
- `fairdm/contrib/identity/` (`Identity`, `Authority`), `fairdm/utils/context_processors.py`, `fairdm/utils/brand.py`, `fairdm/static/brand/`, `fairdm/static/css/fairdm-theme.css`
- `fairdm/templates/mvp_accounts/entrance/base.html`, `fairdm/templates/cotton/entrance/aside.html`
- `fairdm/conf/urls.py` (`legal/`, `i18n/`, `jsi18n/`, `autocomplete/`), `fairdm/conf/checks.py` and `fairdm/apps.py` (`fairdm.E400`)
- `fairdm/contrib/autocomplete/` (`fields.py`, `filters.py`, `views.py`, `throttling.py`, `urls.py`, templates), `fairdm/templates/django_tomselect/`
- `fairdm/db/fields.py` and `fairdm/forms/fields.py` (`PartialDateField`), `fairdm/core/overview.py` (`format_partial_date`), `fairdm/utils/markdown.py`, `fairdm/templatetags/fairdm.py` (`safe_markdown`)
- Docs: `docs/portal-developers/reference/entrance-pages.md`, `docs/framework/reference/record-fields.md`, `docs/framework/reference/legal-documents.md`, `docs/framework/guides/record-fields.md`, `docs/framework/guides/templates-and-components.md`, `docs/portal-developers/guides/home-page-and-look.md`
