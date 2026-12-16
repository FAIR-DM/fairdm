# Planning notes: FS-044 Set up a profile in six steps after joining

## The prototype

This feature is specified from the prototype on the `prototype-onboarding` branch, recorded in
https://github.com/FAIR-DM/fairdm/issues/779. Its hand-over is `PROTOTYPE.md` at the branch's root.
This feature is its "2. Onboarding in six steps": the frame, the name, about you and confirm steps,
the `Onboarding` model and `OnboardingMiddleware`, the home page's "Finish onboarding" panel and the
getting-started block, and the `onboarding_tasks` template tag. Read it with
`git show origin/prototype-onboarding:<path>`.

Rules set for this build: no change to any other repository (daisy-cotton and django-mvp-forms
stay as they are). Signing up and in are allauth's alone. Reuse the portal's components before
drawing new ones. Required fields marked with an asterisk, the rest explained in help text, no
"(optional)". An empty value shows an em dash. One card per step, no cards inside cards.

## The look: ported, never redrawn

Each file below is ported to `main`. The plan names where each lands, and every merge is checked
side by side against the prototype's screens at 390 and 1280 pixels wide.

| Prototype file | What it makes |
|---|---|
| `fairdm/contrib/onboarding/static/onboarding/onboarding.css` | The frame, the steps, the fields and the summary grid (the faked ORCID page is not ported) |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/base.html` | The frame: logo on the page background, Finish later, steps that link, progress on a phone, django-mvp's messages |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/name.html` | Name in parts with a live citation preview, "Why we ask" alert, other names as rows |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/about.html` | About you: profile image, biography, links |
| `fairdm/contrib/onboarding/templates/onboarding/welcome/check.html` | The confirm page (only its name, other names and about you rows here) |
| `fairdm/templates/fairdm/dashboard.html` (getting-started blocks), `fairdm/contrib/onboarding/templates/onboarding/partials/dashboard_setup.html` | "Finish onboarding" at the top of the sidebar, and at the top of the page on a phone. Put in a place of its own, not `dashboard.getting_started` (decisions D6) |

Parity screens: Name at /welcome/name/ as regular.user2, About you at /welcome/about-you/ and
Confirm at /welcome/confirm/ as regular.user, Home with setting up left at / as regular.user2 after
Finish later.

## The shared pieces this feature builds or reuses

In the hand-over's words. Research answers each by name.

- **A row: mark or avatar, name, meta line, actions at the end.** Becomes `c-list` with
  `c-contributor.row` and its actions slot, as `welcome/affiliations.html` already does. Built by
  feature 2, reused by all. (Both exist on `main` already. Say where this feature uses one, or
  that the first sibling to need it adopts it.)
- **"Why we ask".** daisy-cotton's alert as it is, and the form field's help text. Feature 2.
- **Fields with a label, an asterisk when required and help text.** Django forms rendered with
  crispy everywhere. The prototype's `welcome/name.html` still builds "What should we call you?"
  and the name fields by hand: they become a crispy form here.
- **Repeatable rows with an add button.** django-mvp's formset component
  (`c-mvp.form.formset layout="tabular"`) as it is, for other names (`OtherNameFormSet`) and links
  (`LinkFormSet`, at most 3). Features 2 and 5.
- **A web address with https:// joined in front.** No widget of its own: a plain `URLField` laid
  out with crispy's `PrependedText(field, "https://")`, which django-mvp-forms' daisyui template
  pack already draws (`daisyui/layout/prepended_appended_text.html`). `HttpsInput` and its
  template go. Setting up (About you). Note that Django 6.0's `URLField` assumes `https` for an
  address typed without a scheme.
- **Profile image.** django-mvp-forms `ImageInput(aspect_ratio=1, show_input=False, height=9,
  mask="circle")`, as `PersonProfileForm` uses it. As it is. Feature 2.

## Duplication to remove

- The home page draws the onboarding panels twice (`partials/dashboard_setup.html`, once for the
  sidebar and once for the top of a phone's page). One copy once the dashboard can order its
  sidebar above the main column on a phone.
- Inline `style=` attributes across the templates stand in for spacing utilities.
