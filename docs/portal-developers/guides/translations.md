# Translations

A portal that offers German shows FairDM's own menus, buttons and messages in German without you translating a word of them. What you translate is what your portal adds.

FairDM ships a message catalogue for German, in `fairdm/locale/de/`, compiled into the package. A visitor picks a language in the language dialog in the header, and Django then reads each marked string from the catalogues it knows. Your portal needs only to offer the language, which `LANGUAGES` does. The sediment portal's production module offers English and German:

```{literalinclude} ../example/config/production.py
:language: python
:caption: config/production.py
:start-at: LANGUAGES
:end-before: PARLER_LANGUAGES
```

The German catalogue is machine-drafted and has not yet been read by a native speaker, so expect the occasional awkward phrase. [Open an issue](https://github.com/FAIR-DM/fairdm/issues) with the string and your wording, or override it as below.

## Changing a string

Your portal's own catalogue wins over FairDM's. Django searches the directories in [`LOCALE_PATHS`](../reference/settings.md#locale_paths) first, and FairDM's default is `project/locale/` under the portal's root. A string you translate there replaces FairDM's translation of the same string, and every string you leave alone keeps FairDM's.

To replace FairDM's German "Projekte" with "Vorhaben", create `project/locale/de/LC_MESSAGES/django.po` holding only that string:

```po
msgid ""
msgstr ""
"Content-Type: text/plain; charset=UTF-8\n"
"Language: de\n"

msgid "Projects"
msgstr "Vorhaben"
```

The `msgid` is the English text exactly as FairDM marks it, found in `fairdm/locale/de/LC_MESSAGES/django.po`. Compile the file, then restart the portal:

```bash
docker compose exec django python manage.py compilemessages
```

## Translating your own text

The same catalogue holds the text your own apps mark for translation. Collect it from the portal's root, which adds your strings to the file without touching FairDM's:

```bash
docker compose exec django python manage.py makemessages --locale de --ignore ".venv/*"
```

Translate the new entries in `project/locale/de/LC_MESSAGES/django.po` and compile again. Both commands need GNU gettext on the machine, which Linux distributions package as `gettext` and macOS offers through Homebrew.

## A language FairDM lacks

FairDM ships German only for now. A portal that offers French shows FairDM's text in English until the portal's own French catalogue translates it. Copy `fairdm/locale/de/LC_MESSAGES/django.po` into `project/locale/fr/LC_MESSAGES/`, translate it and compile it, or [contribute the language to FairDM](../../contributing/translations.md) so every portal gets it.
