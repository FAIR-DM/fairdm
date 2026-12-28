# 1. Set up the addon

An addon is a Python package with a short setup module, and a portal turns it on by naming it.

This part writes the three files of an empty `loans` addon and installs it. It ends with the portal reporting the settings the addon contributed. It builds on the sediment cores portal that the [portal tutorial](../../portal-developers/tutorial/1-create-your-portal.md) creates.

## Name the setup module

FairDM finds an addon's settings through one name in the package. Create the folder and the package's `__init__.py`:

```bash
mkdir loans
```

```{literalinclude} ../example/loans/__init__.py
:language: python
:caption: loans/__init__.py
```

`__fdm_setup_module__` is the dotted path of a module in the package. FairDM reads it from every addon the portal names, and the [Addons guide](../guides/addons.md#the-setup-module) says what that module may do.

## Write the setup module

The setup module is a file of settings. FairDM runs it with the portal's settings already in scope, so it extends them rather than replacing them.

```{literalinclude} ../example/loans/fdm_setup.py
:language: python
:caption: loans/fdm_setup.py
```

`INSTALLED_APPS` is already defined when this file runs, and the line adds `loans` to it. Django needs the app for the model you add in the next part.

## Describe the app

Django finds the app's name and the label it shows in the administration from its `AppConfig`:

```{literalinclude} ../example/loans/apps.py
:language: python
:caption: loans/apps.py
:end-before: def ready
```

## Install the addon

Open `config/settings.py` and replace the call to `fairdm.setup()` with this one. The portal keeps its other settings below it.

```{literalinclude} ../example/portal/settings.py
:language: python
:caption: config/settings.py
:start-at: import fairdm
```

`addons` names packages, where `apps` names Django apps. The portal's own `sediments` app stays in `apps`. FairDM applies the addon's settings after its own and before the portal's.

## Check the layers

Ask the portal which layers of settings it composed:

```bash
docker compose exec django python manage.py show_config
```

```text
baseline: found
fairdm override: found
addons: found
portal override: absent
```

`addons: found` means FairDM read your setup module and applied it. Ask where one setting came from:

```bash
docker compose exec django python manage.py show_config INSTALLED_APPS
```

The line that comes back starts `INSTALLED_APPS = ['` and ends `'loans'] (addons)`. The addon's app comes last, and the layer in brackets is the one that last changed the setting.

The addon is installed and does nothing yet. It has no model, and the next part writes the one that stores a loan.
