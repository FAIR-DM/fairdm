# Addons

An addon is a package a portal switches on by naming it, and what it adds arrives without the portal copying a line. It brings its settings, its apps, its pages and its own addresses.

This guide builds on the [tutorial](../tutorial/index.md), which writes the `loans` addon from an empty folder, and on the [settings guide](../../portal-developers/guides/settings.md), which explains the layers of settings a portal is made from. A portal developer needs an addon to do nothing more than name it, so everything here is for the person who writes one. The addon's pages are [plugins](plugins.md), and this guide covers the package around them.

## What an addon is

An addon is a Python package that defines one name, `__fdm_setup_module__`, and a portal lists it in `fairdm.setup`:

```{literalinclude} ../example/portal/settings.py
:language: python
:caption: config/settings.py
:start-at: import fairdm
```

`addons` names packages, where `apps` names Django apps. The addon is an app as well, but it adds itself to `INSTALLED_APPS` from its own setup module, so the portal says it once. FairDM imports each named package and reads its `__fdm_setup_module__`, which holds the dotted path of the package's setup module:

```{literalinclude} ../example/loans/__init__.py
:language: python
:caption: loans/__init__.py
```

## The setup module

The setup module is a file of settings, which FairDM runs with the portal's settings already in scope:

```{literalinclude} ../example/loans/fdm_setup.py
:language: python
:caption: loans/fdm_setup.py
```

The line extends `INSTALLED_APPS` where it could have assigned it, because the list already holds FairDM's apps and the portal's. The module follows five rules:

**It is one file.** `__fdm_setup_module__` names a module, never a package. A package is found but can't be applied, and the addon is skipped with an error that says so, in every environment.

**It extends what is there.** A list is extended with `[*LIST, "new"]` or `+=`, and a dictionary is changed by assigning an item, so the entries FairDM and the portal put there stay.

**It never calls `fairdm.setup()`.** FairDM is already running the module from inside that call, with the settings it has composed so far.

**It sees the portal's environment.** `DJANGO_ENV`, `BASE_DIR` and `env`, the reader of environment variables, are in scope beside the settings, so an addon can read its own variables the way the baseline does.

**It applies whole or not at all.** FairDM runs the module on a private copy of the settings and keeps the result only when it reaches the end. A module that fails after its first line leaves none of its settings behind.

:::{admonition} Assigning a list replaces it
:class: warning

A setup module that writes `INSTALLED_APPS = ["loans"]` replaces the whole list, so the portal starts without `django.contrib.auth` and every app FairDM installed. FairDM doesn't stop it. Extend the list as `loans/fdm_setup.py` does.
:::

## Where its settings sit

The addon's settings are the third of five layers. FairDM's baseline and its own environment override apply first, then the addons in the order `addons=` lists them, then the portal's environment override module, and last the portal's own assignments after the `setup()` call. A later layer wins over an earlier one. An addon can therefore replace what FairDM set, and a portal can always replace what an addon set. A second addon sees what the first wrote.

[`show_config`](../../portal-developers/reference/configuration.md#show_config) lists the layers and where one setting came from:

```bash
docker compose exec django python manage.py show_config
```

```text
baseline: found
fairdm override: found
addons: found
portal override: absent
```

```bash
docker compose exec django python manage.py show_config INSTALLED_APPS
```

The second command prints `INSTALLED_APPS = [` followed by the list, which ends `'loans'] (addons)`. FairDM puts the portal's `apps` and its own apps first, so the addon's app comes after both, and its templates and static files are found after theirs. The layer in brackets is the last to change the setting. A value the portal assigns after `setup()` is not a layer, so `show_config` names the layer before it.

## Its own addresses

An addon that serves pages of its own puts them in `urls.py` beside its `__init__.py`. FairDM looks for `<addon>.urls` for every addon the portal names and includes each at the site root, in `fairdm.conf.urls`, which the portal's own URL configuration includes. The portal adds nothing:

```{literalinclude} ../example/loans/urls.py
:language: python
:caption: loans/urls.py
```

`MyLoans` is a list of the signed-in person's own requests, a `FairDMListView` that needs no template of its own, because it draws each loan with the item template the Loans tab uses:

```{literalinclude} ../example/loans/my_loans.py
:language: python
:caption: loans/my_loans.py
```

The page is served at `/loans/` and named `my-loans`. FairDM's own addresses come first and the permanent links of records come last, so an address of the addon's that looks like a permanent link still reaches the addon. The addon's `urls.py` is only for pages that don't hang from a record. The Loans tab and its pages are plugins, which need no `urls.py`, because registering them gives them an address.

## When an addon fails

A broken setup module is a mistake worth stopping for in production and a nuisance in development. In `development` FairDM logs the problem and skips the addon, so the rest of the portal can still be worked on. In every other environment, `production` and any name FairDM ships no override for, a setup module that can't be found or that raises stops the portal.

| What went wrong | Any environment but `development` | `development` |
|---|---|---|
| The package can't be imported | Logs the error and skips the addon | The same |
| The package has no `__fdm_setup_module__` | Logs a warning and skips the addon | The same |
| The setup module can't be found | Raises `ImproperlyConfigured` | Logs a warning and skips the addon |
| The setup module raises | Raises `ImproperlyConfigured` | Logs a warning and skips the addon |

The messages name the addon. A portal that lists `loan` where it meant `loans` logs this, and starts without the addon:

```text
Could not import addon 'loan': No module named 'loan'
```

A package whose `__fdm_setup_module__` names a module that isn't there stops a production portal with:

```text
django.core.exceptions.ImproperlyConfigured: Addon 'loans' setup module 'loans.fdm_setup' could not be found: No module named 'loans.fdm_setup'
```

A setup module with a typo, `MIDDLEWARE = [*MIDDLWARE, "loans.middleware.Audit"]` for example, stops it with:

```text
django.core.exceptions.ImproperlyConfigured: Addon 'loans' setup module raised while applying its settings: name 'MIDDLWARE' is not defined
```

:::{admonition} A missing addon only logs
:class: warning

A package that can't be imported, or that defines no `__fdm_setup_module__`, is skipped in production too, with a line in the log and nothing else. A portal that depends on an addon should check that [`show_config`](../../portal-developers/reference/configuration.md#addons) shows `addons: found`, or its first sign of the problem is a missing page.
:::

## Addon or app?

A plain app suits what one portal needs: its own sample types, views and templates, listed in `apps`. An addon suits what several portals share, because the portal enables everything with one line:

- **Settings.** Apps, middleware and configuration the addon needs arrive with it, in a setup module that no portal copies.
- **Pages.** Plugins register themselves when the portal starts, and `urls.py` adds addresses.
- **Models.** The addon owns its tables and ships its migrations, as `loans/migrations/0001_initial.py` does.

A package that holds a community's schema can announce itself so that a portal installs it without naming it, as the [schema packages guide](schema-packages.md) shows.

An addon has no hooks beyond these. `setup()` applies its settings and its URLs, and nothing else. The package is installed with the portal's other dependencies, and a portal that doesn't name it in `addons` gets none of it, unless it is a schema package that announces itself.
