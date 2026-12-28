# Translating FairDM

FairDM's own text lives in one message catalogue for each language, so every portal gets a translation without writing one. This page is for a contributor who changes marked text or adds a language.

The catalogues are in `fairdm/locale/<language>/LC_MESSAGES/`. `django.po` is the source a person edits, and `django.mo` is its compiled form. Both are committed, because the built package must carry the compiled file: Hatch ships everything under `fairdm/`, and a portal has no gettext step of its own. The catalogue is found as the `fairdm` app's own `locale` directory, so the strings of every FairDM app are in it. A portal's `LOCALE_PATHS` is searched first, which is how [a portal overrides a string](../portal-developers/guides/translations.md#changing-a-string).

## Marking a string

Wrap text a person reads in `gettext` or `gettext_lazy` in Python, and in `{% translate %}` or `{% blocktranslate %}` in a template. Mark a plural with `ngettext` or `{% blocktranslate count %}`. Use named placeholders so a translator can reorder them. Never build a sentence from marked pieces, because word order differs between languages.

## Regenerating the catalogue

Install GNU gettext (`gettext` on Debian and Ubuntu, `brew install gettext` on macOS). From `fairdm/`, run:

```bash
cd fairdm
python ../manage.py makemessages --locale de --no-obsolete --add-location=file \
  --ignore node_modules --ignore static --ignore tests --ignore migrations
python ../manage.py compilemessages --locale de
```

`--no-obsolete` drops strings the code no longer marks, and `--add-location=file` keeps the file names without line numbers so a small code change does not rewrite hundreds of lines. New strings arrive with an empty translation. Fill them in, then commit the `.po` and `.mo` files together. A test fails when the committed `.mo` is not what `django.po` compiles to, when a string is untranslated, and when a translation loses a placeholder of its source.

Reuse the wording Django's own German catalogue and the installed packages' catalogues already use for the same word. "Anmelden" for "Log in" is Django's, so FairDM uses it.

## Adding a language

1. Run `makemessages` with `--locale <code>` (`fr`, for example). It creates the `.po` file in `fairdm/locale/fr/LC_MESSAGES/`.
2. Translate every entry, keeping each placeholder (`{name}`, `%(name)s`, HTML tags) exactly as it is in the English text.
3. Run `compilemessages --locale <code>` and commit both files.
4. Extend `tests/test_locale/test_catalogue.py` with a check that a known string appears in the new language.
5. Add a changelog fragment in `changelog.d/`.

A language is only a change to a catalogue, so it needs no change to the settings: a portal offers it by listing it in `LANGUAGES`.
