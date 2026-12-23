# Create a portal from the portal template

FairDM ships a portal template, from which [Copier](https://copier.readthedocs.io/) generates a new portal. You follow this guide to generate one, start it on your own machine and put it in a repository on GitHub. The portal you get runs on the first start, with an example sample type and measurement type registered, and is ready to deploy with its production stack.

## Before you start

You need:

- Docker with Compose 2.24 or later.
- [uv](https://docs.astral.sh/uv/), which runs Copier and writes the portal's lock file.
- Git.

## Steps

1. Generate the portal. Copier asks four questions.

   ```bash
   uvx copier copy --trust gh:FAIR-DM/fairdm my-portal
   ```

   | Question | What to give |
   | --- | --- |
   | The portal's name | The name the portal's pages show, such as `Rock Portal`: letters, digits, spaces, hyphens, full stops and apostrophes |
   | The Python package | The package that holds your sample and measurement types. The default is made from the name, such as `rock_portal` |
   | The domain | The domain the portal will be served at, such as `rocks.example.org` |
   | The GitHub owner | The GitHub user or organisation the repository will belong to |

   Copier takes the template from FairDM's newest release, and the portal pins FairDM at that release. To generate from another release, add `--vcs-ref v<version>`. `--trust` lets the template run `uv lock`, which writes `uv.lock`.

2. Put the portal under version control. `copier update`, which moves the portal to a newer FairDM later, works on a committed repository.

   ```bash
   cd my-portal
   git init
   git add .
   git commit -m "Generate the portal from the FairDM portal template"
   ```

3. Start the development stack.

   ```bash
   docker compose up --detach
   ```

   The first start downloads the images and installs the locked dependencies, which takes a few minutes.

4. Set the portal up: load the controlled vocabularies, add the licences a dataset can carry, and create one account for each portal role.

   ```bash
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   docker compose exec django python manage.py create_dev_accounts
   ```

5. Open <http://localhost:8000> and sign in as `portal.administrator@example.com` with the password `password`.

6. Create an empty repository under the owner you named, and push the portal to it. Its workflows start on the first push.

## The result

The home page lists **Rock Samples** and **Density Measurements**, the example types in `models.py`, registered in `config.py` of the package you named. Replace them with what your community records, as [How to add a sample type](../your-data-model/add-a-sample-type.md) shows, and run `makemigrations` for the package.

The generated portal holds:

| File | What it is |
| --- | --- |
| `pyproject.toml`, `uv.lock` | The portal's dependencies, FairDM pinned to the release the template came from |
| `config/` | The settings, built on `fairdm.setup()`, the URLs, the WSGI application and the Celery application |
| `<package>/` | The portal's own app: `models.py`, `config.py` and the first migration |
| `compose.yaml` | The development stack, described in [How to develop a portal on the development image](../development-and-testing/develop-a-portal-on-the-development-image.md) |
| `Dockerfile` | The production image, described in [How to deploy a portal in a container](deploy-a-portal-in-a-container.md) |
| `compose.production.yaml`, `.env.example` | The production stack and the settings it reads, described in [How to deploy a portal with the production stack](deploy-a-portal-with-the-production-stack.md) |
| `.env` | This machine's settings: a secret key generated for it. Git leaves it out, and an update never writes over it |
| `.github/` | The checks every pull request runs, the workflow that publishes the production image, and Dependabot |
| `.copier-answers.yml` | Your answers and the release the template came from, which `copier update` reads |
| `tests/` | A first test that the types are registered and the home page answers |

The workflows run lint and format checks, a security scan and a package build from the shared workflows FairDM uses, the tests on the development image beside PostGIS, and a build of the production image. A push to `main` publishes the image to `ghcr.io/<owner>/<package>`. To move to a newer FairDM, see [How to update a portal to a newer FairDM](update-a-portal-to-a-newer-fairdm.md).
