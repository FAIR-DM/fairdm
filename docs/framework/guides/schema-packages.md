# Schema packages

A community packages its schema once, and every portal that installs the package has it. Nobody edits a portal's settings, because FairDM finds an installed schema package when the portal starts.

A schema package is an addon that holds a community's sample types, measurement types and pages, and announces itself so that no portal has to name it. This guide builds on the [addons guide](addons.md), which explains the setup module every addon has, and on the [registry guide](the-registry.md), which registers the types. It follows the snow schema in `examples/fairdm-example-schema/`, a package that FairDM's own tests install and keep working.

## What a package holds

The snow schema is a Python package with a `pyproject.toml` beside it. It holds a sample type for a layer of snow, a measurement type for its density and a page that shows both:

```{literalinclude} ../../../examples/fairdm-example-schema/fairdm_example_schema/models.py
:language: python
:caption: fairdm_example_schema/models.py
:start-at: from django.core
:end-before: class DensityMeasurement
```

The types are registered in `config.py` and the page is a plugin in `plugins.py`, exactly as in a portal's own app, because FairDM imports both modules of every installed app:

```{literalinclude} ../../../examples/fairdm-example-schema/fairdm_example_schema/plugins.py
:language: python
:caption: fairdm_example_schema/plugins.py
```

The package is an addon, so its `__init__.py` names a setup module that adds the app to `INSTALLED_APPS`:

```{literalinclude} ../../../examples/fairdm-example-schema/fairdm_example_schema/__init__.py
:language: python
:caption: fairdm_example_schema/__init__.py
```

It also ships its migrations, in `fairdm_example_schema/migrations/`, so a portal that installs it only runs `migrate`.

## How it is found

The package announces itself in its `pyproject.toml`, in the `fairdm.schemas` entry point group. The value is the name of the addon package:

```{literalinclude} ../../../examples/fairdm-example-schema/pyproject.toml
:language: toml
:caption: pyproject.toml
:start-at: project.entry-points
:end-at: example =
```

When a portal calls `fairdm.setup()`, FairDM reads the group, which imports nothing, and loads each package it finds as an addon. Addons the portal names in `addons` load first, in the order it names them, and the discovered packages follow in the order of their entry point names. A package that the portal names and that also announces itself loads once, where the portal named it, so naming a package stays a way to place it earlier.

```bash
docker compose exec django python manage.py show_config INSTALLED_APPS
```

The reply ends `'fairdm_example_schema'] (addons)` for a portal that installed the snow schema and named no addon at all.

A discovered package is held to the same rules as a named one. In `development` one that fails is skipped with a warning, and in every other environment it stops the portal, as [When an addon fails](addons.md#when-an-addon-fails) says.

## What an addon may rely on

An addon can import anything in FairDM, but only a short list of modules and names is promised to keep working between releases. The list is `ADDON_CONTRACT` in `fairdm.conf.contract`, and it is the whole contract:

```{literalinclude} ../../../fairdm/conf/contract.py
:language: python
:caption: fairdm/conf/contract.py
:start-at: ADDON_CONTRACT
:end-at: "fairdm.views"
:append: "    ...\n}"
```

A name is allowed when its module lists it, or lists `*`. A submodule the contract lists counts as a name of its parent, so `from fairdm.api import router` is allowed because `fairdm.api.router` is listed. Anything else may change in a release without notice.

When the portal starts, the `fairdm.W900` check reads the files of every addon that `fairdm.setup()` loaded, found or named, and warns for each import outside the list. It reads the files without running them and leaves out `migrations` and `tests` folders. A package `snow_extras` whose `plugins.py` imports `NON_PRODUCTION_ENVIRONMENTS` on its fourth line shows:

```text
WARNINGS:
snow_extras: (fairdm.W900) Addon 'snow_extras' imports 'NON_PRODUCTION_ENVIRONMENTS' from 'fairdm.conf.environment', which is outside what an addon may rely on (plugins.py, line 4).
	HINT: Import a name the addon contract lists, or ask for the name to be added to it.
```

The warning names the module, the name and the line. Move to a name the contract lists, or ask for yours to be added. FairDM's own tests run the check over the snow schema, so the package shows what the contract allows.

## Checking it yourself

The check is built from functions you can call while you write a package. `is_in_contract` answers for one name, and `breaches_in_package` reads a whole installed package:

```pycon
>>> from fairdm.conf.contract import breaches_in_package, is_in_contract
>>> is_in_contract("fairdm.registry", "register")
True
>>> breaches_in_package("fairdm_example_schema")
[]
```

Each breach it finds is a `Breach` with the `module` and `name` imported, the `path` of the file and the `line`. `breaches_in_source` does the same for the text of one file. `discover_schema_packages` returns the names of the installed schema packages, and `loaded_addons` in `fairdm.conf.addons` holds every package that `fairdm.setup()` set out to load, which is what the check reads.

## Publishing the package

A schema package is published like any Python package, with the build backend its `pyproject.toml` names. It depends on `fairdm`, and a portal that installs it brings its own FairDM:

```{literalinclude} ../../../examples/fairdm-example-schema/pyproject.toml
:language: toml
:caption: pyproject.toml
:end-before: "[build-system]"
```

Build it with `uv build` in the package's folder and upload the result to PyPI with `uv publish`. The snow schema is an example to copy from and is not published. Choose a version range for `fairdm` that a release of FairDM can satisfy, and publish a new version when the schema changes, with its migrations.

## Installing one

A portal installs the package as it installs any dependency, and runs its migrations:

```bash
uv add fairdm-example-schema
docker compose exec django python manage.py migrate
```

Nothing else is written. The portal's types list, its sample and measurement pages and the snow profile page now include the package's.

Loading code from an installed package when the portal starts is a decision the portal makes by installing it, so install only packages you trust. A portal that wants to load only the addons it names switches discovery off with one environment variable, in its `stack.env` or wherever it sets its environment:

```text
FAIRDM_DISCOVER_SCHEMAS=false
```

`show_config` then lists only the packages named in `addons`.
