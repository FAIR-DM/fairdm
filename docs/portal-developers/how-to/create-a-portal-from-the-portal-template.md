# Create a portal from the portal template

Every portal starts from the portal template that FairDM ships, which [Copier](https://copier.readthedocs.io/) turns into a working portal. This page generates the sediment portal, starts it on your own machine and puts it on GitHub.

The portal runs on its first start, with an example sample type and measurement type, a development stack, the production stack the [deployment guide](../guides/deployment.md) runs and the workflows that test it and publish its image. The [guides](../index.md#guides) then build on it. You need Docker with Compose 2.24 or later, [uv](https://docs.astral.sh/uv/), which runs Copier, and Git.

## Generate the portal

1. Run Copier, which asks four questions:

   ```bash
   uvx copier copy --trust gh:FAIR-DM/fairdm sediment-portal
   ```

   | Question | The sediment portal's answer |
   | --- | --- |
   | The portal's name, as its pages show it | `Sediment Cores` |
   | The Python package for its types | `sediments` |
   | The domain it is served at | `cores.example.org` |
   | The GitHub user or organisation it belongs to | your own |

   A name is letters, digits, spaces, hyphens, full stops and apostrophes, and the package defaults to the name in lower case with underscores. Copier takes the template from FairDM's newest release, and the portal pins FairDM at that release. `--vcs-ref v<version>` takes another release. `--trust` lets the template run `uv lock`, which writes `uv.lock`.

2. Commit the portal, because `copier update` later works only on a committed repository:

   ```bash
   cd sediment-portal
   git init
   git add .
   git commit -m "Generate the portal from the FairDM portal template"
   ```

## Start it

1. Start the development stack. The first start downloads the images and installs the locked dependencies, which takes a few minutes:

   ```bash
   docker compose up --detach
   ```

2. Load the controlled vocabularies, add the licences a dataset can carry and create an account for each portal role:

   ```bash
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   docker compose exec django python manage.py create_dev_accounts
   ```

3. Open <http://localhost:8000> and sign in as `portal.administrator@example.com` with the password `password`.

The home page lists **Rock Samples** and **Density Measurements**, the template's example types in `sediments/models.py`, registered in `sediments/config.py`. Replace them with what your community records, as the [sample types](../guides/sample-types.md) and [measurement types](../guides/measurement-types.md) guides do for sediment cores, and run `makemigrations sediments`.

## Put it on GitHub

Create an empty repository under the owner you named and push the portal to it. Its workflows start on the first push: lint and format checks, a security scan and a package build, the tests on the development image beside PostGIS, and a build of the production image. A push to `main` publishes the image to `ghcr.io/<owner>/sediments`, which the production server pulls.

## What it holds

| File | What it is |
| --- | --- |
| `pyproject.toml`, `uv.lock` | The dependencies, with FairDM pinned to the release the template came from |
| `config/` | The settings, built on `fairdm.setup()`, the URLs, the WSGI application and the Celery application, as the [settings guide](../guides/settings.md) describes |
| `sediments/` | The portal's own app: `models.py`, `config.py` and the first migration |
| `compose.yaml` | The development stack, which the [developing and testing guide](../guides/developing-and-testing.md#running-the-portal) runs |
| `Dockerfile`, `.dockerignore` | The production image |
| `compose.production.yaml`, `.env.example` | The production stack and the settings it reads, which the [deployment guide](../guides/deployment.md#putting-it-on-a-server) puts on a server |
| `.env` | A secret key generated for this machine. Git leaves it out, and an update never writes over it |
| `.github/` | The workflows every pull request runs, the workflow that publishes the image, and Dependabot |
| `.copier-answers.yml` | Your answers and the release the template came from, which `copier update` reads |
| `tests/` | A first test that the types are registered and the home page answers |

:::{admonition} Keep `.copier-answers.yml`
:class: note

[Updating to a newer FairDM](update-a-portal-to-a-newer-fairdm.md) reads the answers file to generate the portal again from the release it came from. Commit it, and don't edit it by hand.
:::
