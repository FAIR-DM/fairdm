# Developing and testing

A portal is developed on FairDM's development image, against a real PostGIS database, and tested with the factories FairDM ships for its records. Development accounts let you see the portal as each of its roles.

This guide builds on the [deployment guide](deployment.md), whose base images it runs on. The sediment portal was generated from the [portal template](../tutorial/1-create-your-portal.md), which writes its development stack. This guide starts that stack, signs in as each role, fills the portal with records to look at, and writes the factories and tests that keep the `sediments` app working.

## Running the portal

The development image runs the portal from your checkout, with no Dockerfile of your own. The template's `compose.yaml` starts it with PostGIS, Valkey, a Redis server, a worker and Celery beat:

```{literalinclude} ../../../template/compose.yaml
:language: yaml
:caption: compose.yaml
:start-at: "  django: &django"
:end-before: "  worker:"
```

The image version and the PostGIS tag are the ones the portal's FairDM names, as the deployment guide's [version table](deployment.md#which-version-to-use) describes, and `copier update` moves them. Start the stack, which needs Docker with Compose 2.24 or later:

```bash
docker compose up
```

The first start installs the locked dependencies into the `venv` volume. The portal then answers on <http://localhost:8000>, and an edit to a Python file reloads the server. The worker and beat wait for `django` to be healthy, so they never install into the volume at once. Uploaded files are written to `media/` in the checkout and backups to the `backups` volume. On Linux, if your user id isn't 1000, add `user: "<your id>:<your group id>"` to the `django` service, so the container can write to your checkout.

The stack reads `.env` beside it when there is one. The template writes it with a secret key generated for your machine, and Git leaves it out, so any other setting you put there reaches the containers and never the repository. The development image sets `DJANGO_ENV=development`, so the portal runs on FairDM's development settings. Email is printed to the console, and errors show Django's debug pages.

:::{admonition} Debug pages are for your machine only
:class: warning

The debug pages show settings and source code to anyone who can reach them. The compose file publishes the port on `127.0.0.1` alone, so only your own machine can open the portal.
:::

## What the template holds

A portal generated from the template holds these files:

| File | What it is |
| --- | --- |
| `pyproject.toml`, `uv.lock` | The dependencies, with FairDM pinned to the release the template came from |
| `config/` | The settings, built on `fairdm.setup()`, the URLs, the WSGI application and the Celery application, as the [settings guide](settings.md) describes |
| `sediments/` | The portal's own app: `models.py`, `config.py` and the first migration |
| `compose.yaml` | The development stack, which this guide runs |
| `Dockerfile`, `.dockerignore` | The production image |
| `compose.production.yaml`, `.env.example` | The production stack and the settings it reads, which the [deployment guide](deployment.md#putting-it-on-a-server) puts on a server |
| `.env` | A secret key generated for this machine. Git leaves it out, and an update never writes over it |
| `.github/` | The workflows every pull request runs, the workflow that publishes the image, and Dependabot |
| `.copier-answers.yml` | Your answers and the release the template came from, which [updating to a newer FairDM](../how-to/update-a-portal-to-a-newer-fairdm.md) reads to generate the portal again. Commit it, and don't edit it by hand |
| `tests/` | A first test that the types are registered and the home page answers |

## Signing in as each role

A portal role changes what a person sees, and you only notice once you sign in as that role. `create_dev_accounts` makes an account for each of the four roles and one that holds none:

```bash
docker compose exec django python manage.py create_dev_accounts
```

The `django` service migrates the database as it starts, which installs the roles. Each account's password is `password`, and its email address is already confirmed:

| Email | Role |
|---|---|
| `portal.administrator@example.com` | Portal Administrator |
| `data.curator@example.com` | Data Curator |
| `community.manager@example.com` | Community Manager |
| `portal.developer@example.com` | Developer |
| `regular.user@example.com` | None |

Running the command again creates no duplicates. Try a private dataset as the Data Curator, the people list as the Community Manager, and the administration pages as each role. Use these accounts rather than a superuser, which skips the checks the roles exist for. [Portal roles](../../administrators/reference/portal-roles.md) lists what each role may do.

:::{admonition} The accounts refuse to leave development
:class: warning

The password is published here, so the command runs only when `DJANGO_ENV` is `development`. A portal anywhere else that holds one of the addresses refuses to start with `fairdm.E501`, which catches a development database copied to a server.
:::

## Records to look at

A portal with no records shows empty pages. `generate_fake_data` fills it with projects, datasets, samples and measurements, and it uses the portal's own factories for the samples and measurements, listed in its settings:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: FAIRDM_FACTORIES
```

Each entry maps a model's label to the dotted path of its factory, and the command picks one at random for each sample or measurement it makes. With no factories listed, it makes no samples or measurements at all, because the base models can't be saved.

```bash
docker compose exec django python manage.py generate_fake_data --projects 3 --max-samples 10
```

Like the accounts, the command runs only in development. The projects and datasets it makes are private. The [management commands reference](../reference/management-commands.md#generate_fake_data) lists every option. The FairDM repository's own demo has seeds that reach each state of the record pages, such as a private project or a sample with no measurements. They are listed under [development accounts](../reference/development-accounts.md), and `demo/seed/` is a pattern for seeds of your own.

:::{admonition} --clear deletes every record
:class: warning

`generate_fake_data --clear` deletes every measurement, sample, dataset, project, person and organization in the database first, real ones and your own account included. Never run it on a copy of a portal that holds real data.
:::

## A factory for each type

A factory builds a valid record in one call, for tests and development data alike. FairDM's `SampleFactory` and `MeasurementFactory` are abstract, because `Sample` and `Measurement` can't be saved, so each type gets a factory of its own:

```{literalinclude} ../example/sediments/factories.py
:language: python
:caption: sediments/factories.py
:pyobject: SedimentSampleFactory
```

The factories are [factory_boy](https://factoryboy.readthedocs.io/) factories, imported from `fairdm.factories`. `SampleFactory` already fills in `name`, `local_id`, `status` and a new private `dataset`, so a type's factory gives a value to each field of its own that the model requires. A field with a default, or one that may be blank, can be left out. A trait in `Params`, such as `undated`, switches a scenario on with a keyword, as in `SedimentSampleFactory(undated=True)`.

`MeasurementFactory` gives `sample` no default, so a measurement type declares one, in the measurement's own dataset:

```{literalinclude} ../example/sediments/factories.py
:language: python
:caption: sediments/factories.py
:pyobject: GrainSizeMeasurementFactory
```

`SelfAttribute("..dataset")` reads `dataset` from the measurement being built. A test that passes its own `dataset` or `sample` replaces the default. Keep the factories in the app, outside `tests/`, so `generate_fake_data` can import them.

## Tests

FairDM ships factories for every core record, so a test builds only the records it needs, and a change to a FairDM model reaches the tests through the factory. The sediment app's tests check that a measurement is made on a sample of its own dataset, and that the API lists only the samples of a published dataset:

```{literalinclude} ../example/tests/test_sediments.py
:language: python
:caption: tests/test_sediments.py
:start-at: "@pytest.mark.django_db"
```

The tests run with [pytest-django](https://pytest-django.readthedocs.io/), as `docker compose exec django pytest`. Every sample refers to terms in FairDM's vocabularies, such as its status, so the test database needs the vocabularies before the first sample is saved. A `conftest.py` loads them once for the whole run:

```{literalinclude} ../example/tests/conftest.py
:language: python
:caption: tests/conftest.py
:pyobject: django_db_setup
```

Without it, the first sample a test saves fails with a foreign key error that names the missing term. `sync_vocabularies` reads the copies the settings declare, so the tests never fetch a vocabulary over the network.

The factories for FairDM's own records, `ProjectFactory`, `DatasetFactory`, `PersonFactory`, `OrganizationFactory` and `ContributionFactory`, take any field of their model as a keyword. `create_batch(3, ...)` makes several at once. A person who signs in needs `is_active=True` and `is_claimed=True`, and `ContributionFactory(content_object=dataset, contributor=person, level=...)` gives them a level on a record.

### Metadata when asked

A factory makes the record and its parents and stops. It creates descriptions and dates only when the test asks, with `descriptions=2` or `dates=1`, and `descriptions__types` chooses their types by their addresses:

```python
from fairdm.core.vocabularies import ABSTRACT, DESCRIPTION_TYPES

project = ProjectFactory(
    descriptions=2,
    descriptions__types=[ABSTRACT, f"{DESCRIPTION_TYPES}/objectives"],
    dates=1,
)
```

A record holds one description of each type, so a default set would clash with the abstract a test adds of its own. Most tests read no description, and those that do should say which. A type that isn't in the record's vocabulary raises `ValueError` with the list of valid ones, at the line that asked for it. Images follow the same rule, and a factory writes one only with `with_image=True`. The [factories reference](../reference/factories.md) lists every factory and argument.

:::{admonition} Factories are for tests
:class: note

A factory fills fields with invented values. Call one from tests and development commands, never from a view or any other code the portal runs for its users.
:::
